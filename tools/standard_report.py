"""HIVE Alpha — STANDARD REPORT (build session 2026-12-18). One call runs any long/short DAILY strategy through every standard check.
Development data only: devdata.guard truncates every bar/minute file at 2025-01-01 (no 2025 / Jan-Sep 2026 row can enter).

usage (python, from alpha/tools):
    import standard_report as sr
    spec = sr.Strategy(name='R13', plain='Turtle 20-day breakout, skip bear', signals=sr.r13_signals, stop=sr.atr_stop(2.0), knobs=4)
    rep = sr.report(spec)                      # -> dict of tables; writes cards/SR_<name>.md / .png / _*.csv
    python3 standard_report.py R13|G100|COINFLIP|MONDAY    (built-in specs)

STRATEGY API
  signals(d) -> dict with any of 'long_entry','long_exit','short_entry','short_exit' (bool arrays, len(d)).
     d = daily bars DataFrame: ts (bar open, unix s), o,h,l,c,v, atr (14-bar mean true range), regime ('bull'/'chop'/'bear', warmup->'chop'),
     regime_prev (label of the previous bar = what was known at this bar's open). Decided at bar i CLOSE, filled at bar i+1 OPEN.
  stop(d, i, side) -> stop price for a position filled at the open of bar i (or None). Checked intrabar from the fill bar on;
     BTC/ETH/SOL fill at the WORST 1-minute price after the cross (L-006); other coins fill at the stop price (lite, disclosed). Stop fee 0.80% always.
  Engine order per bar (identical to exit_lab): pending exit at open -> pending entry at open -> stop check -> exit signal / entry signal.
  Sizing: stake = ratio x equity (default 0.99), cash accounting, daily mark-to-market equity. Shorts pay carry (default 0.03%/day of notional).

C0 lookahead self-check: signals recomputed on data truncated at 12 cut points must not change (review F1).
CHECKS (headline 0.80%/side on every fill; 0.40% optimistic beside it, stop fills stay 0.80%):
  per coin BTC/ETH/SOL 2021-24: net, MTM DD, ret/DD vs B&H (B&H pays one entry + one exit fill), W/L, avg days, ex-best-trade, ex-best-year,
  bull/sideways/bear split (regime of previous day, as regime_score), random twins (500 all-random + 500 same-direction random, same trade count,
  holding times and stop distances; percentile), MAE on 1-minute data, clock offsets (daily bars rebuilt from 1h at 0/4/8/12/16/20 UTC).
  yearly walk-forward folds on BTC 2014-24 / ETH 2017-24 / SOL 2021-24 (median + worst, bull capture; walk_forward.md rule).
  EW portfolios (simple_core: equal weight, quarterly rebalance) vs EW-B&H and the honest baseline EW-G50 (L-089).
  breadth on the 10 unseen coins 2021-24 (lite stops).
DEV SCREEN (pre-stated 2026-12-18 before any strategy was run; all must pass; placebos must fail):
  C1 ret/DD > B&H ret/DD on >=2 of 3 core coins           C2 EW 3-coin ret/DD > EW-G50 baseline (same window, same cost)
  C3 folds: worst fold >= 0.5x B&H worst AND median fold >= 0, on 3 of 3 coins
  C4 market types on >=2 of 3 coins: bear days > B&H bear days, sideways days >= 0, bull capture >= 1/3 of B&H bull days
  C5 breadth: ret/DD > B&H ret/DD on >=6 of 10 unseen coins
  C6 ex-best-trade net > 0 on 3/3 coins and ex-best-year net > 0 on >=2/3 coins
  C7 random twins: >= 95th percentile vs same-direction random twins on >=2 of 3 coins
  C8 clock offsets: every offset net > 0 on >=2 of 3 coins (no clock luck, L-069)
A pass here is "development candidate" only. WIN still needs 2025 validation + sealed 2026 holdout (RUNBOOK)."""
import os, sys, math, json, numpy as np, pandas as pd
from dataclasses import dataclass, field
from typing import Callable, Optional
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import devdata
CORE = ['BTC', 'ETH', 'SOL']; BREADTH = list(devdata.BREADTH)
devdata.guard(CORE + BREADTH, minutes=True)
import turtle_sim
from turtle_sim import bars, worst_fill
from regime import labels
import walk_forward as wf, simple_core as sc

CARDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cards')
CUT = devdata.CUT
MAIN = ('2021-01-01', '2025-01-01')                 # per-coin headline window (SOL starts after listing + warm-up)
FOLDS = wf.WIN                                       # BTC 2014-, ETH 2017-, SOL 2021-06-17 (to 2025-01-01)
EWU = sc.U                                           # BTC+ETH 2017-24, BTC+ETH+SOL 2021-06-17..24
OFFSETS = [0, 4, 8, 12, 16, 20]
HEAD, OPT, SFEE = 0.008, 0.004, 0.008

@dataclass
class Strategy:
    name: str
    signals: Callable
    stop: Optional[Callable] = None
    knobs: int = 0                      # parameters chosen/tuned (L-083)
    variants: int = 1                   # variants tried so far on dev data (multiple-testing log)
    plain: str = ''                     # one plain-English line for the chart/key
    timeframe: str = '1d'
    ratio: float = 0.99
    carry_in: bool = False              # also act on the signal of the bar before the window (always-in styles, e.g. G100)
    short_carry: float = 0.0003
    offsets: bool = True                # clock-offset test relevant (daily bars rebuilt from 1h)

# ---------------------------------------------------------------- data
def _regime(c):
    s = c.rolling(200).mean(); p = s.shift(20)
    r = np.where(p.isna(), 'chop', np.where((c > s) & (s > p), 'bull', np.where((c < s) & (s < p), 'bear', 'chop')))
    return r

def prep(df):
    d = df[['ts', 'o', 'h', 'l', 'c', 'v']].copy().reset_index(drop=True)
    tr = np.maximum(d.h - d.l, np.maximum((d.h - d.c.shift()).abs(), (d.l - d.c.shift()).abs())); d['atr'] = tr.rolling(14).mean()
    d['regime'] = _regime(d.c); d['regime_prev'] = pd.Series(d.regime).shift(1).fillna('chop').values
    return d

_daily = {}
def daily(coin, offset=0):
    k = (coin, offset)
    if k in _daily: return _daily[k]
    if offset == 0:
        d = prep(bars(coin, 1440))
        ref = pd.Series((d.ts.values//86400)*86400).map(labels(coin)).fillna('chop').replace('warmup', 'chop').values
        assert (ref == d.regime.values).all(), f'regime mismatch {coin}'
    else:
        h = pd.read_csv(f'{turtle_sim.D}/{turtle_sim.SYM[coin]}_60.csv', header=None, usecols=[0, 1, 2, 3, 4, 5], names=['ts', 'o', 'h', 'l', 'c', 'v'])
        h = h[h.ts < CUT].sort_values('ts').drop_duplicates('ts')
        g = (h.ts - offset*3600)//86400
        x = h.groupby(g).agg(o=('o', 'first'), h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), v=('v', 'sum')).iloc[:-1]
        x['ts'] = x.index*86400 + offset*3600
        d = prep(x.reset_index(drop=True))
    _daily[k] = d; return d

def is_core(coin): return coin in CORE

# ---------------------------------------------------------------- engine
def run(spec, coin, start, end, fee=HEAD, offset=0, sfee=SFEE, minute_stops=True):
    """Returns (E daily MTM equity Series indexed by bar ts, trades DataFrame). $1,000 start."""
    d = daily(coin, offset); S = spec.signals(d)
    n0 = len(d); z = np.zeros(n0, bool)
    le, lx = np.asarray(S.get('long_entry', z), bool), np.asarray(S.get('long_exit', z), bool)
    se, sx = np.asarray(S.get('short_entry', z), bool), np.asarray(S.get('short_exit', z), bool)
    s, e = (int(pd.Timestamp(x, tz='UTC').timestamp()) for x in (start, end))
    first = max(int(np.searchsorted(d.ts.values, s)), 70); n = int(np.searchsorted(d.ts.values, e))
    O, H, L, C, V, TS = (d[x].values for x in ['o', 'h', 'l', 'c', 'v', 'ts'])
    le = le & (V > 0); se = se & (V > 0)
    fill = (worst_fill if (minute_stops and is_core(coin)) else (lambda c_, t0, t1, st, side: st))
    cash = 1000.0; pos = None; pend = None; pend_out = False; eqs = []; trades = []
    if spec.carry_in and first >= 1:
        if le[first-1]: pend = 1
        elif se[first-1]: pend = -1
    def close(px, fx, why, t_out, j):
        nonlocal cash, pos
        q, sd = pos['qty'], pos['side']
        days = (t_out - pos['t'])/86400
        cy = q*pos['entry']*spec.short_carry*days if sd < 0 else 0.0
        pnl = sd*q*(px - pos['entry']) - q*px*fx - cy
        cash += pnl
        trades.append(dict(side='long' if sd > 0 else 'short', entry_i=pos['i'], exit_i=j, entry_ts=pos['t'], exit_ts=t_out,
                           entry_date=pd.to_datetime(pos['t'], unit='s').date(), exit_date=pd.to_datetime(t_out, unit='s').date(),
                           entry=pos['entry'], exit=px, reason=why, sd=pos['sd'], days=round(days, 2),
                           net_pct=round(100*(pnl - pos['stake']*fee)/pos['stake'], 3)))
        pos = None
    for i in range(first, n):
        if pend_out and pos: close(O[i], fee, 'exit_signal', TS[i], i)
        pend_out = False
        if pend is not None:
            stake = cash*spec.ratio; q = stake*(1 - fee)/O[i]; cash -= stake*fee
            st = spec.stop(d, i, 'long' if pend > 0 else 'short') if spec.stop else None
            pos = dict(qty=q, entry=O[i], t=TS[i], i=i, stake=stake, side=pend, stop=st,
                       sd=(abs(O[i] - st)/O[i] if st is not None else None)); pend = None
        if pos and pos['stop'] is not None:
            st = pos['stop']
            if pos['side'] > 0 and L[i] <= st:
                px = min(O[i], st); px = fill(coin, TS[i], TS[i] + 86400, st, 'long') if px == st else px
                close(px, sfee, 'stop_loss', TS[i] + 86400, i)
            elif pos['side'] < 0 and H[i] >= st:
                px = max(O[i], st); px = fill(coin, TS[i], TS[i] + 86400, st, 'short') if px == st else px
                close(px, sfee, 'stop_loss', TS[i] + 86400, i)
        if pos:
            if (pos['side'] > 0 and lx[i]) or (pos['side'] < 0 and sx[i]): pend_out = True
        elif i < n - 1:
            if le[i]: pend = 1
            elif se[i]: pend = -1
        eqs.append((TS[i], cash + (pos['side']*pos['qty']*(C[i] - pos['entry']) if pos else 0.0)))
    if pos: close(C[n-1], fee, 'window_end', TS[n-1] + 86400, n - 1)
    E = pd.Series([x[1] for x in eqs], index=[x[0] for x in eqs], dtype=float); E.iloc[-1] = cash
    return E, pd.DataFrame(trades)

def lookahead_check(spec, coin='BTC', cuts=12):
    """F1 (review 2026-12-18): recompute the signals on data truncated at several cut points; any signal of bar i < cut that changes when
    later bars are added means the rule looks ahead. Returns number of mismatching cut points (0 = clean)."""
    d = daily(coin); full = spec.signals(d); bad = 0
    for cut in np.linspace(400, len(d) - 1, cuts).astype(int):
        part = spec.signals(prep(d.iloc[:cut][['ts', 'o', 'h', 'l', 'c', 'v']]))
        for k in full:
            if not np.array_equal(np.asarray(full[k], bool)[:cut], np.asarray(part[k], bool)[:cut]): bad += 1; break
    return bad

def rets(E): r = E.pct_change(); r.iloc[0] = E.iloc[0]/1000 - 1; return r
def comp(x): return 100*(np.prod(1 + np.asarray(x)) - 1)
def mdd(x): return wf.dd(pd.Series(np.asarray(x)))
def bh_rets(coin, idx, fee, offset=0):
    d = daily(coin, offset).set_index('ts').loc[idx]; r = (d.c/d.c.shift() - 1).values; r[0] = d.c.iloc[0]/d.o.iloc[0] - 1
    r[0] = (1 + r[0])*(1 - fee) - 1; r[-1] = (1 + r[-1])*(1 - fee) - 1; return pd.Series(r, index=idx)

# ---------------------------------------------------------------- pieces
def wl(tl):
    if len(tl) == 0: return 0, 0, 0.0
    w = int((tl.net_pct > 0).sum()); return w, len(tl) - w, round(tl.days.mean(), 1)

def ex_best_trade(tl, ratio):
    if len(tl) < 2: return 0.0
    x = tl.net_pct.drop(tl.net_pct.idxmax()).values; return round(100*(np.prod(1 + ratio*x/100) - 1), 1)

def year_stats(r):
    yr = pd.to_datetime(r.index, unit='s').year; ys = pd.Series({y: comp(r[yr == y]) for y in sorted(set(yr))})
    best = ys.idxmax(); ex = comp(r[yr != best]); tot = comp(r)
    share = (math.log1p(ys[best]/100)/math.log1p(tot/100)) if tot > 0 and ys[best] > -100 else float('nan')
    return ys, best, round(ex, 1), round(100*share) if share == share else None

def regime_split(coin, r, b, offset=0):
    d = daily(coin, offset).set_index('ts'); lab = d.regime_prev.reindex(r.index).values
    out = {}
    for g in ['bull', 'chop', 'bear']:
        m = lab == g; out[g] = (round(comp(r[m]), 1), round(comp(b[m]), 1), int(m.sum()))
    bs, bb = out['bull'][0], out['bull'][1]; out['bull_capture'] = round(bs/bb, 2) if bb > 0 else None
    return out

def twin_price(O, H, L, C, s, h, sd, side, fee, sfee, n):
    e = O[s]; end = min(s + h, n - 1)
    if sd is not None and sd == sd:
        st = e*(1 - sd) if side > 0 else e*(1 + sd)
        seg = L[s:end] if side > 0 else H[s:end]
        hit = np.nonzero(seg <= st)[0] if side > 0 else np.nonzero(seg >= st)[0]
        if len(hit):
            k = s + hit[0]; px = min(O[k], st) if side > 0 else max(O[k], st); return px, sfee, e
    px = O[end] if s + h <= n - 1 else C[n - 1]; return px, fee, e

def trade_pct(px, fx, e, side, fee): return side*(1 - fee)*(px/e - 1) - fee - (1 - fee)*(px/e)*fx

def twins(spec, coin, tl, fee=HEAD, N=500, seed=7):
    d = daily(coin); s0, e0 = (int(pd.Timestamp(x, tz='UTC').timestamp()) for x in MAIN)
    first = max(int(np.searchsorted(d.ts.values, s0)), 70); n = int(np.searchsorted(d.ts.values, e0))
    O, H, L, C = (d[x].values[:n] for x in ['o', 'h', 'l', 'c'])
    if len(tl) == 0: return None
    hs = np.array([(j - i + 1) if why == 'stop_loss' else max(j - i, 1) for i, j, why in zip(tl.entry_i, tl.exit_i, tl.reason)])
    sds = tl.sd.values.astype(float) if 'sd' in tl else np.full(len(tl), np.nan)
    sides = np.where(tl.side.values == 'long', 1, -1)
    def net(starts, hh, ss, sdd):
        eq = 1.0
        for s, h, sd_, sg in zip(starts, hh, sdd, ss):
            px, fx, e = twin_price(O, H, L, C, s, h, sd_, sg, fee, SFEE, n); eq *= 1 + spec.ratio*trade_pct(px, fx, e, sg, fee)
        return 100*(eq - 1)
    real = net(tl.entry_i.values, hs, sides, sds)
    rng = np.random.default_rng(seed); k = len(tl); span = n - 1 - first
    res = {'all': [], 'same': []}
    for kind in res:
        for _ in range(N):
            p = rng.permutation(k); hh, sdd = hs[p], sds[p]
            free = span - hh.sum()
            if free < 0: hh = np.maximum(1, (hh*span/hh.sum()*0.9).astype(int)); free = span - hh.sum()
            g = np.sort(rng.integers(0, free + 1, k)); starts = first + g + np.concatenate([[0], np.cumsum(hh)[:-1]])
            ss = rng.choice([-1, 1], k) if kind == 'all' else sides[p]
            res[kind].append(net(starts, hh, ss, sdd))
    pa, ps = (round(100*np.mean(np.array(res[x]) < real)) for x in ('all', 'same'))
    return dict(real_repriced=round(real, 1), pct_all=pa, pct_same=ps, med_all=round(np.median(res['all']), 1), med_same=round(np.median(res['same']), 1),
                p95_same=round(np.percentile(res['same'], 95), 1))

def mae(coin, tl):
    if not is_core(coin) or len(tl) == 0: return None
    ts, h, l = turtle_sim.minutes(coin); out = []
    for _, t in tl.iterrows():
        a, b = np.searchsorted(ts, t.entry_ts), np.searchsorted(ts, t.exit_ts)
        if b <= a: continue
        if t.reason == 'stop_loss' and t.sd == t.sd and t.sd is not None:     # count only until the stop filled
            st = t.entry*(1 - t.sd) if t.side == 'long' else t.entry*(1 + t.sd)
            hit = np.nonzero(l[a:b] <= st)[0] if t.side == 'long' else np.nonzero(h[a:b] >= st)[0]
            if len(hit): b = a + hit[0] + 1
        adv =(l[a:b].min()/t.entry - 1) if t.side == 'long' else -(h[a:b].max()/t.entry - 1)
        out.append((100*adv, 100*t.sd if t.sd is not None and t.sd == t.sd else np.nan))
    if not out: return None
    m = np.array(out); beyond = int(np.nansum(-m[:, 0] > m[:, 1] + 0.5)) if np.isfinite(m[:, 1]).any() else None
    return dict(median_mae=round(np.median(m[:, 0]), 1), worst_mae=round(m[:, 0].min(), 1),
                planned_risk=round(np.nanmedian(m[:, 1]), 1) if np.isfinite(m[:, 1]).any() else None, beyond_stop=beyond)

def folds(spec, coin, fee):
    a, b = FOLDS[coin]; E, tl = run(spec, coin, a, b, fee); r = rets(E); bh = bh_rets(coin, r.index, 0.0)
    yr = pd.to_datetime(r.index, unit='s').year; F = []
    for y in sorted(set(yr)):
        m = yr == y; F.append(dict(year=y, days=int(m.sum()), strat=round(comp(r[m]), 1), bh=round(comp(bh[m]), 1)))
    F = pd.DataFrame(F); Fs = F[F.days >= 180]; up = Fs[Fs.bh > 0]
    cap = round((up.strat/up.bh).median(), 2) if len(up) else None
    wb, ws = Fs.bh.min(), Fs.strat.min()
    return F, dict(folds=len(Fs), median=round(Fs.strat.median(), 1), worst=round(ws, 1), bh_worst=round(wb, 1), bull_capture=cap,
                   a_bear=bool(ws >= 0.5*wb) if wb < 0 else True, b_median=bool(Fs.strat.median() >= 0), c_bull=bool(cap is not None and cap >= 0.5))

_base = {}
def baseline(fee):
    if fee in _base: return _base[fee]
    out = {}
    for u, (coins, a, b) in EWU.items():
        S = {}
        for c in coins: x = wf.sleeves(c, a, b, fee); x['G50'] = wf.g50(x, fee).values; S[c] = x
        idx = sorted(set.intersection(*[set(S[c].index) for c in coins]))
        for sl in ['BH', 'G100', 'G50']:
            r = sc.ew(pd.DataFrame({c: S[c].loc[idx, sl] for c in coins}), fee); out[(u, sl)] = (round(comp(r)), round(mdd(r), 1), round(comp(r)/mdd(r), 2))
    _base[fee] = out; return out

def ew(spec, fee):
    out = {}
    for u, (coins, a, b) in EWU.items():
        R = {}
        for c in coins: E, _ = run(spec, c, a, b, fee); R[c] = rets(E)
        idx = sorted(set.intersection(*[set(R[c].index) for c in coins]))
        r = sc.ew(pd.DataFrame({c: R[c].loc[idx] for c in coins}), fee); m = mdd(r)
        out[u] = (round(comp(r)), round(m, 1), round(comp(r)/m, 2) if m else None)
    return out

def per_coin_g50(coin, fee):
    a, b = MAIN; x = wf.sleeves(coin, a, b, fee); r = wf.g50(x, fee); return round(comp(r), 1), round(mdd(r), 1)

# ---------------------------------------------------------------- report
def report(spec, fast=False, write=True, n_twins=500):
    rows, foldrows, chk = [], [], {}
    chk['C0 no lookahead (signals stable when later bars are added)'] = lookahead_check(spec) == 0
    core = {}
    for coin in CORE:
        row = dict(coin=coin)
        for fee, tag in [(HEAD, ''), (OPT, '_040')]:
            E, tl = run(spec, coin, *MAIN, fee=fee); r = rets(E); b = bh_rets(coin, r.index, fee)
            net, m = comp(r), mdd(r); bn, bm = comp(b), mdd(b)
            row.update({'net'+tag: round(net, 1), 'dd'+tag: round(m, 1), 'ret_dd'+tag: round(net/m, 2) if m else None})
            if fee == HEAD:
                w, l, ad = wl(tl); ys, by, exy, share = year_stats(r); rg = regime_split(coin, r, b)
                row.update(bh_net=round(bn, 1), bh_dd=round(bm, 1), bh_ret_dd=round(bn/bm, 2), trades=len(tl), W=w, L=l, avg_days=ad,
                           ex_best_trade=ex_best_trade(tl, spec.ratio), best_year=int(by), best_year_share=share, ex_best_year=exy,
                           bull=rg['bull'][0], bh_bull=rg['bull'][1], chop=rg['chop'][0], bh_chop=rg['chop'][1], bear=rg['bear'][0], bh_bear=rg['bear'][1],
                           bull_capture=rg['bull_capture'], g50_net=per_coin_g50(coin, fee)[0], g50_dd=per_coin_g50(coin, fee)[1])
                core[coin] = (E, tl, r, b)
        if not fast:
            tw = twins(spec, coin, core[coin][1], N=n_twins); row.update({f'twin_{k}': v for k, v in (tw or {}).items()})
            ma = mae(coin, core[coin][1]); row.update({f'mae_{k}': v for k, v in (ma or {}).items()})
            if spec.offsets:
                on = []
                for off in OFFSETS:
                    E, _ = run(spec, coin, *MAIN, fee=HEAD, offset=off); on.append(round(comp(rets(E)), 1))
                row.update(offset_nets=on, offset_min=min(on), offset_max=max(on))
        F, fs = folds(spec, coin, HEAD); F.insert(0, 'coin', coin); foldrows.append(F)
        row.update({'fold_'+k: v for k, v in fs.items()})
        rows.append(row)
    T = pd.DataFrame(rows)
    EW = {fee: ew(spec, fee) for fee in (HEAD, OPT)}; BASE = {fee: baseline(fee) for fee in (HEAD, OPT)}
    BR = []
    if not fast:
        for coin in BREADTH:
            E, tl = run(spec, coin, *MAIN, fee=HEAD); r = rets(E); b = bh_rets(coin, r.index, HEAD); w, l, ad = wl(tl)
            n_, m_ = comp(r), mdd(r); bn, bm = comp(b), mdd(b)
            BR.append(dict(coin=coin, net=round(n_, 1), dd=round(m_, 1), ret_dd=round(n_/m_, 2) if m_ else None, bh_net=round(bn, 1), bh_dd=round(bm, 1),
                           bh_ret_dd=round(bn/bm, 2), trades=len(tl), W=w, L=l, avg_days=ad))
    BR = pd.DataFrame(BR)
    # ---- dev screen
    u3 = 'BTC+ETH+SOL 2021-24'
    chk['C1 ret/DD > B&H on >=2/3 coins'] = int((T.ret_dd.fillna(-9) > T.bh_ret_dd).sum()) >= 2
    chk['C2 EW 3-coin ret/DD > EW-G50'] = (EW[HEAD][u3][2] or -9) > BASE[HEAD][(u3, 'G50')][2]
    chk['C3 folds bear+median ok on 3/3'] = bool((T.fold_a_bear & T.fold_b_median).all())
    mt = [(r.bear > r.bh_bear) and (r.chop >= 0) and (r.bull_capture is not None and r.bull_capture >= 1/3) for r in T.itertuples()]
    chk['C4 market types ok on >=2/3'] = sum(mt) >= 2
    if len(BR): chk['C5 breadth ret/DD > B&H on >=6/10'] = int((BR.ret_dd.fillna(-9) > BR.bh_ret_dd).sum()) >= 6
    chk['C6 ex-best-trade>0 3/3 & ex-best-year>0 2/3'] = bool((T.ex_best_trade > 0).all() and (T.ex_best_year > 0).sum() >= 2)
    if 'twin_pct_same' in T: chk['C7 twins >=95th pct on >=2/3'] = int((T.twin_pct_same.fillna(0) >= 95).sum()) >= 2
    if 'offset_min' in T: chk['C8 all clock offsets >0 on >=2/3'] = int((T.offset_min > 0).sum()) >= 2
    if not all(chk.values()): verdict = 'FAILS dev screen'
    elif len(chk) < 9: verdict = f'INCOMPLETE ({len(chk)}/9 checks run; no pass possible)'      # F4: fast mode / offsets off cannot pass
    else: verdict = 'PASSES dev screen (candidate only)'
    out = dict(spec=spec, table=T, folds=pd.concat(foldrows), ew=EW, base=BASE, breadth=BR, checks=chk, verdict=verdict, core=core)
    if write: write_outputs(out)
    return out

def md(out):
    s, T, BR = out['spec'], out['table'], out['breadth']; u3, u2 = 'BTC+ETH+SOL 2021-24', 'BTC+ETH 2017-24'
    L = [f'# Standard report — {s.name}', '', f'{s.plain}', '',
         f'Timeframe {s.timeframe} · knobs {s.knobs} · variants tried {s.variants} · dev data only (to 2024-12-31) · headline cost 0.80%/side, optimistic 0.40%.', '',
         f'**Verdict: {out["verdict"]}**', '', '| Check | Result |', '|---|---|']
    L += [f'| {k} | {"PASS" if v else "FAIL"} |' for k, v in out['checks'].items()]
    L += ['', '## Per coin, 2021-24 (0.80%/side; 0.40% in brackets)', '',
          '| | ' + ' | '.join(T.coin) + ' |', '|---|' + '---|'*len(T)]
    def r_(lab, f): L.append(f'| {lab} | ' + ' | '.join(f(r) for r in T.itertuples()) + ' |')
    r_('Net %', lambda r: f'{r.net:+.0f}% ({r.net_040:+.0f}%)')
    r_('Worst drop (MTM)', lambda r: f'{r.dd:.0f}%')
    r_('Return / worst drop', lambda r: f'{r.ret_dd}')
    r_('Buy & hold net / drop / ratio', lambda r: f'{r.bh_net:+.0f}% / {r.bh_dd:.0f}% / {r.bh_ret_dd}')
    r_('Honest baseline G50 net / drop', lambda r: f'{r.g50_net:+.0f}% / {r.g50_dd:.0f}%')
    r_('Trades, W/L, avg days', lambda r: f'{r.trades}, {r.W}/{r.L}, {r.avg_days}d')
    r_('Net without best trade', lambda r: f'{r.ex_best_trade:+.0f}%')
    r_('Best year (share of gain) / net without it', lambda r: f'{r.best_year} ({r.best_year_share}%) / {r.ex_best_year:+.0f}%')
    r_('Bull days: strat vs B&H (capture)', lambda r: f'{r.bull:+.0f}% vs {r.bh_bull:+.0f}% ({r.bull_capture})')
    r_('Sideways days: strat vs B&H', lambda r: f'{r.chop:+.0f}% vs {r.bh_chop:+.0f}%')
    r_('Bear days: strat vs B&H', lambda r: f'{r.bear:+.0f}% vs {r.bh_bear:+.0f}%')
    r_('Yearly folds: median / worst (B&H worst)', lambda r: f'{r.fold_median:+.0f}% / {r.fold_worst:+.0f}% ({r.fold_bh_worst:+.0f}%), n={r.fold_folds}')
    r_('Fold bull capture', lambda r: f'{r.fold_bull_capture}')
    if 'twin_pct_same' in T:
        r_('Random twins: pct vs same-dir / all-random', lambda r: f'{r.twin_pct_same} / {r.twin_pct_all} (twin median {r.twin_med_same:+.0f}%)')
    if 'mae_median_mae' in T:
        r_('MAE 1-min: median / worst (planned stop; trades >0.5pp past it)', lambda r: f'{r.mae_median_mae}% / {r.mae_worst_mae}% ({r.mae_planned_risk}; {r.mae_beyond_stop})')
    if 'offset_nets' in T:
        r_('Clock offsets 0/4/8/12/16/20 UTC net', lambda r: '/'.join(f'{x:+.0f}' for x in r.offset_nets))
    e8, e4, b8 = out['ew'][HEAD], out['ew'][OPT], out['base'][HEAD]
    L += ['', '## Equal-weight portfolios (quarterly rebalance) vs honest baseline', '', '| Universe | Strategy net / drop / ratio | EW-G50 | EW-G100 | EW-B&H |', '|---|---|---|---|---|']
    for u in (u3, u2):
        L.append(f'| {u} | {e8[u][0]:+}% / {e8[u][1]}% / **{e8[u][2]}** (0.40%: {e4[u][2]}) | {b8[(u,"G50")][2]} | {b8[(u,"G100")][2]} | {b8[(u,"BH")][2]} |')
    if len(BR):
        k = int((BR.ret_dd.fillna(-9) > BR.bh_ret_dd).sum())
        L += ['', f'## Breadth: 10 unseen coins 2021-24 (lite stops) — beats B&H ret/DD on {k}/10; median net {BR.net.median():+.0f}% vs B&H {BR.bh_net.median():+.0f}%', '',
              '| Coin | Net | Drop | Ratio | B&H ratio | Trades W/L |', '|---|---|---|---|---|---|']
        L += [f'| {r.coin} | {r.net:+.0f}% | {r.dd:.0f}% | {r.ret_dd} | {r.bh_ret_dd} | {r.W}/{r.L} |' for r in BR.itertuples()]
    L += ['', 'Notes: B&H pays one entry and one exit fill. Fold table uses B&H without fees (as walk_forward.py). Stops on breadth coins fill at the stop (no 1-minute files).',
          'Random twins: same trade count, holding times and stop distances, random entry days (and random side for all-random), priced with daily bars; the strategy is repriced the same way.',
          'Known biases (review 2026-12-18): twins shuffle stop distances between trades, which favours strategies WITH stops by ~5 percentile points (treat C7 near 95 as borderline);',
          'breadth stops fill at the stop price (optimistic); short equity does not mark accrued carry until exit. Placebos fail mostly on costs: a low-turnover random rule is the harder control.']
    return '\n'.join(L)

def chart(out, path):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    s, T = out['spec'], out['table']; u3 = 'BTC+ETH+SOL 2021-24'
    panels = [(r.coin + ' 2021-24', [('Buy & hold', r.bh_net, r.bh_dd, '—', None), ('Honest baseline\n(gated core + Turtle)', r.g50_net, r.g50_dd, '—', None),
                                      (s.name, r.net, r.dd, f'{r.W}/{r.L}', r.avg_days)]) for r in T.itertuples()]
    e, bb = out['ew'][HEAD][u3], out['base'][HEAD]
    panels.append(('3 coins equal weight\n2021-06 to 2024', [('Buy & hold', bb[(u3, 'BH')][0], bb[(u3, 'BH')][1], '—', None),
                   ('Honest baseline\n(gated core + Turtle)', bb[(u3, 'G50')][0], bb[(u3, 'G50')][1], '—', None), (s.name, e[0], e[1], '', None)]))
    fig, axs = plt.subplots(1, len(panels), figsize=(4.2*len(panels), 5.6), sharey=False)
    col = ['#9e9e9e', '#a9c7e8', '#1f5fa8']
    for ax, (title, bars_) in zip(axs, panels):
        vals = [b[1] for b in bars_]; ax.bar(range(3), vals, color=col, width=0.65)
        top = max(max(vals), 1); bot = min(min(vals), 0)
        for k, (lab, v, dd_, wl_, ad) in enumerate(bars_):
            txt = f'{v:+.0f}%\nworst drop {dd_:.0f}%' + (f'\nW/L {wl_}' if wl_ not in ('—', '') else '') + (f'\navg {ad:.0f} days' if ad else '') + f'\n{s.timeframe}'
            ax.text(k, (v if v >= 0 else 0) + 0.02*(top - bot), txt, ha='center', va='bottom', fontsize=7.5)
        ax.set_xticks(range(3)); ax.set_xticklabels([b[0] for b in bars_], fontsize=7.5); ax.set_ylim(bot*1.15 if bot < 0 else 0, top*1.55)
        ax.set_title(title, fontsize=10); ax.axhline(0, color='k', lw=0.6); ax.spines[['top', 'right']].set_visible(False); ax.tick_params(axis='y', labelsize=7)
    axs[0].set_ylabel('Net return after 0.80% fees per side (%)', fontsize=8)
    fig.suptitle(f'{s.name}: {s.plain}  —  {out["verdict"]}', fontsize=11)
    fig.text(0.01, 0.01, 'Key: net = after 0.80% fees on every buy and sell · worst drop = biggest fall from a peak, day by day · W/L = winning/losing trades · '
             'avg days = average holding time · 1d = daily candles · honest baseline = half "hold coin unless bear market", half Turtle R13 · development data 2021-24 only',
             fontsize=7, wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.94)); fig.savefig(path, dpi=130); plt.close(fig)

def write_outputs(out):
    nm = out['spec'].name.replace(' ', '_')
    open(f'{CARDS}/SR_{nm}.md', 'w').write(md(out))
    out['table'].to_csv(f'{CARDS}/SR_{nm}_table.csv', index=False); out['folds'].to_csv(f'{CARDS}/SR_{nm}_folds.csv', index=False)
    if len(out['breadth']): out['breadth'].to_csv(f'{CARDS}/SR_{nm}_breadth.csv', index=False)
    chart(out, f'{CARDS}/SR_{nm}.png')

# ---------------------------------------------------------------- built-in specs (reference + placebos)
def atr_stop(k):
    def f(d, i, side):
        a = d.atr.values[i-1]; o = d.o.values[i]; return o - k*a if side == 'long' else o + k*a
    return f

def r13_signals(d):     # frozen R13: 20-day breakout, 10-day low exit, enter only if signal-day regime != bear (stop via atr_stop(2.0))
    h20 = d.h.rolling(20).max().shift(1); l10 = d.l.rolling(10).min().shift(1)
    return dict(long_entry=((d.c > h20) & (d.regime != 'bear')).values, long_exit=(d.c < l10).values)

def g100_signals(d):    # gated core: hold while the day's regime != bear (filled next open)
    return dict(long_entry=(d.regime != 'bear').values, long_exit=(d.regime == 'bear').values)

def coinflip_signals(d, p_in=0.10, p_out=0.10):   # PLACEBO: random entries/exits, seed fixed per data series
    u = np.random.default_rng(int(d.ts.iloc[0]) % 2**32).random((2, 20000))[:, :len(d)]   # fixed-length draw: stable when bars are added
    return dict(long_entry=u[0] < p_in, long_exit=u[1] < p_out)

def monday_signals(d):  # PLACEBO: buy every Monday open (signal on Sunday bar), sell Friday open (signal on Thursday bar)
    wd = pd.to_datetime(d.ts, unit='s').dt.weekday.values; return dict(long_entry=wd == 6, long_exit=wd == 3)

SPECS = {
    'R13': Strategy('R13', r13_signals, atr_stop(2.0), knobs=4, variants=14, plain='Turtle 20-day breakout, 10-day exit, 2xATR stop, skip bear (frozen)'),
    'G100': Strategy('G100', g100_signals, None, knobs=2, variants=1, plain='Hold the coin unless the 200-day rule says bear (frozen)', ratio=1.0, carry_in=True),
    'COINFLIP': Strategy('COINFLIP', coinflip_signals, None, knobs=0, plain='PLACEBO: random coin-flip entries and exits (10%/day)'),
    'MONDAY': Strategy('MONDAY', monday_signals, None, knobs=0, plain='PLACEBO: buy every Monday, sell Friday'),
}

if __name__ == '__main__':
    names = sys.argv[1:] or ['R13']
    for nm in names:
        o = report(SPECS[nm]); print(md(o)); print()

"""Card SHORT-B "bear-regime short" (research/short_b_bear_short.md, pre-registered 2026-12-18 04:08 PT). RESEARCH ONLY.
Entry: bear regime AND close < prior 50-day low -> short at next open. Cover: close > SMA50 -> next open.
Guardrail stop: intrabar high >= entry*(1+0.9/lev) -> forced cover (worst 1m fill on BTC/ETH/SOL; level on breadth coins), 0.80%.
Carry 0.03%/day of entry notional. Notional = lev x 99% equity. Daily mark-to-market equity. Development data only (devdata guard).
usage: python3 short_b.py -> ../cards/shortb_*.csv"""
import os, numpy as np, pandas as pd
import devdata
devdata.guard(['BTC','ETH','SOL'] + list(devdata.BREADTH), minutes=True)
import turtle_sim
from turtle_sim import bars
from regime import labels
from regime_sim import run as rsim
import regime_score as rs
def split(coin, tl, a, b, fee=0.008):   # regime_score.daily_returns (1x, carry excluded), buckets with no days -> None
    D = rs.daily_returns(coin, tl, pd.Timestamp(a), pd.Timestamp(b), fee); o = {}
    for g in ['bull', 'chop', 'bear']:
        x = D[D.regime == g]; o[g] = round(100*(np.prod(1 + x.strat) - 1), 1) if len(x) else None; o['bh_'+g] = round(100*(np.prod(1 + x.bh) - 1), 1) if len(x) else None
        o['days_'+g] = len(x)
    return o
CARDS = os.path.join(os.path.dirname(__file__), '..', 'cards')
FEE, CARRY, RATIO = 0.008, 0.0003, 0.99
CELLS = {'BTC 2014-15': ('BTC','2014-01-01','2016-01-01'), 'BTC 2018': ('BTC','2018-01-01','2019-01-01'), 'ETH 2018': ('ETH','2018-01-01','2019-01-01'),
         'BTC 2022': ('BTC','2022-01-01','2023-01-01'), 'ETH 2022': ('ETH','2022-01-01','2023-01-01'), 'SOL 2022': ('SOL','2022-01-01','2023-01-01')}
FULL = {'BTC': ('2014-01-01','2025-01-01'), 'ETH': ('2017-01-01','2025-01-01'), 'SOL': ('2021-06-17','2025-01-01')}

def run(coin, a, b, lev=1.0, n=50, cover_sma=50, fee=FEE, carry=CARRY, lite=False):
    d = bars(coin, 1440).copy().reset_index(drop=True)
    reg = pd.Series(d.ts).map(labels(coin)).fillna('chop').replace('warmup', 'chop').values
    lo = d.l.rolling(n).min().shift(1); s50 = d.c.rolling(cover_sma).mean()
    ent = (reg == 'bear') & (d.c < lo) & (d.v > 0); cov = (d.c > s50).values
    t0, t1 = (int(pd.Timestamp(x, tz='UTC').timestamp()) for x in (a, b))
    idx = np.nonzero((d.ts >= t0) & (d.ts < t1))[0]
    O, H, C, TS = d.o.values, d.h.values, d.c.values, d.ts.values
    eq = 1000.0; pos = None; pend_in = pend_out = False; eqs = []; trades = []
    def close(i, px, fx, why, t_out):
        nonlocal eq, pos
        q = pos['qty']; days = (t_out - pos['t'])/86400; cy = q*pos['entry']*carry*days
        pnl = q*(pos['entry'] - px) - pos['fee_in'] - q*px*fx - cy
        if pnl < -pos['stake']: pnl = -pos['stake']; why = 'liquidated_margin_lost'   # isolated margin: loss capped at posted margin (fix 2026-12-18, see card)
        eq += pnl
        trades.append(dict(side='short', entry_date=pd.to_datetime(pos['t'], unit='s').date(), exit_date=pd.to_datetime(TS[i], unit='s').date(),
                           entry=pos['entry'], exit=round(px, 6), reason=why, days=round(days, 1), carry_usd=round(cy, 2),
                           net_pct=round(100*pnl/pos['stake'], 2), eq_factor=1 + pnl/(pos['stake']/RATIO)))
        pos = None
    for k, i in enumerate(idx):
        if pend_out and pos: close(i, O[i], fee, 'cover_signal', TS[i])
        pend_out = False
        if pend_in:
            stake = eq*RATIO; N = lev*stake; pos = dict(entry=O[i], t=TS[i], stake=stake, qty=N/O[i], fee_in=N*fee, stop=O[i]*(1 + 0.9/lev)); pend_in = False
        if pos and H[i] >= pos['stop']:
            st = pos['stop']; px = max(O[i], st)
            if px == st and not lite and coin in ('BTC','ETH','SOL'): px = turtle_sim.worst_fill(coin, TS[i], TS[i] + 86400, st, 'short')
            close(i, px, fee, 'guardrail_stop', TS[i] + 86400)
        if pos and cov[i]: pend_out = True
        elif not pos and ent[i] and k < len(idx) - 1: pend_in = True
        m = eq if not pos else eq + pos['qty']*(pos['entry'] - C[i]) - pos['fee_in'] - pos['qty']*pos['entry']*carry*(TS[i] - pos['t'])/86400
        eqs.append((TS[i], m))
    if pos: close(idx[-1], C[idx[-1]], fee, 'window_end', TS[idx[-1]] + 86400); eqs[-1] = (eqs[-1][0], eq)
    E = pd.Series([x[1] for x in eqs], index=[x[0] for x in eqs])
    return E, pd.DataFrame(trades)

def stats(E, tl):
    r = E.pct_change(); r.iloc[0] = E.iloc[0]/1000 - 1
    e = np.r_[1000.0, E.values]; dd = 100*(1 - e/np.maximum.accumulate(e)).max()
    net = 100*(E.iloc[-1]/1000 - 1)
    o = dict(net=round(net, 1), mtm_dd=round(dd, 1), ret_dd=round(net/dd, 2) if dd > 0 else None, trades=len(tl))
    if len(tl):
        o.update(wins=int((tl.net_pct > 0).sum()), losses=int((tl.net_pct <= 0).sum()), avg_days=round(tl.days.mean(), 1), carry_usd=round(tl.carry_usd.sum(), 1),
                 guardrail_stops=int(tl.reason.isin(['guardrail_stop','liquidated_margin_lost']).sum()), liquidations=int((tl.reason == 'liquidated_margin_lost').sum()), best_trade=tl.net_pct.max(), worst_trade=tl.net_pct.min(),
                 ex_best=round(100*(np.prod(tl.eq_factor.drop(tl.net_pct.idxmax())) - 1), 1) if len(tl) > 1 else 0.0)
    else: o.update(wins=0, losses=0, avg_days=0, carry_usd=0, guardrail_stops=0, ex_best=0.0)
    return o

def bh(coin, a, b):
    d = bars(coin, 1440); t0, t1 = (int(pd.Timestamp(x, tz='UTC').timestamp()) for x in (a, b)); d = d[(d.ts >= t0) & (d.ts < t1)]
    x = (d.c/d.c.shift() - 1).values; x[0] = d.c.iloc[0]/d.o.iloc[0] - 1
    e = np.r_[1.0, np.cumprod(1 + x)]; return round(100*(e[-1] - 1), 1), round(100*(1 - e/np.maximum.accumulate(e)).max(), 1), pd.Series(x, index=d.ts.values)

def first_legs(cont):
    tops = [('BTC','2013-10-06','2014-02-01','2016-01-01'), ('BTC','2017-11-01','2018-01-31','2019-01-01'), ('BTC','2021-10-01','2021-12-31','2023-01-01'),
            ('ETH','2017-12-01','2018-02-28','2019-01-01'), ('ETH','2021-10-01','2021-12-31','2023-01-01'), ('SOL','2021-10-01','2021-12-31','2023-01-01')]
    out = []
    for c, ta, tb, end in tops:
        d = bars(c, 1440).copy(); d['date'] = pd.to_datetime(d.ts, unit='s')
        w = d[(d.date >= ta) & (d.date < tb)]; top = w.loc[w.c.idxmax()]
        after = d[(d.date > top.date) & (d.date < end)]; tr = after.loc[after.c.idxmin()]
        lab = pd.Series(labels(c)); lab = lab[(lab.index > top.ts) & (lab.index < tr.ts)]
        fb = lab[lab == 'bear']; fbd = pd.to_datetime(fb.index[0], unit='s').date() if len(fb) else None
        tl = cont[c][1]; tl = tl[(pd.to_datetime(tl.entry_date) > top.date) & (pd.to_datetime(tl.entry_date) < tr.date)]
        if len(tl):
            e0 = tl.iloc[0]; share = np.log(top.c/e0.entry)/np.log(top.c/tr.c)
        else: e0 = None; share = 1.0
        out.append(dict(coin=c, top_date=top.date.date(), top=top.c, trough_date=tr.date.date(), trough=tr.c, decline_pct=round(100*(1 - tr.c/top.c), 1),
                        first_bear_label=fbd, first_shortb_entry=None if e0 is None else e0.entry_date, entry_px=None if e0 is None else e0.entry,
                        share_of_decline_missed=round(100*min(max(share, 0), 1), 1)))
    return pd.DataFrame(out)

if __name__ == '__main__':
    pd.set_option('display.width', 260); pd.set_option('display.max_columns', 40)
    rows, TL = [], []
    for cell, (c, a, b) in CELLS.items():
        bn, bd, _ = bh(c, a, b); rows.append(dict(cell=cell, version='B&H (long)', net=bn, mtm_dd=bd))
        r12, t12 = rsim(c, a, b, long_ok=set(), short_ok={'bear'}, fee=FEE, stop_fee=FEE, carry_per_day=CARRY)
        rows.append(dict(cell=cell, version='R12 bear breakdown short (carry)', net=r12['net_pct'], mtm_dd=r12['mdd_pct'], trades=r12['trades'], wins=r12['wins'],
                         losses=r12['losses'], avg_days=r12['avg_days'], dd_note='closed-trade DD'))
        for lev in (1.0, 2.0):
            E, tl = run(c, a, b, lev=lev); rows.append(dict(cell=cell, version=f'SHORT-B {lev:.0f}x', **stats(E, tl)))
            if len(tl): TL.append(tl.assign(cell=cell, lev=lev))
            if lev == 1.0 and len(tl):
                rows[-1].update(split(c, tl, a, b))
        E4, tl4 = run(c, a, b, lev=1.0, fee=0.004); rows.append(dict(cell=cell, version='SHORT-B 1x @0.40% (optimistic)', **stats(E4, tl4)))
    CT = pd.DataFrame(rows)
    # continuous full-window runs + yearly folds
    cont, frows, crow = {}, [], []
    for c, (a, b) in FULL.items():
        for lev in (1.0, 2.0):
            E, tl = run(c, a, b, lev=lev)
            if lev == 1.0: cont[c] = (E, tl)
            crow.append(dict(coin=c, window=f'{a[:4]}-2024', lev=lev, **stats(E, tl)))
            if lev == 1.0 and len(tl):
                crow[-1].update(split(c, tl, a, b))
        E, tl = cont[c]; r = E.pct_change(); r.iloc[0] = E.iloc[0]/1000 - 1; _, _, bx = bh(c, a, b)
        yr = pd.to_datetime(E.index, unit='s').year
        for y in sorted(set(yr)):
            x = r[yr == y]; xb = bx[pd.to_datetime(bx.index, unit='s').year == y]
            frows.append(dict(coin=c, year=y, days=len(x), shortb=round(100*(np.prod(1 + x) - 1), 1), bh=round(100*(np.prod(1 + xb) - 1), 1),
                              trades_entered=int((pd.to_datetime(tl.entry_date).dt.year == y).sum()) if len(tl) else 0))
    CR, FR = pd.DataFrame(crow), pd.DataFrame(frows)
    # breadth (lite stops at the level), 1x
    br = []
    for c in devdata.BREADTH:
        E, tl = run(c, '2021-01-01', '2025-01-01', lev=1.0, lite=True); bn, bd, _ = bh(c, '2021-01-01', '2025-01-01')
        yr = pd.to_datetime(E.index, unit='s').year; r = E.pct_change(); r.iloc[0] = E.iloc[0]/1000 - 1
        br.append(dict(coin=c, **stats(E, tl), y2022=round(100*(np.prod(1 + r[yr == 2022]) - 1), 1), bh_net=bn, bh_dd=bd))
        if len(tl): TL.append(tl.assign(cell='breadth '+c, lev=1.0))
    BR = pd.DataFrame(br); FL = first_legs(cont); T = pd.concat(TL, ignore_index=True)
    for name, x in [('cells', CT), ('continuous', CR), ('folds', FR), ('breadth', BR), ('first_legs', FL), ('trades', T)]: x.to_csv(f'{CARDS}/shortb_{name}.csv', index=False)
    print(CT.to_string(index=False)); print(CR.to_string(index=False)); print(FR.to_string(index=False)); print(BR.to_string(index=False)); print(FL.to_string(index=False))
    print(T[T.lev == 1.0].to_string(index=False))

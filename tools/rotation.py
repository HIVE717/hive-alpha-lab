"""HIVE Alpha — ROTATION study (research/rotation.md, pre-registered). Weekly: rank 13 coins by 84-day return, hold top 3 equal weight,
only when BTC regime (tools/regime.py) on the signal day is not bear, else cash. Fill next open, fee on traded notional.
Benchmarks: EW B&H (monthly rebalance), BTC B&H, G100 on BTC. Windows: dev 2021-01-01..2025-01-01; extra 2018-01-01..2021-01-01.
Never loads 2025/2026 into any calculation (data cut at 2025-01-01).
usage: python3 rotation.py   (writes cards/rotation_*.csv/png)"""
import os, sys, numpy as np, pandas as pd
from regime import labels
import turtle_sim
D = os.path.join(os.path.dirname(__file__), '..', '..', 'kraken_ohlcvt')
CARDS = os.path.join(os.path.dirname(__file__), '..', 'cards')
SYM = {'BTC':'XBTUSD','ETH':'ETHUSD','SOL':'SOLUSD','XRP':'XRPUSD','ADA':'ADAUSD','DOGE':'XDGUSD','LINK':'LINKUSD','LTC':'LTCUSD',
       'ATOM':'ATOMUSD','XMR':'XMRUSD','BCH':'BCHUSD','ALGO':'ALGOUSD','XLM':'XLMUSD'}
CUT = int(pd.Timestamp('2025-01-01').timestamp()); LB = 84; TOPN = 3; DAY = 86400
WD = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']

def panel():
    O, C, REAL = {}, {}, {}
    for k, f in SYM.items():
        d = pd.read_csv(f'{D}/{f}_1440.csv', header=None, usecols=[0,1,4], names=['ts','o','c']).sort_values('ts').drop_duplicates('ts')
        d = d[d.ts < CUT].set_index('ts'); O[k], C[k] = d.o, d.c
    idx = np.arange(int(pd.Timestamp('2014-01-01').timestamp()), CUT, DAY)
    C = pd.DataFrame(C).reindex(idx); REAL = C.notna(); O = pd.DataFrame(O).reindex(idx)
    Cf = C.ffill(); O = O.fillna(Cf.shift())            # missing day: open = previous close, close = previous close
    return O, Cf, REAL
O, C, REAL = panel()
# BTC regime: regime.py uses turtle_sim.bars (full file); labels of day t use data up to t's close only. Restrict to < CUT.
REG = pd.Series(labels('BTC')); REG = REG[REG.index < CUT].reindex(C.index).fillna('warmup')

def eligible(t, coins):
    p = t - LB*DAY
    return [k for k in coins if p in REAL.index and REAL.at[t, k] and REAL.at[p, k]]

def sim(A, B, signal, fee, coins=tuple(SYM)):
    """signal(t, elig) -> dict target weights or None (no rebalance). Signals evaluated at close of t for t in [A-1d, B-2d]; fill at t+1 open."""
    a, b = int(pd.Timestamp(A).timestamp()), int(pd.Timestamp(B).timestamp())
    days = np.arange(a, b, DAY); cash = 1000.0; H = {}; pend = None
    eq, fees, turn, contrib, fills, legs = [], 0.0, 0.0, {k: 0.0 for k in coins}, [], []
    open_tr = {}   # coin -> (entry ts, entry price)
    t0 = a - DAY
    g = signal(t0, eligible(t0, coins)) if True else None
    pend = g
    for t in days:
        pc = C.loc[t - DAY]; o = O.loc[t]; c = C.loc[t]
        for k in H: v = H[k]*o[k]/pc[k]; contrib[k] += v - H[k]; H[k] = v        # prev close -> open
        if pend is not None:
            tot = cash + sum(H.values()); tgt = {k: w*tot for k, w in pend.items()}
            tr = sum(abs(tgt.get(k, 0) - H.get(k, 0)) for k in set(tgt) | set(H))
            f = fee*tr; fees += f; turn += tr; fills.append(t)
            for k in list(open_tr):
                if k not in tgt or tgt[k] == 0:
                    e_t, e_p = open_tr.pop(k); legs.append((k, e_t, t, o[k]/e_p - 1))
            for k in tgt:
                if tgt[k] > 0 and k not in open_tr: open_tr[k] = (t, o[k])
            tot -= f; H = {k: w*tot for k, w in pend.items() if w > 0}; cash = tot - sum(H.values()); pend = None
        for k in H: v = H[k]*c[k]/o[k]; contrib[k] += v - H[k]; H[k] = v        # open -> close
        if t <= b - 2*DAY:
            pend = signal(t, eligible(t, coins))
        eq.append(cash + sum(H.values()))
    # final exit fill at last close
    f = fee*sum(H.values()); fees += f; turn += sum(H.values()); eq[-1] -= f
    for k, (e_t, e_p) in open_tr.items(): legs.append((k, e_t, days[-1] + DAY, C.at[days[-1], k]/e_p - 1))
    E = pd.Series(eq, index=days)
    return dict(E=E, fees=fees, turn=turn, contrib=contrib, fills=fills, legs=legs)

def rot_signal(wd, coins_ok=None):
    def s(t, elig):
        if pd.Timestamp(t, unit='s').weekday() != wd: return None
        if REG.at[t] == 'bear': return {}
        el = [k for k in elig if coins_ok is None or k in coins_ok]
        r = {k: C.at[t, k]/C.at[t - LB*DAY, k] - 1 for k in el}
        top = sorted(r, key=r.get, reverse=True)[:TOPN]
        return {k: 1.0/len(top) for k in top}
    return s
def ew_signal(t, elig):
    if pd.Timestamp(t + DAY, unit='s').day != 1: return None        # last day of month
    return {k: 1.0/len(elig) for k in elig}
def btc_bh(t, elig):
    return {'BTC': 1.0} if pd.Timestamp(t + DAY, unit='s') == START[0] else None
def g100(t, elig):
    return {} if REG.at[t] == 'bear' else {'BTC': 1.0}
START = [None]

def periods_ret(E, fills, A):
    r = E.pct_change(); r.iloc[0] = E.iloc[0]/1000 - 1
    bounds = list(fills) + [E.index[-1] + DAY]
    per = []
    for i in range(len(bounds) - 1):
        m = (E.index >= bounds[i]) & (E.index < bounds[i+1]); per.append((bounds[i], np.prod(1 + r[m]) - 1, m))
    return r, per

def stats(R, A, years, ex_best=0):
    E = R['E']; r, per = periods_ret(E, R['fills'], A)
    if ex_best:
        best = sorted(per, key=lambda x: x[1], reverse=True)[:ex_best]
        r = r.copy()
        for _, _, m in best: r[m] = 0.0
        E = 1000*np.cumprod(1 + r)
    net = 100*(E.iloc[-1]/1000 - 1); dd = 100*(1 - E/np.maximum.accumulate(np.r_[1000.0, E.values])[1:]).max()
    reg = pd.Series(E.index - DAY).map(REG).replace('warmup', 'chop').values
    yr = pd.to_datetime(E.index, unit='s').year
    o = dict(net=round(net, 1), mtm_dd=round(dd, 1), ret_dd=round(net/dd, 2) if dd else np.nan)
    for g in ['bull', 'chop', 'bear']: o[g] = round(100*(np.prod(1 + r.values[reg == g]) - 1), 1)
    for y in years: o[str(y)] = round(100*(np.prod(1 + r.values[yr == y]) - 1), 1)
    nyr = len(E)/365.25
    o.update(fees_usd=round(R['fees'], 1), turnover_x_per_yr=round(R['turn']/E.mean()/nyr, 2), rebalances=len(R['fills']))
    L = R['legs']
    if L:
        rets = np.array([x[3] for x in L]); held = np.array([(x[2]-x[1])/DAY for x in L])
        o.update(trades=len(L), W=int((rets > 0).sum()), L=int((rets <= 0).sum()), avg_days=round(held.mean(), 1))
    if per:
        pr = np.array([p[1] for p in per]); o.update(periods=len(per), best3=' '.join(f'{pd.Timestamp(p[0],unit="s").date()}:{100*p[1]:+.0f}%' for p in sorted(per, key=lambda x: x[1], reverse=True)[:3]))
    return o

def run_window(A, B, years, fee):
    START[0] = pd.Timestamp(A)
    rows, res = [], {}
    res['EW B&H'] = sim(A, B, ew_signal, fee); res['BTC B&H'] = sim(A, B, btc_bh, fee); res['G100 BTC'] = sim(A, B, g100, fee)
    for wd in range(7): res[f'ROT {WD[wd]}'] = sim(A, B, rot_signal(wd), fee)
    for k, R in res.items():
        s = stats(R, A, years); rows.append(dict(window=f'{A[:4]}-{int(B[:4])-1}', fee=fee, strat=k, **s))
    ex = stats(res['ROT Sun'], A, years, ex_best=3); rows.append(dict(window=f'{A[:4]}-{int(B[:4])-1}', fee=fee, strat='ROT Sun ex-best-3', **ex))
    # concentration + ex-top-coin rerun
    ctb = res['ROT Sun']['contrib']; tot = sum(ctb.values())
    top = max(ctb, key=ctb.get)
    R2 = sim(A, B, rot_signal(6, coins_ok=[k for k in SYM if k != top]), fee)
    rows.append(dict(window=f'{A[:4]}-{int(B[:4])-1}', fee=fee, strat=f'ROT Sun ex-{top}', **stats(R2, A, years)))
    return rows, res, ctb

if __name__ == "__main__" and len(sys.argv) == 1:
    allrows, conc, eqs = [], [], {}
    for (A, B, yrs) in [('2021-01-01', '2025-01-01', [2021, 2022, 2023, 2024]), ('2018-01-01', '2021-01-01', [2018, 2019, 2020])]:
        for fee in [0.008, 0.004]:
            rows, res, ctb = run_window(A, B, yrs, fee); allrows += rows
            tot = sum(ctb.values())
            for k, v in sorted(ctb.items(), key=lambda x: -x[1]):
                n = sum(1 for x in res['ROT Sun']['legs'] if x[0] == k)
                conc.append(dict(window=f'{A[:4]}-{int(B[:4])-1}', fee=fee, coin=k, pnl_usd=round(v, 1), share_pct=round(100*v/tot, 1) if tot else None, trades=n))
            if fee == 0.008:
                for k, R in res.items(): eqs[(A[:4], k)] = R['E']
                pd.DataFrame(res['ROT Sun']['legs'], columns=['coin', 'entry_ts', 'exit_ts', 'price_ret']).assign(
                    entry=lambda d: pd.to_datetime(d.entry_ts, unit='s').dt.date, exit=lambda d: pd.to_datetime(d.exit_ts, unit='s').dt.date,
                    price_ret_pct=lambda d: (100*d.price_ret).round(1))[['coin', 'entry', 'exit', 'price_ret_pct']].to_csv(f'{CARDS}/rotation_trades_{A[:4]}.csv', index=False)
    T = pd.DataFrame(allrows); T.to_csv(f'{CARDS}/rotation_table.csv', index=False)
    pd.DataFrame(conc).to_csv(f'{CARDS}/rotation_concentration.csv', index=False)
    pd.DataFrame({f'{w}_{k}': e for (w, k), e in eqs.items() if w == '2021'}).assign(date=lambda d: pd.to_datetime(d.index, unit='s').date).to_csv(f'{CARDS}/rotation_equity_2021_24.csv', index=False)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
    print(T.drop(columns=['best3']).to_string())
    print(T[T.strat.str.startswith('ROT Sun')][['window', 'fee', 'strat', 'best3']].to_string())
    print(pd.DataFrame(conc).to_string())

def charts():
    """python3 rotation.py charts — reads cards/rotation_table.csv; writes rotation_net.png, rotation_offsets.png, rotation_regime.png"""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    T = pd.read_csv(f'{CARDS}/rotation_table.csv'); T = T[(T.window == '2021-2024') & (T.fee == 0.008)].set_index('strat')
    GRAY, LIGHT, BLUE, RED = '#8c8c8c', '#cfcfcf', '#2b6cb0', '#c0392b'
    order = [('EW B&H', 'EW buy & hold\n(13 coins, monthly)', GRAY), ('BTC B&H', 'BTC buy & hold', GRAY), ('G100 BTC', 'G100 on BTC\n(gated core)', BLUE),
             ('ROT Sun', 'ROTATION base\n(Sun, top-3, gated)', LIGHT), ('ROT Sun ex-best-3', 'ROT ex-best-3\nperiods', LIGHT), ('ROT Sun ex-DOGE', 'ROT without\nDOGE in universe', LIGHT)]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    for i, (k, lab, col) in enumerate(order):
        r = T.loc[k]; ax.bar(i, r.net, color=col, edgecolor='#555')
        wl = f"W/L {int(r.W)}/{int(r.L)}" if not pd.isna(r.W) else ''
        ax.text(i, max(r.net, 0) + 25, f"{r.net:+.0f}%\nDD {r.mtm_dd:.0f}%\nret/DD {r.ret_dd:.2f}\n{wl}\navg {r.avg_days:.0f}d · 1d", ha='center', va='bottom', fontsize=8)
    ax.set_xticks(range(len(order))); ax.set_xticklabels([o[1] for o in order], fontsize=8); ax.axhline(0, color='k', lw=.6)
    ax.set_ylim(min(-80, T.loc[[o[0] for o in order]].net.min() - 40), T.loc[[o[0] for o in order]].net.max()*1.45)
    ax.set_ylabel('net % after costs'); ax.set_title('Rotation vs benchmarks · 13 coins · 2021–2024 · REALISTIC 0.80% per side (development) — FAIL')
    fig.text(.01, .01, 'W/L = coin holdings (entry→exit) for rotation; benchmarks count position legs. DD = mark-to-market. Gray = buy & hold; light gray = failed/diagnostic.', fontsize=7)
    fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(f'{CARDS}/rotation_net.png', dpi=130); plt.close(fig)
    # offsets
    fig, ax = plt.subplots(figsize=(10, 4.8)); ks = [f'ROT {w}' for w in WD]
    for i, k in enumerate(ks):
        r = T.loc[k]; ok = r.ret_dd > T.loc['EW B&H'].ret_dd and r.ret_dd > T.loc['BTC B&H'].ret_dd
        ax.bar(i, r.ret_dd, color=BLUE if ok else LIGHT, edgecolor='#555')
        ax.text(i, r.ret_dd + .6, f"{r.net:+.0f}%\nDD {r.mtm_dd:.0f}%", ha='center', fontsize=8)
    ax.axhline(T.loc['EW B&H'].ret_dd, color=GRAY, ls='--', label=f"EW B&H ret/DD {T.loc['EW B&H'].ret_dd:.2f}")
    ax.axhline(T.loc['BTC B&H'].ret_dd, color='k', ls=':', label=f"BTC B&H ret/DD {T.loc['BTC B&H'].ret_dd:.2f}")
    ax.set_xticks(range(7)); ax.set_xticklabels([f'signal {w}' + (' (base)' if w == 'Sun' else '') for w in WD], fontsize=8)
    ax.set_ylabel('ret/DD (net % / MTM DD %)'); ax.legend(fontsize=8); ax.set_ylim(0, T.loc[ks].ret_dd.max()*1.25)
    ax.set_title('Same rotation, 7 weekday signal offsets · 2021–2024 · 0.80% — beats both benchmarks on 5/7 (needed 6/7)')
    fig.tight_layout(); fig.savefig(f'{CARDS}/rotation_offsets.png', dpi=130); plt.close(fig)
    # market type
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.5)); ks = ['EW B&H', 'BTC B&H', 'G100 BTC', 'ROT Sun']; cols = [GRAY, '#5a5a5a', BLUE, LIGHT]
    for ax, g in zip(axs, ['bull', 'chop', 'bear']):
        v = [T.loc[k][g] for k in ks]; ax.bar(range(4), v, color=cols, edgecolor='#555'); ax.axhline(0, color='k', lw=.6)
        for i, x in enumerate(v): ax.text(i, x + (8 if x >= 0 else -8), f'{x:+.0f}%', ha='center', va='bottom' if x >= 0 else 'top', fontsize=8)
        ax.set_xticks(range(4)); ax.set_xticklabels(['EW B&H', 'BTC B&H', 'G100', 'ROT Sun'], fontsize=8); ax.set_title(f'{g.upper()} days (BTC regime)')
    fig.suptitle('Return by BTC market type · 2021–2024 · 0.80% · compounded over days of each type'); fig.tight_layout(); fig.savefig(f'{CARDS}/rotation_regime.png', dpi=130); plt.close(fig)

import sys
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'charts': charts()

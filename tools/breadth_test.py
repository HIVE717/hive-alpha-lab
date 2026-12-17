"""HIVE Alpha — BREADTH test (research/breadth_test.md): frozen R13 / R6 / G100 / G50 vs buy & hold on 10 coins never used in development.
Window 2021-01-01 -> 2025-01-01 only. LITE stops (fill at stop price or gap open; no 1-minute files for these coins), as kit lite.py.
Costs: realistic 0.80% per side on every fill (headline) and optimistic 0.40%. Does NOT edit any shared tool: SYM is extended in memory.
usage: python3 breadth_test.py   (writes cards/breadth_table.csv, breadth_trades.csv, breadth_pooled.csv, breadth_*.png)"""
import os, numpy as np, pandas as pd
import turtle_sim, exit_lab
from turtle_sim import bars
from regime import labels
NEW = {'XRP':'XRPUSD','ADA':'ADAUSD','DOGE':'XDGUSD','LINK':'LINKUSD','LTC':'LTCUSD','ATOM':'ATOMUSD','XMR':'XMRUSD','BCH':'BCHUSD','ALGO':'ALGOUSD','XLM':'XLMUSD'}
turtle_sim.SYM.update(NEW)                                    # in-memory only
LITE = lambda coin, t0, t1, stop, side: stop                  # lite stops (disclosed)
turtle_sim.worst_fill = LITE; exit_lab.worst_fill = LITE
A, B = '2021-01-01', '2025-01-01'
CARDS = os.path.join(os.path.dirname(__file__), '..', 'cards')

def ex_best(tl, ratio=0.99):
    if len(tl) < 2: return 0.0
    x = tl.net_pct.drop(tl.net_pct.idxmax()).values
    return round(100*(np.prod(1 + ratio*x/100) - 1), 1)

def sleeves(coin, fee):
    s, tl = exit_lab.run(coin, A, B, fee=fee, sfee=fee); E = exit_lab.LAST_E
    r13 = E.pct_change(); r13.iloc[0] = E.iloc[0]/1000 - 1
    d = bars(coin, 1440).set_index('ts').loc[E.index]
    pc = d.c.shift(); bh = d.c/pc - 1; bh.iloc[0] = d.c.iloc[0]/d.o.iloc[0] - 1
    bh.iloc[0] -= fee; bh.iloc[-1] -= fee                       # B&H pays one entry and one exit fill
    lab = pd.Series(labels(coin)); prev = pd.Series(E.index - 86400, index=E.index).map(lab).fillna('chop').replace('warmup', 'chop')
    hold = (prev != 'bear').astype(float); h0 = hold.shift().fillna(0.0)   # same formula as core_satellite.sleeves
    gate = h0*(d.o/pc - 1).fillna(0) + hold*(d.c/d.o - 1) - fee*(hold - h0).abs()
    return pd.DataFrame({'r13': r13, 'bh': bh, 'gate': gate, 'regime': prev}, index=E.index), s, tl

def portfolio(S, w, fee):                                          # same as core_satellite.portfolio, fee parameterised
    v = {k: w[k]*1000.0 for k in w}; out = []; q_prev = None
    for ts, row in S.iterrows():
        q = pd.to_datetime(ts, unit='s').to_period('Q')
        if q_prev is not None and q != q_prev:
            tot = sum(v.values()); tgt = {k: w[k]*tot for k in w}; turn = sum(abs(tgt[k]-v[k]) for k in w)/2
            v = {k: tgt[k]*(1 - fee*turn/tot) for k in w}
        q_prev = q; v = {k: v[k]*(1 + row[k]) for k in w}; out.append(sum(v.values()))
    return pd.Series(out, index=S.index)

def stats(P, reg):
    r = P.pct_change(); r.iloc[0] = P.iloc[0]/1000 - 1; yr = pd.to_datetime(P.index, unit='s').year
    net = round(100*(P.iloc[-1]/1000 - 1), 1); dd = round(100*(1 - P/P.cummax()).max(), 1)
    o = dict(net=net, mtm_dd=dd, ret_dd=round(net/dd, 2) if dd else None)
    for g in ['bull','chop','bear']: o[g] = round(100*(np.prod(1 + r[reg.values == g]) - 1), 1)
    for y in [2021, 2022, 2023, 2024]: o[str(y)] = round(100*(np.prod(1 + r[yr == y]) - 1), 1)
    return o

def run_all(coins, fee):
    rows, trades = [], []
    for c in coins:
        S, s13, t13 = sleeves(c, fee)
        s6, t6 = exit_lab.run(c, A, B, fee=fee, sfee=fee, long_ok=('bull','chop','bear')); E6 = exit_lab.LAST_E.reindex(S.index)
        exit_lab.run(c, A, B, fee=fee, sfee=fee)                  # restore LAST_E (not used further)
        reg = S.regime; days = {g: int((reg == g).sum()) for g in ['bull','chop','bear']}
        P = {'B&H': portfolio(S, {'bh': 1}, fee), 'R6': E6, 'R13': portfolio(S, {'r13': 1}, fee),
             'G100': portfolio(S, {'gate': 1}, fee), 'G50': portfolio(S, {'gate': .5, 'r13': .5}, fee)}
        for k, p in P.items():
            row = dict(coin=c, fee=fee, strat=k, **stats(p, reg), **{f'days_{g}': n for g, n in days.items()})
            if k in ('R13', 'R6'):
                s, tl = (s13, t13) if k == 'R13' else (s6, t6)
                row.update(trades=s['trades'], wins=s['wins'], losses=s['losses'], stops=s['stops'], ex_best=ex_best(tl),
                           best_trade=tl.net_pct.max() if len(tl) else None, engine_net=s['net_pct'])
                trades.append(tl.assign(coin=c, strat=k, fee=fee))
            rows.append(row)
    return pd.DataFrame(rows), pd.concat(trades, ignore_index=True)

def pooled(T):
    o = []
    for (st, fee, grp), x in T.assign(grp=np.where(T.coin.isin(['BTC','ETH','SOL']), 'dev BTC/ETH/SOL', 'new 10 coins')).groupby(['strat','fee','grp']):
        w, l = x[x.net_pct > 0].net_pct, x[x.net_pct <= 0].net_pct; srt = w.sort_values(ascending=False)
        top = srt.head(max(1, int(np.ceil(0.1*len(x))))).sum()
        o.append(dict(strat=st, fee=fee, group=grp, trades=len(x), win_rate=round(100*len(w)/len(x), 1), avg_win=round(w.mean(), 2), avg_loss=round(l.mean(), 2),
                      payoff=round(w.mean()/-l.mean(), 2), median_trade=round(x.net_pct.median(), 2), stop_share=round(100*(x.reason == 'stop_loss').mean(), 1),
                      top10pct_share_of_gains=round(100*top/w.sum(), 1), sum_net_pct=round(x.net_pct.sum(), 1)))
    return pd.DataFrame(o)

def charts(D):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    d = D[(D.fee == 0.008) & (~D.coin.isin(['BTC','ETH','SOL']))]
    order = ['B&H','R6','R13','G100','G50']; col = {'B&H':'#9e9e9e','R6':'#8fb3d9','R13':'#1f5fa8','G100':'#e0a040','G50':'#2e8b57'}
    coins = list(dict.fromkeys(d.coin))
    for metric, fn, ttl in [('net','breadth_net.png','Net return % (log-ish, symlog)'), ('mtm_dd','breadth_dd.png','Mark-to-market max drawdown %'),
                            ('2022','breadth_2022.png','2022 (bear year) return %')]:
        fig, ax = plt.subplots(figsize=(13, 5)); wdt = 0.16
        for j, k in enumerate(order):
            v = [d[(d.coin == c) & (d.strat == k)][metric].iloc[0] for c in coins]
            ax.bar(np.arange(len(coins)) + (j-2)*wdt, v, wdt, label=k, color=col[k])
        if metric == 'net': ax.set_yscale('symlog', linthresh=100)
        ax.axhline(0, color='k', lw=0.6); ax.set_xticks(range(len(coins))); ax.set_xticklabels(coins)
        ax.set_title(f'Breadth test — 10 new coins, 2021-2024, realistic 0.80%/side, lite stops — {ttl}'); ax.legend(ncol=5, frameon=False)
        ax.spines[['top','right']].set_visible(False); fig.tight_layout(); fig.savefig(os.path.join(CARDS, fn), dpi=110); plt.close(fig)

if __name__ == '__main__':
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
    coins = list(NEW) + ['BTC','ETH','SOL']                       # BTC/ETH/SOL only as same-engine (lite) reference for Q4
    D, T = [], []
    for fee in (0.008, 0.004):
        d, t = run_all(coins, fee); D.append(d); T.append(t)
    D = pd.concat(D, ignore_index=True); T = pd.concat(T, ignore_index=True)
    D.to_csv(os.path.join(CARDS, 'breadth_table.csv'), index=False); T.to_csv(os.path.join(CARDS, 'breadth_trades.csv'), index=False)
    PL = pooled(T); PL.to_csv(os.path.join(CARDS, 'breadth_pooled.csv'), index=False)
    charts(D)
    cols = ['coin','strat','net','mtm_dd','ret_dd','bull','chop','bear','2022','2024','trades','wins','losses','ex_best','best_trade']
    for fee in (0.008, 0.004):
        print(f'\n=== fee {fee} ==='); print(D[D.fee == fee][cols].to_string(index=False))
    print(PL.to_string(index=False))

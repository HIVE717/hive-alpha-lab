"""Card LONG-1 "bull capture" (research/long1_bull_capture.md, pre-registered 2026-12-18 04:07 PT). Development data only (devdata guard).
Entry: bull regime (close>SMA200, SMA200 rising vs 20d ago) AND close > prior 50-day high -> next open. Exit: close < SMA200 -> next open.
No stop. 99% equity. Daily returns built like walk_forward G100 (open/close split, fee on switch days).
usage: python3 long1.py  -> ../cards/long1_*.csv, long1_*.png"""
import os, sys, numpy as np, pandas as pd
import devdata
devdata.guard(['BTC','ETH','SOL'] + list(devdata.BREADTH), minutes=True)
from turtle_sim import bars
from regime import labels
import walk_forward as wf, simple_core as sc, regime_score as rs
CARDS = os.path.join(os.path.dirname(__file__), '..', 'cards')
WIN = wf.WIN; R = 0.99

def regime_local(d, sma, slope):
    s = d.c.rolling(sma).mean(); p = s.shift(slope)
    return np.where(p.isna(), 'warmup', np.where((d.c > s) & (s > p), 'bull', np.where((d.c < s) & (s < p), 'bear', 'chop'))), s

def run(coin, a, b, n=50, sma=200, slope=20, fee=0.008):
    d = bars(coin, 1440).copy().reset_index(drop=True)
    reg, s = regime_local(d, sma, slope)
    if sma == 200 and slope == 20:   # must equal the project regime map
        ref = pd.Series(d.ts).map(labels(coin)).values; assert (ref == reg).all()
    hi = d.h.rolling(n).max().shift(1)
    ent = (reg == 'bull') & (d.c > hi) & (d.v > 0); ext = d.c < s
    t0, t1 = (int(pd.Timestamp(x, tz='UTC').timestamp()) for x in (a, b))
    idx = np.nonzero((d.ts >= t0) & (d.ts < t1))[0]
    hold = np.zeros(len(d)); pos = False; trades = []
    for i in idx[:-1]:
        if not pos and ent[i]: pos = True; ei = i + 1
        elif pos and ext[i]: pos = False; trades.append((ei, i + 1, 'exit_signal'))
        hold[i + 1] = 1.0 if pos else 0.0
    last = idx[-1]
    if pos: trades.append((ei, last, 'window_end'))
    D = d.iloc[idx]; h = pd.Series(hold[idx], index=D.ts.values); h0 = h.shift().fillna(0.0)
    pc = D.c.shift().values; O, C = D.o.values, D.c.values
    r = h0.values*np.nan_to_num(O/pc - 1) + h.values*(C/O - 1) - fee*R*np.abs(h.values - h0.values)
    r[0] = h.values[0]*(C[0]/O[0] - 1) - fee*R*h.values[0]
    if pos: r[-1] -= fee*R                                     # close the open position at the window end
    ret = pd.Series(R*0 + r, index=D.ts.values)
    tl = pd.DataFrame([dict(entry_date=pd.to_datetime(d.ts[i], unit='s').date(), exit_date=pd.to_datetime(d.ts[j], unit='s').date(),
                            entry=d.o[i], exit=(d.o[j] if why == 'exit_signal' else d.c[j]), reason=why,
                            days=(d.ts[j] - d.ts[i])/86400,
                            net_pct=round(100*(((d.o[j] if why == 'exit_signal' else d.c[j])/d.o[i])*(1-fee)**2 - 1), 2)) for i, j, why in trades])
    return ret, tl, pd.Series(reg[idx], index=D.ts.values)

def comp(x): return 100*(np.prod(1 + x) - 1)
def dd(x): return wf.dd(pd.Series(x).reset_index(drop=True))
def ex_best(tl):
    if len(tl) < 2: return 0.0
    x = tl.net_pct.drop(tl.net_pct.idxmax()).values; return round(100*(np.prod(1 + R*x/100) - 1), 1)

def folds(S):
    yr = pd.to_datetime(S.index, unit='s').year; out = []
    for y in sorted(set(yr)):
        x = S[yr == y]; out.append(dict(year=y, days=len(x), **{k: round(comp(x[k]), 1) for k in S}, **{k+'_dd': round(dd(x[k]), 1) for k in S}))
    return pd.DataFrame(out)

def per_coin(fee):
    rows, F, TL, DAILY = [], [], [], {}
    for coin, (a, b) in WIN.items():
        S = wf.sleeves(coin, a, b, fee); S['G50'] = wf.g50(S, fee).values
        L, tl, reg = run(coin, a, b, fee=fee); S['LONG1'] = L.reindex(S.index).fillna(0.0).values
        DAILY[coin] = S
        f = folds(S[['BH','R13','G100','G50','LONG1']]); f.insert(0, 'coin', coin); f.insert(0, 'cost', fee); F.append(f)
        fs = f[f.days >= 180]; up = fs[fs.BH > 0]
        g100_in = S.G100 != 0
        inm = L.reindex(S.index).fillna(0) != 0
        for k in ['BH','R13','G100','G50','LONG1']:
            net = comp(S[k]); m = dd(S[k])
            row = dict(cost=fee, coin=coin, window=f'{a[:4]}-{int(b[:4])-1}', sleeve=k, net=round(net, 1), mtm_dd=round(m, 1), ret_dd=round(net/m, 2),
                       median_fold=fs[k].median(), worst_fold=fs[k].min(), bh_worst_fold=fs.BH.min(), folds=len(fs),
                       bull_capture=round((up[k]/up.BH).median(), 2) if k != 'BH' else 1.0)
            if k == 'LONG1':
                row.update(trades=len(tl), wins=int((tl.net_pct > 0).sum()), losses=int((tl.net_pct <= 0).sum()), avg_days=round(tl.days.mean(), 1),
                           ex_best=ex_best(tl), best_trade=tl.net_pct.max(), in_mkt_pct=round(100*inm.mean()), overlap_g100=round(100*(inm & g100_in).sum()/max(inm.sum(), 1)))
                sc_ = rs.score(coin, tl, pd.Timestamp(a), pd.Timestamp(b), fee)
                for g in ['bull','chop','bear']: row[g] = sc_[g]['strat']; row['bh_'+g] = sc_[g]['bh']
                TL.append(tl.assign(coin=coin, cost=fee))
            rows.append(row)
    return pd.DataFrame(rows), pd.concat(F), pd.concat(TL), DAILY

def ew_table(fee, DAILY=None, n=50, sma=200, slope=20):
    out = []
    for u, (coins, a, b) in sc.U.items():
        S = {}
        for c in coins:
            x = wf.sleeves(c, a, b, fee) if DAILY is None or c not in DAILY else DAILY[c].copy()
            x = x[(x.index >= int(pd.Timestamp(a, tz='UTC').timestamp())) & (x.index < int(pd.Timestamp(b, tz='UTC').timestamp()))]
            if 'G50' not in x: x['G50'] = wf.g50(x, fee).values
            L, _, _ = run(c, a, b, n=n, sma=sma, slope=slope, fee=fee); x['LONG1'] = L.reindex(x.index).fillna(0.0).values; S[c] = x
        idx = sorted(set.intersection(*[set(S[c].index) for c in coins]))
        for sl in ['BH','G100','G50','R13','LONG1']:
            P = sc.ew(pd.DataFrame({c: S[c].loc[idx, sl] for c in coins}), fee); yr = pd.to_datetime(P.index, unit='s').year
            fy = pd.Series({y: comp(P[yr == y]) for y in sorted(set(yr)) if (yr == y).sum() >= 180})
            net = comp(P); m = dd(P)
            out.append(dict(cost=fee, universe=u, portfolio='EW-'+sl, n=n, sma=sma, net=round(net), mtm_dd=round(m, 1), ret_dd=round(net/m, 2),
                            median_fold=round(fy.median(), 1), worst_fold=round(fy.min(), 1)))
    return pd.DataFrame(out)

def breadth(fee):
    out = []; A, B = '2021-01-01', '2025-01-01'
    for c in devdata.BREADTH:
        L, tl, reg = run(c, A, B, fee=fee)
        d = bars(c, 1440); d = d[(d.ts >= L.index[0]) & (d.ts <= L.index[-1])]
        bh = (d.c/d.c.shift() - 1).values; bh[0] = d.c.iloc[0]/d.o.iloc[0] - 1; bh[0] -= fee; bh[-1] -= fee
        for k, x in [('BH', bh), ('LONG1', L.values)]:
            net = comp(x); m = dd(x)
            row = dict(cost=fee, coin=c, sleeve=k, net=round(net, 1), mtm_dd=round(m, 1), ret_dd=round(net/m, 2) if m else None)
            yr = pd.to_datetime(L.index, unit='s').year; row['2022'] = round(comp(np.asarray(x)[yr == 2022]), 1)
            if k == 'LONG1': row.update(trades=len(tl), wins=int((tl.net_pct > 0).sum()), ex_best=ex_best(tl), in_mkt_pct=round(100*(L != 0).mean()))
            out.append(row)
    return pd.DataFrame(out)

if __name__ == '__main__':
    pd.set_option('display.width', 260); pd.set_option('display.max_columns', 40)
    T, F, TL, EW, BR = [], [], [], [], []
    for fee in (0.008, 0.004):
        t, f, tl, DAILY = per_coin(fee); T.append(t); F.append(f); TL.append(tl)
        EW.append(ew_table(fee)); BR.append(breadth(fee))
    T, F, TL, EW, BR = (pd.concat(x, ignore_index=True) for x in (T, F, TL, EW, BR))
    G = pd.concat([ew_table(0.008, n=n, sma=s) for n in (30, 50, 100) for s in (150, 200, 250)], ignore_index=True)
    for name, x in [('table', T), ('folds', F), ('trades', TL), ('ew', EW), ('breadth', BR), ('grid', G)]: x.to_csv(f'{CARDS}/long1_{name}.csv', index=False)
    print(T[T.cost == 0.008].to_string(index=False)); print(EW.to_string(index=False)); print(BR[BR.cost == 0.008].to_string(index=False))
    print(G[G.portfolio.isin(['EW-LONG1','EW-G50'])].to_string(index=False)); print(TL[TL.cost == 0.008].to_string(index=False))

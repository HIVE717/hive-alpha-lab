"""Study C (research/walk_forward.md): equal-weight multi-coin portfolios of frozen sleeves, quarterly rebalance.
usage: python3 simple_core.py -> ../cards/simple_core_table.csv, simple_core_folds.csv"""
import numpy as np, pandas as pd
from walk_forward import sleeves, g50, comp, dd
U = {'BTC+ETH 2017-24': (['BTC', 'ETH'], '2017-01-01', '2025-01-01'), 'BTC+ETH+SOL 2021-24': (['BTC', 'ETH', 'SOL'], '2021-06-17', '2025-01-01')}

def ew(R, fee):   # R: DataFrame of daily returns per coin (same sleeve), equal weight, quarterly rebalance
    k = list(R.columns); v = {c: 1000.0/len(k) for c in k}; out = []; qp = None
    for ts, row in R.iterrows():
        q = pd.to_datetime(ts, unit='s').to_period('Q')
        if qp is not None and q != qp:
            tot = sum(v.values()); turn = sum(abs(tot/len(k) - v[c]) for c in k)/2; v = {c: tot/len(k)*(1 - fee*turn/tot) for c in k}
        qp = q; v = {c: v[c]*(1 + row[c]) for c in k}; out.append(sum(v.values()))
    P = pd.Series(out, index=R.index); r = P.pct_change(); r.iloc[0] = P.iloc[0]/1000 - 1; return r

if __name__ == '__main__':
    rows, folds = [], []
    for fee in [0.008, 0.004]:
        for u, (coins, a, b) in U.items():
            S = {}
            for c in coins:
                x = sleeves(c, a, b, fee); x['G50'] = g50(x, fee).values; S[c] = x
            idx = sorted(set.intersection(*[set(S[c].index) for c in coins]))
            port = {}
            for sl in ['BH', 'G100', 'R13', 'G50']:
                port['EW-'+sl] = ew(pd.DataFrame({c: S[c].loc[idx, sl] for c in coins}), fee)
            P = pd.DataFrame(port); yr = pd.to_datetime(P.index, unit='s').year
            F = pd.DataFrame([dict(year=y, days=int((yr == y).sum()), **{k: round(comp(P[k][yr == y]), 1) for k in P}) for y in sorted(set(yr))])
            F.insert(0, 'universe', u); F.insert(0, 'cost', fee); folds.append(F); Fs = F[F.days >= 180]
            for k in P:
                net = comp(P[k]); m = dd(P[k]); up = Fs[Fs['EW-BH'] > 0]
                wb, ws = Fs['EW-BH'].min(), Fs[k].min()
                rows.append(dict(cost=fee, universe=u, portfolio=k, net=round(net), mtm_dd=round(m, 1), ret_dd=round(net/m, 2), median_fold=Fs[k].median(),
                                 worst_fold=ws, bull_capture=round((up[k]/up['EW-BH']).median(), 2), a_bear=bool(ws >= 0.5*wb), b_median=bool(Fs[k].median() >= 0)))
    T = pd.DataFrame(rows); T.to_csv('../cards/simple_core_table.csv', index=False); FF = pd.concat(folds); FF.to_csv('../cards/simple_core_folds.csv', index=False)
    pd.set_option('display.width', 250); print(T.to_string()); print(FF.to_string())

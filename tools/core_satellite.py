"""Core + satellite study (research/core_satellite.md). Daily mark-to-market; quarterly rebalance."""
import numpy as np, pandas as pd
import exit_lab
from turtle_sim import bars, MARKETS
from regime import labels
FEE = 0.004
def sleeves(coin, a, b):
    exit_lab.run(coin, a, b); E = exit_lab.LAST_E; r13 = E.pct_change(); r13.iloc[0] = E.iloc[0]/1000 - 1
    d = bars(coin, 1440).set_index('ts'); d = d.loc[E.index]
    pc = d.c.shift(); bh = d.c/pc - 1; bh.iloc[0] = d.c.iloc[0]/d.o.iloc[0] - 1
    lab = pd.Series(labels(coin)); prev = pd.Series(E.index - 86400, index=E.index).map(lab).fillna('chop').replace('warmup', 'chop')
    hold = (prev != 'bear').astype(float); h0 = hold.shift().fillna(0.0)
    gate = h0*(d.o/pc - 1).fillna(0) + hold*(d.c/d.o - 1) - FEE*(hold - h0).abs()
    return pd.DataFrame({'r13': r13, 'bh': bh, 'gate': gate, 'regime': prev}, index=E.index)
def portfolio(S, w):   # w: dict sleeve->weight, quarterly rebalance
    v = {k: w[k]*1000.0 for k in w}; out = []; q_prev = None
    for ts, row in S.iterrows():
        q = pd.to_datetime(ts, unit='s').to_period('Q')
        if q_prev is not None and q != q_prev:
            tot = sum(v.values()); tgt = {k: w[k]*tot for k in w}; turn = sum(abs(tgt[k]-v[k]) for k in w)/2
            v = {k: tgt[k]*(1 - FEE*turn/tot) for k in w}
        q_prev = q; v = {k: v[k]*(1 + row[k]) for k in w}; out.append(sum(v.values()))
    return pd.Series(out, index=S.index)
MIX = {'S100 R13 only': {'r13': 1}, 'C30 30% B&H + 70% R13': {'bh': .3, 'r13': .7}, 'C50 50/50': {'bh': .5, 'r13': .5},
       'C70 70% B&H + 30% R13': {'bh': .7, 'r13': .3}, 'B100 buy & hold': {'bh': 1}, 'G50 gated core 50 + R13 50': {'gate': .5, 'r13': .5},
       'G100 gated core only': {'gate': 1}}
if __name__ == '__main__':
    rows = []
    for m in ['BTC21', 'ETH21', 'SOL21', 'BTC14']:
        c, a, b = MARKETS[m]; S = sleeves(c, a, b)
        for name, w in MIX.items():
            P = portfolio(S, w); r = P.pct_change(); r.iloc[0] = P.iloc[0]/1000 - 1
            yr = pd.to_datetime(P.index, unit='s').year
            row = dict(market=m, mix=name, net=round(100*(P.iloc[-1]/1000 - 1)), mtm_dd=round(100*(1 - P/P.cummax()).max(), 1))
            for g in ['bull', 'chop', 'bear']: row[g] = round(100*(np.prod(1 + r[S.regime.values == g]) - 1))
            for y in [2014, 2018, 2022]:
                if (yr == y).any(): row[str(y)] = round(100*(np.prod(1 + r[yr == y]) - 1))
            rows.append(row)
    D = pd.DataFrame(rows); D.to_csv('../cards/core_satellite_table.csv', index=False); pd.set_option('display.width', 250); print(D.to_string())

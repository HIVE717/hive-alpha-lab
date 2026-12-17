import pandas as pd, numpy as np
from rev import portfolio, MARKETS
# crash first leg: from B&H rolling peak to the first day labelled bear (lag-1 regime) after it; G50 / B100 / S100 return over that leg
for m in MARKETS:
    S = pd.read_pickle(f'S_{m}.pkl'); idx = pd.to_datetime(S.index, unit='s')
    P = {n: portfolio(S, w) for n, w in {'B100': {'bh':1}, 'G50': {'gate':.5,'r13':.5}, 'S100': {'r13':1}, 'G100': {'gate':1}}.items()}
    bh = P['B100']; isb = (S.regime == 'bear').values
    starts = np.nonzero(isb & ~np.r_[False, isb[:-1]])[0]
    for s in starts:
        if s < 30: continue
        pk = int(np.argmax(bh.values[:s][max(0, s-400):])) + max(0, s-400)
        leg = {n: round(100*(p.iloc[s]/p.iloc[pk]-1)) for n, p in P.items()}
        if leg['B100'] > -20: continue
        # full bear episode: to end of contiguous bear run
        e = s
        while e+1 < len(isb) and isb[e+1]: e += 1
        ep = {n: round(100*(p.iloc[e]/p.iloc[s]-1)) for n, p in P.items()}
        print(m, 'peak', idx[pk].date(), '-> bear', idx[s].date(), '(', s-pk, 'd) first-leg', leg, '| bear run to', idx[e].date(), ep)

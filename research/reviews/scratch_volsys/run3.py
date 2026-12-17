from rv import *
import warnings; warnings.filterwarnings('ignore')
out = []
cfgs = [dict(R=3, phase=0, p=14, k=2.0, lag=L) for L in (-1, 1, 2)]   # lag -1 = deliberate 1h lookahead (sanity)
cfgs += [dict(R=3, phase=ph, p=14, k=2.0) for ph in (1, 2)]
cfgs += [dict(R=R, phase=0, p=p, k=k) for R in (2, 3, 4) for p in (10, 14, 20) for k in (1.5, 2.0, 2.5)]
for cf in cfgs:
    for m, (c, a, b) in MK.items():
        d, f = sig(c, a, b, **cf); T, cash, mdd = sim(d, f, 0.008)
        out.append(dict(cf, m=m, n=len(T), net=round(100*(cash-1), 1), dd=round(100*mdd, 1), exb1=round(100*net_ex(T, 1), 1), bh=round(100*bh(c, a, b), 1)))
G = pd.DataFrame(out); G.to_csv('grid.csv', index=False)
P = G.pivot_table(index=['R', 'phase', 'p', 'k', 'lag'], columns='m', values='net', dropna=False) if 'lag' in G else None
G['lag'] = G['lag'].fillna(0)
P = G.pivot_table(index=['R', 'phase', 'p', 'k', 'lag'], columns='m', values='net'); D = G.pivot_table(index=['R', 'phase', 'p', 'k', 'lag'], columns='m', values='dd')
pd.set_option('display.width', 250); print(P.join(D, rsuffix='_dd').to_string())
bhv = G.groupby('m').bh.first(); print(bhv)
g = G[(G.lag == 0)]
print('beats B&H share per market (all 0-lag configs):', g.assign(w=g.net > g.bh).groupby('m').w.mean().round(2).to_dict(), 'n cfg', g.groupby('m').size().iloc[0])
# B&H by year
for c, a, b in [('BTC', '2014-01-01', '2025-01-01'), ('ETH', '2021-01-01', '2025-01-01'), ('SOL', '2021-06-17', '2025-01-01')]:
    print(c, {y: round(100*bh(c, max(a, f'{y}-01-01'), f'{y+1}-01-01'), 1) for y in range(int(a[:4]), 2025)})

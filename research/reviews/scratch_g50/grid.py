import sys, os
from rev import *
import rev
MIX = {'S100': {'r13':1}, 'C50': {'bh':.5,'r13':.5}, 'B100': {'bh':1}, 'G50': {'gate':.5,'r13':.5}, 'G100': {'gate':1}, 'G30': {'gate':.3,'r13':.7}, 'G70': {'gate':.7,'r13':.3}}
sma, sl = int(sys.argv[1]), int(sys.argv[2]); rev.CFG.update(sma=sma, slope=sl); rows = []
for m,(c,a,b) in MARKETS.items():
    S = sleeves(c, a, b)
    for freq in ['Q', 'M']:
        for n, w in MIX.items():
            if freq == 'M' and n not in ('G50', 'C50'): continue
            P = portfolio(S, w, freq=freq); s = stats(P, S)
            rows.append(dict(sma=sma, slope=sl, market=m, freq=freq, mix=n, net=s['net'], dd=s['dd'], bull=s['bull'], chop=s['chop'], bear=s['bear'],
                             y22=s.get('2022'), y18=s.get('2018'), y14=s.get('2014')))
pd.DataFrame(rows).to_csv('grid.csv', mode='a', header=not os.path.exists('grid.csv'), index=False); print('ok', sma, sl)

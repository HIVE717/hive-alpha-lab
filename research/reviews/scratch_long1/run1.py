from indep import *
WIN={'BTC':('2014-01-01','2025-01-01'),'ETH':('2017-01-01','2025-01-01'),'SOL':('2021-06-17','2025-01-01')}
for c,(a,b) in WIN.items():
    L,tr,d,lab=sim(c,a,b); B=bh(c,a,b); G=g100(c,a,b)
    print(c,'LONG1 net %.0f dd %.1f r/dd %.2f trades %d'%(comp(L),mdd(L),comp(L)/mdd(L),len(tr)),' BH net %.0f dd %.1f'%(comp(B),mdd(B)),' G100 net %.0f dd %.1f'%(comp(G),mdd(G)))
    fl=folds(L); fb=folds(B); fg=folds(G)
    print('  folds',{y:(fl[y][1],fb[y][1],fg[y][1]) for y in fl if fl[y][0]>=180})
    print('  worst full: L %.1f BH %.1f'%(min(v[1] for v in fl.values() if v[0]>=180),min(v[1] for v in fb.values() if v[0]>=180)))
    print('  trades',[(str(pd.to_datetime(d.ts[e],unit='s').date()),str(pd.to_datetime(d.ts[x],unit='s').date()) if x is not None else 'end') for e,x in tr])
    inm=(L!=0); print('  in-mkt %.0f%%  subset of G100 %.1f%%'%(100*inm.mean(),100*(inm&(G!=0)).sum()/inm.sum()))
    if c=='SOL': print('  SOL first non-warmup label',pd.to_datetime(lab[lab!='warmup'].index[0],unit='s').date(), ' first bar',pd.to_datetime(d.ts[0],unit='s').date())

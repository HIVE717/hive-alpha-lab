from rev import *
pd.set_option('display.width',250)
def yrs(E):
    r = E.pct_change(); r.iloc[0] = E.iloc[0]/1000-1; y = pd.to_datetime(E.index,unit='s').year
    return {int(k): round(100*(np.prod(1+r[y==k])-1),1) for k in sorted(set(y))}
FULL = {'BTC':('2014-01-01','2025-01-01'),'ETH':('2017-01-01','2025-01-01'),'SOL':('2021-06-17','2025-01-01')}
CT = {}
for c,(a,b) in FULL.items():
    s,E,T = sim(c,a,b,1.0); CT[c]=T
    print(c, {x:round(v,1) for x,v in s.items()}); print('  folds', yrs(E))
    print(T[['ent','ex','e','x','why','ret']].round(3).to_string())
print('BREADTH')
pos=0; nets=[]
for c in ['XRP','ADA','DOGE','LINK','LTC','ATOM','XMR','BCH','ALGO','XLM']:
    s,E,T = sim(c,'2021-01-01','2025-01-01',1.0,minute=False); nets.append(s['net']); pos += s['net']>0
    print(c, round(s['net'],1), 'dd',round(s['dd'],1),'n',s['n'],'maxadv',round(s['maxadv'],1),'stops',(T.why.str.startswith('stop')).sum(), yrs(E))
print('positive', pos, 'median', np.median(nets))
# first legs
tops = [('BTC','2013-10-06','2014-02-01','2016-01-01'),('BTC','2017-11-01','2018-01-31','2019-01-01'),('BTC','2021-10-01','2021-12-31','2023-01-01'),
        ('ETH','2017-12-01','2018-02-28','2019-01-01'),('ETH','2021-10-01','2021-12-31','2023-01-01'),('SOL','2021-10-01','2021-12-31','2023-01-01')]
for c,ta,tb,end in tops:
    d = daily(c); w = d[(d.ts>=ts(ta))&(d.ts<ts(tb))]; top = w.loc[w.c.idxmax()]; af = d[(d.ts>top.ts)&(d.ts<ts(end))]; tr = af.loc[af.c.idxmin()]
    seg = d[(d.ts>top.ts)&(d.ts<tr.ts)]; fb = seg[seg.reg=='bear'].ts.min()
    first_lab = d[d.c.rolling(200).mean().shift(20).notna()].ts.min()
    T = CT[c]; T2 = T[(pd.to_datetime(T.ent)>pd.to_datetime(top.ts,unit='s'))&(pd.to_datetime(T.ent)<pd.to_datetime(tr.ts,unit='s'))]
    e = T2.e.iloc[0]; sh = np.log(top.c/e)/np.log(top.c/tr.c)
    print(c, pd.to_datetime(top.ts,unit='s').date(), 'decl', round(100*(1-tr.c/top.c),1), 'firstbear', pd.to_datetime(fb,unit='s').date(),
          'entry', T2.ent.iloc[0], 'share', round(100*sh,1), 'labels_possible_from', pd.to_datetime(first_lab,unit='s').date())
# 2x SOL with the single 16:07 wick removed (day high -> next-highest minute high 19.49)
d = daily('SOL'); i = d.index[d.ts==ts('2022-11-10')][0]; d.loc[i,'h'] = 19.49
s,E,T = sim('SOL','2022-01-01','2023-01-01',2.0); print('SOL22 2x de-wicked', {x:round(v,1) for x,v in s.items()})
s,E,T = sim('SOL','2022-01-01','2023-01-01',1.0); print('SOL22 1x de-wicked', round(s['net'],1))

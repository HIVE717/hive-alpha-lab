from rev import *
pd.set_option('display.width',250)
d = daily('SOL'); t0 = ts('2022-11-10'); print(d[(d.ts>=t0-2*86400)&(d.ts<=t0+86400)][['ts','o','h','l','c','reg','lo50']])
m = pd.read_csv(f'{K}/SOLUSD_1.csv', header=None, usecols=[0,1,2,3,4,5], names=['ts','o','h','l','c','v'])
m = m[(m.ts>=t0)&(m.ts<t0+86400)].sort_values('ts')
x = m[m.h >= 13.98*1.45]; print('minutes with high>=20.271:', len(x)); print(x.head(8).assign(t=lambda z: pd.to_datetime(z.ts,unit='s')))
print('top minute highs', m.nlargest(5,'h')[['ts','o','h','l','c','v']].assign(t=lambda z: pd.to_datetime(z.ts,unit='s')))
print('day 1m max high', m.h.max(), 'second-highest minute close', m.c.max())

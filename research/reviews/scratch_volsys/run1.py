from rv import *
import volsys_sim as vs
pd.set_option('display.width', 250)
# 1) signal equality vs engine + reproduction
for m, (c, a, b) in MK.items():
    d, f = sig(c, a, b); de, fe, _ = vs.signals(c, '1h3h', a, b)
    x = d[['ts', 'en', 'ex']].merge(de[['ts', 'enter', 'exit']], on='ts')
    x = x[x.ts >= int(pd.Timestamp(a, tz='UTC').timestamp())]
    s, tl = vs.run(c, '1h3h', a, b, fee=0.008)
    for fee in (0.004, 0.008):
        T, cash, mdd = sim(d, f, fee)
        print(m, fee, 'sig mismatch en/ex', int((x.en != x.enter).sum()), int((x.ex != x.exit).sum()), 'n', len(T), 'net%', round(100*(cash-1), 1),
              'engine', s['net_pct'] if fee == 0.008 else '', 'hourlyMTMdd%', round(100*mdd, 1), 'B&H%', round(100*bh(c, a, b), 1))

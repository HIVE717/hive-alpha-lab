from rev import *
pd.set_option('display.width',250)
CELLS = {'BTC 2014-15':('BTC','2014-01-01','2016-01-01'),'BTC 2018':('BTC','2018-01-01','2019-01-01'),'ETH 2018':('ETH','2018-01-01','2019-01-01'),
 'BTC 2022':('BTC','2022-01-01','2023-01-01'),'ETH 2022':('ETH','2022-01-01','2023-01-01'),'SOL 2022':('SOL','2022-01-01','2023-01-01')}
for k,(c,a,b) in CELLS.items():
    s,E,T = sim(c,a,b,1.0); s4,_,_ = sim(c,a,b,1.0,fee=0.004)
    print(k, {x:round(v,1) for x,v in s.items()}, 'opt0.4', round(s4['net'],1), 'exb0.4', round(s4['exb'],1))
s,E,T = sim('SOL','2022-01-01','2023-01-01',2.0); print('SOL22 2x', {x:round(v,1) for x,v in s.items()}); print(T)
s,E,T = sim('SOL','2022-01-01','2023-01-01',2.0,cap=False); print('SOL22 2x uncapped', round(s['net'],1))

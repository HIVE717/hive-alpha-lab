from indep import *
a,b='2021-06-17','2025-01-01'
for fee in (0.008,0.004):
    S=pd.DataFrame({c:sim(c,a,b,fee)[0] for c in ['BTC','ETH','SOL']}).dropna()
    P=ew(S,fee); print(fee,'EW LONG1 3c net %.0f dd %.1f r/dd %.2f'%(comp(P),mdd(P),comp(P)/mdd(P)), 'folds',folds(P))
    for a2 in ['2022-01-22','2022-01-01']:
        x=P[P.index>=ts(a2)]; print('   from',a2,'net %.0f dd %.1f r/dd %.2f'%(comp(x),mdd(x),comp(x)/mdd(x)))
S=pd.DataFrame({c:sim(c,'2017-01-01','2025-01-01')[0] for c in ['BTC','ETH']}).dropna(); P=ew(S,0.008)
print('EW BTC+ETH 17-24 net %.0f dd %.1f r/dd %.2f'%(comp(P),mdd(P),comp(P)/mdd(P)))
# breadth
wins=[]
for fee in (0.008,0.004):
  w=0
  for c in ['XRP','ADA','DOGE','LINK','LTC','ATOM','XMR','BCH','ALGO','XLM']:
    L,tr,d,lab=sim(c,'2021-01-01','2025-01-01',fee); B=bh(c,'2021-01-01','2025-01-01',fee)
    rl,rb=comp(L)/mdd(L),comp(B)/mdd(B); w+=rl>rb
    if fee==0.008: print(c,'L %.1f/%.1f=%.2f  BH %.1f/%.1f=%.2f trades %d first %s'%(comp(L),mdd(L),rl,comp(B),mdd(B),rb,len(tr),pd.to_datetime(d.ts[0],unit='s').date()))
  print('breadth wins',fee,w)

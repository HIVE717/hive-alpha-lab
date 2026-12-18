from indep import *
L,tr,d,lab=sim('SOL','2021-06-17','2025-01-01')
x=lab[(lab.index>=ts('2022-12-15'))&(lab.index<ts('2023-07-20'))]
ch=x[x!=x.shift()]; print([(str(pd.to_datetime(t,unit='s').date()),v) for t,v in ch.items()])
for c in SYM:
    dd_=load(c); print(c,'zero-vol days',int((dd_.v<=0).sum()),end='; ')
print()
# bear-day exposure: days held where label(day) == bear
for c,a in [('BTC','2014-01-01'),('ETH','2017-01-01'),('SOL','2021-06-17')]:
    L,tr,d,lab=sim(c,a,'2025-01-01'); held=L.index[(L!=0).values]; print(c,'held days labelled bear',int((lab.reindex(held)=='bear').sum()))

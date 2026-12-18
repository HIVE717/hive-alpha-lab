import sys,os; sys.path.insert(0,os.path.expanduser('~/mnt/HIVE-Alpha-Data/alpha/tools')); os.chdir(os.path.expanduser('~/mnt/HIVE-Alpha-Data/alpha/tools'))
import devdata; devdata.guard(['BTC','ETH','SOL'],minutes=True)
import walk_forward as wf, simple_core as sc
sys.path.insert(0,os.path.expanduser('~/mnt/HIVE-Alpha-Data/alpha/research/reviews/scratch_long1'))
from indep import *
a,b='2021-06-17','2025-01-01'; X={}
for c in ['BTC','ETH','SOL']:
    s=wf.sleeves(c,a,b,0.008); s['G50']=wf.g50(s,0.008).values; s['L']=sim(c,a,b)[0].reindex(s.index).fillna(0).values; X[c]=s
    print(c,'wf index start',pd.to_datetime(s.index[0],unit='s').date(),len(s),'G100 2021',round(comp(s.G100[s.index<ts('2022-01-01')]),1))
idx=sorted(set.intersection(*[set(X[c].index) for c in X]))
for sl in ['G50','G100','L']:
    P=sc.ew(pd.DataFrame({c:X[c].loc[idx,sl] for c in X}),0.008)
    print(sl,'full r/dd %.2f (net %.0f dd %.1f)'%(comp(P)/mdd(P),comp(P),mdd(P)), end=' ')
    for a2 in ['2022-01-22']:
        x=P[P.index>=ts(a2)]; print('| from',a2,'r/dd %.2f net %.0f dd %.1f'%(comp(x)/mdd(x),comp(x),mdd(x)))

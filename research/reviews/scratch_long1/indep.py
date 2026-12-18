# Independent LONG-1 harness (review). Reads raw CSVs, truncates at 2025-01-01. Does not import long1.py.
import os, sys, numpy as np, pandas as pd
ROOT=os.path.expanduser('~/mnt/HIVE-Alpha-Data'); D=ROOT+'/kraken_ohlcvt'; CUT=1735689600
SYM={'BTC':'XBTUSD','ETH':'ETHUSD','SOL':'SOLUSD','XRP':'XRPUSD','ADA':'ADAUSD','DOGE':'XDGUSD','LINK':'LINKUSD','LTC':'LTCUSD','ATOM':'ATOMUSD','XMR':'XMRUSD','BCH':'BCHUSD','ALGO':'ALGOUSD','XLM':'XLMUSD'}
def load(c):
    df=pd.read_csv(f'{D}/{SYM[c]}_1440.csv',header=None,usecols=[0,1,2,3,4,5],names=['ts','o','h','l','c','v'])
    df=df[df.ts<CUT].sort_values('ts').drop_duplicates('ts').reset_index(drop=True); assert df.ts.max()<CUT; return df
def ts(x): return int(pd.Timestamp(x,tz='UTC').timestamp())
def sim(c,a,b,fee=0.008,n=50,sma=200,sl=20,expo=1.0):
    d=load(c); s=d.c.rolling(sma).mean(); p=s.shift(sl)
    bull=(d.c>s)&(s>p); bear=(d.c<s)&(s<p); warm=p.isna()
    hh=d.h.rolling(n).max().shift(1)
    w=d[(d.ts>=ts(a))&(d.ts<ts(b))].index.values
    pos=np.zeros(len(d)); inpos=False; tr=[]
    for k,i in enumerate(w):
        # position held during day i decided by signal at close i-1 (only signals inside window)
        if k>0:
            j=w[k-1]
            if not inpos and bull[j] and d.c[j]>hh[j]: inpos=True; e=i
            elif inpos and d.c[j]<s[j]: inpos=False; tr.append((e,i))
        pos[i]=1.0 if inpos else 0.0
    if inpos: tr.append((e,None))
    W=d.loc[w]; h=pos[w]; h0=np.r_[0,h[:-1]]; O,C=W.o.values,W.c.values; PC=np.r_[np.nan,C[:-1]]
    r=expo*(h0*np.nan_to_num(O/PC-1)+h*(C/O-1))-fee*expo*np.abs(h-h0)
    if inpos: r[-1]-=fee*expo
    lab=np.where(warm,'warmup',np.where(bull,'bull',np.where(bear,'bear','chop')))
    return pd.Series(r,index=W.ts.values), tr, d, pd.Series(lab,index=d.ts.values)
def g100(c,a,b,fee=0.008):
    d=load(c); s=d.c.rolling(200).mean(); p=s.shift(20)
    bear=((d.c<s)&(s<p)).values
    w=d[(d.ts>=ts(a))&(d.ts<ts(b))].index.values
    h=np.array([0.0 if bear[i-1] else 1.0 for i in w]); h0=np.r_[0,h[:-1]]
    W=d.loc[w]; O,C=W.o.values,W.c.values; PC=np.r_[np.nan,C[:-1]]
    r=h0*np.nan_to_num(O/PC-1)+h*(C/O-1)-fee*np.abs(h-h0)
    return pd.Series(r,index=W.ts.values)
def bh(c,a,b,fee=0.008):
    d=load(c); W=d[(d.ts>=ts(a))&(d.ts<ts(b))]; r=(W.c/W.c.shift()-1).values; r[0]=W.c.iloc[0]/W.o.iloc[0]-1-fee; r[-1]-=fee
    return pd.Series(r,index=W.ts.values)
def comp(x): return 100*(np.prod(1+np.asarray(x))-1)
def mdd(x): e=np.r_[1,np.cumprod(1+np.asarray(x))]; return 100*(1-e/np.maximum.accumulate(e)).max()
def ew(df,fee):
    k=df.columns; v=np.full(len(k),1000/len(k)); out=[]; qp=None
    for t,row in df.iterrows():
        q=pd.to_datetime(t,unit='s').to_period('Q')
        if qp is not None and q!=qp:
            tot=v.sum(); turn=np.abs(tot/len(k)-v).sum()/2; v=np.full(len(k),tot/len(k)*(1-fee*turn/tot))
        qp=q; v=v*(1+row.values); out.append(v.sum())
    P=np.array(out); r=np.r_[P[0]/1000-1,P[1:]/P[:-1]-1]; return pd.Series(r,index=df.index)
def folds(x):
    yr=pd.to_datetime(x.index,unit='s').year; return {y:(int((yr==y).sum()),round(comp(x[yr==y]),1)) for y in sorted(set(yr))}

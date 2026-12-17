import sys; sys.path.insert(0,'/home/claude/scripts'); from r6 import load
import pandas as pd, numpy as np
def zig(c, th):
    # upswings trough->peak >= th on daily closes
    piv=[(c.index[0],c.iloc[0],'?')]; mode=None; lo=hi=c.iloc[0]; lo_i=hi_i=c.index[0]; out=[]
    for d,v in c.items():
        if v>hi: hi,hi_i=v,d
        if v<lo: lo,lo_i=v,d
        if mode!='up' and v>=lo*(1+th) : mode='up'; start=(lo_i,lo); hi,hi_i=v,d
        elif mode=='up' and v<=hi*(1-th):
            out.append((start[0],hi_i,start[1],hi)); mode='down'; lo,lo_i=v,d
    if mode=='up': out.append((start[0],hi_i,start[1],hi))
    return out
res=[]
for m,p in [('BTC21','BTC'),('ETH21','ETH'),('SOL21','SOL')]:
    px=pd.read_feather(f'user_data/data/kraken/{p}_USD-1d.feather').set_index('date')
    px=px[(px.index>='2021-01-01')&(px.index<'2025-01-01')]
    c=px.close; t=load(f'TurtleCardR5_{m}')
    inpos=pd.Series(False,index=c.index)
    for _,r in t.iterrows():
        inpos[(c.index>=pd.Timestamp(r.open_date))&(c.index<pd.Timestamp(r.close_date))]=True
    # daily open-to-open return held when in position (entries/exits at open)
    o=px.open; oret=o.shift(-1)/o-1
    for s,e,lv,hv in zig(c,0.30):
        w=(c.index>s)&(c.index<=e)
        mv=hv/lv-1; cap=np.prod(1+oret[w&inpos].fillna(0))-1
        days=w.sum(); held=(w&inpos).sum()
        ents=t[(pd.to_datetime(t.open_date)>s)&(pd.to_datetime(t.open_date)<=e)]
        first=pd.Timestamp(ents.open_date.iloc[0]) if len(ents) else None
        late=(o.loc[first]/lv-1) if first is not None else None
        exits=list(ents.exit_reason)
        res.append(dict(mkt=p,start=s.date(),peak=e.date(),move_pct=round(100*mv,1),days=int(days),held_days=int(held),captured_pct=round(100*cap,1),
                        first_entry=first.date() if first is not None else None,entry_after_pct=round(100*late,1) if late is not None else None,exits=';'.join(exits)))
df=pd.DataFrame(res); pd.set_option('display.width',250); print(df.to_string())
df.to_csv('/mnt/user-data/outputs/turtle_R7_missed_moves.csv',index=False)
print('\ncapture ratio (sum captured/sum move):', round(df.captured_pct.sum()/df.move_pct.sum(),3))

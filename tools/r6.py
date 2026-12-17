import json, zipfile, glob, sys, pandas as pd, numpy as np
def load(name):
    z=sorted(glob.glob(f'res/{name}/*.zip'))[-1]
    with zipfile.ZipFile(z) as f:
        j=[n for n in f.namelist() if n.endswith('.json') and 'config' not in n and 'meta' not in n][0]
        d=json.loads(f.read(j))
    s=list(d['strategy'].values())[0]
    return pd.DataFrame(s['trades'])
def ohlc(p): return pd.read_feather(f'user_data/data/kraken/{p}_USD-1d.feather').set_index('date')
def sim(t, px, realistic, fee=0.004, stopfee=0.008, start=1000.0, ratio=0.99):
    eq=start; peak=start; mdd=0; gross=fees=0; rows=[]
    for _,r in t.iterrows():
        stake=eq*ratio
        entry=r.open_rate; ex=r.close_rate; fx=fee
        isstop=r.exit_reason in ('stop_loss','stoploss_on_exchange','trailing_stop_loss')
        if realistic and isstop:
            o=px.loc[pd.Timestamp(r.close_date).floor('D'),'open']
            ex=min(r.stop_loss_abs, o); fx=stopfee
        qty=stake*(1-fee)/entry   # fee taken from stake at entry
        fin=stake*fee; proceeds=qty*ex; fout=proceeds*fx
        pnl=proceeds-fout-stake
        gross+= qty*(ex-entry)+ (stake*(1-fee)-stake*(1-fee))  # price move on held qty
        fees+=fin+fout; eq+=pnl; peak=max(peak,eq); mdd=max(mdd,(peak-eq)/peak)
        rows.append((r.open_date[:10],r.close_date[:10],r.exit_reason,round(100*(ex/entry-1),2),round(100*(r.close_rate/entry-1),2)))
    return dict(n=len(t),gross=gross+0,fees=fees,net=eq-start,netpct=100*(eq/start-1),mdd=100*mdd), rows
if __name__=='__main__':
    for name,p in [('TurtleCardR1_BTC21','BTC'),('TurtleCardR5_BTC21','BTC'),('TurtleCardR5_ETH21','ETH'),('TurtleCardR5_SOL21','SOL'),('TurtleCardR5_BTC14','BTC')]:
        t=load(name); px=ohlc(p)
        a,_=sim(t,px,False); b,rows=sim(t,px,True)
        print(name,'as-is',{k:round(v,1) for k,v in a.items()},'\n   R6',{k:round(v,1) for k,v in b.items()})
        for x in rows:
            if x[2]!='exit_signal' and x[3]!=x[4]: print('     gap',x)

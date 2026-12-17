import sys; sys.path.insert(0,'/home/claude/scripts'); from r6 import load
import pandas as pd
slip=pd.read_csv('slip_out.csv')
def sim(t, run, fee, stopfee, useslip, start=1000.0, ratio=0.99):
    eq=start; peak=start; mdd=0; gross=fees=0
    for _,r in t.iterrows():
        stake=eq*ratio; entry=r.open_rate; ex=r.close_rate; fx=fee
        if r.exit_reason=='stop_loss':
            fx=stopfee
            if useslip:
                d=int(pd.Timestamp(r.close_date).timestamp()); s=slip[(slip.run==run)&(slip.day==d)].slip.iloc[0]
                ex=r.stop_loss_abs*(1+s/100)
        qty=stake*(1-fee)/entry; proceeds=qty*ex; fout=proceeds*fx
        gross+=qty*ex-stake*(1-fee); fees+=stake*fee+fout
        eq+=proceeds-fout-stake; peak=max(peak,eq); mdd=max(mdd,(peak-eq)/peak)
    return len(t),gross,fees,eq-start,100*(eq/start-1),100*mdd
rows=[]
for m in ['BTC21','ETH21','SOL21','BTC14']:
    r1=load(f'TurtleCardR1_{m}'); r5=load(f'TurtleCardR5_{m}'); run=f'TurtleCardR5_{m}'
    for lab,fee in [('base',0.004),('stress',0.008)]:
        a=sim(r1,run,fee,fee,False); b=sim(r5,run,fee,fee,False); c=sim(r5,run,fee,max(0.008,fee),True)
        rows.append((m,lab,'R1',*a)); rows.append((m,lab,'R5',*b)); rows.append((m,lab,'R6',*c))
df=pd.DataFrame(rows,columns=['market','cost','ver','trades','gross','fees','net','net_pct','mdd_closed_pct']).round(1)
print(df.to_string()); df.to_csv('/mnt/user-data/outputs/turtle_R6_table.csv',index=False)

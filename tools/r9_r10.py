import pandas as pd, sys
from turtle_sim import run, MARKETS
rows=[]; tls={}
def add(rnd, ver, m, tf, side, **kw):
    c,a,b = MARKETS[m]
    s,tl = run(c,tf,a,b,side=side,**kw); s.update(round=rnd, ver=ver, market=m, fee=kw.get('fee',0.004), carry=kw.get('carry_per_day',0))
    rows.append(s); tls[(rnd,ver,m)] = tl
    # buy&hold for context
for m in MARKETS:
    # R9 SHORT: mirror of R5 (break below 20-bar low, 2xATR stop, exit on close above 10-bar high), realistic stops
    add('R9','SHORT_R5',m,1440,'short')
    add('R9','SHORT_R5_stress',m,1440,'short',fee=0.008)
    add('R9','SHORT_R5_carry',m,1440,'short',carry_per_day=0.0003)
    add('R9','SHORT_R1_nostop',m,1440,'short',atr_k=0,realistic=False)
    add('R9','LONG_R6_ref',m,1440,'long')
    # R10 timeframe: same rules on 4h bars
    add('R10','R1_4h',m,240,'long',atr_k=0,realistic=False)
    add('R10','R5_4h',m,240,'long')
    add('R10','R5_4h_stress',m,240,'long',fee=0.008)
    add('R10','R5_4h_dayequiv',m,240,'long',n_in=120,n_out=60,warmup=420)
    add('R10','R6_1d_stress',m,1440,'long',fee=0.008)
df=pd.DataFrame(rows)
df['ret_dd']=(df.net_pct/df.mdd_pct).round(2)
cols=['round','ver','market','fee','trades','wins','losses','stops','avg_days','gross','fees','carry','net','net_pct','mdd_pct','ret_dd']
print(df[cols].to_string())
df[cols].to_csv('../cards/turtle_R9_R10_table.csv',index=False)
for k in [('R9','SHORT_R5','BTC21'),('R9','SHORT_R5','ETH21'),('R9','SHORT_R5','SOL21')]:
    tl=tls[k]; tl.insert(0,'market',k[2]); tl.to_csv(f'../cards/turtle_R9_short_trades_{k[2]}.csv',index=False)
    print(k, '\n', tl.to_string())
pd.concat([tls[('R10','R5_4h',m)].assign(market=m) for m in MARKETS]).to_csv('../cards/turtle_R10_4h_trades.csv',index=False)

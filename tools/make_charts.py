"""Build chart specs for Turtle (R1..R14) and Supertrend R1, then render with round_chart.py into cards/."""
import pandas as pd, numpy as np
from turtle_sim import run as tsim, MARKETS
from regime_sim import run as rsim, buy_hold
from supertrend_sim import run as ssim
rows = []
def add(chart, title, order, label, s, tf, status, note=''):
    rows.append(dict(chart=chart, title=title, order=order, label=label, net_pct=s['net_pct'], wins=s.get('wins'), losses=s.get('losses'),
                     avg_days=s.get('avg_days'), tf=tf, status=status, note=note))
NB = {'bull','chop'}
TN = ('R2, R4, R7 are analysis-only (no bar). R3 (EMA50 filter, dropped) was a Freqtrade run, not re-run in the standalone engine. '
      'R1, R5 = simple stop fills; R6 onward realistic stops (1m worst fill, 0.80% stop fee). R9/R12 are shorts (spot-price study).')
for m in ['BTC21','ETH21','SOL21']:
    c,a,b = MARKETS[m]; ch = f'turtle_{m}'
    t = f"Turtle/Donchian · {c} {a[:4] if c!='SOL' else '2021-06'}–2024 · 0.40% per side (development)"
    bh = buy_hold(c,a,b); add(ch,t,0,'Buy & hold',bh,'1d','bh',TN)
    add(ch,t,1,'R1 original (no stop)',tsim(c,1440,a,b,atr_k=0,realistic=False)[0],'1d','original')
    add(ch,t,5,'R5 2xATR stop',tsim(c,1440,a,b,realistic=False)[0],'1d','kept')
    add(ch,t,6,'R6 realistic stops',tsim(c,1440,a,b)[0],'1d','kept')
    add(ch,t,8,'R8 exit 20d low',tsim(c,1440,a,b,n_out=20)[0],'1d','dropped')
    add(ch,t,9,'R9 SHORT all regimes',tsim(c,1440,a,b,side='short')[0],'1d','dropped')
    add(ch,t,10,'R10 same rules on 4h',tsim(c,240,a,b)[0],'4h','dropped')
    add(ch,t,11,'R11 2% risk sizing',tsim(c,1440,a,b,risk_pct=0.02)[0],'1d','dropped')
    add(ch,t,12,'R12 SHORT bear only',rsim(c,a,b,long_ok=set(),short_ok={'bear'})[0],'1d','dropped')
    add(ch,t,13,'R13 LONG skip bear',rsim(c,a,b,long_ok=NB)[0],'1d','leader')
    add(ch,t,14,'R14 long bull/chop + short bear',rsim(c,a,b,long_ok=NB,short_ok={'bear'})[0],'1d','dropped')
SN = ('R1 = unchanged source rules (ROI table, -26.5% stop, trailing), realistic stops. W/L excludes break-even ROI exits. '
      'Buy & hold over the 1d window; SOL 1d starts 2022-01 (199-bar warm-up), so SOL B&H is from 2022-01 (4h/1h windows start mid-2021). R2 analysis-only.')
for c,a in [('BTC','2021-01-01'),('ETH','2021-01-01'),('SOL','2021-06-17')]:
    ch = f'supertrend_R1_{c}'; t = f'Supertrend FT-03 R1 · {c} 2021–2024 · 0.40% per side (development)'
    first = True
    for i,(tf,tn) in enumerate([(1440,'1d'),(240,'4h'),(60,'1h')]):
        s,_ = ssim(c,tf,a,'2025-01-01')
        if first: add(ch,t,0,'Buy & hold',dict(net_pct=s['bh_pct']),'same window as 1d','bh',SN); first = False
        add(ch,t,1+i,f'R1 original {tn}',s,tn,'original')
pd.DataFrame(rows).to_csv('../cards/chart_spec.csv', index=False)

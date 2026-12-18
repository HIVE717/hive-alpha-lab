"""Turtle regime rounds R12-R14 (development data only). Writes cards/turtle_R12_R14_table.csv + trade lists."""
import pandas as pd
from turtle_sim import MARKETS
from regime_sim import run, buy_hold, ALL
rows = []; tls = []
def add(rnd, ver, m, **kw):
    c,a,b = MARKETS[m]; s,tl = run(c,a,b,**kw)
    s.update(round=rnd, ver=ver, market=m, fee=kw.get('fee',0.004), carry_d=kw.get('carry_per_day',0)); rows.append(s)
    if len(tl): tls.append(tl.assign(round=rnd, ver=ver, market=m))
NONE = set(); BEAR = {'bear'}; NOBEAR = {'bull','chop'}
for m in MARKETS:
    for fee, tag in [(0.004,''), (0.008,'_stress')]:
        add('R6','LONG_ref'+tag, m, fee=fee)
        add('R9','SHORT_all'+tag, m, long_ok=NONE, short_ok=ALL, fee=fee)
        add('R12','SHORT_bear'+tag, m, long_ok=NONE, short_ok=BEAR, fee=fee)
        add('R13','LONG_skipbear'+tag, m, long_ok=NOBEAR, fee=fee)
        add('R14','LS_combined'+tag, m, long_ok=NOBEAR, short_ok=BEAR, fee=fee)
    add('R9','SHORT_all_carry', m, long_ok=NONE, short_ok=ALL, carry_per_day=0.0003)
    add('R12','SHORT_bear_carry', m, long_ok=NONE, short_ok=BEAR, carry_per_day=0.0003)
    add('R14','LS_combined_carry', m, long_ok=NOBEAR, short_ok=BEAR, carry_per_day=0.0003)
    c,a,b = MARKETS[m]; bh = buy_hold(c,a,b); rows.append(dict(round='BH', ver='buy_hold', market=m, fee=0.004, net_pct=bh['net_pct'], mdd_pct=bh['mdd_pct'], ret_dd=round(bh['net_pct']/bh['mdd_pct'],2)))
df = pd.DataFrame(rows)
cols = ['round','ver','market','fee','carry_d','trades','wins','losses','avg_days','gross','fees','carry','net_pct','mdd_pct','ret_dd','trades_ex22','net_ex22','mdd_ex22','low_n']
df[cols].to_csv('../cards/turtle_R12_R14_table.csv', index=False)
pd.concat(tls).to_csv('../cards/turtle_R12_R14_trades.csv', index=False)
pd.set_option('display.width', 250)
print(df[cols].to_string())

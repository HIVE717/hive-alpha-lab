"""Runner for DSX-BB-SQUEEZE rounds. usage: python3 cards/bbsq_run.py <round...>  (from alpha/)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import pandas as pd, numpy as np
from bbsq_sim import run, split, MARKETS
from regime_sim import run as rsim, buy_hold
OUT = os.path.dirname(os.path.abspath(__file__))
V = {'R1': dict(), 'R3': dict(tp=False), 'R4': dict(tp=False, gate=True), 'R5': dict(tp=False, adx=False),
     'R4b': dict(tp=True, gate=True), 'R5b': dict(tp=True, adx=False)}
def go(rounds):
    rows, tls = [], []
    for m,(c,a,b) in MARKETS.items():
        bh = buy_hold(c,a,b,fee=0.008)
        rows.append(dict(market=m, ver='B&H', net_pct=bh['net_pct'], mtm_dd=bh['mdd_pct'], ret_dd=round(bh['net_pct']/bh['mdd_pct'],2)))
        for r in rounds:
            s, tl, E = run(c,a,b,**V[r]); so,_,_ = run(c,a,b,fee=0.004,tpfee=0.004,**V[r]); sp = split(c,E)
            row = dict(market=m, ver=r, **s, net_040=so['net_pct'])
            for k,(x,y,nd) in sp.items(): row[k] = f'{x} vs {y}'
            rows.append(row); tl['market']=m; tl['ver']=r; tls.append(tl)
    T = pd.DataFrame(rows); L = pd.concat(tls)
    tag = '_'.join(rounds); T.to_csv(f'{OUT}/bbsq_{tag}_table.csv', index=False); L.to_csv(f'{OUT}/bbsq_{tag}_trades.csv', index=False)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
    print(T.to_string(index=False)); return T, L
def overlap():
    out = []
    for m,(c,a,b) in MARKETS.items():
        _, tl, E = run(c,a,b); _, r13 = rsim(c,a,b,long_ok={'bull','chop'},fee=0.008)
        days13 = set()
        for _,t in r13.iterrows(): days13 |= set(pd.date_range(t.entry_date, t.exit_date))
        dc = set()
        for _,t in tl.iterrows(): dc |= set(pd.date_range(t.entry_date, t.exit_date))
        e13 = pd.to_datetime(r13.entry_date)
        near = sum(any(abs((pd.Timestamp(d)-e13).dt.days) <= 1) for d in tl.entry_date)
        inside = sum(pd.Timestamp(d) in days13 for d in tl.entry_date)
        out.append(dict(market=m, card_days=len(dc), r13_days=len(days13), overlap_days=len(dc & days13),
                        pct_card_days_in_r13=round(100*len(dc & days13)/max(1,len(dc))), entries=len(tl), r13_entry_pm1=near, r13_already_in=inside))
    O = pd.DataFrame(out); O.to_csv(f'{OUT}/bbsq_R2_overlap.csv', index=False); print(O.to_string(index=False))
if __name__ == '__main__':
    if sys.argv[1] == 'overlap': overlap()
    else: go(sys.argv[1:])

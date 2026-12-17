"""Runner for FTX-AWESOMEMACD rounds (development data only, < 2025-01-01). usage (from alpha/): python3 cards/amacd_run.py R1 R3 | explain | overlap"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import numpy as np, pandas as pd
from awesomemacd_sim import run, MARKETS, TFS
from regime_score import score
OUT = os.path.dirname(os.path.abspath(__file__))
V = {'R1': dict(), 'R3': dict(roi=None), 'R4': dict(roi=None, long_ok=('bull', 'chop'))}
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 50)

def rounds(rs):
    rows, tls = [], []
    for r in rs:
        for tfk, tf in TFS.items():
            for m, (c, a, b) in MARKETS.items():
                s, tl = run(c, tf, a, b, fee=0.008, **V[r]); so, _ = run(c, tf, a, b, fee=0.004, **V[r])
                row = dict(round=r, market=m, tf=tfk, **{k: v for k, v in s.items() if k not in ('coin', 'tf')}, net_040=so['net_pct'])
                if len(tl):
                    sc = score(c, tl, a, b, 0.008)
                    row.update(mtm_dd=sc['total']['mtm_dd'], bh=sc['total']['bh'], bh_dd=sc['total']['bh_dd'])
                    for g in ['bull', 'chop', 'bear'] + [str(y) for y in (2018, 2022, 2024)]:
                        if g in sc: row[g] = sc[g]['strat']; row[g+'_bh'] = sc[g]['bh']
                    row['ret_dd'] = round(row['net_pct']/row['mtm_dd'], 2) if row['mtm_dd'] else None
                rows.append(row); tls.append(tl.assign(round=r, market=m, tf=tfk))
    T = pd.DataFrame(rows); tag = '_'.join(rs)
    T.to_csv(f'{OUT}/amacd_{tag}_table.csv', index=False); pd.concat(tls).to_csv(f'{OUT}/amacd_{tag}_trades.csv', index=False)
    print(T[['round','market','tf','trades','tr_per_yr','wins','losses','avg_days','gross','fees','fee_share','net_pct','net_040','mtm_dd','ret_dd','bh','bh_dd',
             'n_roi','n_sig','n_stop','bull','bull_bh','chop','chop_bh','bear','bear_bh','2018','2018_bh','2022','2022_bh','2024','2024_bh']].to_string(index=False))

def explain():
    L = pd.read_csv(f'{OUT}/amacd_R1_R3_trades.csv'); rows = []
    for (r, m, tf), x in L.groupby(['round', 'market', 'tf'], sort=False):
        d = dict(round=r, market=m, tf=tf)
        for rs, y in x.groupby('reason'): d[f'{rs}_n'] = len(y); d[f'{rs}_avg'] = round(y.net_pct.mean(), 2); d[f'{rs}_sum_usd'] = round(y.pnl_usd.sum())
        for g, y in x.groupby('regime'): d[f'sig_{g}_n'] = len(y); d[f'sig_{g}_avg'] = round(y.net_pct.mean(), 2); d[f'sig_{g}_win%'] = round(100*(y.net_pct > 0).mean())
        roi_ = x[x.reason == 'roi']; d['roi_mfe_after_med'] = None
        d['loss_avg'] = round(x[x.net_pct <= 0].net_pct.mean(), 2); d['win_avg'] = round(x[x.net_pct > 0].net_pct.mean(), 2)
        top = x.sort_values('pnl_usd'); d['best3'] = '; '.join(f"{t.entry_time[:10]} {t.reason} {t.net_pct:+.1f}%" for t in top.tail(3).itertuples())
        d['worst3'] = '; '.join(f"{t.entry_time[:10]} {t.reason} {t.net_pct:+.1f}%" for t in top.head(3).itertuples())
        rows.append(d)
    E = pd.DataFrame(rows); E.to_csv(f'{OUT}/amacd_R2_explain.csv', index=False); print(E.to_string(index=False))

def overlap():
    from regime_sim import run as rsim
    from volsys_sim import run as vrun
    out = []
    def days(tl, a='entry_time', b='exit_time'):
        s = set()
        for x, y in zip(pd.to_datetime(tl[a]).dt.normalize(), pd.to_datetime(tl[b]).dt.normalize()): s |= set(pd.date_range(x, y))
        return s
    for m, (c, a, b) in MARKETS.items():
        _, r13 = rsim(c, a, b, long_ok={'bull', 'chop'}, fee=0.008); d13 = days(r13, 'entry_date', 'exit_date')
        _, vs = vrun(c, '1h3h', a, b, fee=0.008); dvs = days(vs)
        for tfk, tf in TFS.items():
            for r in ('R1', 'R3'):
                _, tl = run(c, tf, a, b, fee=0.008, **V[r]); dc = days(tl)
                ent = pd.to_datetime(tl.entry_time).dt.normalize()
                out.append(dict(market=m, tf=tfk, round=r, card_days=len(dc), r13_days=len(d13), vs_days=len(dvs),
                                pct_in_r13=round(100*len(dc & d13)/max(1, len(dc))), pct_in_vs=round(100*len(dc & dvs)/max(1, len(dc))),
                                pct_in_either=round(100*len(dc & (d13 | dvs))/max(1, len(dc))),
                                new_days=len(dc - d13 - dvs), entries=len(tl), entries_in_r13=int(sum(e in d13 for e in ent)), entries_in_vs=int(sum(e in dvs for e in ent))))
    O = pd.DataFrame(out); O.to_csv(f'{OUT}/amacd_R2_overlap.csv', index=False); print(O.to_string(index=False))

if __name__ == '__main__':
    if sys.argv[1] == 'explain': explain()
    elif sys.argv[1] == 'overlap': overlap()
    else: rounds(sys.argv[1:])

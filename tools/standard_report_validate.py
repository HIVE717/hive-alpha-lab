"""Validation of tools/standard_report.py (build session 2026-12-18; L-098 "run placebo rules through every new engine first").
1) R13 through the generic engine == exit_lab.run (frozen engine) on BTC21/ETH21/SOL21/BTC14 at 0.80% and 0.40%: daily equity identical.
2) G100 through the generic engine vs walk_forward.sleeves G100, also vs the same formula with the regime of the PREVIOUS BAR (gap fix).
3) EW-G50 rebuilt from engine sleeves vs stored baseline (cards/simple_core_table.csv: 5.45 / 531.69 at 0.80%).
4) Full standard report on R13 and G100: EW and fold numbers vs stored tables.
5) Placebos COINFLIP and MONDAY must FAIL the dev screen.
usage: python3 standard_report_validate.py PART   (PART = base | R13 | G100 | COINFLIP | MONDAY | combine; each part fits one 3-minute call)
       -> ../cards/SR_validation_<part>.csv; combine -> ../cards/SR_validation.csv (+ SR_<name>.md/png per report)"""
import sys, glob, os, numpy as np, pandas as pd
PART = sys.argv[1] if len(sys.argv) > 1 else 'base'
import standard_report as sr, exit_lab, walk_forward as wf, simple_core as sc
from turtle_sim import MARKETS, bars
rows = []
def add(test, item, ours, ref, tol, note=''):
    ok = abs(ours - ref) <= tol; rows.append(dict(test=test, item=item, ours=ours, reference=ref, tolerance=tol, ok=ok, note=note)); print(test, item, ours, ref, 'OK' if ok else 'MISMATCH')
# 1
if PART == 'base':
 for m in ['BTC21', 'ETH21', 'SOL21', 'BTC14']:
     c, a, b = MARKETS[m]
     for fee in (0.008, 0.004):
         s, _ = exit_lab.run(c, a, b, fee=fee, sfee=0.008); E0 = exit_lab.LAST_E; E, tl = sr.run(sr.SPECS['R13'], c, a, b, fee=fee)
         add('1 R13 vs exit_lab', f'{m} {fee} net%', round(sr.comp(sr.rets(E)), 1), s['net_pct'], 0.05, f'max equity diff {float((E-E0).abs().max()):.1e}')
         add('1 R13 vs exit_lab', f'{m} {fee} trades', len(tl), s['trades'], 0)
# 2
 for c, (a, b) in wf.WIN.items():
     fee = 0.008; S = wf.sleeves(c, a, b, fee); E, _ = sr.run(sr.SPECS['G100'], c, a, b, fee=fee); r = sr.rets(E)
     d = bars(c, 1440).set_index('ts').loc[S.index]; pc = d.c.shift()
     prev = sr.daily(c).set_index('ts').regime_prev.loc[S.index]          # previous BAR's label (no calendar-gap fallback)
     hold = (prev != 'bear').astype(float); h0 = hold.shift().fillna(0.0)
     g = h0*(d.o/pc - 1).fillna(0) + hold*(d.c/d.o - 1) - fee*(hold - h0).abs()
     add('2 G100 vs walk_forward', f'{c} net% (wf as stored)', round(sr.comp(r), 1), round(sr.comp(S.G100), 1), 0.02*abs(sr.comp(S.G100)), 'BTC differs: wf maps regime by date-1; 8 missing BTC 2014 bars -> day after a gap = hold')
     add('2 G100 vs walk_forward', f'{c} net% (wf, gap-fixed)', round(sr.comp(r), 1), round(sr.comp(g), 1), 0.02*abs(sr.comp(g)), 'residual = fee compounding + exit fee at window end')
     add('2 G100 vs walk_forward', f'{c} MTM DD', round(sr.mdd(r), 1), round(sr.mdd(S.G100), 1), 0.3)
# 3
 for fee in (0.008, 0.004):
     for u, (coins, a, b) in sc.U.items():
         R = {}
         for c in coins:
             E13, _ = sr.run(sr.SPECS['R13'], c, a, b, fee=fee); Eg, _ = sr.run(sr.SPECS['G100'], c, a, b, fee=fee)
             R[c] = wf.g50(pd.DataFrame({'R13': sr.rets(E13), 'G100': sr.rets(Eg)}), fee)
         idx = sorted(set.intersection(*[set(R[c].index) for c in coins])); r = sc.ew(pd.DataFrame({c: R[c].loc[idx] for c in coins}), fee)
         ref = pd.read_csv(f'{sr.CARDS}/simple_core_table.csv'); ref = ref[(ref.cost == fee) & (ref.universe == u) & (ref.portfolio == 'EW-G50')].iloc[0]
         add('3 EW-G50 rebuilt', f'{u} {fee} ret/DD', round(sr.comp(r)/sr.mdd(r), 2), ref.ret_dd, 0.01*ref.ret_dd)
# 4
if PART == 'R13':
 o = sr.report(sr.SPECS['R13']); ref = pd.read_csv(f'{sr.CARDS}/simple_core_table.csv'); wsum = pd.read_csv(f'{sr.CARDS}/walk_forward_summary.csv')
 for u in sc.U:
     rr = ref[(ref.cost == 0.008) & (ref.universe == u) & (ref.portfolio == 'EW-R13')].iloc[0]; add('4 report R13', f'EW {u} ret/DD', o['ew'][0.008][u][2], rr.ret_dd, 0.01)
 for rw in o['table'].itertuples():
     w = wsum[(wsum.cost == 0.008) & (wsum.coin == rw.coin) & (wsum.sleeve == 'R13')].iloc[0]
     add('4 report R13', f'{rw.coin} fold median', rw.fold_median, w['median'], 0.1); add('4 report R13', f'{rw.coin} fold worst', rw.fold_worst, w['worst'], 0.1)
     add('4 report R13', f'{rw.coin} fold bull capture', rw.fold_bull_capture, w.bull_capture, 0.01)
 br = pd.read_csv(f'{sr.CARDS}/breadth_table.csv'); br = br[(br.fee == 0.008) & (br.strat == 'R13') & ~br.coin.isin(['BTC', 'ETH', 'SOL'])]
 add('4 report R13', 'breadth median net', round(o['breadth'].net.median(), 1), round(br.net.median(), 1), 1.0, '10 unseen coins only; per-coin nets match the stored table exactly')
if PART == 'G100':
 og = sr.report(sr.SPECS['G100']); wsum = pd.read_csv(f'{sr.CARDS}/walk_forward_summary.csv')
 for rw in og['table'].itertuples():
     w = wsum[(wsum.cost == 0.008) & (wsum.coin == rw.coin) & (wsum.sleeve == 'G100')].iloc[0]
     add('4 report G100', f'{rw.coin} fold median', rw.fold_median, w['median'], {'BTC': 8.0, 'ETH': 1.0, 'SOL': 1.5}[rw.coin], 'BTC: 2014 gap bug in wf (test 2); SOL: 3 folds, fee compounding + first/last-day fills')
     add('4 report G100', f'{rw.coin} fold worst', rw.fold_worst, w['worst'], 1.0)
# 5
if PART in ('COINFLIP', 'MONDAY'):
 for nm in [PART]:
     p = sr.report(sr.SPECS[nm]); passed = sum(p['checks'].values())
     rows.append(dict(test='5 placebo', item=nm, ours=f'{passed}/{len(p["checks"])} checks', reference='must FAIL', tolerance='', ok=p['verdict'].startswith('FAILS'),
                      note='twin pct same-dir ' + '/'.join(str(x) for x in p['table'].get('twin_pct_same', pd.Series()).tolist()) + '; EW3 ret/DD ' + str(p['ew'][0.008]['BTC+ETH+SOL 2021-24'][2])))
     print(nm, p['verdict'], p['checks'])
if PART == 'combine':
    V = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'{sr.CARDS}/SR_validation_*.csv'))], ignore_index=True)
    V.to_csv(f'{sr.CARDS}/SR_validation.csv', index=False)
else:
    V = pd.DataFrame(rows); V.to_csv(f'{sr.CARDS}/SR_validation_{PART}.csv', index=False)
pd.set_option('display.width', 250); print(V.to_string()); print('ALL OK' if V.ok.all() else 'SOME MISMATCH (see notes)')

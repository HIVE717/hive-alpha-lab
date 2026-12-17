"""HIVE Alpha — card #3 VolatilitySystem, session 2026-12-17 afternoon: R9 = R1 + minimum hold (pre-registered in cards/FT-VOLSYS-rounds.md).
One change vs R1: an exit signal is ignored (not remembered) while the trade has been held fewer than min_hold bars since the entry fill
(native 1h(3h): 48 one-hour bars = 2 days; 4h: 12 bars). Everything else = R1 (volsys_sim.signals, next-open fills, 99% equity, no stop/ROI).
Costs: 'real' = 0.80% per side on every fill (RUNBOOK cost standard, all fills are market orders), '0.40' = optimistic.
Scoring: volsys_r7.score_pt (regime_score method, per-trade fees).
usage: python3 volsys_r9.py   (writes ../cards/volsys_r9_table.csv, volsys_r9_trades.csv, volsys_r9_deciding.csv)"""
import numpy as np, pandas as pd
from volsys_sim import signals, MARKETS
from volsys_r7 import score_pt

def run(coin, tfk, start, end, fee=0.008, min_hold=0, start_eq=1000.0, ratio=0.99):
    d, first, sec = signals(coin, tfk, start, end)
    O, H, L, C, TS, EN, EX = (d[x].values for x in ['o', 'h', 'l', 'c', 'ts', 'enter', 'exit'])
    trades = []; pos = None; pend_in = pend_out = False; ignored = 0
    for i in range(first, len(d)):
        if pend_out and pos:
            trades.append(dict(pos, exit=O[i], t_out=TS[i], reason='exit_signal')); pos = None
        pend_out = False
        if pend_in:
            pos = dict(entry=O[i], t_in=TS[i], i_in=i, maxh=O[i], minl=O[i], ign=0); pend_in = False
        if pos:
            pos['maxh'] = max(pos['maxh'], H[i]); pos['minl'] = min(pos['minl'], L[i])
            if EX[i]:
                if i - pos['i_in'] + 1 >= min_hold: pend_out = True      # bars held incl. entry bar (exit fills at next open)
                else: pos['ign'] += 1; ignored += 1
        elif EN[i] and i < len(d)-1:
            pend_in = True
    if pos: trades.append(dict(pos, exit=C[-1], t_out=TS[-1]+sec, reason='window_end'))
    eq = start_eq; gross = fees = 0; rows = []
    for t in trades:
        stake = eq*ratio; qty = stake*(1-fee)/t['entry']
        g = qty*(t['exit']-t['entry']); f = stake*fee + qty*t['exit']*fee; pnl = g - f
        eq += pnl; gross += g; fees += f
        rows.append(dict(entry_time=pd.to_datetime(t['t_in'], unit='s'), exit_time=pd.to_datetime(t['t_out'], unit='s'), entry=t['entry'],
                         exit=round(t['exit'], 4), fin=fee, fout=fee, reason=t['reason'], net_pct=round(100*pnl/stake, 2), pnl_usd=round(pnl, 1),
                         days=round((t['t_out']-t['t_in'])/86400, 2), mfe_pct=round(100*(t['maxh']/t['entry']-1), 2),
                         mae_pct=round(100*(t['minl']/t['entry']-1), 2), exits_ignored=t['ign']))
    tl = pd.DataFrame(rows); n = len(tl); w = int((tl.net_pct > 0).sum()) if n else 0
    return dict(coin=coin, tf=tfk, trades=n, wins=w, losses=n-w, avg_days=round(tl.days.mean(), 2) if n else 0, gross=round(gross, 1),
                fees=round(fees, 1), net_pct=round(100*(eq/start_eq-1), 1), exits_ignored=ignored), tl

HOLD = {'1h3h': 48, '4h': 12}
COSTS = {'real': 0.008, '0.40': 0.004}

def main(out='../cards/volsys_r9'):
    rows, tls = [], []
    for v in ('R1', 'R9'):
        for tf in ('1h3h', '4h'):
            for m, (c, a, b) in MARKETS.items():
                for ck, fee in COSTS.items():
                    s, tl = run(c, tf, a, b, fee=fee, min_hold=HOLD[tf] if v == 'R9' else 0)
                    sc = score_pt(c, tl, a, b); by = '2018' if m == 'BTC14' else '2022'
                    s.update(round=v, market=m, cost=ck, mtm_dd=sc['mtm_dd'], ret_dd=round(s['net_pct']/sc['mtm_dd'], 2), bh=sc['bh'],
                             bull=sc['bull'][0], bull_bh=sc['bull'][1], chop=sc['chop'][0], chop_bh=sc['chop'][1], bear=sc['bear'][0], bear_bh=sc['bear'][1],
                             bear_yr=sc[by][0], bear_yr_bh=sc[by][1], y2022=sc.get('2022', (None,))[0], y2018=sc.get('2018', (None,))[0],
                             y2024=sc.get('2024', (None,))[0])
                    rows.append(s); tls.append(tl.assign(round=v, market=m, tf=tf, cost=ck))
    T = pd.DataFrame(rows); T.to_csv(out+'_table.csv', index=False); TL = pd.concat(tls); TL.to_csv(out+'_trades.csv', index=False)
    # deciding trades: R9 trades (native, real) that held through >=1 ignored exit, with the R1 trades they replaced
    dec = TL[(TL['round'] == 'R9') & (TL.tf == '1h3h') & (TL.cost == 'real') & (TL.exits_ignored > 0)]
    dec.to_csv(out+'_deciding.csv', index=False)
    return T, TL

if __name__ == '__main__':
    import time; t0 = time.time(); T, TL = main(); pd.set_option('display.width', 260); pd.set_option('display.max_rows', 200)
    print(T[['round','market','tf','cost','trades','wins','losses','avg_days','fees','net_pct','mtm_dd','ret_dd','bh','bull','bull_bh','chop','chop_bh',
             'bear','bear_bh','bear_yr','bear_yr_bh','y2024','exits_ignored']].to_string()); print(round(time.time()-t0, 1))

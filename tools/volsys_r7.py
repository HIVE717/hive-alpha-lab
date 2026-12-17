"""HIVE Alpha — card #3 VolatilitySystem, session 2026-12-17 midday: R7 (R5 + SMA50 fast-exit override) and R8 (maker-style limit entries).
Reuses volsys_sim.signals (unchanged). Per-trade entry/exit fees so the realistic Kraken Tier 1 case (maker 0.40% / taker 0.80%) can be priced.
R7: exit signal ignored while regime == bull, EXCEPT when the signal bar's close < SMA50 of completed daily closes (last completed day; same timing as regime).
R8: entry = limit at signal-bar close, 1-bar life: open <= limit -> taker fill at open; elif low < limit (strict) -> maker fill at limit; else missed.
usage: python3 volsys_r7.py   (writes ../cards/volsys_r7_table.csv, volsys_r7_trades.csv, volsys_r7_missed.csv)"""
import numpy as np, pandas as pd
from turtle_sim import bars
from regime import labels
from volsys_sim import signals, MARKETS

def sma50_known(coin, d, sec):
    D = bars(coin, 1440)[['ts', 'c']].copy(); D['s50'] = D.c.rolling(50).mean()
    known_day = ((d.ts.values + sec)//86400 - 1)*86400
    return pd.Series(known_day).map(pd.Series(D.s50.values, index=D.ts.values)).values

def run(coin, tfk, start, end, fee_maker=0.004, fee_taker=0.004, hold_in=None, sma_override=False, maker_entry=False, start_eq=1000.0, ratio=0.99):
    d, first, sec = signals(coin, tfk, start, end)
    O, H, L, C, TS = (d[x].values for x in ['o', 'h', 'l', 'c', 'ts'])
    EN, EX, RG = d.enter.values, d.exit.values, d.regime.values
    S50 = sma50_known(coin, d, sec) if sma_override else None
    trades, missed = [], []; pos = None; pend_in = pend_out = False; lim = None; sig_reg = None; episode_open = None
    for i in range(first, len(d)):
        if pend_out and pos:
            trades.append(dict(pos, exit=O[i], t_out=TS[i], reason='exit_signal', fout=fee_taker)); pos = None
        pend_out = False
        if pend_in:
            pend_in = False
            if not maker_entry:
                pos = dict(entry=O[i], t_in=TS[i], fin=fee_maker if fee_maker == fee_taker else fee_taker, kind='next_open', reg=sig_reg, maxh=O[i], minl=O[i])
            elif O[i] <= lim:
                pos = dict(entry=O[i], t_in=TS[i], fin=fee_taker, kind='taker_open', reg=sig_reg, maxh=O[i], minl=O[i])
            elif L[i] < lim:
                pos = dict(entry=lim, t_in=TS[i], fin=fee_maker, kind='maker_limit', reg=sig_reg, maxh=max(lim, H[i]), minl=L[i])
            if pos: episode_open = None
        if pos:
            pos['maxh'] = max(pos['maxh'], H[i]); pos['minl'] = min(pos['minl'], L[i])
            if EX[i]:
                hold = hold_in and RG[i] in hold_in
                if hold and sma_override and not np.isnan(S50[i]) and C[i] < S50[i]: hold = False
                if not hold: pend_out = True
        else:
            if EN[i] and i < len(d)-1:
                pend_in = True; sig_reg = RG[i]; lim = C[i]
                if episode_open is None: episode_open = (TS[i], C[i])
            elif episode_open is not None:   # signal turned off without a fill -> missed episode
                missed.append(dict(signal_time=pd.to_datetime(episode_open[0], unit='s'), signal_close=episode_open[1],
                                   price_30d_later=C[min(i + int(30*86400/sec), len(d)-1)])); episode_open = None
    if pos: trades.append(dict(pos, exit=C[-1], t_out=TS[-1]+sec, reason='window_end', fout=fee_taker))
    eq = start_eq; gross = fees = 0; rows = []
    for t in trades:
        stake = eq*ratio; qty = stake*(1-t['fin'])/t['entry']
        g = qty*(t['exit']-t['entry']); f = stake*t['fin'] + qty*t['exit']*t['fout']; pnl = g - f
        eq += pnl; gross += g; fees += f
        rows.append(dict(regime=t['reg'], kind=t['kind'], entry_time=pd.to_datetime(t['t_in'], unit='s'), exit_time=pd.to_datetime(t['t_out'], unit='s'),
                         entry=t['entry'], exit=round(t['exit'], 4), fin=t['fin'], fout=t['fout'], reason=t['reason'], net_pct=round(100*pnl/stake, 2),
                         days=round((t['t_out']-t['t_in'])/86400, 2), mfe_pct=round(100*(t['maxh']/t['entry']-1), 2)))
    tl = pd.DataFrame(rows); n = len(tl); w = int((tl.net_pct > 0).sum()) if n else 0
    s = dict(coin=coin, tf=tfk, trades=n, wins=w, losses=n-w, avg_days=round(tl.days.mean(), 2) if n else 0, gross=round(gross, 1), fees=round(fees, 1),
             net_pct=round(100*(eq/start_eq-1), 1), maker_fills=int((tl.kind == 'maker_limit').sum()) if n else 0,
             taker_fills=int((tl.kind == 'taker_open').sum()) if n else 0, missed=len(missed))
    return s, tl, pd.DataFrame(missed)

def score_pt(coin, trades, start, end):
    """regime_score.score with PER-TRADE entry/exit fees (same daily mark-to-market method)."""
    d = bars(coin, 1440).copy(); d['date'] = pd.to_datetime(d.ts, unit='s').dt.normalize()
    d = d[(d.date >= start) & (d.date < end)].set_index('date'); C = d.c; prevC = C.shift()
    r = pd.Series(0.0, index=d.index)
    for _, t in trades.iterrows():
        e0, e1 = pd.Timestamp(t.entry_time).normalize(), pd.Timestamp(t.exit_time).normalize()
        for day in d.index[(d.index >= e0) & (d.index <= e1)]:
            px0 = t.entry if day == e0 else prevC[day]; px1 = t.exit if day == e1 else C[day]
            rr = px1/px0 - 1
            if day == e0: rr -= t.fin
            if day == e1: rr -= t.fout
            r[day] += rr
    bh = C/prevC - 1; bh.iloc[0] = C.iloc[0]/d.o.iloc[0] - 1
    lab = labels(coin); lab = pd.Series(lab.values, index=pd.to_datetime(lab.index, unit='s'))
    reg = pd.Series(lab.reindex(d.index - pd.Timedelta(days=1)).values).fillna('chop').replace('warmup', 'chop').values
    D = pd.DataFrame({'strat': r.values, 'bh': bh.values, 'regime': reg, 'year': d.index.year}, index=d.index)
    comp = lambda x: round(100*(np.prod(1+x)-1), 1); out = {}
    for g in ['bull', 'chop', 'bear']: x = D[D.regime == g]; out[g] = (comp(x.strat), comp(x.bh))
    for y, x in D.groupby('year'): out[str(y)] = (comp(x.strat), comp(x.bh))
    eq = (1+D.strat).cumprod(); out['mtm_dd'] = round(100*(1-eq/eq.cummax()).max(), 1); out['bh'] = comp(D.bh)
    return out

COSTS = {'0.40': (0.004, 0.004), '0.80': (0.008, 0.008), 'real': (0.004, 0.008)}   # real = Kraken Tier 1 maker 0.40 / taker 0.80
VERS = {'R1': dict(), 'R5': dict(hold_in=('bull',)), 'R7': dict(hold_in=('bull',), sma_override=True), 'R8': dict(maker_entry=True)}

def main(out='../cards/volsys_r7'):
    rows, tls, ms = [], [], []
    for v, kw in VERS.items():
        for tf in ('1h3h', '4h'):
            for m, (c, a, b) in MARKETS.items():
                for ck, (fm, ft) in COSTS.items():
                    if ck == 'real' and v not in ('R1', 'R8'): continue
                    s, tl, mi = run(c, tf, a, b, fee_maker=fm, fee_taker=ft, **kw)
                    sc = score_pt(c, tl, a, b); by = '2018' if m == 'BTC14' else '2022'
                    s.update(round=v, market=m, cost=ck, mtm_dd=sc['mtm_dd'], ret_dd=round(s['net_pct']/sc['mtm_dd'], 2), bh=sc['bh'],
                             bull=sc['bull'][0], bull_bh=sc['bull'][1], chop=sc['chop'][0], chop_bh=sc['chop'][1], bear=sc['bear'][0], bear_bh=sc['bear'][1],
                             bear_yr=sc[by][0], bear_yr_bh=sc[by][1], y2024=sc.get('2024', (None,))[0])
                    rows.append(s)
                    if ck == '0.40' or (ck == 'real' and v == 'R8'): tls.append(tl.assign(round=v, market=m, tf=tf, cost=ck))
                    if v == 'R8' and ck == 'real' and len(mi): ms.append(mi.assign(market=m, tf=tf))
    T = pd.DataFrame(rows); T.to_csv(out+'_table.csv', index=False); pd.concat(tls).to_csv(out+'_trades.csv', index=False)
    if ms: pd.concat(ms).to_csv(out+'_missed.csv', index=False)
    return T

if __name__ == '__main__':
    import time; t0 = time.time(); T = main(); pd.set_option('display.width', 260); pd.set_option('display.max_rows', 200)
    print(T[['round','market','tf','cost','trades','wins','losses','avg_days','fees','net_pct','mtm_dd','ret_dd','bh','bull','bull_bh','chop','chop_bh',
             'bear','bear_bh','bear_yr','bear_yr_bh','y2024','maker_fills','taker_fills','missed']].to_string()); print(round(time.time()-t0, 1))

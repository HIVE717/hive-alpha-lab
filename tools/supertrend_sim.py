"""HIVE Alpha — standalone Supertrend (FT-03) simulator, turtle_sim pattern (pandas/numpy, no Freqtrade needed).
Source rules (freqtrade-strategies Supertrend.py @0e5cccc, author @juankysoriano; hyperopted on 1h from 2021):
  Entry (long only): three Supertrends all 'up' on the completed bar: (mult 4, period 8), (7, 9), (1, 8); volume > 0;
          not if the exit signal fires on the same bar. Fill at next bar open.
  Exit signal: three Supertrends all 'down': (1, 16), (3, 18), (6, 18). Fill at next bar open.
  ROI table (minutes since entry -> min profit, fees included): 0: 8.7%, 372: 5.8%, 861: 2.9%, 2221: 0%.
  Stoploss -26.5%; trailing stop on (trails at 26.5% below the high; once profit > 14.4% it trails at 5%).
Supertrend = technical.indicators.supertrend (ATR = simple mean of true range; band/flip recursion copied 1:1).
Modes:
  realistic=True (HIVE standard, R6): the stop for a bar is the one known at the bar's open (no intrabar ratchet),
     stop fills at the worst 1-minute low after the stop is crossed, stop exits pay stop_fee (0.80%).
  realistic=False (Freqtrade-like): trailing stop ratchets with the bar's high first, fills at the stop, all exits at fee.
One position, 99% of equity, $1,000 start, closed-trade drawdown. Optional regime gate on entries (long_ok).
W = net >= +0.1%, BE = |net| < 0.1% (the 0% ROI step creates many break-even exits; Freqtrade counts those as wins)."""
import numpy as np, pandas as pd
from turtle_sim import bars, worst_fill
from regime import labels

BUY = [(4, 8), (7, 9), (1, 8)]; SELL = [(1, 16), (3, 18), (6, 18)]
ROI = [(2221, 0.0), (861, 0.029), (372, 0.058), (0, 0.087)]
SL, TRAIL, OFFSET = 0.265, 0.05, 0.144

def st_dir(h, l, c, period, mult):
    """Port of technical.indicators.supertrend -> direction array (1 up, -1 down, 0 not ready)."""
    n = len(c); pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h - l, np.abs(h - pc), np.abs(l - pc)]), axis=0); tr[0] = np.nan  # TA-Lib TRANGE: first is NaN
    atr = pd.Series(tr).rolling(period).mean().to_numpy()
    mid = (h + l) / 2; bub = mid + mult*atr; blb = mid - mult*atr
    fub = np.zeros(n); flb = np.zeros(n); st = np.zeros(n)
    for i in range(period, n):
        fub[i] = bub[i] if (bub[i] < fub[i-1] or c[i-1] > fub[i-1]) else fub[i-1]
        flb[i] = blb[i] if (blb[i] > flb[i-1] or c[i-1] < flb[i-1]) else flb[i-1]
    for i in range(period, n):
        if st[i-1] == fub[i-1]: st[i] = fub[i] if c[i] <= fub[i] else flb[i]
        elif st[i-1] == flb[i-1]: st[i] = flb[i] if c[i] >= flb[i] else fub[i]
    return np.where(st > 0, np.where(c < st, -1, 1), 0)

def roi_at(minutes):
    for k, r in ROI:
        if minutes >= k: return k, r
    return 0, ROI[-1][1]

def signals(coin, tf, start, end, pre=400):
    df = bars(coin, tf)
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    a = max(0, int(np.searchsorted(df.ts.values, s)) - pre); b = int(np.searchsorted(df.ts.values, e))
    d = df.iloc[a:b].reset_index(drop=True).copy()
    h, l, c = d.h.values, d.l.values, d.c.values
    up = np.ones(len(d), bool); dn = np.ones(len(d), bool)
    for m, p in BUY: up &= st_dir(h, l, c, p, m) == 1
    for m, p in SELL: dn &= st_dir(h, l, c, p, m) == -1
    d['enter'] = up & (d.v.values > 0) & ~(dn & (d.v.values > 0)); d['exit'] = dn & (d.v.values > 0)
    lab = labels(coin); sec = tf*60
    known_day = ((d.ts.values + sec) // 86400 - 1) * 86400   # last daily close known at this bar's close
    d['regime'] = pd.Series(known_day).map(lab).fillna('warmup').values
    first = max(int(np.searchsorted(d.ts.values, s)), 199)
    return d, first

def run(coin, tf, start, end, fee=0.004, stop_fee=0.008, realistic=True, long_ok=None, start_eq=1000.0, ratio=0.99, use_roi=True, atr_k=None):
    """use_roi=False removes the ROI table (R3). atr_k sets the initial stop at entry - atr_k*ATR14 of the signal bar (Turtle ingredient, R4)."""
    d, first = signals(coin, tf, start, end)
    O,H,L,C,TS = (d[x].values for x in ['o','h','l','c','ts']); EN, EX, RG = d.enter.values, d.exit.values, d.regime.values
    gate = np.ones(len(d), bool) if long_ok is None else np.isin(np.where(RG == 'warmup', 'chop', RG), list(long_ok))
    pc = np.r_[np.nan, C[:-1]]; ATR = pd.Series(np.nanmax(np.vstack([H-L, np.abs(H-pc), np.abs(L-pc)]), axis=0)).rolling(14).mean().to_numpy()
    sec = tf*60; trades = []; pos = None; pend_in = pend_out = False
    ow = lambda p: p*(1+fee); pr = lambda p, op: (p*(1-fee))/(op*(1+fee)) - 1    # Freqtrade profit ratio incl. fees
    for i in range(first, len(d)):
        if pend_out and pos:
            trades.append(dict(pos, exit=O[i], t_out=TS[i], reason='exit_signal', fx=fee)); pos = None
        pend_out = False
        if pend_in:
            s0 = O[i]*(1-SL) if atr_k is None else O[i]-atr_k*ATR[i-1]
            pos = dict(entry=O[i], t_in=TS[i], i_in=i, maxp=O[i], stop=s0, stop0=s0, reg=RG[i-1]); pend_in = False
        if pos:
            op = pos['entry']
            if not realistic:   # Freqtrade-like: ratchet trailing with this bar's high before checking the low
                pos['maxp'] = max(pos['maxp'], H[i])
                dist = TRAIL if pr(pos['maxp'], op) > OFFSET else SL
                pos['stop'] = max(pos['stop'], pos['maxp']*(1-dist))
            st = pos['stop']; done = None
            if L[i] <= st:
                px = min(O[i], st) if i > pos['i_in'] or not realistic else st
                fx = fee
                if realistic:
                    if px == st: px = worst_fill(coin, TS[i], TS[i]+sec, st, 'long')
                    fx = stop_fee
                kind = 'stop_loss' if st <= pos['stop0']+1e-9 else 'trailing_stop'
                done = dict(pos, exit=px, t_out=TS[i]+sec, reason=kind, fx=fx)
            elif use_roi:
                k, r = roi_at((TS[i]-pos['t_in'])/60)
                rp = op*(1+fee)*(1+r)/(1-fee)
                if H[i] >= rp:
                    px = O[i] if (i > pos['i_in'] and (TS[i]-pos['t_in'])/60 == k and O[i] > rp) else min(max(rp, L[i]), H[i])
                    done = dict(pos, exit=px, t_out=TS[i]+sec, reason='roi', fx=fee)
            if done:
                trades.append(done); pos = None
                if EN[i] and gate[i] and i < len(d)-1: pend_in = True
                continue
            if realistic:   # ratchet after the bar: next bar's stop uses this bar's high
                pos['maxp'] = max(pos['maxp'], H[i])
                dist = TRAIL if pr(pos['maxp'], op) > OFFSET else SL
                pos['stop'] = max(pos['stop'], pos['maxp']*(1-dist))
            if EX[i]: pend_out = True
        elif EN[i] and gate[i] and i < len(d)-1:
            pend_in = True
    if pos: trades.append(dict(pos, exit=C[-1], t_out=TS[-1]+sec, reason='window_end', fx=fee))
    eq = start_eq; peak = eq; mdd = 0; gross = fees = 0; rows = []
    for t in trades:
        stake = eq*ratio; qty = stake*(1-fee)/t['entry']   # same accounting as turtle_sim
        g = qty*(t['exit']-t['entry']); f = stake*fee + qty*t['exit']*t['fx']; pnl = g - f
        eq += pnl; gross += g; fees += f; peak = max(peak, eq); mdd = max(mdd, (peak-eq)/peak)
        rows.append(dict(regime=t['reg'], entry_time=pd.to_datetime(t['t_in'],unit='s'), exit_time=pd.to_datetime(t['t_out'],unit='s'),
                         entry=t['entry'], exit=round(t['exit'],4), reason=t['reason'], net_pct=round(100*pnl/stake,2),
                         days=round((t['t_out']-t['t_in'])/86400,2)))
    tl = pd.DataFrame(rows); n = len(tl)
    w = int((tl.net_pct >= 0.1).sum()) if n else 0; be = int((tl.net_pct.abs() < 0.1).sum()) if n else 0
    s = dict(coin=coin, tf=tf, trades=n, wins=w, losses=n-w-be, breakeven=be, avg_days=round(tl.days.mean(),2) if n else 0, gross=round(gross,1),
             fees=round(fees,1), net_pct=round(100*(eq/start_eq-1),1), mdd_pct=round(100*mdd,1))
    s['ret_dd'] = round(s['net_pct']/s['mdd_pct'],2) if s['mdd_pct'] else None
    if n: s.update({'exit_'+k: int(v) for k, v in tl.reason.value_counts().items()})
    s['bh_pct'], s['bh_dd'] = buy_hold(O[first], C[first:])
    return s, tl

def buy_hold(o, closes, fee=0.004):
    eqc = 0.99*closes/o*(1-fee)**2 + 0.01; pk = np.maximum.accumulate(eqc)
    return round(100*(eqc[-1]-1),1), round(100*((pk-eqc)/pk).max(),1)

if __name__ == '__main__':
    import time; t0 = time.time()
    for tf in [1440, 240, 60]:
        s,_ = run('BTC', tf, '2021-01-01', '2025-01-01'); print(s, round(time.time()-t0,1))

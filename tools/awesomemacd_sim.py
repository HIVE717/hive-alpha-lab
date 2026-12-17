"""HIVE Alpha — FTX-AWESOMEMACD standalone simulator, SPOT LONG only (the source is long-only).
Source: freqtrade-strategies user_data/strategies/berlinguyinca/AwesomeMacd.py @0e5ccccd543c2b1311b6efe829f419237cb5a26f
  SHA-256 8872b23514791b1e81a67e9d486e4efdd20fc08732ee5c0bf87312a82ff8a4c7, author Gert Wohlgemuth (port of sthewissen/Mynt AwesomeMacd.cs), repo GPL-3.0.
Shipped rules (no hyperopt params in the file): AO = SMA5 - SMA34 of (h+l)/2 (qtpylib.awesome_oscillator); MACD(12,26,9) line = EMA12 - EMA26 (TA-Lib, SMA-seeded EMA).
  enter_long: macd > 0 & ao > 0 & ao.shift() < 0      exit_long: macd < 0 & ao < 0 & ao.shift() > 0
  minimal_roi {"0": 0.10}, stoploss -0.25, no trailing, timeframe 1h. (ADX is computed in the source but unused.)
Freqtrade backtest mechanics reproduced: signal on closed bar -> fill at next open; exit signal -> exit at next open; stoploss checked on low
  (fill at stop or gap open; 1-minute worst fill like turtle_sim, taker 0.80%); ROI checked on high, ROI price = open*(1+roi+fee)/(1-fee)
  (freqtrade close-rate-for-roi), gap open above it fills at open; on the entry candle ROI counts only if the candle closes above it;
  stop is checked before ROI in the same candle (pessimistic). One position, 99% of equity, compounding.
Deviations: indicators get an 800-bar warm-up (source has no startup_candle_count); data cut strictly < end. Development data only.
usage: from awesomemacd_sim import run; run('BTC', 60, '2021-01-01', '2025-01-01')"""
import numpy as np, pandas as pd
from turtle_sim import bars, worst_fill
from regime import labels

def ema_talib(x, p):
    out = np.full(len(x), np.nan); k = 2.0/(p+1)
    v = np.asarray(x, float); i0 = np.argmax(~np.isnan(v))
    if len(v) < i0+p: return out
    out[i0+p-1] = v[i0:i0+p].mean()
    for i in range(i0+p, len(v)): out[i] = v[i]*k + out[i-1]*(1-k)
    return out

def signals(coin, tf, start, end, pre=800):
    df = bars(coin, tf)
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    a = max(0, int(np.searchsorted(df.ts.values, s)) - pre); b = int(np.searchsorted(df.ts.values, e))
    d = df.iloc[a:b].reset_index(drop=True).copy()
    mid = (d.h + d.l)/2
    d['ao'] = mid.rolling(5).mean() - mid.rolling(34).mean()
    d['macd'] = ema_talib(d.c.values, 12) - ema_talib(d.c.values, 26)
    ao1 = d.ao.shift()
    d['enter'] = ((d.macd > 0) & (d.ao > 0) & (ao1 < 0)).values
    d['exit'] = ((d.macd < 0) & (d.ao < 0) & (ao1 > 0)).values
    sec = tf*60; lab = labels(coin)
    known_day = ((d.ts.values + sec)//86400 - 1)*86400      # last completed daily close at signal time
    d['regime'] = pd.Series(known_day).map(lab).fillna('chop').replace('warmup', 'chop').values
    first = max(int(np.searchsorted(d.ts.values, s)), 60)
    return d, first, sec

def run(coin, tf, start, end, fee=0.008, roi=0.10, sl=0.25, long_ok=None, start_eq=1000.0, ratio=0.99, roi_fee=None, stop_fee=0.008):
    """fee: market fills (entry, signal exit). roi_fee: ROI exit fee (default = fee). roi=None removes the take-profit (R3)."""
    roi_fee = fee if roi_fee is None else roi_fee
    d, first, sec = signals(coin, tf, start, end)
    O, H, L, C, TS = (d[x].values for x in ['o', 'h', 'l', 'c', 'ts'])
    EN, EX, RG = d.enter.values, d.exit.values, d.regime.values
    gate = np.ones(len(d), bool) if long_ok is None else np.isin(RG, list(long_ok))
    trades = []; pos = None; pend_in = pend_out = False; sig_reg = None
    for i in range(first, len(d)):
        if pend_out and pos:
            trades.append(dict(pos, exit=O[i], t_out=TS[i], reason='exit_signal', fx=fee)); pos = None
        pend_out = False
        new = False
        if pend_in:
            pos = dict(entry=O[i], t_in=TS[i], reg=sig_reg, maxh=O[i], minl=O[i],
                       stop=O[i]*(1-sl), roi_px=(O[i]*(1+roi+fee)/(1-roi_fee)) if roi is not None else None); pend_in = False; new = True
        if pos:
            pos['maxh'] = max(pos['maxh'], H[i]); pos['minl'] = min(pos['minl'], L[i])
            if L[i] <= pos['stop']:
                st = pos['stop']; px = min(O[i], st) if not new else st
                if px == st: px = worst_fill(coin, TS[i], TS[i]+sec, st, 'long')
                trades.append(dict(pos, exit=px, t_out=TS[i]+sec, reason='stop_loss', fx=stop_fee)); pos = None
            elif pos['roi_px'] is not None and H[i] >= pos['roi_px'] and (not new or C[i] >= pos['roi_px']):
                px = max(pos['roi_px'], O[i]) if not new else pos['roi_px']
                trades.append(dict(pos, exit=px, t_out=TS[i]+sec, reason='roi', fx=roi_fee)); pos = None
            elif EX[i]: pend_out = True
            if pos is None: pend_out = False
        if pos is None and not pend_in and EN[i] and gate[i] and i < len(d)-1:
            pend_in = True; sig_reg = RG[i]
    if pos: trades.append(dict(pos, exit=C[-1], t_out=TS[-1]+sec, reason='window_end', fx=fee))
    eq = start_eq; gross = fees = 0; rows = []
    for t in trades:
        stake = eq*ratio; qty = stake*(1-fee)/t['entry']
        g = qty*(t['exit']-t['entry']); f = stake*fee + qty*t['exit']*t['fx']; pnl = g - f
        eq += pnl; gross += g; fees += f
        rows.append(dict(regime=t['reg'], entry_time=pd.to_datetime(t['t_in'], unit='s'), exit_time=pd.to_datetime(t['t_out'], unit='s'),
                         entry=t['entry'], exit=round(t['exit'], 4), reason=t['reason'], net_pct=round(100*pnl/stake, 2),
                         pnl_usd=round(pnl, 2), gross_usd=round(g, 2), fee_usd=round(f, 2),
                         days=round((t['t_out']-t['t_in'])/86400, 2), mfe_pct=round(100*(t['maxh']/t['entry']-1), 2),
                         mae_pct=round(100*(t['minl']/t['entry']-1), 2)))
    tl = pd.DataFrame(rows); n = len(tl); w = int((tl.net_pct > 0).sum()) if n else 0
    yrs = (pd.Timestamp(end)-pd.Timestamp(start)).days/365.25
    s = dict(coin=coin, tf=tf, trades=n, tr_per_yr=round(n/yrs, 1), wins=w, losses=n-w, avg_days=round(tl.days.mean(), 2) if n else 0,
             gross=round(gross, 1), fees=round(fees, 1), fee_share=round(100*fees/abs(gross), 0) if gross else None, net_pct=round(100*(eq/start_eq-1), 1),
             n_roi=int((tl.reason == 'roi').sum()) if n else 0, n_sig=int((tl.reason == 'exit_signal').sum()) if n else 0,
             n_stop=int((tl.reason == 'stop_loss').sum()) if n else 0,
             exit_bars=int(d.exit.values[first:].sum()), entry_bars=int(d.enter.values[first:].sum()))
    return s, tl

MARKETS = {'BTC21': ('BTC', '2021-01-01', '2025-01-01'), 'ETH21': ('ETH', '2021-01-01', '2025-01-01'),
           'SOL21': ('SOL', '2021-06-17', '2025-01-01'), 'BTC14': ('BTC', '2014-01-01', '2021-01-01')}
TFS = {'1h': 60, '4h': 240, '1d': 1440}

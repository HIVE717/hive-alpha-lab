"""HIVE Alpha — standalone VolatilitySystem (card #3, FTX-VOLATILITYSYSTEM) simulator, SPOT LONG leg only. turtle_sim pattern.
Source: freqtrade-strategies user_data/strategies/futures/VolatilitySystem.py @0e5cccc (GPL-3.0; based on TradingView script 3hhs0XbR).
Rules: atr = 2 x ATR14 (TA-Lib Wilder) and close_change = close.diff() on the signal bars.
  native ('1h3h'): signal bars = 3h resample of 1h, merged onto the bucket's last 1h candle (technical 1.5 resampled_merge), forward-filled; then on the 1h frame
                   enter_long = close_change > atr.shift(1); exit_long = -close_change > atr.shift(1)  (exactly as the source).
  '4h' / '1d'    : same formula directly on 4h / daily bars.
Dropped vs source: shorts (short signal kept only as long exit), 2x leverage, pyramiding (50% + 50% add-on) -> one 99%-of-equity entry.
Fills at next bar open. Optional: long_ok regime gate (label of last completed daily close at signal time), atr_k initial stop
(entry - atr_k * SMA-ATR14 of the signal bar, Turtle definition) with realistic 1-minute worst fill + stop_fee.
usage: from volsys_sim import run; run('BTC','1h3h','2021-01-01','2025-01-01')"""
import numpy as np, pandas as pd
from turtle_sim import bars, worst_fill
from regime import labels
TFMIN = {'1h3h': 60, '4h': 240, '1d': 1440}

def wilder_atr(h, l, c, p=14):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.vstack([h-l, np.abs(h-pc), np.abs(l-pc)]), axis=0); tr[0] = np.nan
    out = np.full(len(c), np.nan)
    if len(c) > p:
        out[p] = np.nanmean(tr[1:p+1])
        for i in range(p+1, len(c)): out[i] = (out[i-1]*(p-1) + tr[i]) / p
    return out

def signals(coin, tfk, start, end, pre=800):
    tf = TFMIN[tfk]; df = bars(coin, tf)
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    a = max(0, int(np.searchsorted(df.ts.values, s)) - pre); b = int(np.searchsorted(df.ts.values, e))
    d = df.iloc[a:b].reset_index(drop=True).copy()
    if tfk == '1h3h':
        x = d.set_index(pd.DatetimeIndex(pd.to_datetime(d.ts.values, unit='s'), name='date'))
        r = x.resample('180min', label='right').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'v': 'sum'}).dropna()
        r['atr'] = 2.0*wilder_atr(r.h.values, r.l.values, r.c.values); r['cc'] = r.c.diff()
        r['ts'] = (r.index.values.astype('datetime64[s]').astype(np.int64)) - 3600   # technical>=1.5: merge on the bucket's LAST 1h candle (date_merge = start+3h-1h)
        d = d.merge(r[['ts', 'atr', 'cc']], on='ts', how='left')
        d[['atr', 'cc']] = d[['atr', 'cc']].ffill()
    else:
        d['atr'] = 2.0*wilder_atr(d.h.values, d.l.values, d.c.values); d['cc'] = d.c.diff()
    prev = d.atr.shift(1)
    d['enter'] = (d.cc > prev).values; d['exit'] = (-d.cc > prev).values
    pc = d.c.shift()
    d['atr_sma'] = np.maximum(d.h-d.l, np.maximum((d.h-pc).abs(), (d.l-pc).abs())).rolling(14).mean()
    sec = tf*60; lab = labels(coin)
    known_day = ((d.ts.values + sec)//86400 - 1)*86400
    d['regime'] = pd.Series(known_day).map(lab).fillna('warmup').values
    first = max(int(np.searchsorted(d.ts.values, s)), 30)
    return d, first, sec

def run(coin, tfk, start, end, fee=0.004, stop_fee=0.008, long_ok=None, atr_k=None, start_eq=1000.0, ratio=0.99, hold_in=None):
    """hold_in: regimes in which the exit signal is ignored (R5: ('bull',) = hold through shakeouts while the macro regime is bull)."""
    d, first, sec = signals(coin, tfk, start, end)
    O, H, L, C, TS = (d[x].values for x in ['o', 'h', 'l', 'c', 'ts'])
    EN, EX, RG, AS = d.enter.values, d.exit.values, d.regime.values, d.atr_sma.values
    gate = np.ones(len(d), bool) if long_ok is None else np.isin(np.where(RG == 'warmup', 'chop', RG), list(long_ok))
    trades = []; pos = None; pend_in = pend_out = False; sig_reg = None
    for i in range(first, len(d)):
        if pend_out and pos:
            trades.append(dict(pos, exit=O[i], t_out=TS[i], reason='exit_signal', fx=fee)); pos = None
        pend_out = False
        if pend_in:
            stop = O[i] - atr_k*AS[i-1] if atr_k else None
            pos = dict(entry=O[i], t_in=TS[i], i_in=i, stop=stop, reg=sig_reg, maxh=O[i], minl=O[i]); pend_in = False
        if pos:
            pos['maxh'] = max(pos['maxh'], H[i]); pos['minl'] = min(pos['minl'], L[i])
            if pos['stop'] is not None and L[i] <= pos['stop']:
                st = pos['stop']; px = min(O[i], st)
                if px == st: px = worst_fill(coin, TS[i], TS[i]+sec, st, 'long')
                trades.append(dict(pos, exit=px, t_out=TS[i]+sec, reason='stop_loss', fx=stop_fee)); pos = None
                if EN[i] and gate[i] and i < len(d)-1: pend_in = True; sig_reg = RG[i]
                continue
            if EX[i] and not (hold_in and RG[i] in hold_in): pend_out = True
        elif EN[i] and gate[i] and i < len(d)-1:
            pend_in = True; sig_reg = RG[i]
    if pos: trades.append(dict(pos, exit=C[-1], t_out=TS[-1]+sec, reason='window_end', fx=fee))
    eq = start_eq; peak = eq; mdd = 0; gross = fees = 0; rows = []
    for t in trades:
        stake = eq*ratio; qty = stake*(1-fee)/t['entry']
        g = qty*(t['exit']-t['entry']); f = stake*fee + qty*t['exit']*t['fx']; pnl = g - f
        eq += pnl; gross += g; fees += f; peak = max(peak, eq); mdd = max(mdd, (peak-eq)/peak)
        rows.append(dict(regime=t['reg'], entry_time=pd.to_datetime(t['t_in'], unit='s'), exit_time=pd.to_datetime(t['t_out'], unit='s'),
                         entry=t['entry'], exit=round(t['exit'], 4), reason=t['reason'], net_pct=round(100*pnl/stake, 2),
                         days=round((t['t_out']-t['t_in'])/86400, 2), mfe_pct=round(100*(t['maxh']/t['entry']-1), 2),
                         mae_pct=round(100*(t['minl']/t['entry']-1), 2)))
    tl = pd.DataFrame(rows); n = len(tl)
    w = int((tl.net_pct > 0).sum()) if n else 0
    s = dict(coin=coin, tf=tfk, trades=n, wins=w, losses=n-w, avg_days=round(tl.days.mean(), 2) if n else 0, gross=round(gross, 1),
             fees=round(fees, 1), net_pct=round(100*(eq/start_eq-1), 1), closed_dd=round(100*mdd, 1),
             stops=int((tl.reason == 'stop_loss').sum()) if n else 0)
    return s, tl

MARKETS = {'BTC21': ('BTC', '2021-01-01', '2025-01-01'), 'ETH21': ('ETH', '2021-01-01', '2025-01-01'),
           'SOL21': ('SOL', '2021-06-17', '2025-01-01'), 'BTC14': ('BTC', '2014-01-01', '2021-01-01')}
VERSIONS = {'R1': dict(), 'R3': dict(long_ok=('bull', 'chop')), 'R4': dict(atr_k=2.0), 'R5': dict(hold_in=('bull',)), 'R6': dict(hold_in=('bull',), long_ok=('bull', 'chop'))}   # R4 (2xATR stop) on 1d only (pre-stated, L-020)

def rounds(versions=VERSIONS, tfs=('1h3h', '4h', '1d'), out='../cards/volsys_rounds'):
    from regime_score import score
    rows, tls = [], []
    for v, kw in versions.items():
        for tf in tfs:
            if v == 'R4' and tf != '1d': continue
            for m, (c, a, b) in MARKETS.items():
                for fee in (0.004, 0.008):
                    s, tl = run(c, tf, a, b, fee=fee, stop_fee=max(0.008, fee), **kw)
                    s.update(round=v, market=m, fee=fee)
                    if len(tl):
                        sc = score(c, tl, a, b, fee)
                        s.update(mtm_dd=sc['total']['mtm_dd'], bh_pct=sc['total']['bh'], bh_dd=sc['total']['bh_dd'])
                        for g in ['bull', 'chop', 'bear'] + [str(y) for y in range(2014, 2025)]:
                            if g in sc: s[g] = sc[g]['strat']; s[g+'_bh'] = sc[g]['bh']; s[g+'_in'] = sc[g]['in_mkt']
                    s['ret_dd'] = round(s['net_pct']/s['mtm_dd'], 2) if s.get('mtm_dd') else None
                    rows.append(s)
                    if fee == 0.004: tls.append(tl.assign(round=v, market=m, tf=tf))
    T = pd.DataFrame(rows); T.to_csv(out+'_table.csv', index=False)
    pd.concat(tls).to_csv(out+'_trades.csv', index=False)
    return T

if __name__ == '__main__':
    import sys, time; t0 = time.time()
    if len(sys.argv) > 1 and sys.argv[1] == 'rounds':
        T = rounds(); pd.set_option('display.width', 250)
        print(T[['round','market','tf','fee','trades','wins','losses','avg_days','fees','net_pct','mtm_dd','ret_dd','bh_pct','bh_dd','stops',
                 'bull','bull_bh','chop','chop_bh','bear','bear_bh','2022','2022_bh','2024','2024_bh']].to_string()); print(round(time.time()-t0,1)); sys.exit()
    for tf in ['1d', '4h', '1h3h']:
        s, _ = run('BTC', tf, '2021-01-01', '2025-01-01'); print(s, round(time.time()-t0, 1))

"""HIVE Alpha — standalone Turtle/Donchian simulator (no Freqtrade needed).
Reproduces the Freqtrade R1/R5 rules + R6 realistic-stop accounting, and adds SHORT mirror and any timeframe.
Rules (long): signal on completed bar close > max(high, prior N_in bars) -> enter next bar open.
Exit: close < min(low, prior N_out bars) -> exit next bar open. Optional stop = entry - k*ATR14(signal bar), checked
intrabar; realistic mode fills at the low of the first 1-minute candle that crosses the stop (worst case) and charges
the stop fee (0.80%). Short is the exact mirror. One position, 99% of equity, $1,000 start, closed-trade drawdown.
Optional carry (short borrow/funding) as a fraction of notional per day held.
usage: python3 turtle_sim.py  (runs the self-check against R6)"""
import os, numpy as np, pandas as pd
D = os.path.join(os.path.dirname(__file__), '..', '..', 'kraken_ohlcvt')
SYM = {'BTC': 'XBTUSD', 'ETH': 'ETHUSD', 'SOL': 'SOLUSD'}
_bars, _min = {}, {}

def bars(coin, tf):
    k = (coin, tf)
    if k not in _bars:
        df = pd.read_csv(f'{D}/{SYM[coin]}_{tf}.csv', header=None, usecols=[0,1,2,3,4,5], names=['ts','o','h','l','c','v'])
        _bars[k] = df.sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
    return _bars[k]

def minutes(coin):
    if coin not in _min:
        df = pd.read_csv(f'{D}/{SYM[coin]}_1.csv', header=None, usecols=[0,2,3], names=['ts','h','l'],
                         dtype={'ts':np.int64,'h':np.float64,'l':np.float64})
        df = df.sort_values('ts')
        _min[coin] = (df.ts.values, df.h.values, df.l.values)
    return _min[coin]

def worst_fill(coin, t0, t1, stop, side):
    ts, h, l = minutes(coin)
    a, b = np.searchsorted(ts, t0), np.searchsorted(ts, t1)
    if side == 'long':
        hit = np.nonzero(l[a:b] <= stop)[0]
        return min(stop, l[a+hit[0]]) if len(hit) else stop
    hit = np.nonzero(h[a:b] >= stop)[0]
    return max(stop, h[a+hit[0]]) if len(hit) else stop

def run(coin, tf, start, end, side='long', n_in=20, n_out=10, atr_k=2.0, fee=0.004, stop_fee=0.008,
        realistic=True, carry_per_day=0.0, warmup=70, start_eq=1000.0, ratio=0.99, risk_pct=None):
    df = bars(coin, tf).copy()
    tr = np.maximum(df.h - df.l, np.maximum((df.h - df.c.shift()).abs(), (df.l - df.c.shift()).abs()))
    df['atr'] = tr.rolling(14).mean()
    df['hin'] = df.h.rolling(n_in).max().shift(1); df['lin'] = df.l.rolling(n_in).min().shift(1)
    df['hout'] = df.h.rolling(n_out).max().shift(1); df['lout'] = df.l.rolling(n_out).min().shift(1)
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    first = max(int(np.searchsorted(df.ts.values, s)), warmup)
    df = df.iloc[:int(np.searchsorted(df.ts.values, e))]
    sec = tf * 60
    O,H,L,C,V,TS,ATR = (df[x].values for x in ['o','h','l','c','v','ts','atr'])
    if side == 'long':
        ent = (C > df.hin.values) & (V > 0); ext = C < df.lout.values
    else:
        ent = (C < df.lin.values) & (V > 0); ext = C > df.hout.values
    eq = start_eq; peak = eq; mdd = 0; gross = fees = carry = 0; trades = []
    pos = None; pend_in = pend_out = False
    for i in range(first, len(df)):
        if pend_out and pos:
            trades.append(close(pos, O[i], TS[i], 'exit_signal', fee)); pos = None
        pend_out = False
        if pend_in:
            stop = None
            if atr_k:
                stop = O[i] - atr_k*ATR[i-1] if side == 'long' else O[i] + atr_k*ATR[i-1]
            pos = dict(entry=O[i], t_in=TS[i], stop=stop, sd=abs(O[i]-stop)/O[i] if stop is not None else None); pend_in = False
        if pos and pos['stop'] is not None:
            st = pos['stop']
            if (side == 'long' and L[i] <= st) or (side == 'short' and H[i] >= st):
                px = min(O[i], st) if side == 'long' else max(O[i], st)
                if realistic and px == st:
                    px = worst_fill(coin, TS[i], TS[i]+sec, st, side)
                trades.append(close(pos, px, TS[i]+sec, 'stop_loss', stop_fee if realistic else fee)); pos = None
                if ent[i] and i < len(df)-1: pend_in = True
                continue
        if pos and ext[i]:
            pend_out = True
        elif not pos and ent[i] and i < len(df)-1:
            pend_in = True
    if pos:
        trades.append(close(pos, C[len(df)-1], TS[len(df)-1]+sec, 'window_end', fee))
    rows = []
    for t in trades:
        r = min(ratio, risk_pct/t['sd']) if (risk_pct and t['sd']) else ratio
        stake = eq*r; qty = stake*(1-fee)/t['entry']
        g = qty*(t['exit']-t['entry']) if side == 'long' else qty*(t['entry']-t['exit'])
        days = (t['t_out']-t['t_in'])/86400
        cy = qty*t['entry']*carry_per_day*days if side == 'short' else 0
        f = stake*fee + qty*t['exit']*t['fx']
        pnl = g - f - cy; pct = 100*pnl/stake
        eq += pnl; gross += g; fees += f; carry += cy; peak = max(peak, eq); mdd = max(mdd, (peak-eq)/peak)
        rows.append(dict(entry_date=pd.to_datetime(t['t_in'],unit='s').date(), exit_date=pd.to_datetime(t['t_out'],unit='s').date(),
                         entry=t['entry'], exit=round(t['exit'],4), reason=t['reason'], size=round(r,3), net_pct=round(pct,2), days=round(days,1)))
    tl = pd.DataFrame(rows)
    w = int((tl.net_pct > 0).sum()) if len(tl) else 0
    summ = dict(coin=coin, tf=tf, side=side, trades=len(tl), wins=w, losses=len(tl)-w, gross=round(gross,1), fees=round(fees,1),
                carry=round(carry,1), net=round(eq-start_eq,1), net_pct=round(100*(eq/start_eq-1),1), mdd_pct=round(100*mdd,1),
                stops=int((tl.reason=='stop_loss').sum()) if len(tl) else 0, avg_days=round(tl.days.mean(),1) if len(tl) else 0)
    return summ, tl

def close(pos, px, t, reason, fx):
    return dict(sd=pos['sd'], entry=pos['entry'], t_in=pos['t_in'], exit=px, t_out=t, reason=reason, fx=fx)

MARKETS = {'BTC21': ('BTC','2021-01-01','2025-01-01'), 'ETH21': ('ETH','2021-01-01','2025-01-01'),
           'SOL21': ('SOL','2021-01-01','2025-01-01'), 'BTC14': ('BTC','2014-01-01','2021-01-01')}

if __name__ == '__main__':
    for m,(c,a,b) in MARKETS.items():
        r1,_ = run(c,1440,a,b,atr_k=0,realistic=False)
        r5,_ = run(c,1440,a,b,realistic=False)
        r6,_ = run(c,1440,a,b,realistic=True)
        print(m, 'R1', r1['trades'], r1['net_pct'], r1['mdd_pct'], '| R5', r5['trades'], r5['net_pct'], '| R6', r6['trades'], r6['net_pct'], r6['mdd_pct'])

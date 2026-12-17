"""HIVE Alpha — Turtle (R5 rules, R6 realistic stops) with a macro regime gate, and a long/short combined mode.
Same mechanics as turtle_sim.run (next-open fills, 2xATR stop checked intrabar, 1m worst-case stop fill at 0.80%,
one position, 99% equity, closed-trade DD). Regime = label of the SIGNAL day's close (regime.py), so no lookahead.
  long_ok / short_ok: sets of regimes in which a new long / short may be opened (exits are never gated).
  Warmup days (no SMA200 history yet) count as 'chop' (pre-stated: unknown regime is treated as neutral).
usage: python3 regime_sim.py  (self-check: ungated runs must equal turtle_sim)"""
import numpy as np, pandas as pd
from turtle_sim import bars, worst_fill, MARKETS, run as tsim
from regime import labels

ALL = {'bull','chop','bear'}

def run(coin, start, end, long_ok=ALL, short_ok=frozenset(), tf=1440, n_in=20, n_out=10, atr_k=2.0, fee=0.004,
        stop_fee=0.008, realistic=True, carry_per_day=0.0, warmup=70, start_eq=1000.0, ratio=0.99):
    df = bars(coin, tf).copy()
    tr = np.maximum(df.h - df.l, np.maximum((df.h - df.c.shift()).abs(), (df.l - df.c.shift()).abs()))
    df['atr'] = tr.rolling(14).mean()
    df['hin'] = df.h.rolling(n_in).max().shift(1); df['lin'] = df.l.rolling(n_in).min().shift(1)
    df['hout'] = df.h.rolling(n_out).max().shift(1); df['lout'] = df.l.rolling(n_out).min().shift(1)
    lab = labels(coin)
    day = (df.ts.values // 86400) * 86400
    reg = pd.Series(day).map(lab).fillna('chop').replace('warmup', 'chop').values
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    first = max(int(np.searchsorted(df.ts.values, s)), warmup)
    n = int(np.searchsorted(df.ts.values, e)); df = df.iloc[:n]; reg = reg[:n]
    sec = tf*60
    O,H,L,C,V,TS,ATR = (df[x].values for x in ['o','h','l','c','v','ts','atr'])
    lg = np.isin(reg, list(long_ok)); sg = np.isin(reg, list(short_ok))
    ent = {'long': (C > df.hin.values) & (V > 0) & lg, 'short': (C < df.lin.values) & (V > 0) & sg}
    ext = {'long': C < df.lout.values, 'short': C > df.hout.values}
    trades = []; pos = None; pend_in = None; pend_out = False
    def want(i):
        if ent['long'][i]: return 'long'
        if ent['short'][i]: return 'short'
        return None
    for i in range(first, len(df)):
        if pend_out and pos:
            trades.append(dict(pos, exit=O[i], t_out=TS[i], reason='exit_signal', fx=fee)); pos = None
        pend_out = False
        if pend_in:
            sd = pend_in; st = None
            if atr_k: st = O[i] - atr_k*ATR[i-1] if sd == 'long' else O[i] + atr_k*ATR[i-1]
            pos = dict(side=sd, entry=O[i], t_in=TS[i], stop=st, reg=reg[i-1]); pend_in = None
        if pos and pos['stop'] is not None:
            st, sd = pos['stop'], pos['side']
            if (sd == 'long' and L[i] <= st) or (sd == 'short' and H[i] >= st):
                px = min(O[i], st) if sd == 'long' else max(O[i], st)
                if realistic and px == st: px = worst_fill(coin, TS[i], TS[i]+sec, st, sd)
                trades.append(dict(pos, exit=px, t_out=TS[i]+sec, reason='stop_loss', fx=stop_fee if realistic else fee)); pos = None
                if want(i) and i < len(df)-1: pend_in = want(i)
                continue
        if pos and ext[pos['side']][i]:
            pend_out = True
        elif not pos and want(i) and i < len(df)-1:
            pend_in = want(i)
    if pos: trades.append(dict(pos, exit=C[-1], t_out=TS[-1]+sec, reason='window_end', fx=fee))
    return account(trades, fee, carry_per_day, start_eq, ratio, coin)

def account(trades, fee, carry_per_day, start_eq, ratio, coin):
    eq = start_eq; peak = eq; mdd = 0; gross = fees = carry = 0; rows = []
    for t in trades:
        stake = eq*ratio; qty = stake*(1-fee)/t['entry']; sd = t['side']
        g = qty*(t['exit']-t['entry']) if sd == 'long' else qty*(t['entry']-t['exit'])
        days = (t['t_out']-t['t_in'])/86400
        cy = qty*t['entry']*carry_per_day*days if sd == 'short' else 0
        f = stake*fee + qty*t['exit']*t['fx']; pnl = g - f - cy
        eq += pnl; gross += g; fees += f; carry += cy; peak = max(peak, eq); mdd = max(mdd, (peak-eq)/peak)
        rows.append(dict(side=sd, regime=t['reg'], entry_date=pd.to_datetime(t['t_in'],unit='s').date(),
                         exit_date=pd.to_datetime(t['t_out'],unit='s').date(), entry=t['entry'], exit=round(t['exit'],4),
                         reason=t['reason'], net_pct=round(100*pnl/stake,2), gross_usd=round(g,2), fee_usd=round(f,2), days=round(days,1)))
    tl = pd.DataFrame(rows)
    return summarize(tl, start_eq, ratio, gross, fees, carry, eq, mdd), tl

def summarize(tl, start_eq, ratio, gross, fees, carry, eq, mdd):
    n = len(tl); w = int((tl.net_pct > 0).sum()) if n else 0
    s = dict(trades=n, wins=w, losses=n-w, avg_days=round(tl.days.mean(),1) if n else 0, gross=round(gross,1), fees=round(fees,1),
             carry=round(carry,1), net_pct=round(100*(eq/start_eq-1),1), mdd_pct=round(100*mdd,1))
    s['ret_dd'] = round(s['net_pct']/s['mdd_pct'],2) if s['mdd_pct'] else None
    # excluding trades entered in 2022 (re-compounded, same sizing)
    if n:
        x = tl[pd.to_datetime(tl.entry_date).dt.year != 2022]
        m = np.prod(1 + ratio*x.net_pct.values/100); e = start_eq*np.cumprod(1 + ratio*x.net_pct.values/100)
        pk = np.maximum.accumulate(np.r_[start_eq, e]); dd = ((pk - np.r_[start_eq, e])/pk).max()
        s.update(trades_ex22=len(x), net_ex22=round(100*(m-1),1), mdd_ex22=round(100*dd,1))
    else: s.update(trades_ex22=0, net_ex22=0.0, mdd_ex22=0.0)
    s['low_n'] = n < 10
    return s

def buy_hold(coin, start, end, fee=0.004):
    df = bars(coin, 1440); s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    d = df[(df.ts >= s) & (df.ts < e)]
    if coin == 'SOL' and start <= '2021-06-17': d = d.iloc[70:]  # same warm-up as the strategy
    eqc = 0.99*d.c.values/d.o.values[0]*(1-fee)**2 + 0.01
    pk = np.maximum.accumulate(eqc); dd = ((pk-eqc)/pk).max()
    return dict(net_pct=round(100*(eqc[-1]-1),1), mdd_pct=round(100*dd,1))

if __name__ == '__main__':
    for m,(c,a,b) in MARKETS.items():
        r,_ = run(c,a,b); t,_ = tsim(c,1440,a,b)
        rs,_ = run(c,a,b,long_ok=set(),short_ok=ALL); ts_,_ = tsim(c,1440,a,b,side='short')
        print(m, 'long', r['net_pct'], t['net_pct'], r['trades'], t['trades'], '| short', rs['net_pct'], ts_['net_pct'], rs['trades'], ts_['trades'], '| B&H', buy_hold(c,a,b))

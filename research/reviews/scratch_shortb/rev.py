# Independent SHORT-B reviewer harness. Does NOT import short_b/turtle_sim/regime. All data truncated ts < 1735689600.
import numpy as np, pandas as pd, os, sys
K = os.path.expanduser('~/mnt/HIVE-Alpha-Data/kraken_ohlcvt'); CUT = 1735689600
SYM = {'BTC':'XBTUSD','ETH':'ETHUSD','SOL':'SOLUSD','XRP':'XRPUSD','ADA':'ADAUSD','DOGE':'XDGUSD','LINK':'LINKUSD','LTC':'LTCUSD','ATOM':'ATOMUSD','XMR':'XMRUSD','BCH':'BCHUSD','ALGO':'ALGOUSD','XLM':'XLMUSD'}
_D = {}
def daily(c):
    if c not in _D:
        d = pd.read_csv(f'{K}/{SYM[c]}_1440.csv', header=None, usecols=range(6), names=['ts','o','h','l','c','v'])
        d = d[d.ts < CUT].sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        s = d.c.rolling(200).mean(); p = s.shift(20)
        d['reg'] = np.where(p.isna(), 'chop', np.where((d.c > s) & (s > p), 'bull', np.where((d.c < s) & (s < p), 'bear', 'chop')))
        d['lo50'] = d.l.rolling(50).min().shift(1); d['sma50'] = d.c.rolling(50).mean()
        _D[c] = d
    return _D[c]
def worst_min(c, t0, level):
    # first 1-minute bar in [t0, t0+86400) whose high >= level; fill = max(level, that high)
    hit = None
    for ch in pd.read_csv(f'{K}/{SYM[c]}_1.csv', header=None, usecols=[0,2], names=['ts','h'], chunksize=2_000_000):
        ch = ch[(ch.ts >= t0) & (ch.ts < t0 + 86400) & (ch.ts < CUT)]
        if len(ch):
            x = ch[ch.h >= level].sort_values('ts')
            if len(x): hit = max(level, x.h.iloc[0]); break
    return level if hit is None else hit
def ts(x): return int(pd.Timestamp(x, tz='UTC').timestamp())
def sim(c, a, b, lev=1.0, fee=0.008, carry=0.0003, minute=True, cap=True):
    d = daily(c); w = d[(d.ts >= ts(a)) & (d.ts < ts(b))]
    eq = 1000.0; pos = None; want_in = want_out = False; curve = []; T = []
    rows = list(w.itertuples())
    def shut(r, px, t_end, why):
        nonlocal eq, pos
        days = (t_end - pos['t'])/86400; cy = pos['N']*carry*days
        pnl = pos['q']*(pos['px'] - px) - pos['N']*fee - pos['q']*px*fee - cy   # short: gain when price falls
        if cap and pnl < -pos['stake']: pnl = -pos['stake']; why += '+capped'
        T.append(dict(ent=pd.to_datetime(pos['t'],unit='s').date(), ex=pd.to_datetime(r.ts,unit='s').date(), e=pos['px'], x=px, why=why,
                      ret=pnl/pos['stake'], ef=1+pnl/eq, cy=cy, hi=pos['hi']/pos['px']-1)); eq += pnl; pos = None
    for k, r in enumerate(rows):
        if want_out and pos: shut(r, r.o, r.ts, 'cover')
        want_out = False
        if want_in:
            stake = 0.99*eq; N = lev*stake; pos = dict(px=r.o, t=r.ts, stake=stake, N=N, q=N/r.o, stop=r.o*(1+0.9/lev), hi=r.h); want_in = False
        if pos:
            pos['hi'] = max(pos['hi'], r.h)
            if r.h >= pos['stop']:                    # checked every day incl. entry day
                f = max(r.o, pos['stop'])
                if f == pos['stop'] and minute and c in ('BTC','ETH','SOL'): f = worst_min(c, r.ts, pos['stop'])
                shut(r, f, r.ts+86400, 'stop')
        if pos and r.c > r.sma50: want_out = True
        elif not pos and r.reg == 'bear' and r.c < r.lo50 and r.v > 0 and k < len(rows)-1: want_in = True
        m = eq if not pos else eq + pos['q']*(pos['px']-r.c) - pos['N']*fee - pos['N']*carry*(r.ts-pos['t'])/86400
        curve.append((r.ts, m))
    if pos: shut(rows[-1], rows[-1].c, rows[-1].ts+86400, 'end'); curve[-1] = (curve[-1][0], eq)
    E = pd.Series([v for _, v in curve], index=[t for t, _ in curve]); T = pd.DataFrame(T)
    e = np.r_[1000, E.values]; dd = (1 - e/np.maximum.accumulate(e)).max()
    exb = (np.prod(T.ef.drop(T.ret.idxmax())) - 1) if len(T) > 1 else 0.0
    return dict(net=100*(E.iloc[-1]/1000-1), dd=100*dd, n=len(T), w=int((T.ret>0).sum()) if len(T) else 0, exb=100*exb,
                cy=T.cy.sum() if len(T) else 0, maxadv=100*T.hi.max() if len(T) else 0), E, T

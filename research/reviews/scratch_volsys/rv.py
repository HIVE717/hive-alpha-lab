"""Reviewer scratch (independent re-implementation of VolSys R1 spot long leg). Dev data only (<2025-01-01)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '../../../tools')
from turtle_sim import bars
from volsys_sim import wilder_atr
MK = {'BTC21': ('BTC', '2021-01-01', '2025-01-01'), 'ETH21': ('ETH', '2021-01-01', '2025-01-01'),
      'SOL21': ('SOL', '2021-06-17', '2025-01-01'), 'BTC14': ('BTC', '2014-01-01', '2021-01-01')}
E = int(pd.Timestamp('2025-01-01', tz='UTC').timestamp())

def sig(coin, start, end, R=3, phase=0, p=14, k=2.0, lag=0, pre=2000):
    df = bars(coin, 60); s = int(pd.Timestamp(start, tz='UTC').timestamp()); e = int(pd.Timestamp(end, tz='UTC').timestamp())
    assert e <= E
    a = max(0, int(np.searchsorted(df.ts.values, s)) - pre); b = int(np.searchsorted(df.ts.values, e))
    d = df.iloc[a:b].reset_index(drop=True).copy()
    B = R*3600; d['bk'] = (d.ts - phase*3600)//B
    g = d.groupby('bk').agg(h=('h', 'max'), l=('l', 'min'), c=('c', 'last'), last_ts=('ts', 'max'))
    g = g.reindex(range(g.index.min(), g.index.max()+1)).dropna()   # pandas resample drops empty buckets too
    g['atr'] = k*wilder_atr(g.h.values, g.l.values, g.c.values, p); g['cc'] = g.c.diff()
    g['vis_ts'] = g.index*B + phase*3600 + B - 3600 + lag*3600   # 1h candle whose CLOSE = bucket end (+lag h)
    # timing assert: visible candle closes at/after the bucket's last included candle closes
    assert lag < 0 or (g.vis_ts + 3600 >= g.last_ts + 3600).all()
    d = d.merge(g[['vis_ts', 'atr', 'cc']].rename(columns={'vis_ts': 'ts'}), on='ts', how='left')
    d[['atr', 'cc']] = d[['atr', 'cc']].ffill()
    prev = d.atr.shift(1); d['en'] = d.cc > prev; d['ex'] = -d.cc > prev
    first = max(int(np.searchsorted(d.ts.values, s)), 30)
    return d, first

def sim(d, first, fee=0.008, ratio=0.99):
    O, H, L, C, TS, EN, EX = (d[x].values for x in ['o', 'h', 'l', 'c', 'ts', 'en', 'ex'])
    tr = []; pos = None; pi = po = False
    for i in range(first, len(d)):
        if po and pos: pos.update(x=O[i], xi=i); tr.append(pos); pos = None
        po = False
        if pi: pos = dict(e=O[i], ei=i); pi = False
        if pos:
            if EX[i]: po = True
        elif EN[i] and i < len(d)-1: pi = True
    if pos: pos.update(x=C[-1], xi=len(d)-1, end=True); tr.append(pos)
    # hourly MTM equity
    eq = np.ones(len(d)); cash = 1.0; t_iter = iter(tr); cur = next(t_iter, None); rets = []
    for t in tr:
        qty_stake = cash*ratio; q = qty_stake*(1-fee)/t['e']
        seg = slice(t['ei'], t['xi']+1)
        pnl = q*(t['x']) * (1-fee) - qty_stake
        # mark: cash outside + q*close (liquidation value before exit fee)
        path = cash - qty_stake + q*np.r_[C[t['ei']:t['xi']], t['x']]
        path_low = cash - qty_stake + q*np.r_[L[t['ei']:t['xi']], t['x']]
        t['path_min'] = path_low.min(); t['cash0'] = cash
        t['net'] = pnl/qty_stake; t['mae'] = L[t['ei']:t['xi']+1].min()/t['e']-1 if t['xi']>t['ei'] else 0
        eq[t['ei']:t['xi']+1] = path; cash += pnl; eq[t['xi']+1:] = cash
        t['t_in'] = pd.to_datetime(TS[t['ei']], unit='s'); t['t_out'] = pd.to_datetime(TS[t['xi']], unit='s')
    eq[:first] = 1.0
    # forward-fill cash between trades
    e2 = pd.Series(eq[first:]); mdd_close = (1 - e2/e2.cummax()).max()
    T = pd.DataFrame(tr)
    sim.eq = pd.Series(eq[first:], index=pd.to_datetime(TS[first:], unit='s'))
    return T, cash, mdd_close

def bh(coin, start, end):
    d = bars(coin, 60); s = int(pd.Timestamp(start, tz='UTC').timestamp()); e = int(pd.Timestamp(end, tz='UTC').timestamp())
    x = d[(d.ts >= s) & (d.ts < e)]; return x.c.iloc[-1]/x.o.iloc[0]-1

def net_ex(T, n, fee_ratio=0.99):
    nets = T.net.values; keep = np.argsort(nets)[:len(nets)-n] if n else np.arange(len(nets))
    return np.prod(1 + fee_ratio*nets[np.sort(keep)]) - 1

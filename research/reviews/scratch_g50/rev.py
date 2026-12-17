"""Reviewer scratch (G50). Read-only use of tools/. Data truncated < 2025-01-01. Does NOT import core_satellite (it writes cards)."""
import sys, os, numpy as np, pandas as pd
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'); sys.path.insert(0, T)
import turtle_sim, regime, exit_lab
CUT = int(pd.Timestamp('2025-01-01', tz='UTC').timestamp())
_ob = turtle_sim.bars
def bars(coin, tf):
    d = _ob(coin, tf); return d[d.ts < CUT].reset_index(drop=True)
turtle_sim.bars = bars; regime.bars = bars; exit_lab.bars = bars
_om = turtle_sim.minutes
def minutes(coin):
    ts, h, l = _om(coin); k = np.searchsorted(ts, CUT); return ts[:k], h[:k], l[:k]
turtle_sim.minutes = minutes
CFG = dict(sma=200, slope=20)
def table(coin):
    df = bars(coin, 1440)[['ts','c']].copy(); df['sma'] = df.c.rolling(CFG['sma']).mean(); prev = df.sma.shift(CFG['slope'])
    up, dn = df.sma > prev, df.sma < prev
    df['regime'] = np.where(prev.isna(), 'warmup', np.where((df.c > df.sma) & up, 'bull', np.where((df.c < df.sma) & dn, 'bear', 'chop')))
    return df
_c = {}
def labels(coin):
    k = (coin, CFG['sma'], CFG['slope'])
    if k not in _c: t = table(coin); _c[k] = pd.Series(t.regime.values, index=t.ts.values)
    return _c[k]
regime.labels = labels; exit_lab.labels = labels
FEE = 0.004
MARKETS = turtle_sim.MARKETS
def sleeves(coin, a, b, lag=1, gate_r13=True):
    kw = {} if gate_r13 else dict(long_ok=('bull','chop','bear'))
    exit_lab.run(coin, a, b, **kw); E = exit_lab.LAST_E; r13 = E.pct_change(); r13.iloc[0] = E.iloc[0]/1000 - 1
    d = bars(coin, 1440).set_index('ts').loc[E.index]
    pc = d.c.shift(); bh = d.c/pc - 1; bh.iloc[0] = d.c.iloc[0]/d.o.iloc[0] - 1
    lab = labels(coin); prev = pd.Series(E.index - 86400*lag, index=E.index).map(lab).fillna('chop').replace('warmup', 'chop')
    reg1 = pd.Series(E.index - 86400, index=E.index).map(lab).fillna('chop').replace('warmup', 'chop')
    hold = (prev != 'bear').astype(float); h0 = hold.shift().fillna(0.0)
    gate = h0*(d.o/pc - 1).fillna(0) + hold*(d.c/d.o - 1) - FEE*(hold - h0).abs()
    return pd.DataFrame({'r13': r13, 'bh': bh, 'gate': gate, 'cash': 0.0, 'regime': reg1, 'hold': hold}, index=E.index)
def portfolio(S, w, freq='Q', fee_mult=1.0):
    v = {k: w[k]*1000.0 for k in w}; out = []; q_prev = None; fees = 0.0
    for ts, row in S.iterrows():
        q = pd.to_datetime(ts, unit='s').to_period(freq) if freq else None
        if freq and q_prev is not None and q != q_prev:
            tot = sum(v.values()); tgt = {k: w[k]*tot for k in w}; turn = sum(abs(tgt[k]-v[k]) for k in w)/2
            f = FEE*fee_mult*turn; fees += f; v = {k: tgt[k]*(1 - f/tot) for k in w}
        q_prev = q; v = {k: v[k]*(1 + row[k]) for k in w}; out.append(sum(v.values()))
    P = pd.Series(out, index=S.index); P.attrs['fees'] = fees; return P
def stats(P, S):
    r = P.pct_change(); r.iloc[0] = P.iloc[0]/1000 - 1; yr = pd.to_datetime(P.index, unit='s').year
    o = dict(net=round(100*(P.iloc[-1]/1000-1)), dd=round(100*(1-P/P.cummax()).max(), 1))
    for g in ['bull','chop','bear']: o[g] = round(100*(np.prod(1 + r[S.regime.values == g]) - 1))
    for y in sorted(set(yr)): o[str(y)] = round(100*(np.prod(1 + r[yr == y]) - 1))
    return o

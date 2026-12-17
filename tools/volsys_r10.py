"""HIVE Alpha — FT-VOLSYS R10 (pre-registered in cards/FT-VOLSYS-rounds.md): phase ensemble = three 1/3-size copies of R1 whose 3h signal buckets start at
00:00 / 01:00 / 02:00 UTC; $1,000 split $333.33 each, no rebalancing; realistic 0.80%/side headline (0.40% shown). Dev data only (< 2025-01-01).
Signals = volsys_sim.signals with a bucket offset (copy 0 must equal volsys_sim exactly; checked). Hourly MTM = cash + qty*close (before exit fee).
usage: python3 volsys_r10.py"""
import sys, time, numpy as np, pandas as pd
from turtle_sim import bars
from regime import labels
from volsys_sim import wilder_atr, signals as r1_signals, run as r1_run, MARKETS
END_MAX = int(pd.Timestamp('2025-01-01', tz='UTC').timestamp())

def signals(coin, start, end, phase=0, pre=800):
    df = bars(coin, 60)
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp()); assert e <= END_MAX
    a = max(0, int(np.searchsorted(df.ts.values, s)) - pre); b = int(np.searchsorted(df.ts.values, e))
    d = df.iloc[a:b].reset_index(drop=True).copy()
    x = d.set_index(pd.DatetimeIndex(pd.to_datetime(d.ts.values, unit='s'), name='date'))
    r = x.resample('180min', label='right', origin='epoch', offset=f'{phase}h').agg({'o': 'first', 'h': 'max', 'l': 'min', 'c': 'last', 'v': 'sum'}).dropna()
    r['atr'] = 2.0*wilder_atr(r.h.values, r.l.values, r.c.values); r['cc'] = r.c.diff()
    r['ts'] = r.index.values.astype('datetime64[s]').astype(np.int64) - 3600      # visible on the bucket's LAST 1h candle (closes at bucket end)
    d = d.merge(r[['ts', 'atr', 'cc']], on='ts', how='left'); d[['atr', 'cc']] = d[['atr', 'cc']].ffill()
    prev = d.atr.shift(1); d['enter'] = (d.cc > prev).values; d['exit'] = (-d.cc > prev).values
    return d, max(int(np.searchsorted(d.ts.values, s)), 30)

def copy_sim(d, first, fee, eq0, ratio=0.99):
    O, C, TS, EN, EX = (d[k].values for k in ['o', 'c', 'ts', 'enter', 'exit'])
    n = len(d); val = np.full(n, np.nan); cash = eq0; pos = None; pin = pout = False; tr = []
    for i in range(first, n):
        if pout and pos:
            pnl = pos['q']*O[i]*(1-fee) - pos['stake']; cash += pnl
            tr.append(dict(t_in=TS[pos['i']], t_out=TS[i], entry=pos['e'], exit=O[i], ret=pnl/pos['stake'], pnl=pnl, end=False)); pos = None
        pout = False
        if pin:
            stake = cash*ratio; pos = dict(e=O[i], i=i, stake=stake, q=stake*(1-fee)/O[i]); pin = False
        if pos:
            if EX[i]: pout = True
        elif EN[i] and i < n-1: pin = True
        val[i] = cash if pos is None else cash - pos['stake'] + pos['q']*C[i]
    if pos:
        pnl = pos['q']*C[-1]*(1-fee) - pos['stake']; cash += pnl; val[-1] = cash
        tr.append(dict(t_in=TS[pos['i']], t_out=TS[-1]+3600, entry=pos['e'], exit=C[-1], ret=pnl/pos['stake'], pnl=pnl, end=True))
    return pd.DataFrame(tr), pd.Series(val[first:], index=pd.to_datetime(TS[first:], unit='s')), cash

def final_wo(rets, k, eq0, ratio=0.99):
    r = np.array(rets, float); r[k] = 0.0; return eq0*np.prod(1 + ratio*r)   # == compounding with that trade's result (incl. fees) set to 0

def ex_best(books):
    """books: list of (ret array, eq0, final). Returns (portfolio final without the largest-contributing trade, (copy, idx))."""
    tot = sum(b[2] for b in books); best = (tot, None)
    for c, (r, eq0, fin) in enumerate(books):
        for k in range(len(r)):
            v = tot - fin + final_wo(r, k, eq0)
            if v < best[0]: best = (v, (c, k))
    return best

def daily_score(coin, eq, start, end, eq0):
    """bull/sideways(chop)/bear and per-year compounded returns from the daily close of the hourly MTM curve; B&H on the same days (regime_score convention:
    regime = label of the PREVIOUS day's close)."""
    de = eq.groupby(eq.index.normalize()).last(); r = de/de.shift() - 1; r.iloc[0] = de.iloc[0]/eq0 - 1
    dd = bars(coin, 1440).copy(); dd['date'] = pd.to_datetime(dd.ts, unit='s').dt.normalize(); dd = dd[(dd.date >= start) & (dd.date < end)].set_index('date')
    bh = dd.c/dd.c.shift() - 1; bh.iloc[0] = dd.c.iloc[0]/dd.o.iloc[0] - 1
    lab = pd.Series(labels(coin)); lab.index = pd.to_datetime(lab.index, unit='s') if not isinstance(lab.index, pd.DatetimeIndex) else lab.index
    D = pd.DataFrame({'s': r, 'bh': bh}).dropna(); D['reg'] = pd.Series(lab.reindex(D.index - pd.Timedelta(days=1)).values, index=D.index).fillna('chop').replace('warmup', 'chop')
    c = lambda x: round(100*(np.prod(1+x)-1), 1); out = {}
    for g in ['bull', 'chop', 'bear']: x = D[D.reg == g]; out[g] = c(x.s); out[g+'_bh'] = c(x.bh)
    for y, x in D.groupby(D.index.year): out[str(y)] = c(x.s); out[str(y)+'_bh'] = c(x.bh)
    return out

def mdd(eq): return round(100*(1 - eq/eq.cummax()).max(), 1)

if __name__ == '__main__':
    t0 = time.time(); rows, trows = [], []
    for m, (coin, a, b) in MARKETS.items():
        sig = {}
        for ph in (0, 1, 2): sig[ph] = signals(coin, a, b, ph)
        d0, f0, _ = r1_signals(coin, '1h3h', a, b)                    # engine check: copy 0 == R1 signals
        assert f0 == sig[0][1] and (d0.enter.values == sig[0][0].enter.values).all() and (d0.exit.values == sig[0][0].exit.values).all(), m
        for fee in (0.008, 0.004):
            # R1 (00:00 only, full $1,000)
            T1, E1, F1 = copy_sim(*sig[0], fee, 1000.0)
            s_ref, _ = r1_run(coin, '1h3h', a, b, fee=fee); assert len(T1) == s_ref['trades'] and abs(100*(F1/1000-1) - s_ref['net_pct']) < 0.06, (m, fee)
            xb1, _ = ex_best([(T1.ret.values, 1000.0, F1)])
            # R10 ensemble
            books, eqs, Ts = [], [], []
            for ph in (0, 1, 2):
                T, E, F = copy_sim(*sig[ph], fee, 1000.0/3); books.append((T.ret.values, 1000.0/3, F)); eqs.append(E); Ts.append(T.assign(copy=ph))
                if fee == 0.008: trows.append(T.assign(market=m, copy=f'{ph:02d}:00', t_in=pd.to_datetime(T.t_in, unit='s'), t_out=pd.to_datetime(T.t_out, unit='s')))
            EP = eqs[0] + eqs[1] + eqs[2]; FP = sum(x[2] for x in books); xbp, who = ex_best(books)
            bt = Ts[who[0]].iloc[who[1]] if who else None
            for ver, eq, fin, xb, ntr in [('R1', E1, F1, xb1, len(T1)), ('R10', EP, FP, xbp, '/'.join(str(len(t)) for t in Ts))]:
                net = round(100*(fin/1000-1), 1); dd = mdd(eq)
                row = dict(market=m, fee=fee, ver=ver, trades=ntr, net=net, mtm_dd_1h=dd, ret_dd=round(net/dd, 2), ex_best=round(100*(xb/1000-1), 1))
                if ver == 'R10' and bt is not None: row['best_trade'] = f"copy {who[0]:02d}:00 {pd.to_datetime(bt.t_in, unit='s').date()} {100*bt.ret:+.1f}%"
                row.update(daily_score(coin, eq, a, b, 1000.0)); rows.append(row)
    R = pd.DataFrame(rows); R.to_csv('../cards/volsys_r10_table.csv', index=False); pd.concat(trows).to_csv('../cards/volsys_r10_trades.csv', index=False)
    pd.set_option('display.width', 300); pd.set_option('display.max_columns', 60)
    cols = ['market', 'fee', 'ver', 'trades', 'net', 'mtm_dd_1h', 'ret_dd', 'ex_best', 'best_trade', 'bull', 'bull_bh', 'chop', 'chop_bh', 'bear', 'bear_bh',
            '2018', '2018_bh', '2022', '2022_bh', '2023', '2023_bh', '2024', '2024_bh']
    print(R[[c for c in cols if c in R]].to_string())
    Rr = R[R.fee == 0.008].set_index(['market', 'ver'])
    p1 = sum(Rr.loc[(mk, 'R10'), 'net'] > Rr.loc[(mk, 'R1'), 'net'] for mk in MARKETS)
    p2 = sum(Rr.loc[(mk, 'R10'), 'ret_dd'] > Rr.loc[(mk, 'R1'), 'ret_dd'] for mk in MARKETS)
    p3 = sum(Rr.loc[(mk, 'R10'), 'ex_best'] > 0 for mk in MARKETS)
    print(f'PASS RULE (0.80%): net>R1 {p1}/4, ret/DD>R1 {p2}/4, ex-best>0 {p3}/4 ->', 'PASS' if min(p1, p2, p3) >= 3 else 'FAIL', round(time.time()-t0, 1), 's')

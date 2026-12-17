"""HIVE Alpha — market-type scoring (owner approved 2026-12-17): how a strategy does in BULL, CHOP (sideways) and BEAR days, and per year,
next to buy & hold on the same days. Daily mark-to-market: in a position the day's return is close-to-close (entry day: close/entry, exit day:
exit/prev close); fees charged on entry and exit days (0.80% on stop exits). Out of the market = 0. Regime = label of the PREVIOUS day's close
(what was known that morning). Returns are compounded within each bucket; also reports mark-to-market max drawdown for the whole run.
usage: from regime_score import score; score(coin, trades_df, start, end, fee)"""
import numpy as np, pandas as pd
from turtle_sim import bars
from regime import labels

def _col(t, *names):
    for n in names:
        if n in t: return t[n]
    raise KeyError(names)

def daily_returns(coin, trades, start, end, fee=0.004, stop_fee=0.008):
    d = bars(coin, 1440).copy(); d['date'] = pd.to_datetime(d.ts, unit='s').dt.normalize()
    d = d[(d.date >= start) & (d.date < end)].set_index('date')
    r = pd.Series(0.0, index=d.index); C = d.c; prevC = C.shift()
    ent = pd.to_datetime(_col(trades, 'entry_date', 'entry_time')).dt.normalize()
    ext = pd.to_datetime(_col(trades, 'exit_date', 'exit_time')).dt.normalize()
    side = trades['side'] if 'side' in trades else pd.Series('long', index=trades.index)
    for (_, t), e0, e1, sd in zip(trades.iterrows(), ent, ext, side):
        sg = 1 if sd == 'long' else -1
        fx = stop_fee if t.get('reason') == 'stop_loss' else fee
        days = d.index[(d.index >= e0) & (d.index <= e1)]
        for k, day in enumerate(days):
            if day == e0 and day == e1: px0, px1 = t.entry, t.exit
            elif day == e0: px0, px1 = t.entry, C[day]
            elif day == e1: px0, px1 = prevC[day], t.exit
            else: px0, px1 = prevC[day], C[day]
            if day == e1 and e1 > e0 and t.exit == prevC.get(day, np.nan): pass
            rr = sg * (px1 / px0 - 1)
            if day == e0: rr -= fee
            if day == e1: rr -= fx
            r[day] += rr
    bh = C / prevC - 1; bh.iloc[0] = C.iloc[0] / d.o.iloc[0] - 1
    lab = pd.Series(labels(coin)); lab.index = pd.to_datetime(lab.index, unit='s') if not isinstance(lab.index, pd.DatetimeIndex) else lab.index
    reg = lab.reindex(d.index - pd.Timedelta(days=1)).values
    return pd.DataFrame({'strat': r.values, 'bh': bh.values, 'regime': pd.Series(reg).fillna('chop').replace('warmup', 'chop').values,
                         'year': d.index.year}, index=d.index)

def _comp(x): return round(100 * (np.prod(1 + x) - 1), 1)

def score(coin, trades, start, end, fee=0.004):
    D = daily_returns(coin, trades, start, end, fee)
    out = {}
    for g in ['bull', 'chop', 'bear']:
        x = D[D.regime == g]; out[g] = dict(days=len(x), strat=_comp(x.strat), bh=_comp(x.bh), in_mkt=round(100*(x.strat != 0).mean()))
    for y, x in D.groupby('year'): out[str(y)] = dict(days=len(x), strat=_comp(x.strat), bh=_comp(x.bh), in_mkt=round(100*(x.strat != 0).mean()))
    eq = (1 + D.strat).cumprod(); out['total'] = dict(days=len(D), strat=_comp(D.strat), bh=_comp(D.bh), mtm_dd=round(100*(1 - eq/eq.cummax()).max(), 1),
                                                     bh_dd=round(100*(1 - (1+D.bh).cumprod()/(1+D.bh).cumprod().cummax()).max(), 1))
    return out

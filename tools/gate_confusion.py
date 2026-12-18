"""Bear gate confusion matrix + SMA-length sweep (research/walk_forward.md, Study B). Descriptive only; SMA200 stays the rule.
usage: python3 gate_confusion.py -> ../cards/gate_confusion_days.csv, gate_confusion_episodes.csv"""
import numpy as np, pandas as pd
from turtle_sim import bars
WIN = {'BTC': ('2014-01-01', '2025-01-01'), 'ETH': ('2017-01-01', '2025-01-01'), 'SOL': ('2021-06-17', '2025-01-01')}
H, BAD, GOOD = 30, -0.15, 0.15

def gate_out(df, n):
    sma = df.c.rolling(n).mean(); prev = sma.shift(20)
    bear = (df.c < sma) & (sma < prev)
    return bear.shift(1, fill_value=False).astype(bool)     # OUT on day t if day t-1 was labelled bear

def zigzag(c, r=0.30):
    """Alternating swing pivots: a pivot is confirmed once price reverses >= r (30%) from the running extreme. Returns legs (i0, i1, 'dd'|'up')."""
    piv = [0]; d = 0; ext = 0
    for i in range(1, len(c)):
        if d == 0:
            if c[i] >= c[0]*(1+r): d = 1; ext = i
            elif c[i] <= c[0]*(1-r): d = -1; ext = i
            continue
        if d == 1:
            if c[i] > c[ext]: ext = i
            elif c[i] <= c[ext]*(1-r): piv.append(ext); d = -1; ext = i
        else:
            if c[i] < c[ext]: ext = i
            elif c[i] >= c[ext]*(1+r): piv.append(ext); d = 1; ext = i
    piv.append(ext)
    return [(a, b, 'dd' if c[b] < c[a] else 'up') for a, b in zip(piv[:-1], piv[1:]) if a != b]

def episodes(c, thr, kind):
    return [(a, b) for a, b, k in zigzag(c) if k == kind and abs(c[b]/c[a] - 1) >= thr]

if __name__ == '__main__':
    days, eps = [], []
    for coin, (a, b) in WIN.items():
        df = bars(coin, 1440).copy(); df['date'] = pd.to_datetime(df.ts, unit='s')
        fwd = df.c.shift(-H)/df.c.shift(1) - 1           # forward 30d from close t-1 (what the gate decision on day t faces)
        for n in [50, 100, 150, 200, 250, 300]:
            out = gate_out(df, n)
            m = (df.date >= a) & (df.date < b) & fwd.notna()
            o, f = out[m], fwd[m]; bad, good = f <= BAD, f >= GOOD
            tp = int((o & bad).sum()); fp = int((o & ~bad).sum()); fn = int((~o & bad).sum())
            days.append(dict(coin=coin, sma=n, days=int(m.sum()), out_share=round(o.mean(), 3), base_bad=round(bad.mean(), 3), base_good=round(good.mean(), 3),
                             precision_bad=round(tp/(tp+fp), 3) if tp+fp else np.nan, recall_bad=round(tp/(tp+fn), 3) if tp+fn else np.nan,
                             lift=round((tp/(tp+fp))/bad.mean(), 2) if tp+fp and bad.mean() else np.nan,
                             false_alarm_good=round((o & good).sum()/good.sum(), 3) if good.sum() else np.nan,
                             out_good_share=round((o & good).sum()/o.sum(), 3) if o.sum() else np.nan))
            # episodes
            w = df[(df.date >= a) & (df.date < b)].reset_index(drop=True); ow = out[(df.date >= a) & (df.date < b)].values
            lr = np.log(w.c/w.c.shift()).fillna(0).values
            for kind, thr in [('dd', 0.30), ('up', 0.50)]:
                for i0, i1 in episodes(w.c.values, thr, kind):
                    seg = slice(i0+1, i1+1); tot = lr[seg].sum()
                    share = (lr[seg]*(ow[seg] if kind == 'dd' else ~ow[seg])).sum()/tot if tot else np.nan
                    eps.append(dict(coin=coin, sma=n, kind=kind, start=w.date[i0].date(), end=w.date[i1].date(), move_pct=round(100*(w.c[i1]/w.c[i0]-1)),
                                    days=i1-i0, share_avoided_or_captured=round(share, 2)))
    D = pd.DataFrame(days); E = pd.DataFrame(eps)
    D.to_csv('../cards/gate_confusion_days.csv', index=False); E.to_csv('../cards/gate_confusion_episodes.csv', index=False)
    S = E.groupby(['coin', 'sma', 'kind']).agg(n=('move_pct', 'size'), median_share=('share_avoided_or_captured', 'median'),
          logweighted=('share_avoided_or_captured', 'mean')).reset_index()
    S.to_csv('../cards/gate_confusion_episode_summary.csv', index=False)
    pd.set_option('display.width', 250); print(D.to_string()); print(S.to_string())
    print(E[E.sma == 200].to_string())

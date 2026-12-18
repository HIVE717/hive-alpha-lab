"""HIVE Alpha — macro regime map (bull / bear / chop) on daily closes. Rule pre-registered in research/regime_map.md.
bull = close > SMA200 and SMA200 > SMA200 20 days ago; bear = close < SMA200 and SMA200 < SMA200 20 days ago; else chop.
Label of day t uses data up to t's close only. usage: python3 regime.py  (writes research/regime_map.csv + summary)
Import: from regime import labels; labels('BTC') -> Series indexed by day-start unix ts (UTC)."""
import os, numpy as np, pandas as pd
from turtle_sim import bars
R = os.path.join(os.path.dirname(__file__), '..', 'research')

def table(coin):
    df = bars(coin, 1440)[['ts','c']].copy()
    df['sma200'] = df.c.rolling(200).mean()
    prev = df.sma200.shift(20)
    up, dn = df.sma200 > prev, df.sma200 < prev
    df['regime'] = np.where(prev.isna(), 'warmup', np.where((df.c > df.sma200) & up, 'bull',
                   np.where((df.c < df.sma200) & dn, 'bear', 'chop')))
    df['date'] = pd.to_datetime(df.ts, unit='s').dt.date
    df['coin'] = coin
    return df

_cache = {}
def labels(coin):
    if coin not in _cache:
        t = table(coin); _cache[coin] = pd.Series(t.regime.values, index=t.ts.values)
    return _cache[coin]

def periods(t, min_days=60):
    """Contiguous runs of bull/bear, merging chop gaps < 30 days, kept if >= min_days."""
    t = t[t.regime != 'warmup'].reset_index(drop=True)
    runs = []; cur = None
    for d, r in zip(t.date, t.regime):
        if cur and r == cur[0]: cur[2] = d; continue
        if cur: runs.append(cur)
        cur = [r, d, d]
    runs.append(cur)
    # merge same-label runs separated by short other runs (<30 days)
    out = []
    for r in runs:
        if r[0] == 'chop': out.append(r); continue
        if out:
            j = len(out)-1
            while j >= 0 and out[j][0] != r[0] and (r[1]-out[j][1]).days < 400: j -= 1
            if j >= 0 and out[j][0] == r[0] and all((x[2]-x[1]).days < 30 for x in out[j+1:]):
                out[j][2] = r[2]; del out[j+1:]; continue
        out.append(r)
    keep = [(r[0], r[1], r[2], (r[2]-r[1]).days+1) for r in out if r[0] != 'chop' and (r[2]-r[1]).days+1 >= min_days]
    return keep

if __name__ == '__main__':
    allt = pd.concat([table(c) for c in ['BTC','ETH','SOL']])
    gaps = {c: int((np.diff(bars(c,1440).ts.values) != 86400).sum()) for c in ['BTC','ETH','SOL']}
    allt[['coin','date','c','sma200','regime']].round(4).to_csv(f'{R}/regime_map.csv', index=False)
    allt['year'] = pd.to_datetime(allt.date).dt.year
    lab = allt[allt.regime != 'warmup']
    cnt = lab.groupby(['coin','year','regime']).size().unstack(fill_value=0).reindex(columns=['bull','chop','bear'], fill_value=0)
    cnt['days'] = cnt.sum(axis=1)
    for r in ['bull','chop','bear']: cnt[r+'%'] = (100*cnt[r]/cnt['days']).round(0).astype(int)
    print('daily gaps (non-24h steps):', gaps)
    print(cnt.to_string())
    for c in ['BTC','ETH','SOL']:
        print(c, 'first labelled day', lab[lab.coin==c].date.min())
        for p in periods(allt[allt.coin==c]): print('  ', p[0], p[1], '->', p[2], p[3], 'd')
    cnt.to_csv(f'{R}/regime_summary_by_year.csv')

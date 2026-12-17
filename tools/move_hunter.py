"""Move Hunter steps 1, 2, 4 (catalog, pre-move snapshot, base rates). Definitions: research/move_hunter.md (pre-registered)."""
import numpy as np, pandas as pd
from turtle_sim import bars
from regime import labels
SPAN = {'BTC': ('2014-01-01','2025-01-01'), 'ETH': ('2016-01-01','2025-01-01'), 'SOL': ('2021-06-17','2025-01-01')}
def frame(coin):
    d = bars(coin, 1440).copy(); d['date'] = pd.to_datetime(d.ts, unit='s')
    tr = np.maximum(d.h-d.l, np.maximum((d.h-d.c.shift()).abs(), (d.l-d.c.shift()).abs()))
    d['atrp'] = tr.rolling(14).mean()/d.c
    d['atr_pct'] = d.atrp.rolling(365, min_periods=200).rank(pct=True)
    d['r20'] = d.c/d.c.shift(20)-1; d['r5'] = d.c/d.c.shift(5)-1
    d['vol_x'] = d.v/d.v.rolling(20).mean().shift(1)
    d['sma200'] = d.c.rolling(200).mean(); d['dist200'] = d.c/d.sma200-1
    hi, lo = d.h.rolling(20).max(), d.l.rolling(20).min(); d['pos20'] = (d.c-lo)/(hi-lo)
    d['regime'] = pd.Series(d.ts.values).map(labels(coin)).replace('warmup','chop').values
    fh = pd.concat([d.h.shift(-k) for k in range(1,11)], axis=1); fl = pd.concat([d.l.shift(-k) for k in range(1,11)], axis=1)
    d['up10'] = fh.max(axis=1)/d.c-1; d['dn10'] = fl.min(axis=1)/d.c-1
    d['pump'] = d.up10 >= 0.15; d['dump'] = d.dn10 <= -0.15
    a, b = SPAN[coin]; d = d[(d.date >= a) & (d.date < b) & d.up10.notna() & d.atr_pct.notna()]
    d['P1_squeeze'] = d.atr_pct <= 0.2; d['P2_volume'] = d.vol_x >= 2; d['P3_capit'] = d.r20 <= -0.2
    d['P4_momentum'] = d.r20 >= 0.2; d['P5_top'] = d.pos20 >= 0.9; d['P6_bottom'] = d.pos20 <= 0.1
    return d.assign(coin=coin)
def events(d, col, sign):
    out = []; i = 0; idx = d.index.tolist()
    while i < len(idx):
        r = d.loc[idx[i]]
        if r[col]:
            k = int(np.argmax([(d.h if sign>0 else -d.l).get(idx[i]+j, np.nan) for j in range(1,11)]))+1 if False else None
            out.append(r); i += 10   # skip the move window (de-dup)
        else: i += 1
    return pd.DataFrame(out)
F = pd.concat([frame(c) for c in SPAN]); P = [c for c in F.columns if c.startswith('P')]
cat = pd.concat([events(F[F.coin==c].reset_index(drop=True), 'pump', 1).assign(kind='PUMP') for c in SPAN] +
                [events(F[F.coin==c].reset_index(drop=True), 'dump', -1).assign(kind='DUMP') for c in SPAN])
keep = ['coin','date','kind','c','up10','dn10','regime','r20','r5','atrp','atr_pct','vol_x','dist200','pos20']+P
cat[keep].round(4).to_csv('../research/moves_catalog.csv', index=False)
print('events by coin/kind/regime:'); print(cat.groupby(['coin','kind','regime']).size().unstack(fill_value=0).to_string())
rows = []
for c in SPAN:
    for g in ['all','bull','chop','bear']:
        x = F[F.coin==c] if g=='all' else F[(F.coin==c)&(F.regime==g)]
        for kind in ['pump','dump']:
            base = x[kind].mean()
            for p in P:
                y = x[x[p]]; rows.append(dict(coin=c, regime=g, kind=kind, precursor=p, days=len(y), base=round(base,3), hit=round(y[kind].mean(),3) if len(y) else np.nan,
                                              lift=round(y[kind].mean()/base,2) if len(y) and base else np.nan))
B = pd.DataFrame(rows); B.to_csv('../research/move_base_rates.csv', index=False)
pd.set_option('display.width',250)
A = B[B.regime=='all'].pivot_table(index=['kind','precursor'], columns='coin', values='lift'); A['coins_ge_1.5'] = (A>=1.5).sum(axis=1); print('\nLIFT (all regimes):'); print(A.to_string())
print('\nbase rates (all regimes):'); print(B[(B.regime=='all')&(B.precursor=='P1_squeeze')][['coin','kind','base']].to_string())

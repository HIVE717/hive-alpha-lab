"""Move Hunter — per-regime cut, event study, top-move coverage. Definitions: research/move_hunter.md (pre-registered) +
research/move_hunter_regime.md. Data: BTC 2014-24, ETH 2016-24, SOL 2021-06..2024 (dates < 2025-01-01). usage: cd tools; python3 move_hunter_regime.py"""
import numpy as np, pandas as pd
from turtle_sim import bars
from regime import labels
SPAN = {'BTC': ('2014-01-01','2025-01-01'), 'ETH': ('2016-01-01','2025-01-01'), 'SOL': ('2021-06-17','2025-01-01')}
P = ['P1_squeeze','P2_volume','P3_capit','P4_momentum','P5_top','P6_bottom']; REG = ['bull','chop','bear']; H = [1,3,5,10]
R = '../research'
def frame(coin):   # identical snapshot to tools/move_hunter.py frame(), plus forward close-to-close returns
    d = bars(coin, 1440).copy(); d['date'] = pd.to_datetime(d.ts, unit='s')
    tr = np.maximum(d.h-d.l, np.maximum((d.h-d.c.shift()).abs(), (d.l-d.c.shift()).abs()))
    d['atrp'] = tr.rolling(14).mean()/d.c
    d['atr_pct'] = d.atrp.rolling(365, min_periods=200).rank(pct=True)
    d['r20'] = d.c/d.c.shift(20)-1; d['r5'] = d.c/d.c.shift(5)-1
    d['vol_x'] = d.v/d.v.rolling(20).mean().shift(1)
    hi, lo = d.h.rolling(20).max(), d.l.rolling(20).min(); d['pos20'] = (d.c-lo)/(hi-lo)
    d['regime'] = pd.Series(d.ts.values).map(labels(coin)).replace('warmup','chop').values
    fh = pd.concat([d.h.shift(-k) for k in range(1,11)], axis=1); fl = pd.concat([d.l.shift(-k) for k in range(1,11)], axis=1)
    d['up10'] = fh.max(axis=1)/d.c-1; d['dn10'] = fl.min(axis=1)/d.c-1
    d['pump'] = d.up10 >= 0.15; d['dump'] = d.dn10 <= -0.15
    for k in H: d[f'f{k}'] = d.c.shift(-k)/d.c-1
    a, b = SPAN[coin]; d = d[(d.date >= a) & (d.date < b) & d.up10.notna() & d.atr_pct.notna()].copy()
    d['P1_squeeze'] = d.atr_pct <= 0.2; d['P2_volume'] = d.vol_x >= 2; d['P3_capit'] = d.r20 <= -0.2
    d['P4_momentum'] = d.r20 >= 0.2; d['P5_top'] = d.pos20 >= 0.9; d['P6_bottom'] = d.pos20 <= 0.1
    mid = d.date.min() + (d.date.max()-d.date.min())/2; d['half'] = np.where(d.date < mid, 'H1', 'H2')
    return d.assign(coin=coin).reset_index(drop=True)
F = {c: frame(c) for c in SPAN}

# ---------- Task 1: per-regime cells + pre-registered interest rule + shuffle null ----------
def lifts(prec, out):   # prec, out boolean arrays
    n = prec.sum(); base = out.mean()
    return n, (out[prec].mean()/base if n and base else np.nan)
rows = []
for g in REG:
    for kind in ['pump','dump']:
        for p in P:
            r = dict(regime=g, kind=kind, precursor=p)
            ok = 0
            for c in SPAN:
                x = F[c][F[c].regime==g]; n, l = lifts(x[p].values, x[kind].values)
                ep = int((x[p] & ~x[p].shift(1, fill_value=False)).sum())     # distinct episodes (runs)
                r[f'{c}_days'] = n; r[f'{c}_episodes'] = ep; r[f'{c}_lift'] = round(l, 2)
                ok += (n >= 30) and (l >= 1.5)
            r['coins_pass'] = ok; r['PASS'] = ok >= 2; rows.append(r)
T = pd.DataFrame(rows); T.to_csv(f'{R}/move_hunter_regime_cells.csv', index=False)
pd.set_option('display.width', 250); print(T.to_string())
print('PASSING CELLS:', int(T.PASS.sum()), 'of', len(T))
# null: circularly shift each precursor series within each coin x regime (keeps clustering, breaks timing link). 1000 draws.
rng = np.random.default_rng(7); NS = 1000; cnt = []
arr = {(c,g): (F[c][F[c].regime==g][P].values, F[c][F[c].regime==g][['pump','dump']].values) for c in SPAN for g in REG}
for s in range(NS):
    k = 0
    for g in REG:
        sh = {c: np.roll(arr[(c,g)][0], rng.integers(1, len(arr[(c,g)][0])), axis=0) for c in SPAN}
        for j, kind in enumerate(['pump','dump']):
            for i in range(len(P)):
                ok = 0
                for c in SPAN:
                    pr = sh[c][:, i].astype(bool); out = arr[(c,g)][1][:, j].astype(bool); n, l = lifts(pr, out)
                    ok += (n >= 30) and (l >= 1.5)
                k += ok >= 2
    cnt.append(k)
cnt = np.array(cnt)
print(f'NULL passing cells per run: mean {cnt.mean():.2f}, median {np.median(cnt):.0f}, 95th pct {np.percentile(cnt,95):.0f}, P(>= observed {int(T.PASS.sum())}) = {(cnt >= T.PASS.sum()).mean():.3f}')
pd.Series(cnt).value_counts().sort_index().rename('runs').to_csv(f'{R}/move_hunter_regime_null.csv')

# ---------- Task 2: event study (forward close-to-close returns), precursor days vs all days same regime, by half ----------
STUDY = [('bear','dump','P6_bottom','SURVIVOR'), ('bear','dump','P3_capit','near-miss (not passed)'),
         ('bull','pump','P4_momentum','near-miss (not passed)'), ('bear','pump','P3_capit','near-miss (BTC only)')]
er = []
for g, kind, p, tag in STUDY:
    for c in SPAN:
        for half in ['ALL','H1','H2']:
            x = F[c][F[c].regime==g]; x = x if half=='ALL' else x[x.half==half]; y = x[x[p]]
            r = dict(cell=f'{g}/{kind}/{p}', tag=tag, coin=c, half=half, n_days=len(y),
                     n_episodes=int((x[p] & ~x[p].shift(1, fill_value=False)).sum()), n_regime_days=len(x),
                     P_move=round(y[kind].mean(),3) if len(y) else np.nan, P_move_base=round(x[kind].mean(),3),
                     P_opposite=round(y['pump' if kind=='dump' else 'dump'].mean(),3) if len(y) else np.nan,
                     P_opposite_base=round(x['pump' if kind=='dump' else 'dump'].mean(),3))
            for k in H:
                r[f'mean{k}'] = round(100*y[f'f{k}'].mean(),2) if len(y) else np.nan; r[f'base_mean{k}'] = round(100*x[f'f{k}'].mean(),2)
                r[f'up{k}'] = round((y[f'f{k}']>0).mean(),2) if len(y) else np.nan; r[f'base_up{k}'] = round((x[f'f{k}']>0).mean(),2)
            er.append(r)
E = pd.DataFrame(er); E.to_csv(f'{R}/move_hunter_regime_event_study.csv', index=False)
print(E[['cell','coin','half','n_days','n_episodes','P_move','P_move_base','P_opposite','P_opposite_base','mean1','base_mean1','mean5','base_mean5','mean10','base_mean10','up5','base_up5','up10','base_up10']].to_string())

# ---------- Task 3: top-10 pumps & dumps per coin (de-duplicated events, same rule as moves_catalog) ----------
def events(d, col):
    out = []; i = 0
    while i < len(d):
        if d[col].iat[i]: out.append(i); i += 10
        else: i += 1
    return d.iloc[out]
tr = []
for c in SPAN:
    d = F[c]
    for kind, mag in [('pump','up10'), ('dump','dn10')]:
        ev = events(d, kind); ev = ev.reindex(ev[mag].abs().sort_values(ascending=False).index)[:10]
        for i, e in ev.iterrows():
            w = d.loc[max(0, i-5):i]           # day t and the 5 prior days, all known by t's close
            r = dict(coin=c, kind=kind.upper(), date=e.date.date(), move=round(e[mag],3), regime=e.regime,
                     survivor_on_t=bool(e.regime=='bear' and e.P6_bottom and kind=='dump'),
                     survivor_t_5=bool(kind=='dump' and ((w.regime=='bear') & w.P6_bottom).any()),
                     any_raw_precursor_t=','.join(p.split('_')[0] for p in P if e[p]) or '-',
                     right_regime_for_side=(e.regime=='bull') if kind=='pump' else (e.regime=='bear'))
            tr.append(r)
M = pd.DataFrame(tr); M.to_csv(f'{R}/move_hunter_regime_top_moves.csv', index=False); print(M.to_string())
print(M.groupby(['coin','kind'])[['survivor_on_t','survivor_t_5','right_regime_for_side']].sum().to_string())

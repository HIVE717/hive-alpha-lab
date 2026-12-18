"""HIVE Alpha — candle-anatomy ingredient library (build session 2026-12-18; research/signal_coach_batch_intake.md).
Every feature at bar t uses data up to and including bar t's close only (no lookahead). Pivots are flagged on the bar where they become
CONFIRMED (Gann 3-bar: one bar after the pivot; fractal 5-bar and OBV 5-bar: two bars after), never on the pivot bar itself.

usage:  import candles; f = candles.features(df)      # df columns: ts,o,h,l,c,v (any timeframe)
        python3 candles.py test                       # unit tests (synthetic bars + known BTC dates)
        python3 candles.py stats                      # descriptive pattern stats -> ../research/pattern_stats.csv/.md (dev data only)

Columns added
  body, rng, body_pct (body/range), upper_wick, lower_wick (fractions of range), close_loc (0 = low, 1 = high),
  rng_rel, vol_rel, body_rel  (vs the average of the PRIOR 20 bars), bull (close > open)
  hammer        lower wick >= 2x body, upper wick <= body, body > 0          (Homma)
  long_bull     bull bar with body >= 1.5x prior-20 average body             (Homma)
  long_bear     bear bar with body >= 1.5x prior-20 average body
  strong_bar    volume >= 2x avg, range >= 1.5x avg, close in top third      (VSA, Tom Williams)
  buying_climax new 20-bar high, volume >= 2x avg, close in lower half       (VSA)
  top_third / bottom_third  close location >= 2/3 / <= 1/3
  gann_sh / gann_sl         3-bar swing high/low confirmed at this bar; gann_sh_lvl / gann_sl_lvl = last confirmed level (carried forward)
  frac_up / frac_dn         5-bar fractal confirmed at this bar; frac_up_lvl / frac_dn_lvl carried forward
  obv, obv_ph / obv_pl      OBV and its 5-bar pivot high/low confirmed at this bar; obv_ph_lvl / obv_pl_lvl carried forward
  Derived events: gann_break (close crosses above last Gann swing high), frac_break (close crosses above last up-fractal),
  obv_break (OBV crosses above its last pivot high), hammer_at_low (hammer within 3 bars of a 20-bar low)."""
import os, sys, numpy as np, pandas as pd
EPS = 1e-12

def _pivot(x, left, right, kind):
    """Pivot at bar p if x[p] is strictly above (high) / below (low) the `left` bars before and `right` bars after.
    Returns (flag on confirmation bar p+right, level carried forward from confirmation bar)."""
    x = pd.Series(np.asarray(x, float)); n = len(x); flag = np.zeros(n, bool); lvl = np.full(n, np.nan)
    cmp = (lambda a, b: a > b) if kind == 'high' else (lambda a, b: a < b)
    xs = x.values
    for p in range(left, n - right):
        v = xs[p]
        if all(cmp(v, xs[p - k]) for k in range(1, left + 1)) and all(cmp(v, xs[p + k]) for k in range(1, right + 1)):
            flag[p + right] = True; lvl[p + right] = v
    return flag, pd.Series(lvl).ffill().values

def features(df):
    d = df[['ts', 'o', 'h', 'l', 'c', 'v']].copy().reset_index(drop=True)
    d['rng'] = d.h - d.l; d['body'] = (d.c - d.o).abs(); r = d.rng.where(d.rng > 0, np.nan)
    d['body_pct'] = d.body/r; d['upper_wick'] = (d.h - d[['o', 'c']].max(axis=1))/r; d['lower_wick'] = (d[['o', 'c']].min(axis=1) - d.l)/r
    d['close_loc'] = (d.c - d.l)/r; d['bull'] = d.c > d.o
    for k, src in [('rng_rel', 'rng'), ('vol_rel', 'v'), ('body_rel', 'body')]:
        d[k] = d[src]/(d[src].rolling(20).mean().shift(1) + EPS)
    uw, lw = d.h - d[['o', 'c']].max(axis=1), d[['o', 'c']].min(axis=1) - d.l
    d['hammer'] = (d.body > 0) & (lw >= 2*d.body) & (uw <= d.body)
    d['long_bull'] = d.bull & (d.body_rel >= 1.5); d['long_bear'] = (~d.bull) & (d.c < d.o) & (d.body_rel >= 1.5)
    d['strong_bar'] = (d.vol_rel >= 2) & (d.rng_rel >= 1.5) & (d.close_loc >= 2/3)
    d['buying_climax'] = (d.h > d.h.rolling(20).max().shift(1)) & (d.vol_rel >= 2) & (d.close_loc < 0.5)
    d['top_third'] = d.close_loc >= 2/3; d['bottom_third'] = d.close_loc <= 1/3
    d['gann_sh'], d['gann_sh_lvl'] = _pivot(d.h, 1, 1, 'high'); d['gann_sl'], d['gann_sl_lvl'] = _pivot(d.l, 1, 1, 'low')
    d['frac_up'], d['frac_up_lvl'] = _pivot(d.h, 2, 2, 'high'); d['frac_dn'], d['frac_dn_lvl'] = _pivot(d.l, 2, 2, 'low')
    d['obv'] = (np.sign(d.c.diff().fillna(0))*d.v).cumsum()
    d['obv_ph'], d['obv_ph_lvl'] = _pivot(d.obv, 2, 2, 'high'); d['obv_pl'], d['obv_pl_lvl'] = _pivot(d.obv, 2, 2, 'low')
    def cross_up(x, lvl): lv = pd.Series(lvl).shift(1); return ((x > lv) & (pd.Series(x).shift(1) <= lv)).values
    d['gann_break'] = cross_up(d.c.values, d.gann_sh_lvl.values); d['frac_break'] = cross_up(d.c.values, d.frac_up_lvl.values)
    d['obv_break'] = cross_up(d.obv.values, d.obv_ph_lvl.values)
    low20 = d.l <= d.l.rolling(20).min()
    d['hammer_at_low'] = d.hammer & (low20.rolling(3).max().fillna(0) > 0)
    return d

PATTERNS = ['hammer', 'hammer_at_low', 'long_bull', 'long_bear', 'strong_bar', 'buying_climax', 'top_third', 'bottom_third',
            'gann_break', 'frac_break', 'obv_break']
PLAIN = {'hammer': 'Hammer (long lower wick)', 'hammer_at_low': 'Hammer near a 20-day low', 'long_bull': 'Long green candle',
         'long_bear': 'Long red candle', 'strong_bar': 'Strong bar (big volume+range, close high)', 'buying_climax': 'Buying climax (new high, big volume, weak close)',
         'top_third': 'Close in top third', 'bottom_third': 'Close in bottom third', 'gann_break': 'Close above last 3-bar swing high',
         'frac_break': 'Close above last 5-bar fractal high', 'obv_break': 'OBV breaks its last pivot high'}

# ------------------------------------------------------------------ tests
def _bars(rows):
    return pd.DataFrame(rows, columns=['o', 'h', 'l', 'c', 'v']).assign(ts=lambda x: np.arange(len(x))*86400)[['ts', 'o', 'h', 'l', 'c', 'v']]

def test():
    ok = []
    def check(name, cond): ok.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name)
    # synthetic: 20 dull bars then a hammer, a strong bar and a climax
    base = [[100, 101, 99, 100.5, 10]]*20
    f = features(_bars(base + [[100, 100.6, 96, 100.5, 10]]))
    r = f.iloc[-1]; check('hammer flagged (lower wick 4.0 >= 2x body 0.5, upper 0.1 <= body)', r.hammer)
    check('close_loc of hammer = (100.5-96)/4.6', abs(r.close_loc - 4.5/4.6) < 1e-9)
    check('range rel = 4.6 / avg 2.0', abs(r.rng_rel - 2.3) < 1e-9)
    f = features(_bars(base + [[100, 104, 99.8, 103.8, 30]])); r = f.iloc[-1]
    check('strong bar (vol 3x, range 2.1x, close top third)', r.strong_bar and r.long_bull and not r.hammer)
    f = features(_bars(base + [[100, 106, 99, 100.2, 25]])); r = f.iloc[-1]
    check('buying climax (new 20-bar high, vol 2.5x, close in lower half)', r.buying_climax and not r.strong_bar)
    # pivots: highs 1,2,5,2,1 -> Gann pivot at bar 2 confirmed at bar 3; fractal confirmed at bar 4
    p = _bars([[1, 1, 0.5, 1, 1], [2, 2, 1.5, 2, 1], [5, 5, 4.5, 5, 1], [2, 2, 1.5, 2, 1], [1, 1, 0.5, 1, 1], [1, 1, 0.5, 1, 1]])
    f = features(p)
    check('Gann 3-bar swing high confirmed at bar 3 (not 2), level 5', f.gann_sh.tolist() == [False, False, False, True, False, False] and f.gann_sh_lvl.iloc[3] == 5)
    check('fractal 5-bar up confirmed at bar 4, level carried forward', f.frac_up.tolist()[4] and np.isnan(f.frac_up_lvl.iloc[3]) and f.frac_up_lvl.iloc[5] == 5)
    check('OBV = cumulative signed volume', f.obv.tolist() == [0, 1, 2, 1, 0, 0])
    # no lookahead: features of the first k bars do not change when later bars are appended
    import turtle_sim
    btc = turtle_sim.bars('BTC', 1440); a = features(btc.iloc[:2000]); b = features(btc.iloc[:2300])
    cols = [c for c in a.columns if c != 'ts']
    check('no lookahead: first 2000 BTC bars identical with 300 more bars appended',
          all(np.allclose(a[c].astype(float).values, b[c].iloc[:2000].astype(float).values, equal_nan=True) for c in cols))
    # known dates (values recomputed by hand from the raw Kraken row)
    F = features(btc); F['date'] = pd.to_datetime(F.ts, unit='s').dt.date.astype(str)
    x = F[F.date == '2020-03-12'].iloc[0]; raw = btc[pd.to_datetime(btc.ts, unit='s').dt.date.astype(str) == '2020-03-12'].iloc[0]
    check(f'2020-03-12 (COVID crash): close_loc {x.close_loc:.3f} = (c-l)/(h-l) by hand, long red candle, range {x.rng_rel:.1f}x avg',
          abs(x.close_loc - (raw.c - raw.l)/(raw.h - raw.l)) < 1e-12 and x.long_bear and x.rng_rel > 2 and x.vol_rel > 2)
    x = F[F.date == '2020-03-13'].iloc[0]
    check(f'2020-03-13 (rebound day): long lower wick {x.lower_wick:.2f} of range, close_loc {x.close_loc:.2f}', x.lower_wick > 0.4 and x.close_loc > 0.5)
    print(f'{sum(ok)}/{len(ok)} tests passed'); return all(ok)

# ------------------------------------------------------------------ pattern stats (descriptive)
def stats(n_null=1000, seed=11):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import devdata; coins = ['BTC', 'ETH', 'SOL'] + list(devdata.BREADTH); devdata.guard(coins)
    import turtle_sim
    rng = np.random.default_rng(seed); rows = []; per = []
    for c in coins:
        f = features(turtle_sim.bars(c, 1440)); f = f.iloc[25:].reset_index(drop=True)
        f = f[pd.to_datetime(f.ts, unit='s') >= '2017-01-01'].reset_index(drop=True)
        for h in (5, 20):   # close t -> close t+h (close-to-close: the raw XMR file has a bad 0.01 open on 2018-01-13)
            f[f'fwd{h}'] = 100*(f.c.shift(-h)/f.c - 1)
        per.append(f.assign(coin=c))
    A = pd.concat(per, ignore_index=True)
    for h in (5, 20):
        col = f'fwd{h}'; X = A.dropna(subset=[col])
        base = X.groupby('coin')[col].mean()
        for p in PATTERNS:
            ev = X[X[p]]; n = len(ev)
            if n == 0: continue
            exc = (ev[col] - ev.coin.map(base)).mean()                      # excess vs same coin's all-day mean
            # null: same number of random days per coin, 1000 draws
            cnt = ev.coin.value_counts(); nulls = np.zeros(n_null)
            groups = {c: (X[X.coin == c][col].values - base[c]) for c in cnt.index}
            for c, k in cnt.items():
                g = groups[c]; nulls += rng.choice(g, (n_null, k), replace=True).sum(axis=1)
            nulls /= n
            pct = round(100*np.mean(nulls < exc))
            pos_coins = int(sum((ev[ev.coin == c][col].mean() - base[c]) > 0 for c in cnt.index))
            rows.append(dict(pattern=p, plain=PLAIN[p], horizon_days=h, events=n, coins_with_events=len(cnt), coins_positive_excess=pos_coins,
                             mean_fwd=round(ev[col].mean(), 2), all_days_mean=round(X[col].mean(), 2), excess=round(exc, 2),
                             median_fwd=round(ev[col].median(), 2), all_days_median=round(X[col].median(), 2),
                             median_excess=round((ev[col] - ev.coin.map(X.groupby('coin')[col].median())).median(), 2),
                             hit_rate=round(100*(ev[col] > 0).mean()), all_days_hit=round(100*(X[col] > 0).mean()),
                             null_pct=pct, null_95=f'[{np.percentile(nulls, 2.5):.2f}, {np.percentile(nulls, 97.5):.2f}]'))
    T = pd.DataFrame(rows); R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'research')
    T.to_csv(f'{R}/pattern_stats.csv', index=False)
    ncells = len(T); out_band = int(((T.null_pct >= 97.5) | (T.null_pct <= 2.5)).sum())
    L = ['# Pattern stats (descriptive only — NOT a strategy claim)', '',
         'Built 2026-12-18 by tools/candles.py stats. Dev data only (2017-01-01 or listing .. 2024-12-31; devdata guard). Coins: BTC, ETH, SOL + 10 breadth coins.',
         'Event = pattern on day t (known at the close). Forward return = close t -> close 5 / 20 days later (close-to-close) (overlapping windows, correlated coins: counts overstate evidence, L-075).',
         'Excess = pattern-day mean minus the same coin\'s all-day mean. Null = 1,000 draws of the same number of random days per coin; null_pct = where the pattern sits in that null (50 = chance).',
         f'Chance baseline (L-041): {ncells} cells; at a 95% two-sided band about {0.05*ncells:.1f} would fall outside by luck. Observed outside: {out_band}.', '',
         'Means are dominated by tails (review 2026-12-18: 20-day mean +7.8% but median +0.1%), so the median columns are shown too; a lead must hold on medians.', '',
         '| Pattern | Days ahead | Events (coins +) | Mean fwd % | All days % | Excess pp | Median excess pp | Hit % vs all | Null pct |', '|---|---|---|---|---|---|---|---|---|']
    for r in T.itertuples():
        L.append(f'| {r.plain} | {r.horizon_days} | {r.events} ({r.coins_positive_excess}/{r.coins_with_events}) | {r.mean_fwd:+.2f} | {r.all_days_mean:+.2f} | {r.excess:+.2f} | {r.median_excess:+.2f} | {r.hit_rate} vs {r.all_days_hit} | {r.null_pct} |')
    L += ['', 'Reading guide: a pattern is only worth a pre-registered card if it sits outside the null band at BOTH horizons, on most coins (coins +), and the excess survives costs (0.80%/side ~ 1.6 pp per round trip).',
          'Overlapping 20-day windows and the common 2021/2024 rallies make the null band too narrow; treat any single cell as a lead, not evidence.']
    open(f'{R}/pattern_stats.md', 'w').write('\n'.join(L)); print('\n'.join(L)); return T

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'test'
    if cmd == 'test':
        import devdata; devdata.guard(['BTC']); sys.exit(0 if test() else 1)
    if cmd == 'stats': stats()

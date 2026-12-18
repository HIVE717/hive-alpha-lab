# Review: tools/standard_report.py + tools/candles.py (independent, 2026-12-18)

**Verdict: AGREE WITH CORRECTIONS.** Every number the author claims reproduced. No lookahead or accounting bug in the engine or its built-in specs, and none in candles.py. Two changes are needed before the report is used to judge new strategies: an automatic lookahead guard (F1) and a fix for the stop-distance bias in the random twins (F2). The rest are low-severity wording, robustness or disclosure items.

Method: I wrote my own scripts in a session scratch folder outside the project (`$HOME/review/a.py … k.py`) and ran them from alpha/tools. Data came only through devdata.guard (cut 2025-01-01). `report()` was always called with `write=False`. I did not run `standard_report_validate.py`, because it writes to cards/.

**Process note (my error):** two calibration CSVs were written by mistake into `alpha/tools/` (`cal_0.csv`, `cal_20.csv`, review scratch data only). Deleting is blocked in this session. Please delete both. Nothing else in tools/, cards/ or research/ was changed.

## Claims checked

| Claim | Result | Evidence |
|---|---|---|
| a) R13 via generic engine == exit_lab.run | **Confirmed** | BTC21/ETH21/SOL21/BTC14 × 0.80%/0.40%: daily equity max abs diff ≤ 5.5e-12 $; trades 17/14/15/26 identical; per-trade net_pct identical (≤0.01 rounding); MTM DD identical. |
| b) walk_forward G100 BTC gap bug | **Confirmed; small effect; no verdict changes** | BTC has 11 missing daily bars from 2013-10 to 2014-12. In the window, 8 days have wf label 'chop' (fallback) where the previous bar's label is 'bear': 2014-08-07, 08-27, 09-04, 09-06, 09-13, 09-28, 10-20, 12-26. Each is the day after a missing bar. Stored BTC 2014 fold at 0.80%: G100 −45.1% → −33.5% gap-fixed (engine −33.1%); G50 −22.6% → −15.4%. 0.40%: G100 −39.9 → −30.7, G50 −18.8 → −13.2. BTC 2014-24 total G100 +24,618% → +29,830%; G50 +18,003% → +19,673%; MTM DD unchanged (68.0 / 53.6). 2014 is not the worst BTC fold for G100 (−55.4) or G50 (−31.5), and the median is unchanged, so the walk_forward_summary verdict flags stay as stored. ETH has one gap (2018-01-12); the affected day maps chop vs bull, both 'hold', so no effect. SOL has none. EW baselines (2017+ and 2021+) are not affected. The bug makes stored BTC G100/G50 slightly worse than they should be. |
| c) EW-G50 rebuilt ≈ stored | **Confirmed** | Engine sleeves → wf.g50 → sc.ew: 5.42 vs 5.45 (3 coins 2021-24, 0.80%), 529.61 vs 531.69 (BTC+ETH 2017-24), 0.40%: 6.30/6.32, 651.63/653.01. The wf.sleeves route reproduces the stored values exactly. The engine is about 0.5% lower because fees compound per fill. The report's C2 uses the stored (slightly higher) baseline, which is conservative. |
| d) Placebos fail; twin percentiles look like chance | **Confirmed, with a caveat (F5)** | Re-ran report(write=False): COINFLIP 0/8, MONDAY 0/8; same-dir twin pct 58/46/90 and 51/50/18, identical to the stored cards. R13 and G100 also reproduced exactly (R13 fails C2/C5/C6; G100 fails C3/C5). |
| Dev screen C1–C8 vs docstring | **Coded as stated** | Read line by line: C1 strict > on ≥2/3; C2 EW3 ret/DD > EW-G50 same window/cost; C3 a_bear & b_median on all 3; C4 bear>B&H, chop≥0, capture≥1/3 on ≥2; C5 ≥6/10; C6 ex-best-trade>0 all & ex-best-year>0 ≥2; C7 same-dir pct ≥95 on ≥2; C8 min offset >0 on ≥2. See F4 for checks that can drop out silently. |
| Engine timing / fees / short math | **OK** | Signals come from bar-i close (rolling+shift), fills at the i+1 open, stop = O[i] − k·ATR[i−1]. Entry fee on stake, exit fee on proceeds, stop fee 0.80% always, B&H pays one fee in and one out. Short check: a synthetic 'short while bear, 3×ATR stop' on 3 coins (25 trades, 6 stops). Hand formula −q(x−e) − q·x·fee − carry − fee matches net_pct to ≤0.0005 pp. Final equity = 1000·Π(1+0.99·net) exactly (1077.64 / 652.85 / 760.04). |
| Regime split | **OK** | Uses regime_prev, the label of the previous bar, which equals wf's date−1 label except on the gap days above. |
| Clock offsets | **OK** | Offset 0 rebuilt from the 60-min file equals the 1440 file exactly (O/H/L/C max rel diff 0) for BTC/ETH/SOL from 2020-06. The incomplete last bar is dropped (offset-4 last bar 2024-12-30 04:00). The regime is recomputed on the rebuilt bars. 8–13 days per offset have fewer than 24 hourly rows, the same as the source data. |
| MAE | **OK** | Spot-checked 4 BTC R13 trades from the raw 1-min file: MAE −5.03/−7.63/−0.47/−2.19%. The stop trade is truncated at the first minute that crosses the stop (exit/stop 0.998). Report: median −2.8, worst −9.2, 1 trade >0.5 pp past the planned stop. |
| Twin construction / direction | **Mostly OK; see F2** | Same count, permuted holding times, sides and stop distances. Gaps are uniform order statistics with no overlap. Holding-time mapping is right: stop = j−i+1 bars checked, signal exit = O[j]. The real trades are repriced the same way. Percentile = share of twins below the strategy (higher = better), which is the right direction. |

## Findings

**F1 — medium (process gap, not a bug in the built-ins): the report cannot detect lookahead in a user's `signals()`.** A deliberate cheat, `long_entry = c.shift(-1) > c` (tomorrow's close), went through `report(write=False)` and got **"PASSES dev screen" 8/8**, with twin pct 100/100/100. The engine fills correctly at the next open, but `signals(d)` sees the whole frame. Fix: inside `report()`, recompute signals on `d.iloc[:k]` at ~20 random cut points and assert they equal `signals(d)[:k]`, the same idea as the candles.py test. The built-in specs (rolling+shift) are clean.

**F2 — medium: the random twins favour strategies that use stops (about +5 percentile points).** Twins get stop distances permuted from other trades, so a stop is no longer matched to the volatility at the twin's own entry. Calibration: random low-turnover strategies (p_in 3%/day, p_out 5%/day, 2×ATR stop, 200 seeds × 3 coins, 15–45 trades, N=200 twins). Same-dir pct: mean 53.3, median 56, 6.7% ≥95. The same experiment without stops gives mean 48.0, median 47, 3.8% ≥95, which is unbiased. C7's false-positive rate is still 0/200, so the screen is not broken, but the bias pushes borderline strategies towards 95. Fix: store the stop as an ATR multiple (sd/ATR at entry) and rebuild it from the twin's own ATR, or keep each trade's stop distance tied to its own holding time and volatility bucket.

**F3 — low (affects walk_forward.py, not the new tool): the gap bug is real.** Numbers are under (b). It is worth fixing in walk_forward.py by mapping the previous BAR, not date−1, and noting it in the stored BTC 2014 cells. It does not change any verdict or EW baseline.

**F4 — low: checks can disappear without being reported.** C5, C7 and C8 are only added when breadth is non-empty, `fast=False` and `spec.offsets=True`. A strategy run with `fast=True` or `offsets=False` can print "PASSES dev screen" on 5–7 checks. Make the verdict "INCOMPLETE" unless all 8 ran.

**F5 — low: the two placebos are weak.** Both fail mainly through cost: MONDAY makes 209 trades (−93% BTC) and COINFLIP 67–78 trades. They do not test whether the screen would let a low-turnover lucky strategy through. My low-turnover random strategy above gives a stronger result: C1 passes 0/200 seeds and C7 passes 0/200. Suggest adding a low-turnover random placebo (about 15 trades/coin, R13-like) to standard_report_validate.

**F6 — low: optimistic or conservative details, all small.**
(i) Breadth stops fill at the stop price. On the core coins this adds +5.1 / +21.7 / +4.5 pp net to R13 (BTC 254.8 vs 249.7, ETH 475.0 vs 453.3, SOL 138.2 vs 133.7), so C5 is slightly optimistic. It is disclosed.
(ii) Short MTM equity leaves out accrued carry, so short DD is slightly understated. Carry on stop exits runs to the end of the bar, which is conservative.
(iii) Folds compare the strategy at 0.80% with B&H at 0%, which is conservative and disclosed.
(iv) `pct_all` (random side) is not a valid null for a long-only strategy in a rising window. Random strategies score a median of 72 on it. It is not used in the screen, but readers may misread it.
(v) `best_year_share` prints nan or >100% (e.g. 330%) when total gain is ≤0 or other years are negative. Cosmetic.

## candles.py

**Tests:** 11/11 pass. They are meaningful (exact hand values for close_loc and rng_rel, pivot confirmation bar, OBV, real BTC dates). The built-in lookahead test only compares a prefix at one cut (2000 vs 2300 bars), so it would only catch a pivot leak near bar 2000. My stronger test compared the last row of `features(btc[:k])` with `features(btc)` at about 50 cut points (k = 300…, step 97), across all columns: **0 mismatches**. Pivots are flagged on bar p+right with strict comparisons, and levels carry forward. Breaks compare with the level as of t−1, so there is no lookahead.

**Formulas vs docstring:** hammer, long_bull/bear, strong_bar, buying_climax, thirds, prior-20 rel (shift 1) and hammer_at_low (20-bar low including today, within 3 bars) all match.

**Null:** correct as an iid null. It draws the same number of random days per coin from that coin's demeaned forward returns, averages over all events, and uses a two-sided band for the "outside" count. The caveats about overlap and correlation are stated.

**Spot check:** I recomputed 3 cells with my own loop implementation, without candles.features:

| Cell | events | excess | mean fwd | hit % | coins+ |
|---|---|---|---|---|---|
| hammer 5d | 1561 | −1.14 | 0.61 | 49 | 4 |
| long_bull 20d | 3766 | +5.69 | 13.38 | 55 | 13 |
| frac_break 20d | 1646 | +3.40 | 10.96 | 50 | 12 |

All three match pattern_stats.csv exactly. All-days means are 1.75 (5d) and 7.82 (20d).

**C1 — low (doc mismatch):** pattern_stats.md says "Forward return = next open → close 5/20 days later". The code is **close t → close t+h**, and the code comment explains why (a bad XMR open). Fix the md text. Close-to-close from the signal close cannot be traded exactly, but that matters little on 24/7 bars.

**C2 — low/medium (interpretation): the means are dominated by tails.** All-days 20d forward return: mean 7.82% but **median 0.11%**. Measured as median excess against each coin's median, frac_break 20d drops from +3.40 to +0.29 and gann_break from +2.35 to +0.38. long_bull (+2.65), strong_bar (+5.09) and buying_climax (+6.16) keep most of their excess. Log-return excess is about 35% smaller across the board. Excluding DOGE changes nothing. Suggest adding median-excess and log-return columns before any cell is promoted to a card. The "8 of 22 outside the band" headline overstates the evidence for the break patterns.

## Summary for the owner
- Use the report as is for R13/G100-style rules.
- Add the signal-prefix lookahead guard (F1) and ATR-relative twin stops (F2) before judging new strategies.
- Mark incomplete runs (F4) and add a low-turnover placebo (F5).
- Fix the gap mapping in walk_forward.py (no verdict changes).
- Correct the forward-return wording in pattern_stats.md and add median/log columns.

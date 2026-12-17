# Move Hunter — regime cut, event study, top-move coverage (2026-12-17)
Builds on research/move_hunter.md (pre-registered definitions, unchanged). Script: tools/move_hunter_regime.py (runs in ~2 s).
Data: BTC 2014-24, ETH 2016-24, SOL 2021-06→2024, daily UTC, dates < 2025-01-01. 2025/2026 untouched. Regime = tools/regime.py (SMA200 rule, known at t's close).
Outputs: move_hunter_regime_cells.csv, move_hunter_regime_null.csv, move_hunter_regime_event_study.csv, move_hunter_regime_top_moves.csv.

## Rules added here before looking at results (stated so they can fail)
- Interest rule (from move_hunter.md) applied per regime: a coin "passes" a cell if precursor days in that regime ≥ 30 AND lift ≥ 1.5x; a cell passes if ≥ 2 of 3 coins pass.
  Note: "≥30 events" is read as ≥30 precursor *days*; distinct episodes (runs of consecutive days) are also reported and are much fewer.
- Chance check: shuffle null = circularly shift each precursor series within each coin×regime (keeps clustering, breaks the link to the future), 1000 draws, count passing cells.
- Event study: forward close-to-close return at 1/3/5/10 days and share of up days, precursor days vs ALL days of the same regime and coin.
  Time split: each coin's history cut at the midpoint date (H1/H2). "Robust" = precursor beats regime base in the expected direction in both halves on ≥2 coins.
- Top moves: 10 largest de-duplicated pumps and dumps per coin (same event rule as moves_catalog). "Preceded" = survivor fired on day t, or on t-5..t.

## 1. Per-regime cut — result: 1 of 36 cells passes, which is what chance gives
| Passing cell | BTC lift (days/episodes) | ETH | SOL |
|---|---|---|---|
| BEAR / DUMP / P6 close in bottom 10% of 20-day range | 1.53 (110/61) | 1.97 (76/40) | 1.31 (67/26) |

- Shuffle null: passing cells per run = 0 in 69%, 1 in 25%, 2 in 4.5%, 3 in 0.9%; mean 0.37; **P(≥1 by chance) = 31%**. So 1 pass is *not* distinguishable from luck.
- Near misses (1 coin only or SOL < 30 days): bear/dump/P3 capitulation (1.81/1.46/1.43 — all three under or near 1.5), bull/pump/P4 momentum (1.54/1.38/1.16),
  bear/pump/P3 (BTC 2.03 only), bull/pump/P3 and bull/dump/P3 (BTC only, 45 days). No pump cell passes in any regime.
- Squeeze (P1) is an *anti*-precursor almost everywhere (lift 0.5-0.8): in daily data, big moves follow already-high volatility, not quiet.

## 2. Event study (survivor + 3 near misses, near misses shown for context only — they did NOT pass)
Forward 5-day mean return, precursor vs same-regime base (full table in the csv):
| Cell | BTC all (H1 / H2) | ETH all (H1 / H2) | SOL all (H1 / H2) | Verdict |
|---|---|---|---|---|
| bear/dump/P6 (survivor) | +1.15 vs -0.08 (+2.14 / -0.40) | -1.09 vs +0.52 (-0.52 / -1.88) | -2.13 vs -0.40 (H2 n=6) | **Not directional; BTC goes the wrong way for a short and flips sign between halves** |
| bear/dump/P3 capitulation | +1.26 vs -0.08 (both halves +) | -0.26 vs +0.52 (+0.12 / -0.85) | -0.42 vs -0.40 | No short edge; BTC bounces |
| bull/pump/P4 momentum (r20 ≥ +20%) | +3.01 vs +1.52 (+3.88 vs 2.09 / +2.00 vs 0.97) | +5.07 vs +2.17 (+7.09 vs 2.89 / +2.57 vs 1.53) | +4.65 vs +2.55 (H1 n=3) | **Robust: beats base in both halves on BTC and ETH, and SOL overall** |
- Key mechanism: the survivor raises BOTH tails. BTC bear+P6: P(dump) 0.245 vs 0.160 base, but P(pump) 0.218 vs 0.154. It is a *volatility* marker
  (bottom of the range in a bear = stretched, prone to squeezes), not a direction signal. Same for P4 in bull: P(dump) also rises (BTC 0.247 vs 0.169).
- Hit rates move little: bull/P4 up-share at 5d 0.59-0.62 vs base 0.53-0.56. The momentum edge is a fatter mean, not a much higher win rate — this is what trend systems (R13) already harvest.
- SOL time split is degenerate (2022 bear sits almost entirely in H1; H2 has 6 bear/P6 days) — SOL cannot confirm or refute halves.

## 3. Top 10 pumps / dumps per coin — honest coverage (60 moves: 30 pumps, 30 dumps)
- Survivor (bear+P6) preceded **4/30 top dumps on day t, 7/30 within t-5..t** (BTC 2014-09; ETH 2022-06; SOL 2022-05, 2022-04 …). **0/30 top pumps** (no pump precursor survived).
- Where the big moves start: top dumps — **16 bull, 4 chop, 10 bear**; top pumps — 20 bull, 3 chop, 7 bear. A bear-gated short (L-014) can reach at most 10/30 of the biggest dumps
  by construction; the largest ones (BTC 2017-12/2018-01, 2020-03, 2021-05; ETH 2021-02, 2020-03) start in bull/chop as blow-off reversals or shock crashes.
- No pre-registered precursor at all on day t: 13/60 (dumps 9, pumps 4) — e.g. BTC 2020-03-02 dump, BTC 2015-10 pump. Counting these plus the bull/chop dumps,
  **26/30 top dumps were not signalled by the surviving precursor on day t (23/30 even with the 5-day window)** — honest 'missed because not predictable with these features'; 30/30 top pumps likewise.
- Descriptive only (not a passed cell): bull+P4 was on day t for 17/30 top pumps (BTC 4, ETH 8, SOL 5); 4/7 bear-regime top pumps came on capitulation days (P3/P6) —
  i.e. the biggest short squeezes start exactly where the survivor says "dump".

## Bottom line
- Price/volume/volatility snapshots at daily resolution do not give a pre-registered, cross-coin, regime-specific precursor that beats chance. The one pass is consistent with luck and is non-directional.
- What is real and robust is old news: in a bull regime, strong 20-day momentum is followed by above-base returns (the trend effect R13 already trades).
- Most big dumps start in bull regime with no warning in these features → the defence is position risk (stops, regime gate, size), not prediction. Next data to try (not price-derived): funding/OI, F&G, macro calendar (TEAM.md list).

## Proposed records
### Proposed lessons (no IDs; lead assigns)
- ALL / MOVE-HUNTER: "Hit ±15% within 10 days" lifts mostly measure volatility. bear+bottom-of-range raised both P(dump) and P(pump) (BTC 0.245/0.218 vs 0.160/0.154). Always report the opposite-tail rate and forward close returns before calling a precursor directional. (process / test design)
- ALL / MOVE-HUNTER: Cutting 6 precursors × 2 sides × 3 regimes = 36 cells; a shuffle null gave ≥1 pass 31% of the time. Observed: 1. A per-regime table needs its own null count before any cell is quoted. (process / test design)
- SHORTS / MOVE-HUNTER: 20 of the 30 biggest dumps (BTC/ETH/SOL) began in bull or chop regime; bear-gated shorts structurally cannot catch them. Treat big-dump protection as a long-side risk problem (stops/gate/size), not a short-entry problem. (shorts)
- SHORTS / MOVE-HUNTER: 4 of 7 bear-regime top pumps began on capitulation days (r20 ≤ -20% or close in bottom 10% of 20-day range). Opening shorts on those days means selling into the highest squeeze risk. (shorts / risk)
- ALL / MOVE-HUNTER: A midpoint time split is meaningless when the regime of interest sits in one half (SOL bear: 61 vs 6 days). Check day counts per half before using it as a robustness test. (process / test design)

### Proposed strategy-card ideas (IDEAS ONLY — must be pre-registered and tested on development data before any result is quoted)
- **LONG-1 "Bull momentum hold" (evidence: §2 bull/P4 beats base in both halves BTC/ETH; but near-miss on lift rule and overlaps R13).**
  Entry at day-t close if regime(t)=bull AND close/close[t-20]-1 ≥ +0.20. Exit at close of t+10, or earlier at the first close with regime ≠ bull. No re-entry while in a position.
  Pre-stated test: must beat (a) bull-regime buy-and-hold over the same days and (b) add something on top of R13 (overlap of in-market days < 70%), after 0.26%/side costs, on ≥3 of 4 dev markets. Prior: low-to-moderate (it is the trend effect R13 already trades).
- **LONG-2: none proposed.** Bear capitulation bounce (bear/P3, BTC lift 2.03) fails on ETH (H2 -0.85% 5d) and SOL — would be BTC-only coin-picking.
- **SHORT-1 "Bear bottom-of-range continuation" (evidence: the only passing cell; §2 shows ETH/SOL negative 5d returns but BTC positive and sign-flipping → low prior, expected to FAIL).**
  Requires regime(t)=bear (L-014). Entry short at day-t close if pos20 ≤ 0.10 AND r20 > -0.20 (excludes capitulation days, per squeeze evidence). Exit at close of t+5, or stop at entry + 1.5×ATR14 (daily close basis). Pass rule must be able to fail (L-039): positive after costs on ≥3 of 4 dev markets incl. BTC 2018 and 2022, scored on ALL bear days vs the same rule with entry on random bear days.
- **SHORT-2 "No-short-into-capitulation" filter for the research short shadow (risk filter, not a new edge).** In bear regime, block any NEW short entry on a day with r20 ≤ -0.20 OR pos20 ≤ 0.10 (the days where 4/7 bear top pumps began).
  Pre-stated test: compare shadow-short rules with vs without the block on 2018 and 2022 (BTC/ETH/SOL where available); pass only if the filter cuts worst-trade loss AND does not lower total return on ≥2 of 3 coins; also report the same comparison with blocks on random matched days.

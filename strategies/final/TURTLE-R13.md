# Strategy Card · TURTLE-R13 (v1, 2026-12-17) — PAPER candidate, NOT proven
Status: frozen · independent review APPROVE WITH CONDITIONS (PAPER only) · PAPER/shadow started 2026-12-17 · LIVE: not eligible.

## Read this first (known weaknesses, from the independent review)
- **Breadth test 2026-12-17 (L-072): on 10 unseen coins R13 did NOT hold up** (median +3.5% vs B&H +50%; beats B&H on net 2/10; win rate 31%, stop-outs 57%).
  Only the bear gate generalised (2022 better than B&H 10/10). R13's edge is limited to BTC/ETH/SOL and may partly reflect that these were the winners. PAPER: BTC/ETH/SOL only.
- **All of its development advantage comes from one bear year (2022).** Without 2022 it trails the ungated version (R6) on BTC, ETH and SOL 2021-24.
- **BTC 2014-2020 counterexample:** the regime gate loses to R6 (+2,426% vs +3,299%) and in 27 of 27 parameter variants. Cost: late re-entry into new bull runs.
- **The 2026 holdout was a known-bear window:** it shows the gate keeps it in cash in a bear market, not that it makes money. 8 trades.
- **Weak market type: sideways/early recovery** (BTC sideways days +54% vs buy & hold +221%; SOL -25% vs +218%). 2025-style chop is untested for R13.
- Drawdown (mark-to-market, daily): BTC 2021-24 31.8% · ETH 32.1% · SOL 52.6% · BTC 2014-20 51.2% (buy & hold 77-96%).

## Rules (plain words)
Daily UTC candles, long only, spot. When today's close breaks above the highest high of the previous 20 days AND today's regime is not "bear",
buy at tomorrow's open. Sell at the next open after a close below the lowest low of the previous 10 days. Safety stop at entry - 2 x ATR(14) of the
signal day (sell immediately if hit). Regime: bull = close > 200-day average and that average rising vs 20 days ago; bear = mirror; else sideways.
Fees modelled 0.40% per side, 0.80% on stop exits with worst-case fill. Position 99% of the paper account.

## Evidence (development 2021-2024 unless noted; net after costs)
| Market | R13 net | MTM worst drop | Buy & hold | B&H worst drop | Bull / sideways / bear days (R13 vs B&H) |
|---|---|---|---|---|---|
| BTC 21-24 | +294% | 31.8% | +222% | 76.7% | +161/+78 · +54/+221 · 0/-44 |
| ETH 21-24 | +509% | 32.1% | +352% | 79.3% | +378/+477 · +29/+7 · 0/-27 |
| SOL 21-24 | +159% | 52.6% | +370% | 96.3% | +278/+341 · -25/+218 · -8/-67 |
| BTC 14-20 | +2,426% | 51.2% | +3,829% | 83.6% | (R6 without gate: +3,299%) |
| 2026 Jan-Sep holdout (known bear) | BTC +3.6 · ETH -12.4 · SOL +16.8 | 11.0 / 15.0 / 13.2 | -5.2 / -10.2 / -5.8 | 39 / 53 / 57 | 8 trades |
History: 14 rounds (cards/DSX-TURTLE-DONCHIAN-rounds.md). Reusable ingredients: 2xATR stop on daily breakouts; skip-bear gate; realistic stop accounting.

## Code, data, freeze
tools/regime_sim.py run(long_ok={'bull','chop'}), tools/regime.py, tools/turtle_sim.py; hashes in cards/turtle_R13_FREEZE_hashes.txt.
PAPER engine: tools/shadow_r13.py (replay of Jan-Sep 2026 reproduces the frozen results exactly; live data = archive on 423 overlapping days).

## PAPER pass criteria (pre-stated 2026-12-17, mechanics only — 30 days gives ~0-2 trades per coin)
1. Runs every day (missed days caught up); no unexplained gaps in r13_daily.csv.
2. Re-running the backtest engine on the same days gives the same regime labels, signals, entries and exits (100% agreement).
3. Paper fills within 0.5% of the next-open price; stop fills no better than the stop price; fees as modelled.
4. No performance claims from PAPER until ≥20 forward trades.

## Promotion rules
- LIVE: only after ≥20 forward trades OR a fresh unseen window (after 2026-09) that includes a non-bear stretch, a second independent review,
  and Ethan's written approval. Small size, hard limits, kill switch.
- Open owner decision: one recorded "semi-blind" 2025 run (the bull-labelled chop year that probes the weak spot).

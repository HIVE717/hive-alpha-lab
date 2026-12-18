# LONG-1 "bull capture" — rounds card
Opened 2026-12-18 04:07 PT (scheduled mission session). Pre-registration: research/long1_bull_capture.md (written before any result).
Tool: tools/long1.py (+ tools/devdata.py guard: every bar/minute file truncated at 2025-01-01). Charts: cards/long1_{BTC,ETH,SOL,EW}.png,
cards/mission_20261218_summary.png. Data: cards/long1_{table,folds,trades,ew,breadth,grid}.csv.
Independent review: research/reviews/REVIEW-LONG-1.md — AGREE WITH CORRECTIONS (all applied 2026-12-18 ~04:40 PT).
**Development data only. 2025 validation and the Jan-Sep 2026 holdout untouched.** Knobs: 3 (50-day high, SMA200, slope 20). Variants chosen: 1.
Sanity: with the guard on, EW-G50 3-coin 2021-24 = +212% / DD 38.9% / ret÷DD 5.45 and BTC+ETH 2017-24 = 531.69 — identical to BOOK-WALKFORWARD.

## Verdict: FAIL (2 of 3 pre-registered rules failed). Dropped. Not a PAPER candidate.
| Rule (0.80%/side) | Needed | Result | |
|---|---|---|---|
| 1. EW BTC+ETH+SOL 2021-08-26..2024 ret÷DD vs EW-G50 | > 5.45 | **4.05** (+129%, MTM DD 31.8%) | FAIL |
| (secondary) BTC+ETH 2017-24 ret÷DD vs EW-G50 | > 531.7 | 157.7 (+11,683%, DD 74.1%) | fail |
| 2. Worst full yearly fold better than B&H's worst, each coin | 3/3 | BTC -51.5 vs -73.6 · ETH -38.5 vs -82.5 · SOL -5.3 vs -94.1 | pass (3/3) |
| 3. Breadth: ret÷DD > B&H on unseen coins | ≥ 6/10 | **2/10** (ADA, ATOM); median net -10% vs B&H +50% | FAIL |
| Robustness grid (30/50/100 × SMA150/200/250) | ≥ 5/9 beat 5.45 | 1/9 (30/250: 6.58) | would be "fragile" anyway |
0.40% optimistic case: same verdict (3-coin ret÷DD 4.40 vs EW-G50 6.32; breadth 2/10).

## R1 baseline (the only round) — per coin, 0.80%/side
| | B&H | R13 (PAPER) | G100 | G50 | **LONG-1** |
|---|---|---|---|---|---|
| BTC 2014-24 net / MTM DD | +12,566% / 83.6% | +7,536% / 52.9% | +24,618% / 68.0% | +18,003% / 53.6% | **+8,458% / 75.0%** (11 trades, 5W/6L, 170 d avg) |
| ETH 2017-24 | +41,052% / 94.1% | +31,408% / 59.1% | +36,538% / 85.1% | +43,309% / 69.9% | **+23,195% / 81.7%** (8 trades, 5W/3L, 183 d) |
| SOL 2021-08-26..24 | +163% / 96.3% | +134% / 53.9% | +573% / 79.7% | +366% / 66.5% | **+210% / 54.2%** (4 trades, 1W/3L, 88 d) |
| Bull capture (median share of B&H up-years) BTC/ETH/SOL | 1 | 0.32 / 0.33 / 0.01 | 0.80 / 0.47 / 0.44 | 0.60 / 0.36 / 0.21 | **0.53 / 0.42 / 0.09** |
| Worst full year BTC/ETH/SOL | -74 / -83 / -94 | -9 / -18 / -19 | -55 / -39 / -47 | -32 / -20 / -24 | **-52 / -39 / -5** |
- Ex-best-trade (L-065/L-070): BTC +259% (best trade 2015-10→2018-02 +2,263%), ETH +524% (2017 +3,625%), **SOL -39%** (2023-24 +407%).
- Market-type split (regime_score.py, same days as B&H): bull BTC +7,877% vs +8,317%, ETH +19,605% vs +18,157%, SOL +217% vs +341%;
  sideways BTC +8% vs +339%, ETH +19% vs +164%, SOL -2% vs +218%; bear ≈0% (almost never in on bear days; BTC was held on 2 bear-labelled days).
- LONG-1 is in the market 29-50% of days and 100% of its in-market days are also G100 days. That is true by construction (it can only hold above SMA200), so it is a strict subset of the gated core: it enters later and exits earlier or at the same time.
- Breadth (10 unseen coins, 2021-24): LONG-1 net > B&H 2/10; MTM DD median 74% (B&H 91%) — the SMA200 exit gives back most of an alt rally.
- Grid: only 1 of 9 cells beat EW-G50 on ret÷DD; no cell beats it on BTC+ETH 2017-24.

**Round line R1:** Observed: a 50-day-high entry in bull regime with a close-below-SMA200 exit kept more of BTC/ETH up-years than R13 (0.53/0.42 vs 0.32/0.33)
but less than plain G100, with G100-sized drawdowns (BTC 2018 -52%, BTC 2021 -34%) and only 2/10 breadth wins -> Learned: waiting for a 50-day high
and exiting at SMA200 gives a version of the gated core that is worse on return and ret÷DD in every window tested (it has lower DD on SOL and the 3-coin EW): it enters later than G100 and exits earlier or at the same time, still gives back the
first legs off tops (L-087) and misses the starts of trends (SOL 2023 entered July; SOL bull capture 0.09) -> Changed: nothing (one pre-registered rule set)
-> Net 3-coin EW +129% vs EW-G50 +212% (Δ -83 pp; ret÷DD 4.05 vs 5.45) and vs EW-B&H +163% (Δ -34 pp; DD 31.8% vs 84.9%) -> **Drop.**

## Lessons (lessons.csv)
- L-091 A breakout-entry + SMA200-exit trend hold is a subset of the gated core by construction (enters later, exits earlier or same time): it was worse
  than G100/G50 on return and ret÷DD in every window tested. Hypothesis (untested): bull capture needs a different EXIT, not a stricter entry.
- L-092 The bull-capture gap on ETH/SOL is not closed by holding longer: LONG-1 lifted BTC/ETH capture (0.53/0.42 vs R13 0.32/0.33) but paid with
  -52%/-39% years; on SOL it was worse (0.09) because SOL's 2023 bull began from a bear label (L-013 lag).

## Caveats
- SOL and the 3-coin EW series start 2021-08-26 (70-day warm-up) and SOL regime labels exist only from 2022-01-22, so LONG-1 could not trade SOL in 2021.
  Reviewer re-check from 2022-01-22: EW-LONG-1 ret÷DD 4.92 vs EW-G50 7.41 — verdict unchanged. SOL bull capture is the median of only 2 years.
- Nits from review: fees charged on 99% of equity, returns on 100% (tiny); a volume>0 entry filter (not pre-registered) never triggered.
Same development years used to build the regime gate and the baseline (in-sample for the gate). SOL has only 3 full folds and 4 trades. No stops, so the
lite/1-minute stop question does not apply. EW-LONG-1 W/L in the 3-coin window: 7W/9L.

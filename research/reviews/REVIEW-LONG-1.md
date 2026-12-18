# REVIEW — card LONG-1 "bull capture" (independent reviewer, 2026-12-18)
Scope: research/long1_bull_capture.md (pre-reg), cards/LONG-1-rounds.md, tools/long1.py, cards/long1_*.csv.
Method: own harness in research/reviews/scratch_long1/ (indep.py, run1-4.py). It reads the raw Kraken daily CSVs itself and cuts them at ts < 1735689600.
It re-implements the regime, the LONG-1 rule, daily returns, folds, EW quarterly rebalance and ret/DD from scratch. long1.py is not imported.
The EW-G50 baseline (R13 leg) was taken from walk_forward.sleeves/g50 behind the devdata guard; R13 was not re-derived.

## Verdict: AGREE WITH CORRECTIONS. The FAIL stands (rules 1 and 3 fail clearly); some wording in the round line and lessons overclaims.

## Reproduction (0.80%/side; mine vs card)
- BTC 2014-24: +8,442% / DD 75.0% / 11 trades vs +8,458% / 75.0% / 11. ETH 2017-24: +23,165% / 81.7% / 8 vs +23,195% / 81.7% / 8.
  SOL: DD 54.2%, 4 trades (07-2023, 10-2023, 07-2024, 11-2024), +210% vs +210% / 54.2%. The small gaps come from finding 6 (exposure).
- Worst full yearly fold, LONG-1 vs B&H: BTC -51.5 vs -73.6, ETH -38.6 vs -82.5, SOL -5.3 vs -94.1. Same as the card. Rule 2 passes 3/3.
- EW BTC+ETH+SOL: 4.04 on the card's own day index (4.11 starting 2021-06-17) vs card 4.05. EW-G50 5.45. Rule 1 FAILS.
  BTC+ETH 2017-24: 157.4 vs 157.7 (EW-G50 531.7), so the secondary check fails too.
- Breadth: ret/DD beats B&H on 2/10 coins (ADA 6.49 vs 3.88, ATOM 0.70 vs -0.06), same at 0.40%. Rule 3 FAILS.
  Medians match the card: net -10% vs +50%, MTM DD 74% vs 91%.
- Bull capture 0.53 / 0.43 / 0.09 matches. Ex-best-trade, the 7W/9L of the 3-coin window and the 1/9 grid count (only 30/250 = 6.58) also match.
  No grid cell beats EW-G50 on BTC+ETH 2017-24 (best is 221 vs 531.7).
- Pass/fail was applied as pre-registered. The one rule set was run as written: knobs 50/200/20, no stop, 0.80% headline, ≥180-day folds.

## Lookahead / accounting / data: no defects found
- Signal uses close(t) against the high of t-50..t-1 (shift 1); the regime uses data up to close(t); the fill is at open(t+1) (hold[i+1]).
  Entry day = open->close, exit day = prev close->open, fee on every switch, an open position is closed with a fee at the window end.
- The regime equals regime.labels (long1.py asserts this; my independent SMA200/slope-20 version gives the same trades).
- devdata.guard truncates at 2025-01-01 and asserts it. My harness truncates on its own. No 2025+ row enters.

## Findings (most severe first)
1. Lesson L-091 and the round line say LONG-1 "exits at the same slow line" as G100. That is wrong.
   G100 (walk_forward.sleeves) exits only on a BEAR label: close < SMA200 AND SMA200 falling vs 20 days earlier.
   LONG-1 exits on ANY close < SMA200, so it exits earlier or on the same day, never later. It also gets whipsawed out in chop: BTC Aug 2021 had 3 trades in 11 days.
   Fix: "it enters later than G100 and exits earlier or at the same time (any close below SMA200, vs G100's bear label)".
2. "cannot beat G100/G50 on risk" (L-091) and "a strictly worse version of the gated core" (round line) overclaim.
   LONG-1 had LOWER drawdown in several places: SOL MTM DD 54.2% vs G100 79.7% / G50 66.5%; SOL worst year -5 vs -47 / -24; 3-coin EW DD 31.8% vs G100 53.3% / G50 38.9%.
   ETH 2024 was also better (+19 vs G100 +10). What the data supports: worse on net return and on ret/DD on every coin and portfolio tested.
   One rule set cannot show "cannot". Fix: "a worse version on return and ret÷DD in every window tested", and drop "cannot".
3. The "strict subset" (100% of in-market days are G100 days) is TRUE, but it holds by construction, not as an empirical finding.
   LONG-1 holds day t+1 only if close(t) ≥ SMA200(t), and that already rules out the bear label that is G100's only exit.
   The card and L-091 should say "by construction" rather than present the 100% as a measured result.
4. The window labels "SOL 2021-06-17..2024" and "EW BTC+ETH+SOL 2021-06-17..2024" are inaccurate.
   The per-coin and EW series are reindexed to walk_forward's index, and for SOL that index starts 2021-08-26 (exit_lab warm-up).
   So the SOL B&H +163% and the EW numbers run from 2021-08-26 (SOL B&H from 06-17 is about +360%). The comparison stays like-for-like (EW-G50 5.45 uses the same index).
   Fix: label the window 2021-08-26..2024, or add a footnote.
5. Missing caveat: SOL's SMA200 regime is 'warmup' until 2022-01-22, so LONG-1 cannot trade SOL in 2021. G100/G50 treat warmup as chop and hold SOL through the 2021 run.
   This handicaps LONG-1 in rule 1's window. It does not change the verdict: from 2022-01-22, EW-LONG-1 is 4.92 vs EW-G50 7.41, and rule 3 fails on its own anyway. Add one caveat line.
6. Nit (code): daily returns use 100% exposure but fees are charged on 99% (R=0.99 only multiplies the fee).
   So the card's "99% of equity" is only partly applied. The effect is about 0.1 on ret/DD. G100 charges fee on 100%, so this slightly favours LONG-1. It does not change the verdict.
7. Nit (code): the entry also requires volume > 0, which was not pre-registered. It never binds (0 zero-volume days on all 13 coins before 2025).
8. Nit: "bear ≈0% (by construction — it is never in on bear days)". Because of the 1-day signal lag, BTC was held on 2 bear-labelled days. Say "almost never".
9. L-092 "SOL's 2023 bull began from a bear label" is supported: SOL was labelled bear from Dec 2022, chop from 2023-04-11 and bull only from 2023-07-07, and LONG-1 entered 2023-07-14.
   SOL bull capture 0.09 is the median of only 2 up-folds (2023, 2024). Mention that next to it.
   "bull capture needs a different EXIT, not a stricter entry" is a hypothesis, not a result. The card shows both the later entry and the quicker exit cost capture. Label it as a hypothesis.

## Not checked
- R13 and G50 sleeve internals (exit_lab), which I used as given. regime_score.py market-type split numbers. Charts/PNGs. G50 at 0.40% (6.32).

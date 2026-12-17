# Independent review — Turtle R13 (gate: freeze → Final Card → PAPER)
Reviewer: fresh agent, no prior context. 2026-12-17. No project files modified.

## Verdict: APPROVE WITH CONDITIONS (for PAPER only)
The code is clean and has no lookahead. The numbers reproduce exactly. PAPER is fake money, so the downside is small. But the records overstate the evidence. The holdout was not a real test of edge. Drawdown is understated by 10-15 points. R13's advantage depends on one bear year (2022) and fails on the one long comparison period (BTC 2014-20). Treat PAPER as a plumbing test, not a confirmation.

## What I ran
- Checked the hashes of regime_sim.py, regime.py, turtle_sim.py and the three `*_1440.csv` files against `cards/turtle_R13_FREEZE_hashes.txt`. All match. The data was staged read-only from the laptop.
- Reproduced R6 and R13 on development (BTC21 +217.2/+294.2, ETH21 +403.1/+508.9, SOL21 +149.3/+159.2, BTC14 +3,298.8/+2,426.3) and the 2026 holdout (+3.6 / −12.4 / +16.8). All exact.
- Recomputed drawdown mark-to-market on daily closes.
- Re-ran with the regime label lagged one extra day.
- Ran a perturbation grid on development only: SMA {150, 200, 250} × slope {10, 20, 40} × entry {15, 20, 25}, R13 vs R6 at the same entry length (108 runs). Nothing new was run on 2025.

## Findings (most severe first)

**1. The holdout was not blind to the regime and cannot show edge (High).** `research/regime_map.csv` (committed with the holdout) holds every 2026 close and label. `regime_map.md:38` shows 2026 as 84% bear. The option memo (`rounds.md:254`, `STATUS.md:102`) picked 2026 because it was "mostly bear-labelled". In a bear year, a skip-bear gate mostly sits in cash, so beating R6 there was close to certain by construction. The same memo set aside 2025, where BTC was 73% bull-labelled (`regime_map.md:37`) and R5 lost 14%. The gate would barely have changed those BTC trades. So the one window that probes R13's weak spot (choppy markets labelled bull) was avoided. The result itself: 8 trades, and 6 of them are one correlated move (all 3 coins entered 2026-08-20, then re-entered 09-19/22). Two trades were still open and marked at the window end. ETH lost 12.4%, worse than buy-and-hold (−10.2%). What the holdout supports: "the gate keeps the strategy mostly out of a bear market." It does not support "PASSED" or "the piece that makes Turtle survive bad years" (`rounds.md:271-273`, L-022).

**2. Drawdown is understated, and the buy-and-hold comparison is unequal (High).** `regime_sim.account()` (lines 60-67) and `turtle_sim` (line 252) measure drawdown only on closed trades. `buy_hold` (lines 93-94) marks daily. Mark-to-market drawdown on daily closes:

| | Reported (closed trades) | Mark-to-market |
|---|---|---|
| BTC21 R13 | 18.4% | 31.8% |
| ETH21 R13 | 19.1% | 32.1% |
| SOL21 R13 | 37.7% | 52.6% |
| BTC14 R13 | 34.1% | 51.2% |
| 2026 BTC | 4.2% | 11.0% |
| 2026 ETH | 13.5% | 15.0% |
| 2026 SOL | 0.0% | 13.2% |

"DD a quarter of buy & hold" and every return-to-drawdown ratio (e.g. 15.99) rest on the flattering method.

**3. The development gain is one bear year, and BTC 2014-20 contradicts it (Medium-High).** The records already say that without 2022, R13 trails R6 on all three 2021-24 markets (`turtle_R12_R14_table.csv`, column `net_ex22`, e.g. BTC 329.5 vs 399.1). In my grid, R13 beats R6 on net return in **0 of 27** BTC 2014-20 variants (Δ −503 to −1,571 pp) and on return-to-drawdown in only 4 of 27. So the development and holdout evidence are the same single phenomenon (sitting out bears). The cost (late entries into new bulls) is shown and is never recovered.

**4. Robustness is mixed: solid on BTC21, fragile on SOL (Medium).** R13 beats R6 on net in 24/27 variants on BTC21, 18/27 on ETH21 and 18/27 on SOL21.
- SMA150 wrecks SOL: +16.8%, 65.9% drawdown, vs R6 +149%.
- SMA250 makes ETH worse than R6: −44 pp.
- SMA200/20 ranks 1st of 9 regime settings on BTC21, the headline market. That is mild selection.
- Lagging the label one day moves BTC14 from +2,426% to +1,762% and SOL21 from +159% to +180%. The results hang on a handful of trades.

**5. Pre-registration cannot be verified (Medium).** The rule (`regime_map.md:3`) is plausible and conventional, but:
- the rule, R12-R14 and the holdout sit in one git commit (598df3a), so there is no independent timestamp;
- earlier rounds on the same data had already shown that a 200-day / trend split helps (R2: above vs below EMA200, +140.8 vs −1.1 pp).

This is roughly the 14th variant on the same data. Call it "chosen with prior knowledge", not "pre-registered".

**6. Lookahead: none found (OK).**
- Bars are UTC day-start (0 non-midnight timestamps).
- The label for bar i uses close[i] and SMA200 up to i (`regime.py:112-116`), and gates the entry at open i+1 (`regime_sim.py:28-29`).
- Stop = O[i] − 2·ATR[i−1] (line 42), the signal-day ATR.
- The Donchian bands are shifted by 1.
- The stop fill is the first crossing minute's low (conservative).

Minor: SOL has no labels for 2021 (warm-up counts as chop), so SOL's gate evidence covers 2022-24 only.

**7. Accounting is otherwise sound (Low).** The 0.40% fee is charged on entry stake and exit value, the 0.80% on stops, and window-end trades close at the last close with the fee. The sizing is 99% of equity, but R11 says PAPER/LIVE should use 2%-risk sizing. Backtest-vs-PAPER tolerance needs the same sizing on both sides.

**8. PAPER readiness (Medium, operational).**
- `STATUS.md:16`: there is no data after 2026-09-30 yet, and the gate needs 220+ continuous daily bars up to today.
- 30 days of a daily breakout system gives about 0-2 trades per coin, so PAPER can confirm mechanics only.

## Conditions
1. Restate the holdout as "behaved as designed in a known-bear window; not evidence of edge". Fix L-022 and the scorecard wording.
2. Report mark-to-market drawdown (daily close, ideally intraday) for R13, R6 and buy-and-hold everywhere. Recompute return-to-drawdown with it. Add it to the Final Card.
3. Put the BTC 2014-20 counterexample and the "all gain from 2022" fact on the Final Card's front page.
4. Before PAPER starts:
   - fill the Oct-Dec 2026 data gap;
   - check that live regime labels and signals match a backtest replay of the same days;
   - fix sizing (99% or 2% risk) on both sides of the comparison.
5. Pre-state the PAPER pass criteria: signal/fill/label agreement with the replay, and fees and slippage within X. No performance claims from 30 days.
6. Owner decision: run R13 on 2025 once, recorded as "semi-blind". It is the only available window with bull-labelled chop, where R13 is expected to be weak. Record it whatever the result.
7. No LIVE promotion until about 20 or more forward trades, or a fresh unseen window (post-2026-09) that includes a non-bear stretch.

Files: grid output at `/home/claude/rev/grid.csv`; scripts in `/home/claude/rev/scripts/`.

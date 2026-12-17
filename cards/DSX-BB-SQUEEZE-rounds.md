# DSX-BOLLINGER-SQUEEZE (card #4) — rounds
Source: HIVE Strategy Bible, DSA YAML "Bollinger squeeze" (prompt-to-rule translation), as recorded in research/queue_screen.md §1 (R0 freeze proposal).
Engine: tools/bbsq_sim.py (standalone; turtle_sim bars/worst_fill, regime.py labels). Development data only: BTC/ETH/SOL 2021-24, BTC 2014-20. No 2025/2026.
Analyst: strategy research sub-agent, 2026-12-17. Lead = Claude; owner = Ethan.

## Prior stated BEFORE any run (counter-evidence)
research/move_hunter_regime.md: on daily crypto a volatility squeeze (ATR in bottom 20%) PRECEDES big ±15%/10d moves LESS often than normal
(lift 0.5-0.8, "anti-precursor"). The card's premise (quiet → explosive) is therefore contradicted by our own data. Expectation: few trades, weak edge;
any profit more likely comes from the breakout/trail mechanics than from the squeeze. A loss or a near-zero result is the expected outcome.

## Intake — FROZEN rule R0 (lead sign-off requested)
Chosen branch = queue_screen R0 (closest to the source's primary description: "squeeze, then break out of the upper band with volume, ADX rising from low").
Dropped OR-branches: "bandwidth < 8%" absolute threshold (coin-dependent level; percentile is the scale-free primary form) and "already broken out"
(a late-entry branch, L-030/L-031). One rule only:
- Squeeze: BB(20,2) on close (population std) bandwidth (U-L)/mid of day t-1 < 25th percentile of bandwidth over the 60 days before it (t-61..t-2).
- Trigger (day t close): %B ≥ 0.80 and close > VWAP20 (sum(close×vol,20)/sum(vol,20), incl. t).
- Filters: vol(t) ≥ 1.5 × mean vol(t-5..t-1); Wilder ADX14(t) in [18,30] and ADX14(t) > ADX14(t-1).
- Entry: next open (market/taker). Long only (source is long-only). One position, 99% equity, $1,000.
- Exits: initial stop entry − 2×ATR14(signal day), intrabar, 1m worst-case fill, 0.80%. 2R target = entry + 2×(entry−stop) as a resting limit
  (fill at max(open, target); 0.40% if filled at target, 0.80% if gap above). ATR trail = highest high since entry − 2×ATR14(today);
  a CLOSE below it → exit next open (0.80%). Not ratcheted (source literal). Stop and target on the same bar → stop assumed first.
- Timeframe 1d (pre-stated in screen). 4h not run (check only; skipped for time).
- Costs: headline REALISTIC 0.80% per market fill (entries, stops, trail exits); 0.40% optimistic shown alongside (stops stay 0.80%).
- Market-type scoring: daily MTM equity; day bucketed by the previous day's regime label (regime.py SMA200 rule); B&H on the same days.

## Event count first (L-033) — done before R1
| Market | squeeze days | base signals (no ADX) | frozen signals (with ADX) | per year | signal-day regime |
|---|---|---|---|---|---|
| BTC21 | 441 | 39 | 11 | 2.8 | bull 8, chop 1, bear 2 |
| ETH21 | 456 | 32 | 9 | 2.2 | bull 5, bear 4 |
| SOL21 | 425 | 22 | 3 | 0.8 | bull 1, chop 2 |
| BTC14 | 838 | 54 | 15 | 2.2 | bull 10, chop 2, bear 3 |
Red flag confirmed: 3-15 trades per market. Every verdict below will rest on 1-3 trades (L-047). SOL21 (3 trades) is not scorable on its own.

## Pre-registered rounds and pass rules (written before running R1)
- R1 frozen rule. Development pass (RUNBOOK a/b/c) requires ALL in ≥3 of 4 markets at 0.80%: (a) bear-day return > B&H bear-day return,
  (b) sideways-day return ≥ 0, (c) bull-day return ≥ 25% of B&H bull-day return. Also report net, MTM DD, ret/DD vs B&H. Can fail on (b) or (c).
- R2 explain: exit mix, win/loss sizes, regime at signal, market-type split, overlap with Turtle R13 (share of card in-market days on which R13 is
  also in the market; share of card entries with an R13 entry within ±1 day). STOP after R2 if in-market overlap > 70% (duplicate).
- R3 one change: drop the 2R target (trail + initial stop remain). Keep if MTM ret/DD AND net both improve in ≥3 of 4 markets vs R1 at 0.80%.
- R4 skip-bear gate (no entry when signal-day regime = bear), ONLY IF R2 shows bear-signal trades have negative summed net in ≥2 of 4 markets
  (L-035); otherwise "not applicable". Applied on top of the R3 decision. Keep rule as R3. Scored on all days, not on gate days (L-039).
- R5 (optional) remove the ADX 18-30 filter, on top of the best prior version. Keep rule as R3.

## R1 · frozen rule unchanged (1d, long only) — FAILS development
Files: cards/bbsq_R1_table.csv, cards/bbsq_R1_trades.csv. Runner: cards/bbsq_run.py (python3 cards/bbsq_run.py R1 | overlap).
| Market | B&H net / MTM DD / ret-DD (0.80%) | R1 net 0.80% (0.40%) | Trades W/L | Stops / 2R target / trail | Fees $ (on $1k) | Avg win / loss / best | MTM DD | Ret/DD |
|---|---|---|---|---|---|---|---|---|
| BTC21 | +215.1% / 76.3% / 2.82 | **-7.6%** (-3.0%) | 9 · 4/5 | 3 / 3 / 3 | 116 | +8.8 / -7.8 / +17.8 | 26.1% | -0.29 |
| ETH21 | +341.4% / 79.2% / 4.31 | **-24.8%** (-21.7%) | 7 · 3/4 | 3 / 1 / 3 | 87 | +3.7 / -9.3 / +7.4 | 32.3% | -0.77 |
| SOL21 | +156.8% / 96.0% / 1.63 | **-29.5%** (-28.3%) | 3 · 0/3 | 2 / 0 / 1 | 41 | — / -11.0 / -7.3 | 33.6% | -0.88 |
| BTC14 | +3728% / 83.5% / 44.7 | **+1.5%** (+7.8%) | 11 · 4/7 | 3 / 4 / 4 | 158 | +12.8 / -6.3 / +14.4 | 24.0% | 0.06 |
(Trades < signals because some signals fire while already in a position.) Gross ≈ net + fees: BTC21 ≈ +$40 gross turned negative by $116 fees; BTC14 ≈ +$173 gross.

Market-type split at 0.80% (strategy vs B&H on the same days, compounded):
| Market | BULL | SIDEWAYS | BEAR | 2022 | 2024 | 2018 |
|---|---|---|---|---|---|---|
| BTC21 | -21.5 vs +77.8 | +17.6 vs +221.0 | +0.2 vs -43.5 | -4.1 vs -64.2 | +3.9 vs +121.0 | — |
| ETH21 | -10.0 vs +476.7 | 0.0 vs +7.0 | -16.4 vs -26.8 | -22.1 vs -67.5 | -1.2 vs +46.1 | — |
| SOL21 | -10.0 vs +341.0 | -15.2 vs -19.3 | -7.6 vs -66.6 | 0.0 vs -94.1 | 0.0 vs +85.5 | — |
| BTC14 | +11.0 vs +4634 | -3.4 vs +11.4 | -5.4 vs -39.3 | — | — | +14.3 vs -73.6 |
Pre-registered pass (≥3 of 4): (a) bear better than B&H 4/4 ✔ (mostly by being out of the market); (b) sideways ≥ 0: 2/4 ✘ (SOL -15.2, BTC14 -3.4);
(c) bull ≥ 25% of B&H bull: 0/4 ✘ (negative bull-day return in 3 of 4). **R1 fails.** 2022 lost less than B&H (-4.1 / -22.1 vs -64 / -68) only by sitting out.
Deciding trades (L-047): BTC14 is +1.5% only because of two 2R targets (2018-07-18 +14.5%, 2020-12-17 +14.4%); BTC21 2021-07-27 +17.8% is its only big win.
Round line: Observed 3-11 trades/market, net -7.6 / -24.8 / -29.5 / +1.5% at 0.80% → Learned the squeeze breakout fires rarely and mostly fails →
Changed nothing (baseline) → Net -7.6% vs B&H +215.1% (Δ -222.7 pp, BTC21) → Explain in R2.

## R2 · explain (analysis, no new backtest bar)
- **Overlap with Turtle R13 (same costs, R13 = regime_sim long_ok bull+chop at 0.80%; cards/bbsq_R2_overlap.csv):**
  | Market | card in-market days | of which R13 also in market | card entries | R13 entry within ±1 day | R13 already long at card entry |
  |---|---|---|---|---|---|
  | BTC21 | 88 | 78 (**89%**) | 9 | 3 | 7 |
  | ETH21 | 98 | 70 (**71%**) | 7 | 1 | 4 |
  | SOL21 | 14 | 11 (**79%**) | 3 | 2 | 2 |
  | BTC14 | 72 | 48 (67%) | 11 | 3 | 7 |
  Pooled 207/272 = **76%**; above 70% in 3 of 4 markets. The squeeze card mostly enters a move that R13 is already in (20 of 30 entries), then exits it sooner.
- **Exit mix (30 trades):** stop-outs 11 (avg -10.3%, sum -114 pp), ATR trail 11 (avg -3.3%, sum -36 pp), 2R target 8 (avg +11.7%, sum +93 pp). Stops and
  the close-based trail together lose more than the capped winners earn. Risk per trade (2×ATR) was 3-15% of price (median ≈ 8%), so a stop-out at 0.80%
  costs ≈ -10%, while the 2R target caps a win at ≈ +12-18%.
- **Failed breakouts:** 9 of 19 losers never got more than +3% above entry (MFE); this matches the move-hunter prior (squeeze = anti-precursor on daily data).
- **Regime at signal (summed trade net):** bull 17 trades (BTC21 -22.2, ETH -9.8, SOL -10.1, BTC14 +13.7); sideways 5 (BTC21 +17.8, SOL -23.0, BTC14 -3.4);
  bear 8 (BTC21 +0.4, ETH -16.3, BTC14 -3.6). Bear-signal trades negative in 2 of 4 → R4 would have been applicable — not run (stop rule below).
- Strongest explanation: the squeeze adds no new opportunity days; it is a late, capped, narrower subset of R13's breakouts. Counterexample: BTC14 2018-07-18
  (+14.5%, bear regime) — a trade R13 skips by its gate; one trade, not a pattern.
- **Pre-registered stop rule fires (in-market overlap > 70%).** Per the brief, STOP after R2: R3 (drop 2R target), R4 (skip-bear gate), R5 (no ADX) NOT run.
  Note for the lead: R3 would likely improve this card (L-027), but even a better copy would trade the same days as R13 — no diversification.
Round line: Observed 76% of in-market days shared with R13, 11 stop-outs costing -114 pp, 9/19 losers never +3% → Learned the card duplicates R13's exposure
with worse payoffs, and its premise is contradicted by our move-hunter data → Changed nothing (analysis) → Net -7.6% vs R13 (R13 BTC21 ≈ +250% at 0.80%)
→ **DROP card #4 (duplicate + fails development). Do not open R3-R5.** Next queue item: #2 DSX-RSI-MEAN-REVERSION (different exposure: sideways days).

## Proposed records (for the lead; no IDs)
Proposed lessons:
- DSX-BB-SQUEEZE R2: a daily BB-squeeze breakout shared 67-89% of its in-market days with Turtle R13 (pooled 76%; 20/30 entries while R13 already long)
  and lost at 0.80% in 3 of 4 markets. → Run the overlap-with-leader check right after the event count, before full rounds; a breakout variant that
  only re-enters the leader's moves adds no diversification. Applies to intake of all breakout cards.
- DSX-BB-SQUEEZE R1/R2: the move-hunter prior (squeeze lift 0.5-0.8) predicted the result: 9/19 losers never reached +3%. → When our own precursor study
  calls an entry premise an anti-precursor, require the card to beat that prior quickly (R1 + overlap) or drop it. Applies to intake / queue screening.
- DSX-BB-SQUEEZE R2: a 2×ATR stop with a 2R target on daily crypto means ≈ -10% per stop-out vs ≈ +12-18% per capped win at 0.80% costs; 11 stops (-114 pp)
  outweighed 8 targets (+93 pp). Same direction as L-027 (caps) but untested here (R3 not run).
Proposed scorecard rows:
DSX-BB-SQUEEZE,R1 frozen,dev,BTC/USD,1d,2021-2024,9,4,5,-7.6,26.1,0.80%,MTM DD; fails b/c; 89% days shared with R13; DROP
DSX-BB-SQUEEZE,R1 frozen,dev,ETH/USD,1d,2021-2024,7,3,4,-24.8,32.3,0.80%,MTM DD; 71% shared with R13; DROP
DSX-BB-SQUEEZE,R1 frozen,dev,SOL/USD,1d,2021-2024,3,0,3,-29.5,33.6,0.80%,MTM DD; low n; DROP
DSX-BB-SQUEEZE,R1 frozen,dev,BTC/USD,1d,2014-2020,11,4,7,1.5,24.0,0.80%,MTM DD; 2 deciding 2R wins; DROP
Proposed ingredient rows:
Volatility squeeze (BB bandwidth < 25th pct of 60d) as breakout precondition,—,—,DSX-BB-SQUEEZE R1,net <0 in 3 of 4 at 0.80%; 76% days shared with R13,BTC21 -7.6% vs B&H +215%,move_hunter_regime (anti-precursor) + new lesson
2R fixed target on daily breakout (DSA),—,—,DSX-BB-SQUEEZE R1,8 targets +93 pp vs 11 stops -114 pp; removal (R3) not run — card stopped on overlap,—,L-027 (untested here)

# DSX-RSI-MEAN-REVERSION (daily) — improvement rounds

Opened 2026-12-17 (strategy research analyst subagent; lead = Claude). Purpose: the only queued card aimed at the hole every trend card shares —
choppy/sideways markets (L-024, L-026). Engine: alpha/tools/rsimr_sim.py (sha256 prefix 9b59351a339c; `python3 rsimr_sim.py` reruns everything in ~15 s).

## Stage 0 · Intake
- **Source:** research/queue_screen.md §2 (a prompt translation from the DSX library, not exact code — red flag kept). Frozen R0 rules used unchanged:
  - Veto: no entry when ADX14 ≥ 28 and −DI > +DI (trigger day t).
  - Setup: RSI6 < 30 on day t−1 AND the low touched/broke the lower BB(20,2) on any of days t−3..t−1 ("within the last 3 days", read relative to the setup day).
  - Trigger: day t, RSI6 rises and close > prior close. Buy at the next open (market).
  - Exits: close ≥ BB mid → sell next open; initial stop = entry − 2×ATR14 (signal day); exit at the next open after a CLOSE below the stop.
  - MFI / KDJ / OBV-divergence and the VWAP20 OR-branch dropped (as the screen specified).
- **Implementation choices (stated before results):** Wilder RSI/ATR/ADX (TA-Lib convention); BB = SMA20 ± 2σ (population σ); long only, one position,
  99% equity, $1,000 start, daily mark-to-market equity; regime of a day = SMA200 label of the previous close (tools/regime.py), as in exit_lab/core_satellite.
- **Costs:** headline REALISTIC = 0.80% on every fill (all fills are market orders: next-open entries, next-open exits, close-based stops). Optimistic 0.40% shown
  alongside. Maker case: the mid exit is placed as a sell limit at the signal-day close for the next day — 0.40% only if the day's high reaches it and the open is
  below it; a gap through it is a taker fill; a miss is counted and sold at the following open at 0.80%. (A limit AT the BB mid is not a maker order here: when the
  close is already ≥ mid the order is marketable.) Result: 0 misses; maker fills only 3/4/6/7 of the mid exits — most exits open above the limit → taker anyway.
- **Data:** development only — BTC/ETH 2021-01-01→2025-01-01, SOL from Kraken start (2021-06) →2025-01-01, BTC 2014-01-01→2021-01-01. No 2025/2026 data touched.

## Pre-registered plan (written before any run)
- **R1** unchanged rules. "Alive" check: net > 0 at realistic cost in ≥3 of 4 markets. (Can fail.)
- **Why no recipe-book trend transfer (L-019/L-027 'let winners run', L-030 entry filters, skip-bear L-021):** those lessons are about trend cards, which are paid by a
  few large uncapped winners and lose by exiting early. Mean reversion's payoff is the snap-back TO the mean — the BB-mid exit IS the thesis, and removing it
  turns the card into an unexited dip-buy (a different strategy holding through the next leg down). Delay filters were proven harmful on day-1 breakout entries,
  not on stretched counter-trend entries. The regime gate is only worth testing if R2 shows bear signals lose and others don't (L-035).
- **R2** explain: market-type split vs B&H and vs Turtle R13 (0.80%) on the same days; regime at signal; correlation of daily returns with R13; stop-out share;
  2018/2022. Question pre-stated: "does it earn in sideways days?" = sideways-day result > 0 in ≥3 of 4 markets.
- **R3** portfolio: 50% R13 + 50% RSI-MR, quarterly rebalance (core_satellite.portfolio; rebalance turnover at 0.40%), R13 sleeve at 0.80%.
  Pass if, in ≥3 of 4 markets, ALL of: MTM ret/DD > R13 alone; sideways-day result > R13 alone; bull-day result ≥ 75% of R13's. Same rule shown for
  RSI-MR alone, B&H and the existing C50 (B&H+R13) so the rule is visibly able to pass and fail (L-039).
- **R4** (conditional) stop placement 2×ATR vs prior swing low (lowest low of signal day and the 3 days before) — run only if ≥50% of R2 losers were stop-outs
  that later closed ≥ BB mid within 20 days. Pass: ret/DD AND net better than R1 in ≥3 of 4.
- **4h check** (pre-stated by the queue): R1 rules on 4h bars, separate from rule changes.

## R1 · Baseline (1d, unchanged) — FAIL (1 of 4 positive)
Realistic cost 0.80%/side (optimistic 0.40% in brackets). MTM = mark-to-market max drawdown. Sideways = SMA200 'chop' days.

| Market | Trades | W/L | Stop-outs | Fees $ | Net % | MTM DD | ret/DD | Bull / Side / Bear (RSI-MR) | B&H Bull / Side / Bear | R13 Bull / Side / Bear | 2018 / 2022 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC21 | 26 | 14/12 | 7 | 298 | **−25.8** (−8.7) | 49.0 | −0.53 | −52 / +82 / −15 | +78 / +221 / −44 | +139 / +48 / −1 | – / −9.4 (B&H −64) |
| ETH21 | 16 | 12/4 | 1 | 341 | **+48.3** (+68.4) | 20.4 | 2.37 | −1 / +36 / +10 | +477 / +7 / −27 | +337 / +27 / 0 | – / +3.8 (B&H −68) |
| SOL21 | 20 | 9/11 | 6 | 186 | **−69.9** (−64.7) | 77.3 | −0.90 | −39 / −4 / −49 | +341 / +78 / −67 | +256 / −29 / −8 | – / −62.4 (B&H −94) |
| BTC14 | 34 | 17/17 | 14 | 231 | **−90.8** (−87.9) | 91.6 | −0.99 | −53 / −47 / −63 | +4634 / +37 / −39 | +1354 / +35 / +8 | −65.1 (B&H −74) / – |

B&H net: BTC21 +222% (DD 77), ETH21 +352% (79), SOL21 +163% (96), BTC14 +3829% (84). R13 at 0.80%: +250 / +453 / +134 / +2011%.
Avg hold 10-13 days. Maker-exit case: within ±1.4 pp of the realistic case (BTC21 −24.9, ETH +50.7, SOL −69.0, BTC14 −90.1) — cost is not what kills it.
**Deciding trades:** ETH's positive result survives removing its best trade (+48 → +32). The losses are dominated by a few close-based stop-outs:
BTC21 2021-05-14 −27%; SOL21 2022-05-02 −32% (LUNA week), 2022-01-09 −22%; BTC14 2018-01-19 −40%, 2020-03-12 −40% (COVID crash), 2018-03-12 −27%.
Round line: Observed 1 of 4 markets positive at 0.80% (ETH +48%), 3 negative incl. BTC14 −91% → Learned the daily rule with a falling-knife veto still catches
falling knives; average stop-out loses −14 to −21% (close-based 2×ATR stop + next-open fill ≈ 3-5×ATR realised) → Changed nothing (baseline) →
Net −25.8 / +48.3 / −69.9 / −90.8% vs B&H +222 / +352 / +163 / +3829% → Drop as a standalone; explain in R2.

## R2 · Explain — sideways question: NO (2 of 4 positive)
| Market | Side-day RSI-MR | Side-day B&H | Side-day R13 | Corr daily ret w/ R13 (all days) | % days in market (MR / R13) | Vetoed signals | Losers | of which stop-outs | stop-outs later ≥ mid ≤20d | Stop-outs' share of loss sum |
|---|---|---|---|---|---|---|---|---|---|---|
| BTC21 | +82 | +221 | +48 | 0.07 | 18 / 41 | 32 | 12 | 7 | 6 | 93% |
| ETH21 | +36 | +7 | +27 | 0.00 | 11 / 33 | 45 | 4 | 1 | 1 | 61% |
| SOL21 | −4 | +78 | −29 | 0.03 | 21 / 30 | 30 | 11 | 6 | 5 | 74% |
| BTC14 | −47 | +37 | +35 | 0.00 | 16 / 37 | 49 | 17 | 14 | 13 | 97% |

- **Sideways days:** earns in 2 of 4 (BTC21, ETH21) → pre-stated answer NO. Beats R13 on sideways days in 3 of 4 (not BTC14) but beats B&H's sideways days only on ETH.
- **Where it bleeds:** bull days (−39 to −53% on BTC/SOL) and bear days. Bull-regime dips that keep falling (BTC May 2021, Jan/Mar 2018) are the big stop-outs.
- **Regime at signal (sum of trade %):** chop-labelled signals are the only good bucket on 2021-24 (BTC21 7 of 8 wins, +58; ETH 3/3, +25; SOL 2/3, +2) but
  lose on BTC14 (2 of 5 wins, −30). Bull signals: −56 / +10 / −43 / −79; bear signals: −20 / +8 / −58 / −83. A skip-bear gate would not fix it (bull signals lose as much),
  and a chop-only scope already has a counterexample (BTC14) and only 19 trades in total → NOT pre-registered here (L-045, L-047); recorded as an idea only.
- **Correlation with R13:** ≈0 on all days (−0.00 to 0.07) because the two are rarely in the market together (0-20 overlap days); on overlap days they move
  together (0.89-0.99, same coin, both long). Diversification is real in timing, but a near-zero correlation with a sleeve that loses money only dilutes.
- **2018 / 2022:** BTC 2018 −65% (B&H −74%, R13 −7%); 2022 −9 / +4 / −62% (B&H −64 / −68 / −94%; R13 −9 / 0 / 0%). Not a bear-year protector.
- **Stop-outs** are 61-97% of the loss sum, and 25 of 44 losers (57%) were stop-outs that later closed ≥ BB mid within 20 days (BTC21 6/12, ETH 1/4, SOL 5/11,
  BTC14 13/17) → R4 trigger met (pooled). Caveat: the BB mid itself falls during a crash, so "later reached mid" is easier than "recovered to entry".
- **4h check:** 129-199 trades, −91 / −95 / −98 / −98% at 0.80% (−72 to −94% even at 0.40%) → confirms L-002 at 4h; 1d was the only fair test and it also failed.
Round line: Observed sideways-day result >0 in only 2/4, losses come from stop-outs in bull/bear dips, ~0 correlation with R13 → Learned the 'sideways
diversifier' story holds only on BTC21/ETH21; on BTC14/SOL21 it loses in every market type → Changed nothing → Net as R1 → Test R3 (portfolio) as pre-registered; R4 triggered.

## R3 · Portfolio 50% R13 + 50% RSI-MR (quarterly rebalance, 0.80%) — FAIL 0 of 4
| Market | Mix | Net % | MTM DD | ret/DD | Bull / Side / Bear | 2018 / 2022 | Rule (ret/DD ↑, side ↑, bull ≥75% R13) |
|---|---|---|---|---|---|---|---|
| BTC21 | R13 alone | +250 | 34.2 | 7.30 | +139 / +48 / −1 | – / −9 | ref |
| BTC21 | **P50 R13+MR** | +76 | 33.0 | 2.30 | +14 / +69 / −8 | – / −9 | F (ret/DD, bull) |
| ETH21 | R13 alone | +453 | 33.2 | 13.65 | +337 / +27 / 0 | – / 0 | ref |
| ETH21 | **P50 R13+MR** | +213 | 23.4 | 9.11 | +130 / +29 / +5 | – / +2 | F (ret/DD, bull) |
| SOL21 | R13 alone | +134 | 53.9 | 2.48 | +256 / −29 / −8 | – / 0 | ref |
| SOL21 | **P50 R13+MR** | +12 | 53.8 | 0.22 | +83 / −14 / −29 | – / −37 | F (ret/DD, bull) |
| BTC14 | R13 alone | +2011 | 52.9 | 38.0 | +1354 / +35 / +8 | −7 / – | ref |
| BTC14 | **P50 R13+MR** | +133 | 66.9 | 1.99 | +298 / −12 / −34 | −38 / – | F (all three) |

Same rule on the alternatives: RSI-MR alone 0/4, B&H 1/4 (BTC14), C50 B&H+R13 2/4 (SOL21, BTC14) — the rule can pass (and does for some markets), it is not circular.
B&H net for reference: +222 / +352 / +163 / +3829%. The P50 improves sideways days on 3/4 (BTC21 +69 vs +48, ETH +29 vs +27, SOL −14 vs −29) and lowers DD on ETH,
but ret/DD falls in 4/4 and bull-day capture drops to 10-39% of R13's (rule needs ≥75%) — half the capital sits in cash or in losing dips during bull runs.
Deciding trades: not close — the ret/DD gaps are 30-95%, not decided by 1-3 trades.
Round line: Observed P50 ret/DD 2.30 / 9.11 / 0.22 / 1.99 vs R13 7.30 / 13.65 / 2.48 / 38.0 → Learned a low-correlation sleeve only helps if it earns on its own;
RSI-MR's sideways gains (BTC21/ETH) are smaller than the bull capture it gives up → Changed 50% R13 → 50% RSI-MR → Net +76 / +213 / +12 / +133% vs R13 +250 / +453 / +134 / +2011%
(Δ −174 / −240 / −122 / −1878 pp) → Drop.

## R4 · Stop at prior swing low instead of 2×ATR (triggered by R2) — FAIL 1 of 4
| Market | Trades | W/L | Stop-outs | Avg stop-out % | Net % (0.40%) | MTM DD | ret/DD | vs R1 ret/DD |
|---|---|---|---|---|---|---|---|---|
| BTC21 | 30 | 14/16 | 12 | −7.4 | −17.1 (+5.3) | 45.3 | −0.38 | better |
| ETH21 | 22 | 14/8 | 8 | −9.1 | −13.3 (+3.4) | 33.4 | −0.40 | worse (2.37) |
| SOL21 | 24 | 8/16 | 15 | −11.5 | −74.9 (−69.6) | 77.9 | −0.96 | worse |
| BTC14 | 42 | 19/23 | 23 | −14.0 | −91.8 (−88.6) | 92.6 | −0.99 | worse (net) |

Round line: Observed the tighter swing-low stop halves the average stop-out loss but nearly doubles stop-outs (ETH 1 → 8) and turns ETH negative →
Learned the 2×ATR stop is not the root problem — dips that keep falling are; a tighter stop just takes the same loss in smaller, more frequent pieces (L-036
in reverse: stretched entries need room, but room makes each failure −15 to −40%) → Changed 2×ATR → swing-low stop → Net −17.1 / −13.3 / −74.9 / −91.8% vs R1
−25.8 / +48.3 / −69.9 / −90.8% (Δ +8.7 / −61.6 / −5.0 / −1.0 pp) → Drop.

## Verdict
Retire at development stage (no freeze, no validation run). 3 of 4 pre-registered tests failed and the 4th (R2 sideways question) answered NO. ETH21 is the only
market where it works (+48%, DD 20%), and it does not carry over to BTC (2014-20 or 2021-24) or SOL. L-002 (mean reversion loses at these costs) now extends from
1h/4h to 1d with a falling-knife veto. The chop hole for R13 remains open; the next candidate should be something that is FLAT (not long dips) in chop.
Chart: cards/rsimr_rounds.png (B&H, R13 reference, R1, R4, R3 P50 per market; realistic cost; no version kept). Tables: cards/rsimr_R1_table.csv,
rsimr_R1_trades.csv, rsimr_R2_explain.csv, rsimr_R3_table.csv, rsimr_R4_4h_table.csv.

## Proposed records (no IDs; for the lead)
**Lessons**
- R1/R4 · "Daily RSI6/BB mean reversion with an ADX falling-knife veto lost on 3 of 4 markets at 0.80% (BTC21 −26%, SOL −70%, BTC14 −91%; ETH +48%); 4h −91 to −98%;
  maker exits changed results by ≤2 pp" → "Mean reversion fails on crypto at 1d too, and not because of fees: dips that keep falling cost −15 to −40% each and a tighter
  stop only splits the same loss into more pieces. Extends L-002 to 1d." Applies to: mean reversion / long dip entries.
- R3 · "50/50 R13 + RSI-MR lifted sideways days in 3/4 but cut ret/DD in 4/4 and bull capture to 10-39% of R13" → "A low-correlation sleeve improves a portfolio only if it
  earns on its own; 'it works in chop' must be checked per market before combining (pre-registered rule must include bull-capture retention)." Applies to: portfolio / combinations.
- R2 · "Close-based 2×ATR stop with next-open fill realised −14 to −21% average stop-out loss (≈3-5×ATR); worst −40% (2018-01, 2020-03)" → "A stop checked on the close
  is much wider than its ATR multiple on crash days; quote realised stop-out loss, not the multiple." Applies to: stops.
**Scorecard rows** (strategy,version,stage,coin,timeframe,period,trades,wins,losses,net_pct,max_dd_pct,fee_side,notes)
- DSX-RSI-MEAN-REVERSION,R1,dev,BTC/USD,1d,2021-2024,26,14,12,-25.8,49.0,0.80% realistic,original rules; MTM DD
- DSX-RSI-MEAN-REVERSION,R1,dev,ETH/USD,1d,2021-2024,16,12,4,48.3,20.4,0.80% realistic,original rules; MTM DD
- DSX-RSI-MEAN-REVERSION,R1,dev,SOL/USD,1d,2021-06..2024,20,9,11,-69.9,77.3,0.80% realistic,original rules; MTM DD
- DSX-RSI-MEAN-REVERSION,R1,dev,BTC/USD,1d,2014-2020,34,17,17,-90.8,91.6,0.80% realistic,original rules; MTM DD
- DSX-RSI-MEAN-REVERSION,R4,dev,BTC|ETH|SOL|BTC14,1d,dev,30|22|24|42,14|14|8|19,16|8|16|23,-17.1|-13.3|-74.9|-91.8,45.3|33.4|77.9|92.6,0.80% realistic,swing-low stop; dropped
- PORTFOLIO,P50 R13+RSI-MR,dev,BTC21|ETH21|SOL21|BTC14,1d,dev,-,-,-,76|213|12|133,33.0|23.4|53.8|66.9,0.80% realistic,quarterly rebalance; failed 0/4; dropped
**Ingredient rows** (ingredient,proven_on,conditions_where_proven,tried_on,result,net_effect,lesson)
- 2xATR(14) initial stop (close-based),DSX-TURTLE R5,1d breakout entries,DSX-RSI-MR R1/R4,swing-low alternative worse 3/4; stop-outs = 61-97% of losses,ETH +48% → −13% with swing-low,(new R4 lesson)
- ADX≥28 & −DI>+DI falling-knife veto,—(new),DSX-RSI-MR R1,blocked 30-49 signals/market but big knife losses still got through (BTC 2018-01 −40%, 2020-03 −40%),not isolated (no veto-off round),(new R1 lesson)
- Low-correlation sleeve (50/50 with R13),PORTFOLIO,—,DSX-RSI-MR R3,sideways ↑3/4 but ret/DD ↓4/4,BTC21 ret/DD 7.30 → 2.30,(new R3 lesson)

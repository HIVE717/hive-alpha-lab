# DSX-TURTLE-DONCHIAN — improvement rounds

Card: Strategy Bible `cards/DSX-TURTLE-DONCHIAN-v0.1.md` (Reviewed · On hold · Untested as of 2026-12-11).
Engine: Freqtrade 2026.11 native backtest (not a reference replay). Coin: Kraken BTC/USD. Timeframe: 1d (completed UTC bars).
Window: development 2021-01-01 to 2024-12-31 (validation 2025 and holdout Jan-Sep 2026 untouched).
Costs: 0.40% per side. Start $1,000, one position at a time, entry/exit at next daily open.
Note: the last trade in both runs (entered 2024-10-16) was closed by the window end on 2025-01-01, not by the rule.

## R1 · Baseline (unchanged source rule)
- Entry: close[t] > max(high[t-20..t-1]). Exit: close[t] < min(low[t-10..t-1]) (Turtle System-1 exit the source discusses). No trend filter, no stop.
- Result: 21 trades, 9 wins / 12 losses. Gross +$1,785.58, fees $269.10, **net +$1,516.47 (+151.6%)**. Max drawdown 39.7%. BTC buy-and-hold over the window: +221%.
- Round line: Observed 21 trades, +151.6% net, 39.7% drawdown → Learned the raw breakout works on BTC daily but trails buy-and-hold → Changed nothing (baseline) → Net +151.6% vs N/A (Δ N/A) → Keep as reference.

## R2 · Explain the result (analysis only, Δ N/A)
Context at the signal candle for every trade: `turtle_R1_trades_context.csv` (breakout size, 20-day return, ATR%, RSI14, candle body and close position, volume vs 20-day average, EMA200 side, EMA50 slope).
- Strongest explanation: trend regime. Trades taken while the 50-day EMA was rising: 8 trades, 5 wins, sum +152.0 pp. Trades while it was falling: 13 trades, 4 wins, sum -12.3 pp. Same split by price above/below EMA200: +140.8 pp vs -1.1 pp. Five of six 2022 bear-market trades lost.
- Other variables did not separate cleanly: winners had smaller breakouts (median 0.9% vs 1.6% above the 20-day high) and slightly higher volume (1.77x vs 1.46x); candle shape and RSI were similar.
- Counterexample that could prove it wrong: the two best early-reversal winners, 2021-07-26 (+20.4%) and 2023-01-09 (+26.2%), both came while EMA50 was still falling. A trend filter would cut exactly the trades that catch new bull legs.
- Change that earns a test: take breakouts only when EMA50 is rising (EMA50 above its value 10 days earlier).
- Round line: Observed losers cluster in falling-trend periods → Learned regime matters more than candle shape here, with a known counterexample → Changed nothing (analysis) → Δ N/A → Test the EMA50-rising filter next.

## R3 · Test one change: EMA50 rising filter
- Changed: entry also requires EMA50 > EMA50 ten days earlier. Expected: fewer 2022 losers, smaller drawdown, some early-reversal winners lost.
- Result: 15 trades, 7 wins / 8 losses. Gross +$1,546.56, fees $191.08, **net +$1,355.49 (+135.5%)**. Max drawdown 24.0%.
- vs original, same dates/costs/engine: **net +135.5% vs +151.6% (Δ -16.1 pp)**; max drawdown 24.0% vs 39.7% (Δ -15.7 pp, better); return per unit of drawdown 5.6 vs 3.8.
- What got worse: the filter did not skip the reversal winners, it entered them late: 2021-07-26 +20.4% became 2021-07-31 +1.0%; 2023-01-09 +26.2% became 2023-01-13 +14.7%. Three 2024 entries also came later and lost more (-1.2/-5.9/-2.3 became -8.3/-10.6/-7.4). It removed four 2022 losers (-8.3, -11.7, -17.9, -7.2) but added a new one (2022-11-05, -13.0%).
- Round line: Observed less return but much smaller drawdown → Learned a lagging trend filter mostly delays entries rather than avoiding bad ones → Changed EMA50-rising filter → Net +135.5% vs +151.6% (Δ -16.1 pp) → Keep as a risk-reduction candidate; test next a regime filter that does not delay entries, and an exit-side change (2xATR initial stop) on the original.

## Caution
21 and 15 trades are small samples. Before any R4 confirmation, the same rules will be compared on ETH/USD, SOL/USD and BTC 2014-2020 as separate comparison rounds (no setup edits), to see whether the regime effect holds beyond these 21 trades.

## R4 · Comparison round (no setup edit): does the R3 trend filter hold on other markets?
Same R1 and R3 rules, fee 0.40%, one position, $1,000 start.

| Market | R1 net | R3 net | Δ | R1 max DD | R3 max DD | Buy & hold |
|---|---|---|---|---|---|---|
| BTC/USD 2021-2024 | +151.6% | +135.5% | -16.1 pp | 39.7% | 24.0% | +221% |
| ETH/USD 2021-2024 | +279.9% | +219.7% | -60.2 pp | 38.1% | 41.4% | +359% |
| SOL/USD 2021-07 to 2024 | -3.7% | -28.7% | -25.1 pp | 77.1% | 78.0% | +159% |
| BTC/USD 2014-2020 | +5,686.8% | +3,390.6% | -2,296 pp | 22.4% | 26.2% | +3,799% |

- Round line: Observed the EMA50-rising filter lowered return in all four markets and lowered drawdown only on BTC 2021-2024 → Learned the R2 trend explanation came from 21 trades and does not generalize; the filter just enters late → Changed nothing (comparison only) → BTC 2021-24 net +135.5% vs +151.6% (Δ -16.1 pp), worse elsewhere → **Drop the R3 filter.**
- Also learned: the raw rule fails on SOL (-3.7%, 77% drawdown); SOL's swings hit the 10-day-low exit too late.

## R5 · Test one change on the original: 2 x ATR(14) initial stop (the card's own suggestion)
- Changed: fixed stop at entry price minus 2 x ATR(14) of the signal candle; the 10-day-low exit still applies. Justified by R2: losers lasted a median 14.5 days and some lost 18-23%; a volatility stop should cap them. Expected: smaller losses and drawdown, a few winners stopped out early.

| Market | R1 net | R5 net | Δ | R1 max DD | R5 max DD | Stop exits (avg) |
|---|---|---|---|---|---|---|
| BTC/USD 2021-2024 | +151.6% | +234.9% | +83.3 pp | 39.7% | 35.3% | 8 (-7.5%) |
| ETH/USD 2021-2024 | +279.9% | +450.7% | +170.8 pp | 38.1% | 22.6% | 8 (-8.1%) |
| SOL/USD 2021-07 to 2024 | -3.7% | +161.7% | +165.3 pp | 77.1% | 23.9% | 6 (-12.8%) |
| BTC/USD 2014-2020 | +5,686.8% | +3,953.2% | -1,733.6 pp | 22.4% | 16.7% | 12 (-7.6%) |

Stress at 0.80% per side: BTC 21-24 +181.9% vs +113.3%; ETH +368.0% vs +222.3%; SOL +125.1% vs -17.7%; BTC 14-20 +3,021% vs +4,543%. Same direction as at 0.40%.

- What got worse: in BTC 2014-2020 the stop cut several winners early (5 more trades, lower return), though drawdown still fell.
- Caveats: stops are filled at the stop price and charged the 0.40% fee; real stops are market orders (0.80%) and can gap through on daily candles. Next round checks gap fills.
- Round line: Observed the ATR stop improved return and drawdown in 3 of 4 markets and drawdown in all 4 → Learned the card's weakness is the slow 10-day-low exit on fast drops; a volatility stop fixes most of it → Changed 2xATR initial stop → BTC 2021-24 net +234.9% vs +151.6% (Δ +83.3 pp) → **Keep. Leading candidate (R5).** Next: gap-through stop realism, then MISSED and SHORT rounds.

---
## Session 2026-12-16 (night, scheduled run) — R6, R7, R8
Accounting note: from R6 on, net and drawdown come from a trade-by-trade re-simulation of the Freqtrade trade lists
(alpha/tools/stop_realism_sim.py; one position, 99% of equity, $1,000 start). It reproduces the Freqtrade nets within
about 1 pp (R5 BTC 21-24: +233.6% vs +234.9%). Max drawdown here is on closed-trade equity, so it differs from the
Freqtrade figure quoted in R1-R5; all rows in the tables below use the same method. Full table: turtle_R6_R8_table.csv.

## R6 · Stop realism (no setup edit): gap-through fills + taker fee on stop exits
- Checked first: daily gap-through never happened. Kraken trades 24/7, so every daily open equals the prior close;
  0 of 34 stop exits opened below the stop. Daily-bar gap risk is not the real issue.
- Real issue: intrabar slippage. For each stop exit, found the first 1-minute candle that crossed the stop and filled
  at that minute's low (worst case). Median slippage 0.2%; worst 4.4% (BTC 2016-05-29, thin book); 2021-24 worst
  2.3% (ETH 2024-04-12). File: turtle_stop_slippage_1m.csv.
- Then charged 0.80% (taker) on every stop exit; other exits stay at the case fee.

| Market | R1 net | R5 (as before) | R6 realistic | Δ R6 vs R1 | R1 DD | R6 DD |
|---|---|---|---|---|---|---|
| BTC 2021-24 (0.40%) | +151.0% | +233.6% | +217.2% | +66.2 pp | 39.6% | 36.5% |
| ETH 2021-24 | +278.5% | +447.8% | +403.2% | +124.7 pp | 38.0% | 28.1% |
| SOL 2021-07 to 24 | -3.1% | +161.3% | +152.2% | +155.3 pp | 76.9% | 39.4% |
| BTC 2014-20 | +5,618.6% | +3,909.4% | +3,298.7% | -2,319.9 pp | 28.8% | 31.4% |
| BTC 2021-24 (0.80% stress) | +112.3% | +179.9% | +174.8% | +62.5 pp | 42.2% | 38.4% |

BTC 2021-24 R6 detail: 22 trades, gross +$2,563, fees $391, net +$2,172 (+217.2%), max DD 36.5%.
- Round line: Observed realistic stop fills cost 9-45 pp of net vs R5 and add 1-5 pp of drawdown → Learned the R5 edge
  survives execution realism in 3 of 4 markets, but on BTC 2014-2020 R5 is now worse than R1 on both return and
  drawdown → Changed stop fill model + 0.80% stop fee (realism, not a setup edit) → Net +217.2% vs +151.0% (Δ +66.2 pp,
  BTC 21-24) → Keep R5 as leading candidate, scored from now on with realistic stops (R6 accounting).

## R7 · MISSED round (analysis, Δ N/A): big moves 2021-2024 that R5 did not catch
Up-moves of ≥30% (trough to peak on daily closes, 30% reversal) on BTC/ETH/SOL: 29 moves. File: turtle_R7_missed_moves.csv.
- Capture: R5 took 39% of the summed move (BTC 44%, ETH 55%, SOL 29%).
- Never entered: 5 moves, all short spikes of 3-16 days (ETH 2021-05, SOL x4). Fair skips: a 20-day breakout cannot catch V-spikes.
- Late entry: median first entry came after 27.7% of the move had already happened.
- Partial holding: median share of the move's days spent in a trade was 50%. In the long 2022-11 to 2024 trends,
  BTC was held 378 of 757 days and ETH 202 of 488. Repeated 10-day-low exits and stops, then late re-entries.
- Data artifact, not a rule miss: SOL 2021-07-20 to 09-08 (+715%) was entered only after 525% because SOL data starts 2021-06-17
  and the strategy needs 70 warm-up days.
- Strongest explanation: inside long trends the 10-day-low exit shakes out too often. Counterexample: in short or
  choppy trends a slower exit gives back more (2022 bear rallies).
- Round line: Observed 39% capture, losses from late entry and from exit-and-re-enter inside long trends → Learned the exit
  side, not the entry side, leaves the most on the table in long trends → Changed nothing (analysis) → Δ N/A → Test a
  slower exit (20-day low) next.

## R8 · Test one change on R5: exit on close below the 20-day low (instead of the 10-day low)
Realistic stops (R6 accounting) on both sides. Expected: fewer trades, longer holds, more captured in long trends, more given back in chop.

| Market | R6 (R5 realistic) | R8 realistic | Δ | DD R6 → R8 | Return/DD R6 → R8 | Trades |
|---|---|---|---|---|---|---|
| BTC 2021-24 | +217.2% | +156.3% | -60.9 pp | 36.5% → 41.9% | 5.95 → 3.73 | 22 → 19 |
| ETH 2021-24 | +403.2% | +407.8% | +4.6 pp | 28.1% → 28.4% | 14.35 → 14.36 | 21 → 16 |
| SOL 2021-07 to 24 | +152.2% | +259.9% | +107.7 pp | 39.4% → 57.0% | 3.86 → 4.56 | 19 → 14 |
| BTC 2014-20 | +3,298.7% | +3,319.6% | +20.9 pp | 31.4% → 31.8% | 105.0 → 104.4 | 34 → 29 |
| BTC 2021-24 stress 0.80% | +174.8% | +129.2% | -45.6 pp | 38.4% → 43.3% | 4.55 → 2.98 | |

BTC 2021-24 R8 detail: 19 trades, gross +$1,848, fees $285, net +$1,563 (+156.3%), max DD 41.9%.
- What got worse: BTC 2021-24 lost 61 pp, and more trades ended on the 2xATR stop (10 vs 8) because the slower exit let
  positions ride into stop-outs. SOL gained a lot but its drawdown rose by 18 pp.
- Round line: Observed mixed results: BTC much worse, ETH flat, SOL more return with much more drawdown, BTC 14-20 flat
  → Learned the slower exit is market-dependent; it does not fix the R7 shake-out problem in a robust way → Changed exit
  l10 → l20 → Net +156.3% vs +217.2% (Δ -60.9 pp, BTC 21-24) → **Drop R8.** R5 stays leader.

## Progress check (LIFECYCLE exhaustion rule)
Setup edits so far: R3 (dropped), R5 (kept), R8 (dropped). Since R5, no change has raised risk-adjusted net by more than 5% across markets.
Remaining R2/R7 ideas: SHORT price study; 4h timeframe comparison; volatility-scaled sizing. After those, freeze R5 (realistic stops) for 2025 validation.
Open concern for the freeze decision: on BTC 2014-2020 the R5 stop is worse than no stop (R6: +3,299% vs +5,619%; DD 31.4% vs 28.8%).

---
## Session 2026-12-16 late (on-demand, Claude lead) — R9, R10, R11, freeze, 2025 validation
Engine note: new standalone simulator alpha/tools/turtle_sim.py (pandas; same rules, next-open fills, intrabar stops,
1-minute worst-case stop fills at 0.80%, closed-trade drawdown). Self-check reproduces R6 exactly on BTC 21-24 (+217.2%, 22 trades),
ETH (+403.1%) and BTC 14-20 (+3,298.8%); SOL +149.3% vs +152.2% (minute-fill difference). From here R6 numbers use this tool.
Tables: turtle_R9_R10_table.csv, turtle_R11_sizing_table.csv, turtle_VALIDATION_2025.csv (+ trade lists).

## R9 · SHORT price study (research only, spot prices, no real shorts)
Mirror of R5: short on close below the 20-day low, 2xATR stop above entry, cover on close above the 10-day high. Realistic stops.
| Market | SHORT net (0.40%) | 0.80% | + carry 0.03%/day | No-stop short | W/L | Max DD | LONG R6 ref |
|---|---|---|---|---|---|---|---|
| BTC 2021-24 | -21.2% | -29.5% | -28.6% | -40.3% | 8/10 | 41.8% | +217.2% |
| ETH 2021-24 | -59.0% | -63.0% | -62.9% | -57.5% | 5/14 | 66.4% | +403.1% |
| SOL 2021-24 | -15.1% | -23.1% | -23.3% | -19.2% | 6/9 | 53.0% | +149.3% |
| BTC 2014-20 | -2.1% | -19.7% | -20.1% | -30.2% | 13/16 | 57.1% | +3,298.8% |
- Shorts made money only in the 2022 crash (BTC 04-07/2022 +19%/+18%; ETH 2022-05 +54%; SOL 2022 +35%/+55%). In 2021, 2023 and 2024 nearly every
  breakdown reversed into a stop (worst ETH 2022-11-10, -22.5% in one day).
- Regime check (price vs EMA200 at signal): no consistent split. Below-EMA200 shorts lost on BTC21/ETH21/SOL21 but won on BTC14 (+45.8 pp).
- Round line: Observed the mirrored breakdown loses in all 4 markets at every cost → Learned crypto's 20-day breakdowns mostly snap back;
  the asymmetry (long +217% vs short -21%) is the market's upward drift, not the rule → Changed side long→short → Net -21.2% vs +217.2%
  (Δ -238.4 pp, BTC 21-24) → **Drop. Turtle stays LONG-only.** Shorts need a different signal family (e.g., failed-rally / mean-reversion), later.

## R10 · Timeframe comparison (no setup edit): same rules on 4h bars
| Market | 1d R6 | 4h R1 | 4h R5 | 4h R5 @0.80% | 4h R5 day-equivalent (120/60 bars) | Trades 1d → 4h |
|---|---|---|---|---|---|---|
| BTC 2021-24 | +217.2% (DD 36.5) | +31.4% | -13.3% (DD 59.6) | -60.6% | +136.1% (DD 33.6) | 22 → 127 |
| ETH 2021-24 | +403.1% (DD 28.1) | -46.4% | -73.9% | -89.3% | +237.0% (DD 32.6) | 21 → 143 |
| SOL 2021-24 | +149.3% (DD 40.1) | +160.5% | +103.8% | -2.9% | +143.3% (DD 35.4) | 19 → 117 |
| BTC 2014-20 | +3,298.8% (DD 31.4) | +2,369% | +108.2% | -42.8% | +2,781.8% (DD 26.1) | 34 → 205 |
- 20/10-bar rules on 4h trade 6x more often; fees (~$1,150 vs $390 on BTC) and noise stop-outs (56 stops) eat the edge.
  Using the same calendar lookbacks on 4h (120/60 bars) gets close to 1d but does not beat it (ret/DD better only on BTC 14-20: 106.6 vs 105.1).
- Round line: Observed 4h is worse in all 4 markets with bar-count rules, and no better with day-equivalent lookbacks → Learned this edge
  lives on the daily scale; faster bars add cost, not information → Changed 1d → 4h → Net -13.3% vs +217.2% (Δ -230.5 pp, BTC 21-24)
  → **Drop 4h. Keep 1d.**

## R11 · Test one change on R5: volatility-scaled sizing (risk 2% of equity per trade at the 2xATR stop; pre-chosen, one setting)
| Market | R6 net / DD / ret÷DD | R11 net / DD / ret÷DD | Avg position |
|---|---|---|---|
| BTC 2021-24 | +217.2% / 36.5% / 5.95 | +62.1% / 11.5% / 5.40 | 30% |
| ETH 2021-24 | +403.1% / 28.1% / 14.35 | +50.2% / 7.7% / 6.52 | 26% |
| SOL 2021-24 | +149.3% / 40.1% / 3.72 | +42.8% / 8.2% / 5.22 | 18% |
| BTC 2014-20 | +3,298.8% / 31.4% / 105.1 | +369.6% / 11.4% / 32.4 | 33% |
- Round line: Observed drawdown falls ~3-4x but return per unit of drawdown is lower in 3 of 4 → Learned sizing is a risk dial, not an edge
  (and compounding penalises small positions in this metric) → Changed full size → 2% risk sizing → Net +62.1% vs +217.2% (Δ -155.1 pp,
  BTC 21-24) → **Not adopted for the research freeze. Carry to PAPER/LIVE as the owner's risk setting.**

## Stage 4 · Freeze (exhaustion rule met: R9, R10, R11 = 3 rounds without >5% gain in risk-adjusted net)
Frozen: **TURTLE-R5** = long only, 1d, enter next open after close > 20-day high, exit next open after close < 10-day low,
fixed stop entry - 2xATR(14) of the signal day, 99% of equity, scored with realistic stops (1m worst-case fill, 0.80% stop fee).
Hashes (sha256): turtle_sim.py 1ba523e7…4e83fd · turtle_card.py 033118bf…a74717 · XBTUSD_1440 27fd91e9…9b69266 ·
ETHUSD_1440 63f81fbd…cec63 · SOLUSD_1440 6f4f6971…25e.
Development ret/DD vs R1: BTC21 5.95 vs 3.81, ETH 14.35 vs 7.33, SOL 3.72 vs -0.04, BTC14 105.1 vs 195.1 (the known counterexample).

## Stage 5 · Validation 2025 (one run, untouched data, recorded as is)
| Market 2025 | R1 net / DD | R5 frozen net / DD | Δ | W/L (R5) | Buy & hold | @0.80% R1 → R5 |
|---|---|---|---|---|---|---|
| BTC | -28.0% / 28.0% | -14.0% / 15.8% | +14.0 pp | 2/4 | -6.3% | -31.3% → -16.7% |
| ETH | -17.6% / 31.0% | +2.3% / 18.9% | +19.9 pp | 3/3 | -11.0% | -21.4% → -1.3% |
| SOL | -4.5% / 19.0% | -14.7% / 16.4% | -10.2 pp | 2/3 | -34.1% | -7.5% → -17.4% |
- 2025 was a down, choppy year for all three coins. Only 17 trades in total; 9 of them hit the stop.
- Verdict against the LIFECYCLE gate ("same sign, no collapse"): **NOT PASSED.** Development was clearly positive; 2025 is negative on BTC and SOL.
  The stop still did its job (drawdown lower than R1 in all 3; better than R1 on 2 of 3), but the breakout itself has no edge in a non-trending year.
- Holdout 2026 **not run** (reserved for candidates that pass validation; kept sealed).
- Status: **Turtle R5 → Retired as a standalone strategy; kept as an ingredient.** Reusable ingredients: (1) 2xATR initial stop (cut drawdown
  in 7 of 7 market-periods tested), (2) 1d > 4h for breakout rules, (3) realistic-stop accounting. Candidate future combination: Turtle entries only
  when a regime/trend-strength ingredient says "trending" — to be tested on a later card, judged on fresh data.

---
## Session 2026-12-17 overnight (scheduled, Claude lead) — macro regime rounds R12, R13, R14
Why: Ethan — shorts depend on the macro market (R9 short lost overall but paid in 2022). New ingredient: regime map
(alpha/research/regime_map.md; rule pre-registered before results: bull = close > SMA200 & SMA200 up vs 20 days ago, bear = mirror, else chop).
Gate uses the label of the SIGNAL day's close (no lookahead). SOL 2021 has no label yet (warm-up) → treated as chop (pre-stated).
Engine: alpha/tools/regime_sim.py (= turtle_sim mechanics + gate + long/short combined; ungated runs reproduce turtle_sim exactly on all 4 markets).
Development data only (BTC 2014-20, BTC/ETH/SOL 2021-24). 2025 and 2026 not touched. Tables: turtle_R12_R14_table.csv, turtle_R12_R14_trades.csv.
Charts (RUNBOOK standard): turtle_BTC21.png, turtle_ETH21.png, turtle_SOL21.png.

## R12 · SHORT only when the regime is bear (vs R9 short in all regimes)
| Market | R9 net | R12 net (0.40%) | Δ | 0.80% | +carry 0.03%/d | Trades W/L | Avg days | Gross / fees | Max DD | Ret/DD | Excl. 2022 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC 2021-24 | -21.2% | **+24.7%** | +45.9 pp | +20.7% | +20.5% | 5 (3/2) ⚠ | 25.4 | $293 / $45 | 13.3% | 1.86 | 1 trade, -13.3% |
| ETH 2021-24 | -59.0% | -12.9% | +46.1 pp | -15.1% | -15.5% | 5 (1/4) ⚠ | 24.4 | -$64 / $65 | 43.2% | -0.30 | 1 trade, -9.6% |
| SOL 2021-24 | -15.1% | -14.8% | +0.3 pp | -18.5% | -19.3% | 8 (3/5) ⚠ | 24.6 | -$50 / $98 | 44.7% | -0.33 | 5 trades, -43.9% |
| BTC 2014-20 | -2.1% | **+26.3%** | +28.4 pp | +16.3% | +14.4% | 13 (5/8) | 27.8 | $410 / $147 | 39.0% | 0.67 | (no 2022) |
⚠ = fewer than 10 trades; not evidence on its own.
- The gate removes most of the losing shorts (2021, 2023, 2024 snap-backs) but on 2021-24 **2022 does all the work**: outside 2022 the gated short
  made 1-5 trades and lost on every market. SOL 2023 (labelled bear while it rallied) cost -44%. Only BTC 2014-20 (13 trades, bears of 2014-15 and 2018) is
  positive without 2022, with a 39% drawdown.
- Round line: Observed the bear gate improves the short in 4/4 markets (+0.3 to +46 pp) but stays negative on ETH/SOL, rests on <10 trades in 3 of 4,
  and on 2021-24 is all 2022 → Learned the regime gate is necessary for shorts but a 20-day breakdown is still a weak short signal → Changed short: all
  regimes → bear only → Net +24.7% vs -21.2% (Δ +45.9 pp, BTC 21-24) → **Drop as a standalone strategy; keep "bear regime required" as a fixed rule for
  every future SHORT card.** Test next: a short signal built for bears (failed rally to SMA20/50 inside a bear regime).

## R13 · LONG only in bull or chop (skip bear) (vs R6 long)
| Market | R6 net | R13 net (0.40%) | Δ | 0.80% (R6 → R13) | Trades W/L | Avg days | Gross / fees | Max DD R6 → R13 | Ret/DD R6 → R13 | Excl. 2022 R6 → R13 |
|---|---|---|---|---|---|---|---|---|---|---|
| BTC 2021-24 | +217.2% | **+294.2%** | +77.0 pp | +174.8% → +249.7% | 17 (9/8) | 34.5 | $3,299 / $358 | 36.5% → **18.4%** | 5.95 → **15.99** | +399.1% → +329.5% |
| ETH 2021-24 | +403.1% | **+508.9%** | +105.8 pp | +339.4% → +453.3% | 14 (9/5) | 33.4 | $5,674 / $585 | 28.1% → **19.1%** | 14.35 → **26.64** | +525.9% → +508.8% |
| SOL 2021-24 | +149.3% | +159.2% | +9.9 pp | +119.4% → +133.7% | 15 (5/10) | 23.7 | $1,821 / $228 | 40.1% → 37.7% | 3.72 → 4.22 | +263.2% → +159.3% |
| BTC 2014-20 | +3,298.8% | +2,426.3% | -872.5 pp | +2,618.5% → +2,011.2% | 26 (12/14) | 36.0 | $25,726 / $1,463 | 31.4% → 34.1% | 105.1 → 71.2 | (no 2022) |
Buy & hold (0.40% in/out): BTC 21-24 +217.6% (DD 76%), ETH +345.0% (79%), SOL +158.9% (96%), BTC 14-20 +3,759% (84%).
Compounded return by entry year, R6 → R13: BTC21 2022 -36.5% → -8.2% but 2023 +52.1% → +30.8%; ETH 2022 -19.6% → 0, 2023 +30.9% → +11.4%;
SOL 2022 -31.4% → 0, 2023 +281.9% → +172.6%; BTC14 2019 +42.4% → -2.1%, 2020 +272.4% → +136.2%.
- Strongest explanation: the gate is crash insurance. It removes the 2022 bear-rally longs (drawdown halves on BTC/ETH) but SMA200 lags, so the first
  leg of every new bull is still labelled bear and gets skipped (2019-03-30 BTC +86% trade, 2020-04, early 2023). Counterexample: BTC 2014-20, where those
  turn entries carried the period, R13 is worse on return and drawdown. Excluding 2022, R13 trails R6 on all three 2021-24 markets.
- Round line: Observed better return and much lower drawdown on 3/4 markets (ret/DD 2-3x on BTC/ETH), worse on BTC 2014-20, and the gain comes from
  2022 while 2023 recoveries are given up → Learned a slow macro gate trades early-bull return for crash protection; it is a risk tool, not a free edge
  → Changed long: all regimes → skip bear → Net +294.2% vs +217.2% (Δ +77.0 pp, BTC 21-24) → **Keep as new Turtle leader (R13) on development
  evidence**, with the BTC 2014-20 counterexample on record. Not validated (see decision needed below).

## R14 · Analysis: long in bull/chop + short in bear, one position at a time (vs R6 long-only and buy & hold)
| Market | B&H net / DD | R6 net / DD | R13 net / DD | R14 net / DD | R14 trades W/L | R14 0.80% | R14 +carry | R14 excl. 2022 |
|---|---|---|---|---|---|---|---|---|
| BTC 2021-24 | +217.6% / 76.3% | +217.2% / 36.5% | +294.2% / 18.4% | **+391.7% / 18.4%** | 22 (12/10) | +322.1% | +375.0% | +272.5% |
| ETH 2021-24 | +345.0% / 79.2% | +403.1% / 28.1% | +508.9% / 19.1% | +430.4% / 47.7% | 19 (10/9) | +370.0% | +414.4% | +450.2% |
| SOL 2021-24 | +158.9% / 96.0% | +149.3% / 40.1% | +159.2% / 37.7% | +120.9% / 59.3% | 23 (8/15) | +90.5% | +109.1% | +45.4% |
| BTC 2014-20 | +3,759% / 83.5% | +3,298.8% / 31.4% | +2,426.3% / 34.1% | +3,053.4% / 41.0% | 39 (17/22) | +2,327.4% | +2,758.8% | (no 2022) |
- Shorts add on BTC (2022: +32% vs -8% for R13), but on ETH/SOL the bear-regime shorts in 2023 hit stops and push drawdown to 48-59%.
  BTC-only is not a general rule (one coin, one crash year, 5 short trades).
- Round line: Observed combined beats R13 only on BTC 2021-24, and raises drawdown on the other 3 → Learned shorts help only in a deep, persistent bear;
  the R12 short leg is too weak to add as a default → Changed nothing (analysis) → Net +391.7% vs R6 +217.2% (Δ +174.5 pp, BTC 21-24) / ETH +430.4% vs R13 +508.9%
  → **Do not adopt combined. Long-only R13 stays leader.** Revisit when a dedicated bear-short signal exists.

## Decision needed (Ethan)
R13 is a new leader on development data, but 2025 was already used once to validate this card's R5. Running R13 on 2025 is no longer an untouched test
(we know 2025 was choppy/down and that BTC was mostly "bull"-labelled in 2025). Options: (a) accept a "semi-blind" 2025 check, recorded as such;
(b) skip 2025 and go straight to the sealed Jan-Sep 2026 holdout once (2026 is mostly bear-labelled → a real test of the gate); (c) hold until fresh
data after 2026-09-30 exists. Claude's suggestion: (b), one run, recorded whatever the result.

---
## Stage 4b/6 · R13 frozen → sealed holdout Jan-Sep 2026 (owner approved 2026-12-17; one run, recorded as is)
Why 2026 and not 2025: 2025 was already used to validate R5, so it is not untouched for R13. Owner chose option (b).
Frozen TURTLE-R13 = R5 rules + realistic stops + no new long entries when the signal day's regime is bear (SMA200 rule, research/regime_map.md).
Hashes: cards/turtle_R13_FREEZE_hashes.txt (regime_sim.py 71cfd468…, regime.py 48df20fa…, turtle_sim.py 1ba523e7…, same 1d data files as R5 freeze).
Regime mix of the holdout: BTC 84% bear, ETH 72% bear (+18% chop), SOL 84% bear — a hard, mostly bear test of the gate.
| Coin 2026 Jan-Sep | Buy & hold | R1 original | R6 (R5 realistic) | **R13 frozen** | R13 @0.80% |
|---|---|---|---|---|---|
| BTC | -5.2% (DD 39.3) | +2.0% (5 tr) | -10.0% (DD 21.7) | **+3.6%** (1W/1L, DD 4.2) | +1.9% |
| ETH | -10.2% (DD 52.9) | -27.1% | -26.1% (DD 27.1) | **-12.4%** (1W/3L, DD 13.5) | -14.5% |
| SOL | -5.8% (DD 57.1) | -12.3% | -9.3% (DD 22.4) | **+16.8%** (2W/0L, DD 0.0) | +14.9% |
- R13 beat R6 on all 3 coins and cut drawdown to a quarter of buy & hold or less; net positive on 2 of 3. All R13 profits came from the Aug-Sep 2026 recovery
  (entries in chop/bull after the bear). Last trades were closed by the window end (2026-10-01).
- Caveat: only 2-4 trades per coin (8 total). This is a "behaves as designed" result, not statistical proof of edge. Also no clean 2025 validation for R13.
- Round line: Observed in a mostly-bear 2026 the regime gate kept R13 flat-to-positive while buy & hold and R6 lost → Learned the skip-bear gate is the
  piece that makes Turtle survive bad years (the gap R5 showed in 2025) → Changed nothing (holdout) → Net +3.6% vs R6 -10.0% (Δ +13.6 pp, BTC) → **Holdout
  recorded — RESTATED after independent review: "behaved as designed in a known-bear window; NOT evidence of edge".** Next: independent review, then Final Strategy Card and PAPER/shadow 30+ days (no keys).


## Independent review (fresh agent, 2026-12-17) — APPROVE WITH CONDITIONS, PAPER only
Full text: research/reviews/REVIEW-TURTLE-R13-2026-12-17.md. Key findings, all accepted:
1. The 2026 holdout was not blind to the regime: 2026 labels were already in regime_map.csv, and 2026 was chosen BECAUSE it was mostly bear, where a
   skip-bear gate sits in cash by construction. It shows the gate works, not that R13 has edge. 8 trades, mostly one correlated move; ETH lost more than B&H.
   (Lead's error: the earlier "PASSED" wording overclaimed.)
2. Drawdown was understated (closed-trade only). Mark-to-market: BTC21 31.8%, ETH21 32.1%, SOL21 52.6%, BTC14 51.2%; 2026 BTC 11.0%, ETH 15.0%, SOL 13.2%.
3. The whole development gain is 2022: without it R13 trails R6 everywhere; on BTC 2014-20 R13 loses to R6 in 27 of 27 parameter variants.
4. Robustness mixed: R13 beats R6 in 24/27 variants on BTC21, 18/27 on ETH and SOL; SMA150 wrecks SOL; SMA200/20 ranks 1st on BTC21 (mild selection).
5. "Pre-registered" cannot be verified (same commit as results; earlier rounds already hinted EMA200 helps) → call it "chosen with prior knowledge".
6. No lookahead found; accounting otherwise sound.
Conditions status: (1) restated here, L-022 fixed ✔ (2) mark-to-market DD now standard (RUNBOOK, L-023) ✔ (3) counterexamples on the Strategy Card ✔
(4) data gap: live Kraken data covers the 77 days after the archive; live vs archive agree 100% on 423 overlapping days (prices, regime, entry signals) ✔;
sizing 99% on both sides ✔ (5) PAPER pass criteria pre-stated in strategies/final/TURTLE-R13.md ✔ (6) semi-blind 2025 check → owner decision
(7) no LIVE before ~20 forward trades or a fresh non-bear window ✔ (on the card).

## Semi-blind 2025 check of frozen R13 (owner approved 2026-12-17; reviewer condition 6; recorded as is)
"Semi-blind": 2025 had been seen before (R5 validation), so this is not an untouched test. Tables: turtle_R13_SEMIBLIND_2025.csv (+ trades).
| 2025 | Buy & hold | R1 | R6 | **R13 frozen** | R13 @0.80% | R13 MTM DD |
|---|---|---|---|---|---|---|
| BTC | -7.0% | -28.0% | -14.0% | **-14.0%** (2W/4L; all entries bull-labelled, gate never acted) | -16.7% | 21.3% |
| ETH | -11.6% | -17.6% | +2.3% | **-5.7%** (2W/3L; gate skipped one winner) | -8.3% | 29.9% |
| SOL | -34.3% | -4.5% | -14.7% | **-35.5%** (1W/4L) | -37.1% | 42.4% |
- 13 of R13's 16 losing trades in 2025 were stop-outs: breakouts in a choppy year fail, the stop is hit, each round trip pays fees.
- Round line: Observed R13 loses on all 3 coins in choppy 2025 and is no better than R6 → Learned the gate protects in bear years but does nothing for
  chop/false breakouts, which is R13's real weakness → Changed nothing (check) → Net -14.0% vs B&H -7.0% (BTC) → **Recorded: NOT PASSED.** PAPER continues as a
  mechanics test only (unchanged; Strategy Card already says "not proven"). Next: chop filter / false-breakout ingredient.

## Exit Lab (owner request: take-profit / tighter stops / fee awareness) — pre-registered in research/exit_lab.md; development only
Table: exit_lab_table.csv. Same R13 entries; one exit change each; MTM drawdown; ret/DD = net ÷ MTM DD.
| Variant | BTC 21-24 | ETH 21-24 | SOL 21-24 | BTC 14-20 | Beats R13 ret/DD in |
|---|---|---|---|---|---|
| R13 base | +294% (17 tr, fees $358, DD 31.8) | +509% (DD 32.1) | +159% (DD 52.6) | +2,426% (DD 51.2) | — |
| X1a sell all at +10% | +14% (45 tr, 15 stops) | +233% (fees $1,393) | +46% | +342% | 0 of 4 |
| X1b sell all at +20% | +86% | +276% | **+451%** | +729% | 1 of 4 |
| X1c sell all at +30% | +46% | +222% | +68% | +2,246% | 0 of 4 |
| X2 half at +15%, rest breakeven | +108% (DD 26.6) | +77% | +122% | +975% | 0 of 4 |
| X3a stop 1.0×ATR | +369% | +139% (DD 64.5) | +107% | +1,681% | 1 of 4 |
| **X3b stop 1.5×ATR** | **+323%** (DD 30.1) | **+559%** (DD 28.8) | **+186%** (DD 47.8) | +1,801% (DD 48.8) | **3 of 4** |
| X4 breakeven after +1×ATR | +146% | +16% (DD 65.4) | +130% | +2,341% | 1 of 4 |
| X5 trailing 3×ATR | +31% | +123% | +188% | +446% | 1 of 4 |
- Fixed take-profits HURT in 3-4 of 4 markets: they add 2-3x more trades and stop-outs and cut the few big winners that pay for everything
  (e.g. BTC 21-24 +294% → +14% with a +10% target). SOL +20% target is the lone exception (1 of 4 → luck risk, not adopted).
- Tighter stop 1.5×ATR is the only variant meeting the pre-stated bar (3 of 4); it is worse on BTC 2014-20 (-625 pp). Earns a follow-up, not adoption.
- Round line: Observed capping profits destroys a trend strategy's edge, and only a modestly tighter stop helps → Learned trend profits come from a few
  long runs; the fix for chop is smarter ENTRIES (avoid false breakouts), not earlier exits → Changed exits (9 variants) → Net +323% vs +294% (Δ +29 pp, BTC 21-24,
  X3b) → **Follow-up X3b (robustness 1.25/1.75×ATR, by market type); drop take-profit ideas for trend strategies.**

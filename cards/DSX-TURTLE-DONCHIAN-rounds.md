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

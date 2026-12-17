# FTX-VOLATILITYSYSTEM (card #3, spot long leg) — improvement rounds

Card #3 in research/strategy_queue.md. Opened 2026-12-17 ~16:00 UTC (strategy research analyst subagent, Claude lead). Test of the "baking principle":
does card #3 get good faster than Turtle (4 rounds) and Supertrend (first test round)?

## Stage 0 · Intake
- **Source:** freqtrade/freqtrade-strategies `user_data/strategies/futures/VolatilitySystem.py` at commit 0e5ccccd543c2b1311b6efe829f419237cb5a26f
  (the link the queue cites). Fetched from raw.githubusercontent.com on 2026-12-17; file SHA-256 10a32ea131fb8f4684741b48cd3eae70aa4d4990319b49a7acb7a2f9c7c8a672.
- **Author / credit:** the header names no person; it says "Based on https://www.tradingview.com/script/3hhs0XbR/" (TradingView "Volatility System").
  Repo licence: GNU GPL v3 (LICENSE file at the same commit). We reimplement the rules in our own engine; no source code is copied.
- **Original rules (unchanged, as in the source):**
  - Timeframe 1h. Indicators are computed on a **3-hour resample** (`resample_to_interval(df, 180)`: OHLC buckets 00/03/06… UTC, label = bucket END),
    merged back onto the 1h candle whose date equals the bucket end (`resampled_merge`, then forward-filled for the next 1h candles).
  - `atr` = 2.0 × ATR(14) of the 3h bars (TA-Lib ATR = Wilder smoothing). `close_change` = 3h close − previous 3h close.
  - **Long entry:** `close_change > atr.shift(1)` (shift on the 1h frame). **Short entry:** `−close_change > atr.shift(1)`.
  - **Exits:** exit_long = short entry signal; exit_short = long entry signal → always-in long/short reversal system.
  - `minimal_roi = {"0": 100}` (none), `stoploss = -1` (none), no trailing stop.
  - Stake: 50% of proposed stake on the first entry; `adjust_trade_position` adds one more 50% on a fresh (rising-edge) signal → max 2 entries (pyramiding).
  - `leverage()` returns 2.0; `can_short = True` (futures mode).
- **Spot long-leg adaptation — exactly what was dropped:**
  1. All short entries (`enter_short`) dropped; the short signal is kept ONLY as the long exit (`exit_long`). Long-only → flat between exit and next long signal
     (no longer always-in).
  2. Leverage 2.0 dropped → 1.0 (spot).
  3. Pyramiding dropped (`position_adjustment_enable`, 50% initial stake + one add-on): full 99%-of-equity entry once, as the queue's spot adaptation says.
  4. Futures-only items (funding, liquidation, margin mode) not applicable.
  Nothing else changed: no ROI, no stop, same 3h resample, same signal timing.
- **Signal timing / lookahead check:** the 3h bucket labelled 03:00 holds the 1h candles opened 00:00-02:00 (closes 03:00). It lands on the 1h candle
  dated 03:00, whose close is 04:00; Freqtrade fills at the next open (04:00). No lookahead (and one hour slower than strictly possible).
  Quirk kept: because `shift(1)` is taken on the 1h frame, the first 1h candle of a bucket compares to the PREVIOUS bucket's ATR, the next two to the
  current one (which already includes the big bar).

## Pre-stated plan (written BEFORE any result)
- **Markets:** BTC, ETH 2021-01-01→2025-01-01; SOL 2021-06-17→2025-01-01; extra history BTC 2014-01-01→2021-01-01. Never 2025 or 2026.
- **Timeframes (pre-stated):** (1) **native 1h with 3h resample** = the source, primary; (2) **1d** = same rule on daily bars (close change vs 2×ATR14 of
  the prior day) — expected to suit the recipe book (L-010: breakout edges live on the daily scale); (3) **4h** = same rule on 4h bars, as the
  in-between check. Timeframe comparisons are kept separate from rule changes; no per-coin timeframe picking.
- **Costs:** 0.40% and 0.80% per side. Realistic stop accounting (1-minute worst fill + 0.80% stop fee) whenever a stop exists (L-006).
- **Engine:** tools/volsys_sim.py (turtle_sim pattern): signals on completed bars, fills at next open, one position, 99% equity, $1,000 start.
  Scoring: tools/regime_score.py (bull / sideways / bear vs buy & hold, years 2022 and 2024, mark-to-market DD).
- **Rounds:** R1 unchanged long leg · R2 explain · head-start step (each ONE change vs R1):
  (a) profit caps / ROI table (L-019/L-027): the source has NONE (`minimal_roi 100`, `stoploss -1`) → already "let winners run"; no backtest needed, recorded as a pass.
  (b) skip-bear regime gate (L-021) on all three timeframes → **R3**.
  (c) 2×ATR(14) initial stop (L-020) — **pre-stated reasoning:** the entry is a one-bar volatility expansion bought at the next open, i.e. an early momentum
      breakout like Turtle's (not a late flip like Supertrend), and the source has NO stop at all (a slow bleed is only exited by a >2×ATR down bar).
      The ingredient was proven only on DAILY breakout entries and hurt on 1h/4h (L-020, L-010), so **R4 tests it on 1d only**; 1h/4h are out of the
      proven conditions and are not tested.
  Further rounds only if R2 points to a specific leak. Decision rule for "better": net % at 0.40% AND mark-to-market ret/DD, in at least 3 of the
  4 markets on the timeframe concerned (BTC21, ETH21, SOL21, BTC14).

## Engine and cross-check
alpha/tools/volsys_sim.py (`python3 volsys_sim.py rounds` reruns every round in ~13 s on the laptop VM). Fills at next open; one position, 99% equity;
$1,000 start; per-trade compounding as turtle_sim; scoring by tools/regime_score.py (mark-to-market DD, bull/sideways/bear vs B&H on the same days).
- **Timing correction found during intake:** the current `technical` library (1.5, installed with Freqtrade 2026.11) resamples with label = bucket START and
  merges onto the bucket's LAST 1h candle (`date_merge = start + 3h − 1h`, freqtrade issue #4073). So the 3h value is visible at the close of the 3rd 1h
  candle and fills at the next open — one hour earlier than the Intake note above assumed. Still no lookahead. The engine uses the library behaviour.
- **Cross-check vs the real library (cloud workspace, TA-Lib 0.6 + technical, the source's populate_indicators/entry/exit code path, BTC 1h 2021-2024):**
  35,046 candles; entry signals 393 vs 393, exit signals 328 vs 328 — **100% identical**; ATR max relative difference 1e-15.
  (Signal-level check; a full Freqtrade trade-level run was not repeated — fill rules are the same as the cross-checked Supertrend engine.)
  File: cards/volsys_xcheck_signals.csv.

## R1 · Baseline — unchanged long leg (0.40%; 0.80% column), development only
Files: cards/volsys_rounds_table.csv (all rounds, both costs, regime columns), volsys_rounds_trades.csv (0.40% trades), volsys_summary_0p40.csv.
Market-type cells = strategy / buy & hold, compounded on those days. "Bear yr" = 2022 (BTC14: 2018).
| Market | TF | Trades | W/L | Avg days | Gross | Fees | Net 0.40% | Net 0.80% | MtM DD | Ret/DD | Buy & hold | Bull | Sideways | Bear | Bear yr | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC 21-24 | 1h(3h) | 68 | 30/38 | 11.3 | $3,701 | $1,127 | **+257.4%** | +107.9% | 48.1% | 5.35 | +222.4% (DD 77) | +61/+78 | +140/+221 | -7/-44 | -26.1 | +60.3 |
| ETH 21-24 | 1h(3h) | 54 | 20/34 | 13.9 | $14,439 | $3,553 | **+1088.7%** | +673.0% | 46.3% | 23.51 | +352.1% (DD 79) | +398/+477 | +44/+7 | +68/-27 | +24.3 | +37.0 |
| SOL 21-24 | 1h(3h) | 41 | 19/22 | 15.9 | $11,640 | $1,908 | **+973.2%** | +674.1% | 56.0% | 17.38 | +369.7% (DD 96) | +149/+341 | +316/+218 | +4/-67 | -31.9 | +11.1 |
| BTC 14-20 | 1h(3h) | 110 | 48/62 | 11.2 | $10,744 | $2,380 | +836.4% | +289.8% | 59.0% | 14.18 | +3828.5% (DD 84) | +1152/+4634 | -32/+37 | +10/-39 | -54.1 | — |
| BTC 21-24 | 4h | 51 | 20/31 | 15.2 | $2,079 | $675 | +140.4% | +60.1% | 69.1% | 2.03 | | +39/+78 | +154/+221 | -32/-44 | -48.9 | +53.0 |
| ETH 21-24 | 4h | 39 | 18/21 | 14.7 | $3,833 | $802 | +303.1% | +195.4% | 41.5% | 7.30 | | +257/+477 | +17/+7 | -3/-27 | -27.2 | +82.0 |
| SOL 21-24 | 4h | 27 | 10/17 | 29.8 | $12,744 | $1,271 | +1147.2% | +905.8% | 75.4% | 15.21 | | +109/+341 | +811/+218 | -34/-67 | -69.9 | +14.5 |
| BTC 14-20 | 4h | 91 | 50/41 | 12.5 | $20,409 | $3,360 | +1704.9% | +774.0% | 53.8% | 31.69 | | +633/+4634 | +99/+37 | +25/-39 | -37.0 | — |
| BTC 21-24 | 1d | 6 | 4/2 | 142.7 | $2,182 | $73 | +210.8% | +196.3% | 48.0% | 4.39 | | +153/+78 | +74/+221 | -29/-44 | -32.9 | +48.8 |
| ETH 21-24 | 1d | 7 | 4/3 | 107.6 | $2,975 | $126 | +284.9% | +264.0% | 56.4% | 5.05 | | +214/+477 | +2/+7 | +21/-27 | -8.5 | +46.1 |
| SOL 21-24 | 1d | 2 | 1/1 | 589.5 | $2,718 | $21 | +269.7% | +263.9% | 94.7% | 2.85 | | +341/+341 | +137/+218 | -65/-67 | -91.8 | +85.5 |
| BTC 14-20 | 1d | 17 | 12/5 | 79.5 | $7,502 | $214 | +728.8% | +623.7% | 75.0% | 9.72 | | +838/+4634 | +56/+37 | -42/-39 | -56.3 | — |
- **12 of 12 cases positive at 0.40% AND at 0.80%** (cards #1/#2 R1: Turtle positive but below B&H; Supertrend 17/18 negative). Native 1h(3h) beats buy &
  hold on BTC/ETH/SOL 2021-24 with ~half the drawdown; it trails B&H on BTC 2014-20 (one giant bull) and in bull days everywhere.
- Native 1h(3h) has the best ret/DD on 3 of 4 markets; 1d trades only 2-7 times in 4 years (too few to judge) and SOL 1d held one trade through the whole 2022 crash.
- Weak spot: costs. BTC 21-24 1h(3h) falls from +257% to +108% at 0.80% (fees ≈ 30% of gross).
- Round line: Observed 12/12 positive after costs, native beats B&H on 3/3 dev coins with DD 46-56% vs 77-96% → Learned the source already obeys the recipe book's
  biggest rule (no profit cap: `minimal_roi 100`, `stoploss -1`; exits only on an opposite volatility signal) → Changed nothing → Net +257.4% vs B&H +222.4%
  (Δ +35 pp, BTC 1h(3h)) → Keep as reference; explain in R2.

## R2 · Explain (analysis only, Δ N/A) — R1 trades at 0.40%
- **Exits:** 100% opposite-signal exits (+ window end). Losers small on 1h(3h): median -4.8%, worst -24.8% (the opposite signal acts as a natural stop);
  winners median +10.6%, mean +19.8%, best +198%. Median giveback from the trade's peak to exit ≈ 8.5% (1h(3h)), 25-27% (1d).
- **Positive skew, concentrated:** removing the best 3 trades leaves 0.27x (SOL 4h), 0.78x (SOL 1h(3h)), 0.68x (BTC 4h), 1.35x (BTC 1h(3h)), 2.1x (ETH 1h(3h)).
  The edge is real on BTC/ETH native but SOL depends on a few trades (2021 +715% move).
- **Regime at signal:** bear-regime entries are still positive on average (1h(3h) +2.5%/trade over 93; 4h +2.7%; bull +5.8%/+7.4%). The 3h volatility
  entry catches bear-market rallies (ETH 2022 +24% vs B&H -68%). Prediction from this: the skip-bear gate will cost return here (unlike Turtle).
- **By entry year (2021-24 coins, 1h(3h)):** 2021 +24.9%/trade, 2022 +4.6%, 2023 +2.3%, 2024 +2.8% — slow grinding bulls pay little.
- **Misses (big up-moves, Turtle R7 list):** native in the market 64% of move days (median) but compounded only +15.6% per move vs Turtle's +27.4%.
  Leak = exit-and-re-enter inside long bull trends: BTC 2022-11→2024-12 (+574%): 42 trades, +170% (Turtle +242%); ETH 2022-11→2024-03 (+270%):
  26 trades, **+8.5%** (Turtle +132%). One 3h bar falling >2×ATR ends the trade, then fees + re-entry higher.
- **Deep-drawdown trades:** 1d variant has no fast exit: SOL 1d held 2021-08-16→2022-11-10 (MFE +384%, closed -74%) — a slow bleed never prints a
  >2×ATR down day because ATR grows with volatility. This is why 1d is unusable as is (and why a stop looked attractive).
- **Strongest explanation:** good entries + uncapped exits = trend capture; the leak is premature exits on single shakeout bars in bull markets.
  **Counterexample:** in bear/early-crash phases the same fast exit is what saves it (ETH/SOL bear-day columns +68%/+4% vs B&H -27%/-67%), so any "hold longer"
  fix must be switched off outside bull markets.
- Round line: Observed small losers, big uncapped winners, bear rallies captured, but long bull trends chopped into 26-42 trades → Learned the leak is the
  exit inside bull trends, not the entry and not bear exposure → Changed nothing (analysis) → Δ N/A → Head-start step, then **R5: ignore exit signals while the
  regime is bull** (pre-stated after R2, before running).

## Head-start step (recipe book) — each ONE change vs R1, same dates/costs/engine
Decision rule (pre-stated): better = net % at 0.40% AND mtm ret/DD in ≥3 of 4 markets on that timeframe.
**(a) Profit caps / ROI table (L-019, L-027):** source has none → nothing to remove. Recorded as a pass with no backtest (no bar on the chart).
This is the transfer that made R1 good: the main fix of cards #1/#2 is already in this recipe.

### R3 · skip-bear regime gate on entries (L-021), all 3 timeframes
| TF | Both better | Net better | Ret/DD better | Lower MtM DD | Net better @0.80% |
|---|---|---|---|---|---|
| 1h(3h) | 1/4 | 1/4 | 2/4 | 4/4 | 3/4 |
| 4h | 2/4 | 2/4 | 3/4 | 4/4 | 3/4 |
| 1d | 2/4 | 2/4 | 2/4 | 3/4 | 2/4 |
Examples: BTC 1h(3h) +238.0% vs +257.4% (DD 38.7 vs 48.1); ETH 1h(3h) +531.5% vs +1088.7% (bear-day return +68% → +13%); SOL 4h +1999.8% vs +1147.2%
(DD 43.8 vs 75.4); BTC 2018 1h(3h) -24.2% vs -54.1%.
- Round line: Observed the gate lowers DD in 11/12 but removes profitable bear-rally trades → Learned the regime gate is crash insurance only where the strategy
  LOSES in bear markets; this entry already earns in bear rallies, so the gate costs return → Changed skip-bear gate → Net +238.0% vs +257.4% (Δ -19.4 pp,
  BTC 1h(3h)); -557 pp ETH → **Drop as default** (fails the rule on every TF); keep as a risk dial (DD 4/4 lower on 1h(3h) and 4h).

### R4 · 2×ATR(14) initial stop, 1d only (L-020)
BTC 21-24 +6.8% vs +210.8% (8 losses, 7 stop-outs); ETH -23.2% vs +284.9%; SOL +1067.2% vs +269.7% (avoids the 2022 hold-through); BTC 14-20 +39.6% vs +728.8%
(18 stop-outs). Both better 1/4.
- My pre-stated reasoning was WRONG: the entry follows a day that already moved >2×ATR, so the next-open price is extended (like Supertrend's late flip,
  not like a Turtle 20-day breakout); a 2×ATR stop sits inside the normal pullback after an expansion day.
- Round line: Observed stop hurts 3/4 (fixes only the SOL slow bleed) → Learned "daily breakout" is not the right transfer condition; what matters is
  entry extension vs stop distance → Changed 2×ATR stop → Net +6.8% vs +210.8% (Δ -204 pp, BTC 1d) → **Drop.**

## R5 · ignore the exit signal while the regime is bull (one change vs R1; from R2; new ingredient "regime-aware exit")
| Market | TF | Trades | W/L | Avg days | Net 0.40% | Net 0.80% | MtM DD | Ret/DD | Bull | Sideways | Bear | Bear yr | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC 21-24 | 1h(3h) | 33 | 18/15 | 35.3 | +305.7% | +211.9% | 57.5% | 5.32 | +55/+78 | +172/+221 | -2/-44 | -26.1 | +65.2 |
| ETH 21-24 | 1h(3h) | 26 | 10/16 | 44.4 | +1027.4% | +816.3% | 57.3% | 17.93 | +455/+477 | +22/+7 | +68/-27 | +1.0 | +45.6 |
| SOL 21-24 | 1h(3h) | 29 | 12/17 | 27.5 | +1535.5% | +1198.0% | 56.6% | 27.13 | +320/+341 | +254/+218 | +11/-67 | -31.9 | +20.5 |
| BTC 14-20 | 1h(3h) | 65 | 26/39 | 30.1 | +5955.9% | +3507.7% | 81.1% | 73.44 | +5021/+4634 | +8/+37 | +10/-39 | -73.0 | — |
| BTC 21-24 | 4h | 25 | 14/11 | 45.8 | +184.0% | +132.7% | 69.5% | 2.65 | +50/+78 | +167/+221 | -28/-44 | -48.9 | +86.0 |
| ETH 21-24 | 4h | 24 | 9/15 | 44.4 | +396.3% | +309.9% | 57.3% | 6.92 | +411/+477 | +1/+7 | -3/-27 | -40.8 | +65.2 |
| SOL 21-24 | 4h | 20 | 8/12 | 44.5 | +2393.5% | +2026.2% | 75.4% | 31.74 | +291/+341 | +836/+218 | -32/-67 | -69.9 | +94.9 |
| BTC 14-20 | 4h | 57 | 31/26 | 33.1 | +16502.0% | +10440.4% | 77.1% | 214.03 | +5926/+4634 | +124/+37 | +25/-39 | -66.1 | — |
| BTC 21-24 | 1d | 5 | 3/2 | 237.8 | +250.2% | +236.5% | 63.9% | 3.92 | | | | -47.2 | +121.0 |
| ETH 21-24 | 1d | 5 | 4/1 | 215.8 | +374.4% | +355.8% | 57.3% | 6.53 | | | | -36.3 | +46.1 |
| SOL 21-24 | 1d | 2 | 1/1 | 589.5 | +269.7% (= R1) | +263.9% | 94.7% | 2.85 | | | | -91.8 | +85.5 |
| BTC 14-20 | 1d | 9 | 5/4 | 204.9 | +3567.1% | +3313.1% | 75.0% | 47.56 | | | | -56.3 | — |
Vs R1: **4h both better 3/4, net 4/4 (passes the rule)**; 1h(3h) net 3/4, ret/DD 2/4 (BTC 5.32 vs 5.35 tie), net at 0.80% 4/4 (trades halve: fees -40 to -60%);
1d net 3/4, ret/DD 2/4. **MtM DD is higher in 9 of 12 cases and never lower** (equal: SOL 4h, SOL 1d, BTC 14-20 1d) (e.g. BTC 1h(3h) 57.5% vs 48.1%; BTC 14-20 81% vs 59%).
- **Known weakness (crash starts):** the SMA200 label still says "bull" at the top of a crash (L-013), so R5 rides the first leg down: BTC 2018 -73.0% vs R1 -54.1%;
  ETH 2022 +1.0% vs +24.3%. All the gain comes from bull days (BTC 14-20 bull +5,021% vs R1 +1,152%) — exactly the "bull-flattered" pattern the owner warned about.
- Round line: Observed trades halve, bull capture rises to near B&H, fees fall, but drawdown rises in 9 of 12 (never falls) and crash starts get worse → Learned holding
  through shakeouts fixes the trend-chop leak (like L-007 for Turtle) but trades crash protection for bull capture; the regime label lags tops →
  Changed exit ignored while bull → Net +305.7% vs +257.4% (Δ +48.3 pp, BTC 1h(3h)); +184.0% vs +140.4% (Δ +43.6 pp, BTC 4h) →
  **Keep as candidate (4h passes; native net-only).** Not a clear risk-adjusted win; needs a faster top-detector before it can lead.

## R6 · R5 + skip-bear gate (one change vs R5)
Vs R5: 1h(3h) net 0/4 better (ret/DD 2/4); 4h 2/4; 1d 2/4. BTC 2018 1h(3h) -55.5% (vs R5 -73.0%). BTC 1h(3h) +283.7% vs +305.7%.
- Round line: Observed the gate trims R5's crash-start damage but costs bear-rally profit again → Learned the two regime ingredients overlap rather than
  complement on this entry → Changed + skip-bear → Net +283.7% vs +305.7% (Δ -22.0 pp, BTC 1h(3h)) → **Drop.**

## Status after this session (development only; 2025 and 2026 untouched)
- **Leader:** R1 native 1h(3h) on risk-adjusted terms (best ret/DD 3/4 markets, DD 46-59%); **R5 candidate** (4h: passes the rule; native: +net, +DD).
- Charts: cards/volsys_BTC21.png, volsys_ETH21.png, volsys_SOL21.png, volsys_BTC14.png (chart standard: B&H, R1, rounds; DD in labels);
  cards/volsys_market_type.png (bull/sideways/bear, R1 vs R5 vs B&H, native TF). Moves table: cards/volsys_R2_moves.csv.
- Multiple-testing count for this card: 5 versions × 3 TFs (R4 1d only) = 13 configurations × 4 markets × 2 costs.
- **Next ideas (not run):** (1) R7 = R5 with a FAST bull-exit override (e.g. hold through exits only while price > its 50-day SMA, so crash starts exit) —
  aims at R5's one weakness; (2) maker-fee execution study (0.80% halves BTC native); (3) pyramiding (the dropped 50%+50% add-on) as its own spot round;
  (4) independent reviewer before any freeze; (5) remember: native R1 beats B&H only in 2021-24, not in BTC 2014-20 — validation 2025 must be pre-registered first.

## Baking-principle scoreboard (card #3)
- Rounds to beat R1 clearly: **R1 itself already beat buy & hold on 3/3 dev coins (0 fix rounds needed)**, because the recipe book's main fix (no profit cap,
  L-019/L-027) was already true of the source — the recipe book correctly predicted there was nothing to fix there. First round to beat R1 on the pre-stated rule:
  R5 (4h only) — the 3rd test round, driven by R2, not by the recipe book. Turtle needed 4 rounds; Supertrend 1 (R3).
- Transfers: (a) no-cap: confirmed (explains R1); (b) skip-bear gate: **hurt return** 3/3 TFs (lowered DD 11/12) — did not transfer, because this entry earns in bear
  rallies; (c) 2×ATR stop: **hurt** 3/4 on 1d — did not transfer; (d) L-010 "daily > 4h for breakouts": **did not transfer** — ATR-normalised expansion rules fire
  too rarely on 1d (2-7 trades/4 yrs); native 3h is best; (e) L-007 "leak = exit-and-re-enter inside trends": **transferred as a diagnosis** → R5.
  Share of transferred ingredients that helped as a CHANGE: 0 of 3 tested (gate, stop, daily TF); diagnoses/rules that transferred as KNOWLEDGE: 2 (no-cap, L-007 leak).

## Proposed records (for the lead to integrate — not written to the shared files)
### Proposed lessons
- L-030 · FTX-VOLATILITYSYSTEM · R1 · Source with no ROI/stop and opposite-signal exits was positive in 12/12 cases at both costs and beat B&H on 3/3 dev coins with
  half the DD · The recipe book's "no profit cap" check works as a screen: cards that already let winners run start strong; check it at intake to rank cards · intake / all cards
- L-031 · FTX-VOLATILITYSYSTEM · R3 · Skip-bear gate cut DD in 11/12 but lost return on every TF (ETH 1h(3h) +1089% → +532%) because 3h volatility entries earn in
  bear rallies · A regime gate only helps strategies that LOSE in bear regimes; check R2 "return by regime at signal" before transferring it · regime ingredient
- L-032 · FTX-VOLATILITYSYSTEM · R4 · 2×ATR stop on a 1d volatility-expansion entry hurt 3/4 (BTC +211% → +7%) · Transfer condition for tight ATR stops is
  "entry not extended" (Turtle 20-day breakout), not "daily breakout"; entries after a >2×ATR bar need room (refines L-020) · stops / ingredient transfer
- L-033 · FTX-VOLATILITYSYSTEM · R1 · ATR-normalised expansion rule fires 2-7 times in 4 years on 1d; native 3h best ret/DD 3/4 · L-010 (daily > 4h) holds for
  bar-count breakouts, not for ATR-normalised volatility rules; pre-state timeframe by rule family · timeframe
- L-034 · FTX-VOLATILITYSYSTEM · R5 · Ignoring exits in bull regime: net up 3-4/4, trades halve, but MtM DD up in 9/12 (never lower) and BTC 2018 -54% → -73% ·
  Fixing the in-trend exit leak with the SMA200 label trades crash protection for bull capture; a hold-through rule needs a fast top detector · exits / regime
### Proposed scorecard rows (round, market, TF, net 0.40%, vs, decision)
- VOLSYS R1 BTC21 1h(3h) +257.4% (B&H +222.4%) reference; ETH21 +1088.7%; SOL21 +973.2%; BTC14 +836.4% (B&H +3828.5%)
- VOLSYS R2 analysis only
- VOLSYS R3 skip-bear BTC21 1h(3h) +238.0% vs R1 +257.4% → drop (risk dial)
- VOLSYS R4 2×ATR stop BTC21 1d +6.8% vs +210.8% → drop
- VOLSYS R5 hold-in-bull BTC21 1h(3h) +305.7% vs +257.4%; 4h +184.0% vs +140.4% → candidate (4h passes rule)
- VOLSYS R6 R5+skip-bear BTC21 1h(3h) +283.7% vs R5 +305.7% → drop
### Proposed ingredients.csv rows
- Skip-bear regime gate,DSX-TURTLE R13,1d breakout longs,FTX-VOLSYS R3,hurt return 3/3 TFs (DD lower 11/12),ETH 1h(3h) +1089% -> +532%,L-031
- 2xATR(14) initial stop,DSX-TURTLE R5,1d breakout entries,FTX-VOLSYS R4 (1d),hurt 3/4 (helped SOL slow bleed),BTC 1d +210.8% -> +6.8%,L-032
- Let winners run (no ROI cap),FT-03 R3,all,FTX-VOLSYS intake,already in source -> R1 12/12 positive,—,L-030
- Daily > 4h for breakout rules,DSX-TURTLE R10,bar-count breakouts,FTX-VOLSYS R1 TF compare,did not transfer (1d too few trades; native 3h best),—,L-033
- Hold exits while regime bull (new),FTX-VOLSYS R5,3h volatility entries 2021-24,—,net up 3-4/4 per TF; DD up 9/12 never lower; worse crash starts,BTC 4h +140% -> +184%,L-034

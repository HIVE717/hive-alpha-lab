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

---
## Session 2026-12-17 midday (parallel analyst) — R7 (fast exit override) and R8 (maker-entry execution)
Data: development only (BTC/ETH/SOL 2021-24, BTC 2014-20). 2025 and 2026 not touched. Engine tools/volsys_sim.py unchanged (R1 must still reproduce
BTC 1h(3h) +257.4%, 68 trades); new code only in tools/volsys_r7.py. Files cards/volsys_r7_*.

### Task 1 · market-type scoring of R1 and R5 (native)
Already done in the standard way this morning (tables above: MtM DD via regime_score.py, bull/sideways/bear vs B&H, 2022 (BTC14: 2018), 2024; chart
cards/volsys_market_type.png). Re-run below only as the reference rows of the R7/R8 tables — no new scoring method.

### PRE-REGISTRATION (written 2026-12-17 midday, BEFORE any R7/R8 result)
**R7 = R5 + fast exit override (one change vs R5).** R5 ignores the exit signal while the regime label (SMA200) is bull. R7: same, EXCEPT the exit signal
is still taken when the signal bar's close is below the 50-day SMA of completed daily closes (SMA50 of the last completed day, same timing as the regime label:
no lookahead). Outside bull, exits as R1. Entries unchanged. Timeframes: native 1h(3h) = primary; 4h reported (R5 passed there). 1d not run (2-7 trades).
- Expectation: R7 sits between R1 and R5 — exits at crash starts (BTC 2018, ETH 2022 first legs) like R1, holds through bull shakeouts above SMA50 like R5.
- **Pass rule (can fail; both parts required, on the native TF, 4 markets, 0.40%):**
  (A) vs R5: MtM DD lower in ≥3/4 AND bear-year (2022; BTC14: 2018) return better in ≥3/4 — i.e. it must fix R5's weakness;
  (B) vs R1: net % higher in ≥3/4 AND MtM ret/DD ≥ R1 in ≥3/4 — i.e. it must still beat the leader risk-adjusted.
  Fail either → drop (or "risk dial" if only A passes). 4h reported with the same tests, decision on native only.

**R8 = maker-style entries (one change vs R1; chosen over a min-hold rule because R5/R7 already test "hold longer", and because the 0.40% base case
already ASSUMES maker fills at the next open — L-004/L-005 say that must be modelled before it is trusted).**
- Entry order: limit at the signal bar's close, posted at that close, lives ONE bar. If the next bar opens at/below the limit, the order is marketable →
  filled at the open as TAKER. Else filled at the limit as MAKER only if the bar's low trades THROUGH it (low < limit, strict). Else cancelled = missed.
  While the entry signal stays on (the 3h value is forward-filled over 1h candles), a new limit is posted at the next bar's close (same rule as R1, which
  enters on any signal bar while flat). Missed signal episodes (no fill before the signal turns off) counted and listed.
- Exits unchanged (market at next open).
- **Cost cases:** (i) 0.40% both sides and (ii) 0.80% both sides — same flat costs as R1, isolates the fill effect; (iii) **REALISTIC Kraken Tier 1:**
  maker 0.40% on maker-filled entries, taker 0.80% on taker entries and on all exits; compared with R1 all-taker (= R1 at 0.80%) and with R1 at 0.40%
  (the current optimistic assumption).
- **Pass rule (can fail):** on native 1h(3h), R8 realistic (iii) beats R1 all-taker 0.80% on net AND ret/DD in ≥3/4 markets → keep as the execution
  model for paper. Also reported, not a pass test: how much of the R1 0.40% figure survives realistic maker execution (L-005 predicts 1/5-1/3 lost).
  If missed fills remove the best trades (L-005), R8 fails.

### Results (run after the pre-registration above; `python3 tools/volsys_r7.py`, ~6 s)
Engine check: R1 reproduces exactly (BTC 1h(3h) +257.4%, 68 trades, 30/38, fees $1,127, MtM DD 48.1%); R5 reproduces (+305.7%, 33 trades). Scoring = regime_score.py
method with per-trade entry/exit fees (identical numbers for R1/R5). Files: cards/volsys_r7_table.csv (all rounds × 2 TFs × 4 markets × costs, market-type columns),
volsys_r7_trades.csv, volsys_r7_missed.csv, charts volsys_r7_BTC21/ETH21/SOL21/BTC14.png (chart standard; worst drop in labels).

## R7 · R5 + still exit below SMA50 (one change vs R5) — native 1h(3h), 0.40% (0.80% column)
| Market | Trades | W/L | Avg d | Fees | Net 0.40% | Net 0.80% | MtM DD | Ret/DD | Bull (B&H) | Sideways (B&H) | Bear (B&H) | Bear yr | 2024 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC 21-24 | 48 | 23/25 | 21.4 | $876 | +338.6% | +199.2% | 53.7% | 6.31 | +116/+78 | +109/+221 | -2/-44 | -26.1 | +53.3 |
| ETH 21-24 | 41 | 17/24 | 24.2 | $2,210 | +898.3% | +620.0% | 50.4% | 17.82 | +318/+477 | +44/+7 | +68/-27 | +24.3 | +26.9 |
| SOL 21-24 | 33 | 12/21 | 22.1 | $1,732 | +1468.8% | +1106.0% | 57.1% | 25.72 | +338/+341 | +245/+218 | +4/-67 | -31.9 | +16.0 |
| BTC 14-20 | 80 | 33/47 | 22.1 | $5,391 | +5282.4% | +2745.0% | 76.0% | 69.51 | +5191/+4634 | -6/+37 | +10/-39 | -65.7 | — |
Reference rows (same table): R1 BTC +257.4/DD 48.1/5.35 · ETH +1088.7/46.3/23.51 · SOL +973.2/56.0/17.38 · BTC14 +836.4/59.0/14.18 (bear yr -26.1/+24.3/-31.9/-54.1);
R5 BTC +305.7/57.5/5.32 · ETH +1027.4/57.3/17.93 · SOL +1535.5/56.6/27.13 · BTC14 +5955.9/81.1/73.44 (bear yr -26.1/+1.0/-31.9/-73.0).
**Pre-registered test (native):**
- (A) vs R5 — MtM DD lower 3/4 (BTC 53.7<57.5, ETH 50.4<57.3, BTC14 76.0<81.1; SOL 57.1>56.6) ✓ · bear year better **2/4** (ETH +24.3 vs +1.0, BTC 2018 -65.7 vs -73.0;
  BTC21 and SOL tie at R1's value — R5 had no crash-start damage there to fix) ✗ → **A fails.**
- (B) vs R1 — net higher 3/4 (BTC, SOL, BTC14; ETH 898 < 1089) ✓ · ret/DD ≥ R1 3/4 (6.31>5.35, 25.72>17.38, 69.51>14.18; ETH 17.82<23.51) ✓ → B passes.
- **Verdict: FAIL by the pre-registered rule (part A).** Not promoted. Honest notes: (1) part A was designed badly — it asked for bear-year gains in 3/4 when R5's
  crash-start weakness only existed in 2/4 markets; I am NOT re-scoring with a fixed rule after seeing results (L-039). (2) R7 is still worse than R1 on MtM DD
  in 4/4 (53.7 vs 48.1; 50.4 vs 46.3; 57.1 vs 56.0; 76.0 vs 59.0) and BTC 2018 is still -65.7% vs R1 -54.1%: SMA50 is faster than SMA200 but still lags the
  first leg of a crash. (3) BTC 2014-20 gain is again almost all bull days (+5,191% of bull vs B&H +4,634%) — the bull-flattered pattern.
- 4h (reported, not decided): vs R5 DD lower 2/4, bear yr better 2/4 (ETH -27.2 vs -40.8; BTC 2018 -40.0 vs -66.1); vs R1 net 3/4 and ret/DD 3/4 (BTC +318.6% vs +140.4%).
- Round line: Observed the SMA50 override restores R1's ETH 2022 (+24.3%) and cuts BTC 2018 from -73% to -66%, keeps most of R5's bull gain (BTC +339% vs R1 +257%),
  but DD stays above R1 in 4/4 and the bear-year test passes only 2/4 → Learned a faster trend line fixes some crash starts, not the first leg; and my pass rule
  counted markets where the weakness did not exist → Changed exit-below-SMA50 override → Net +338.6% vs R5 +305.7% (Δ +32.9 pp) / vs R1 +257.4% (Δ +81.2 pp)
  (BTC 1h(3h)) → **Drop as pre-registered (fail A); leader stays R1.** If the lead wants it re-tested, it needs a NEW pre-registration (e.g. a weakness-only
  bear test) and an independent reviewer — not a re-score of this run.

## R8 · maker-style limit entries (one change vs R1) — native 1h(3h)
| Market | Trades | Maker / taker fills | Missed episodes | Net 0.40% (R1) | Net 0.80% (R1) | **Realistic 0.40/0.80** | vs R1 all-taker 0.80% | Ret/DD real (R1 taker) | MtM DD real |
|---|---|---|---|---|---|---|---|---|---|
| BTC 21-24 | 67 | 28 / 39 | 1 | +258.5% (+257.4) | +110.2% (+107.9) | **+135.0%** | +107.9% ✓ | 2.50 (1.92) ✓ | 53.9% |
| ETH 21-24 | 53 | 31 / 22 | 3 | +816.1% (+1088.7) | +500.5% (+673.0) | **+579.4%** | +673.0% ✗ | 10.65 (12.13) ✗ | 54.4% |
| SOL 21-24 | 41 | 22 / 19 | 2 | +838.2% (+973.2) | +576.7% (+674.1) | **+638.6%** | +674.1% ✗ | 10.32 (11.29) ✗ | 61.9% |
| BTC 14-20 | 110 | 27 / 83 | 1 | +961.5% (+836.4) | +341.8% (+289.8) | **+392.0%** | +289.8% ✓ | 6.13 (4.47) ✓ | 63.9% |
- Pre-registered test: realistic R8 beats R1 all-taker on net AND ret/DD in **2/4** (BTC21, BTC14) → **FAIL.** 4h also 2/4 (BTC21 +43.9% vs +60.1% ✗; ETH, BTC14 ✓; SOL ✗).
- Why (L-005 confirmed, again): about half the orders fill as taker anyway (the next 1h bar opens at/below the signal close), and the misses are the runaway
  moves: ETH 2021-01-02 limit missed → re-entered a day later at 914 vs 763 (+124% trade became +87%) = most of ETH's -273 pp; SOL 2022-10-25 and 2023-04-11
  re-entered +11% / +5% higher; ETH 2022-08-29 winner (+4.4%) skipped. Missed fills: 6 episodes native, 9 on 4h (cards/volsys_r7_missed.csv).
- **Key number for the owner:** under realistic Tier 1 execution, R1 native keeps only about half of its 0.40% headline: BTC +135% (vs +257%), ETH +579% (vs +1,089%),
  SOL +639% (vs +973%), BTC14 +392% (vs +836%). Still above B&H on BTC21 (+222%) and ETH (+352%) and SOL (+370%), but BTC21's edge over B&H shrinks to ~+13 pp
  with a 54% drawdown (B&H 77%). The 0.40% base case should no longer be quoted alone for this card.
- Round line: Observed limit entries save fees on ~half the fills but miss the fastest moves (ETH 2021 alone ≈ -270 pp) → Learned maker entries do not pay on a
  momentum-expansion entry: the signal is the move, and the price does not come back → Changed limit entry at signal close → Net +135.0% realistic vs +107.9% R1 all-taker
  (Δ +27.1 pp, BTC 1h(3h)); ETH +579.4% vs +673.0% (Δ -93.6 pp) → **Drop as execution model (2/4).** Test next: cut TRADE COUNT instead (fees scale with trades; R5/R7
  already halve trades and are the cheapest path at 0.80%: R7 BTC +199% and R5 +212% vs R1 +108% at 0.80%).

### Status after this session
- Leader unchanged: **R1 native 1h(3h)** (best ret/DD, lowest DD). R5 stays candidate (4h). R7 failed its pre-registered rule (A); R8 failed (2/4).
- New realism caveat: R1 headline numbers assume maker fees with guaranteed fills; realistic Tier 1 ≈ half the 0.40% net. Paper/validation should be costed at
  maker 0.40% entry fills only when filled + 0.80% exits, or at 0.80% flat.
- Multiple-testing count: +2 versions (R7, R8) × 2 TFs × 4 markets × 2-3 cost cases → card total 15 configurations.
- Next (proposal): (1) re-pre-register a "fewer trades" test (e.g. 3h signal must persist 2 buckets before exit) scored at the realistic cost; (2) independent review
  of R1 vs R5/R7 at realistic cost before any freeze; (3) pyramiding round still open.

## Proposed records (for the lead — no ID numbers assigned)
### Proposed lessons
- FT-VOLSYS · R7 · SMA50 exit override on top of hold-in-bull: ETH 2022 restored (+1% → +24%), BTC 2018 -73% → -66%, net vs R1 up 3/4, but MtM DD above R1 in 4/4 and
  the pre-registered bear test passed 2/4 · A 50-day line is faster than the 200-day label but still lags the first leg of a crash; hold-through rules keep R1-beating
  bull gains only by accepting higher drawdown · exits / regime
- FT-VOLSYS · R7 · Pass rule demanded bear-year gains in ≥3/4 markets, but the weakness being fixed existed in only 2/4 (others tied by construction) · When a round
  targets a specific weakness, pre-register the test on the markets where that weakness exists (and say so before running); do not fix the rule after the result · process / test design
- FT-VOLSYS · R8 · Maker limit entries at the signal close: ~half fill as taker anyway, misses are the runaway moves (ETH 2021 trade +124% → +87%, ETH total -273 pp at 0.40%);
  realistic Tier 1 beat all-taker only 2/4 · On momentum/expansion entries, limit orders do not pay; cut fees by cutting trade count instead (confirms L-005) · execution / fees
- FT-VOLSYS · R8 · Realistic Kraken Tier 1 (maker 0.40% only when filled, taker 0.80% otherwise and on exits) leaves ~half of the 0.40% headline (BTC +257% → +135%) ·
  Quote every card at realistic cost next to 0.40%; the 0.40% base case assumes guaranteed maker fills on both sides · costs / reporting
### Proposed scorecard rows (round, market, TF, net, vs, decision)
- VOLSYS R7 R5+SMA50 exit BTC21 1h(3h) +338.6% (DD 53.7) vs R5 +305.7% / R1 +257.4% → fail pre-reg (A: bear yr 2/4) → drop; ETH +898.3%; SOL +1468.8%; BTC14 +5282.4%
- VOLSYS R8 maker entries BTC21 1h(3h) realistic +135.0% vs R1 all-taker +107.9% (R1 0.40% +257.4%) → fail (2/4) → drop; ETH +579.4% vs +673.0%; SOL +638.6% vs +674.1%; BTC14 +392.0% vs +289.8%
### Proposed ingredients.csv rows
- SMA50 exit override on hold-in-bull,FTX-VOLSYS R7,3h volatility entries 2021-24,—,net vs R1 up 3/4 but DD up 4/4; bear test 2/4 (fail),BTC 1h(3h) +305.7% (R5) -> +338.6%,(new lesson)
- Maker limit entry at signal close (1-bar life),baselines L-004/L-005,EMA/Donchian 1h/4h,FTX-VOLSYS R8,hurt on expansion entries (misses runaway moves) 2/4,ETH realistic +579% vs all-taker +673%,(new lesson)

---
## Session 2026-12-17 afternoon (parallel analyst) — R9 "fewer trades" (minimum hold before an exit is honoured)
Data: development only (BTC/ETH/SOL 2021-24, BTC 2014-20). 2025 and 2026 not touched. volsys_sim.py / volsys_r7.py unchanged; new code only tools/volsys_r9.py;
files cards/volsys_r9_*. Cost standard (RUNBOOK, L-052): headline = REALISTIC = 0.80% per side on every fill (all fills are next-open market orders); 0.40% shown as optimistic.

### PRE-REGISTRATION (written 2026-12-17 16:12 UTC, BEFORE any R9 result)
**Mechanism chosen: (a) minimum hold.** R9 = R1 with ONE change: an exit signal is IGNORED (not remembered) while the open trade has been held fewer than
**N = 48 one-hour bars (2 days = 16 three-hour buckets)** since the entry fill; the first exit signal at/after bar 48 exits at the next open as in R1. Entries, signal timing,
sizing, no stop, no ROI: unchanged. Decision TF = native 1h(3h). 4h reported only (same N in time: 12 bars), not decided.
- **Why (a), not (b) or (c):** (c) is already measured — R1 4h at 0.80% is worse than native on BTC (+60% vs +108%) and ETH (+195% vs +673%), so it is not a new test.
  (b) taken literally (2 consecutive 3h exit signals) needs two back-to-back >2×ATR down buckets; that is rare by construction, so it would mostly mean "never exit"
  = an untested hold-forever variant with no crash exit. (a) targets exactly the fee drain: fast round trips. It is exit-side only (L-030/L-031 concern entries).
- **Disclosure (in-sample peek, before choosing N):** I looked at R1 native trade durations already in cards/volsys_rounds_trades.csv: trades shorter than 2 days are
  30 of 273 (BTC21 12, BTC14 11, ETH 5, SOL 2) and are net losers as a group (mean -2.6% to -4.5%). N = 2 days was chosen from that; this biases R9 toward passing,
  so it is ONE N only (no sweep) and any pass needs an independent review. Risk that can make it fail: an ignored early exit may be followed by a much worse later
  exit (no stop), and suppressed exits re-time all later entries.
- **Expectation:** trades down ~10-20% on BTC21/BTC14, little change on ETH/SOL; fees down; bear years roughly unchanged.
- **Pass rule (can fail; all three required; native 1h(3h), realistic 0.80% cost):**
  (1) net % > R1 in ≥3/4 markets; (2) MTM ret/DD > R1 in ≥3/4 markets;
  (3) bear-year return (2022; BTC14: 2018) no worse than R1 by more than 1.0 pp in every market where R1's bear year was negative (BTC21, SOL21, BTC14 — this
  targets only markets where the risk exists, per L-050; ETH 2022 is positive for R1 and is reported, not tested).
  Fail any → drop. Deciding trades reported (L-047). Pass → independent review before any freeze (not a freeze candidate by itself).

### Results (run after the pre-registration above; `python3 tools/volsys_r9.py`, ~3 s)
Engine check: R1 reproduces exactly (BTC 1h(3h) 68 trades, +257.4% at 0.40%, +107.9% at 0.80%). Files: cards/volsys_r9_table.csv (R1 + R9 × 2 TFs × 4 markets × 2 costs,
market-type columns), volsys_r9_trades.csv, volsys_r9_deciding.csv (R9 native realistic trades that held through ≥1 ignored exit). No chart made (round failed).
Note: R1 at REALISTIC cost has bear years BTC21 2022 -36.2%, SOL 2022 -36.7%, BTC14 2018 -60.2% (the -26.1/-31.9/-54.1 above were at 0.40%).

## R9 · R1 + 2-day minimum hold before an exit is honoured (one change vs R1) — native 1h(3h); REALISTIC 0.80% headline (0.40% optimistic)
| Market | Trades (R1) | W/L | Avg d | Fees real | **Net real** (R1) | Net 0.40% (R1) | MtM DD real (R1) | Ret/DD real (R1) | Bull (B&H) | Sideways (B&H) | Bear (B&H) | Bear yr (R1) | 2024 | Exits ignored |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC 21-24 | 61 (68) | 29/32 | 14.2 | $1,694 ($1,674) | **+129.9%** (+107.9) | +273.9% (+257.4) | 62.6% (56.2) | 2.08 (1.92) | +52/+78 | +118/+221 | -30/-44 | 2022 -45.3 (-36.2) | +39.6 | 31 |
| ETH 21-24 | 52 (54) | 19/33 | 15.1 | $3,731 ($5,678) | **+417.7%** (+673.0) | +683.5% (+1088.7) | 57.1% (55.5) | 7.32 (12.13) | +299/+477 | +50/+7 | -14/-27 | 2022 -34.0 (+12.2) | +13.5 | 9 |
| SOL 21-24 | 40 (41) | 19/21 | 17.2 | $1,712 ($3,117) | **+299.8%** (+674.1) | +449.9% (+973.2) | 82.1% (59.7) | 3.65 (11.29) | +123/+341 | +277/+218 | -53/-67 | 2022 -71.9 (-36.7) | +0.3 | 7 |
| BTC 14-20 | 102 (110) | 48/54 | 13.4 | $2,119 ($2,699) | **+196.1%** (+289.8) | +567.5% (+836.4) | 66.6% (64.9) | 2.94 (4.47) | +723/+4634 | -47/+37 | -34/-39 | 2018 -60.2 (-60.2) | — | 49 |
Buy & hold: BTC21 +222.4% · ETH +352.1% · SOL +369.7% · BTC14 +3,828.5%. Lower fees on ETH/SOL/BTC14 are mostly smaller equity, not savings (trades fell only 2-10%).
**Pre-registered test (native, realistic):** (1) net > R1 **1/4** (BTC21 only) ✗ · (2) ret/DD > R1 **1/4** ✗ · (3) bear year no worse than R1 −1 pp: BTC21 -45.3 vs -36.2 ✗,
SOL -71.9 vs -36.7 ✗, BTC14 -60.2 = -60.2 ✓ → **FAIL on all three parts.** Same at 0.40% (net 1/4). 4h (reported only): net 2/4 (ETH, BTC14), BTC21 +31.6% vs +60.1%.
- **Deciding trades (L-047):** ONE event decides it — the 2022-05-04 entry just before the LUNA crash, on all three 2021-24 coins. R1 took the exit signal the next day
  (BTC -3.6%, ETH -5.4%, SOL -6.0%); R9 ignored it (inside 2 days) and the next exit signal came weeks later: BTC -23.8% (to 06-01), ETH -38.8% (to 05-26),
  SOL **-58.3%** (to 06-07, MAE -64%). Second: 2022-06-06 entry before the June capitulation (BTC -12.9% vs -6.5%; ETH -16.7% vs -8.4%). BTC14: 2014-09-16
  (-34.9% vs -25.5%) and 2017-01-05 (-26.6% vs -16.7%). BTC21 passes net only because of 2021-01-02 (+71.4% vs R1 -3.5%) and 2022-12-13 (+24.2% vs +0.3%).
  Held-through trades sum: BTC21 +47%, ETH -72%, SOL -46%, BTC14 -63% (net % per trade, 11/5/2/15 trades).
- Why my disclosed in-sample peek did not rescue it: R1's <2-day trades are small losers ONLY BECAUSE the fast exit cut them; removing the exit turns some of them into
  the biggest losers of the card. The fast exit is the strategy's only stop (R2: "opposite signal acts as a natural stop").
- Round line: Observed trades fell only 2-10% (61 vs 68 on BTC) while three ignored first-day exits became -24/-39/-58% losses in May 2022 → Learned on a no-stop
  system the early opposite signal IS the stop; a minimum hold removes the stop exactly when the entry was wrong (crash starts), and saves little in fees →
  Changed 2-day minimum hold before exits → Net realistic +129.9% vs R1 +107.9% (Δ +22.0 pp, BTC 1h(3h)); ETH +417.7% vs +673.0% (Δ -255 pp); SOL +299.8% vs +674.1% (Δ -374 pp)
  → **Drop (fails 3/3 parts).** No independent review needed (not a candidate). Leader unchanged: R1 native.

### Status after this session
- Leader unchanged: **R1 native 1h(3h)**; at REALISTIC cost: BTC21 +107.9% (B&H +222.4%, so BELOW B&H), ETH +673.0%, SOL +674.1%, BTC14 +289.8%. R5 stays candidate (4h).
- "Fewer trades" via the exit timing does not work on this card: R5/R7 cut trades by holding in bull (higher DD), R9 by a min hold (loses the stop). Remaining
  fee levers that keep the fast exit: fewer ENTRIES (e.g. a higher ATR multiple for entry only), or position size. Not run; needs its own pre-registration.
- Multiple-testing count: +1 version (R9) × 2 TFs × 4 markets × 2 costs → card total 16 configurations.

## Proposed records (for the lead — no ID numbers assigned)
### Proposed lessons
- FT-VOLSYS · R9 · 2-day minimum hold before honouring an exit: trades -2 to -10% only; the 2022-05-04 (pre-LUNA) first-day exits were ignored and became BTC -24%, ETH -39%,
  SOL -58% (R1 -4/-5/-6%); realistic net beat R1 1/4, bear year worse 2/3 · On a no-stop reversal-exit system the earliest opposite signal is the stop; do not delay
  or filter it to save fees — cut fees on the entry side or by size instead · exits / fees / stops
- FT-VOLSYS · R9 · The <2-day R1 trades looked like a cheap fee drain (30/273, small losers) but were small only because the fast exit cut them · A trade group's
  outcome under the current exit says nothing about its outcome without that exit; in-sample "these trades lose" peeks are not evidence for removing the exit · process / test design
### Proposed scorecard rows (round, market, TF, net realistic 0.80% [0.40%], vs, decision)
- VOLSYS R9 min-hold 2d BTC21 1h(3h) +129.9% [+273.9%] vs R1 +107.9% [+257.4%] → fail pre-reg (net 1/4, ret/DD 1/4, bear yr 1/3) → drop; ETH +417.7% vs +673.0%;
  SOL +299.8% vs +674.1%; BTC14 +196.1% vs +289.8%
### Proposed ingredients.csv rows
- Minimum hold before exit (2 days),FTX-VOLSYS R9,3h volatility entries with opposite-signal exit (no stop),—,hurt 3/4 (realistic net); bear yr worse 2/3; removes the natural stop,SOL 1h(3h) realistic +674% -> +300%,(new lesson)

---
## Independent review (2026-12-17): MORE ROUNDS (max one, pre-registered) — research/reviews/REVIEW-VOLSYS-R1-2026-12-17.md
RESTATEMENT (lead): withdraw "strongest starting point; beats buy & hold on ETH/SOL". Accepted framing: **VolatilitySystem R1 is 2022 crash protection that
trails buy & hold in bull years** (2022 BTC -36/-64, ETH +13/-68, SOL -36/-94; 2023-24 trails B&H on every coin). Without its single best trade: ETH +250% vs B&H
+352%, SOL +164% vs +370%; without the best 3, BTC21/SOL/BTC14 lose. Knife-edge: starting the 3h buckets at 01:00 or 02:00 UTC instead of 00:00 gives BTC21 +26% / -23%
(R1 +108% at realistic cost); no parameter plateau in 29 variants. No lookahead (independent rebuild: 0 mismatches). Realistic-cost MTM DD 55.5-64.9%; no stop
(worst trade -25%, worst in-trade drop -43%). Source added 2023-01-08 (after 2021-22 data existed).
Allowed next round R10 (reviewer's pre-registration, adopted as is): three 1/3-size copies on 00/01/02 UTC bucket starts, realistic cost. Pass = beats R1 on net
AND hourly ret/DD in ≥3 of 4 markets AND stays positive ex-best-trade in ≥3 of 4. Fail → park VolSys as a bear-protection ingredient, move on.
If pass: freeze, run 2025 once (semi-blind), and build a 1h live feed + engine before any PAPER.

---
## R10 (2026-12-17) — phase ensemble: three 1/3-size copies of R1 on 00:00 / 01:00 / 02:00 UTC 3h bucket starts (reviewer's pre-registration, adopted as is)
### PRE-REGISTRATION (written BEFORE any R10 result; copied from the review section above / lead's task)
- **Version:** R1 rule unchanged (2×ATR14 Wilder on 3h bars, close_change > atr.shift(1) enter, −close_change > atr.shift(1) exit, long-only, no stop, no ROI,
  fills at next 1h open, 99% of the copy's own equity). Only change: three copies whose 3h buckets start at 00:00, 01:00 and 02:00 UTC
  (copy 0 = R1 exactly). Bucket value visible on the 1h candle that closes at the bucket end (same timing as R1 / technical 1.5).
- **Portfolio:** $1,000 start, each copy gets $333.33 and compounds on its own; **no rebalancing between copies**. Portfolio equity = sum of the three.
- **Cost:** realistic **0.80% per side** on every fill = headline; 0.40% shown too (not used for the verdict).
- **Markets:** BTC/ETH 2021-01-01→2025-01-01, SOL 2021-06-17→2025-01-01 (data start, as R1), BTC 2014-01-01→2021-01-01. Never 2025/2026.
- **Hourly MTM:** each copy marked every 1h close (cash + qty×close, before exit fee); DD on the summed curve. R1 measured the same way.
- **Ex-best-trade (pre-stated definition):** the "largest-contributing trade" = the one trade (across all three copies) whose removal lowers the portfolio's final
  net the most; removal = that copy compounds as if the trade had a 0% result (no fees either). Reported for R1 the same way (its best trade).
- **PASS rule (all three, realistic cost):** (1) portfolio net > R1 net in ≥3 of 4 markets AND (2) portfolio hourly MTM ret/DD > R1 hourly ret/DD in ≥3 of 4
  markets AND (3) portfolio net ex-best-trade > 0 in ≥3 of 4 markets. Fail any → FAIL → park VolSys as a bear-protection ingredient, move on.
  (Reviewer's original also had "2022 no worse than R1 by >5 pp"; the lead adopted the rule above — 2022 is reported, not tested.)
- If pass: freeze, run 2025 once (semi-blind), build 1h live feed + engine before any PAPER. Run ONCE. No other variants.

### Results (run ONCE after the pre-registration above; `python3 tools/volsys_r10.py`, ~1.4 s). Files: cards/volsys_r10_table.csv, cards/volsys_r10_trades.csv (realistic, per copy)
Engine checks (asserted in the script): copy 00:00 signals identical to volsys_sim.signals in all 4 markets; R1 trades and net reproduce volsys_sim.run at both costs
(BTC21 68 trades, +107.9% realistic). R1 hourly MTM DD here 55.7-65.1% (reviewer's hourly figures).
| Market | Trades per copy 00/01/02 | **Net real R10** (R1) | Net 0.40% R10 (R1) | 1h MTM DD real R10 (R1) | **Ret/DD R10** (R1) | **Ex-best R10** (R1) | Removed trade | Bull / Side / Bear R10 (R1; B&H) | Bear yr R10 (R1; B&H) | 2023 R10 (B&H) | 2024 R10 (R1; B&H) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC 21-24 | 68/82/68 | **+37.1%** (+107.9) | +144.2 (+257.4) | 58.8% (56.5) | **0.63** (1.91) | **+14.8** (+41.2) | 00:00 2021-01-29 +47.7% | +4/+87/-30 (+19/+114/-18; +78/+221/-44) | 2022 -44.3 (-35.6; -64.2) | +52.4 (+155.6) | +3.5 (+35.8; +121.0) |
| ETH 21-24 | 54/60/59 | **+429.8%** (+673.0) | +732.5 (+1088.7) | 53.3% (55.7) | **8.06** (12.08) | **+288.7** (+249.6) | 00:00 2021-01-02 +122.3% | +224/+15/+42 (+289/+35/+47; +477/+7/-27) | 2022 -3.0 (+12.6; -67.5) | +0.1 (+91.0) | -2.2 (+20.6; +46.1) |
| SOL 21-24 | 41/36/42 | **+1,133.8%** (+674.1) | +1604.9 (+973.2) | 63.1% (61.7) | **17.97** (10.93) | **+574.1** (+163.5) | 02:00 2021-07-21 +349.1% | +231/+304/-8 (+123/+275/-8; +341/+227/-67) | 2022 -41.1 (-36.3; -94.1) | +342.2 (+922.6) | +17.2 (+0.8; +85.5) |
| BTC 14-20 | 110/108/114 | **+398.6%** (+289.8) | +1094.1 (+836.4) | 66.3% (65.1) | **6.01** (4.45) | **+254.4** (+105.0) | 01:00 2017-04-26 +106.1% | +962/-31/-32 (+763/-44/-20; +4634/+37/-39) | 2018 -51.2 (-59.6; -73.6) | — | — |
Buy & hold: BTC21 +222.4% · ETH +352.1% · SOL +369.7% · BTC14 +3,828.5%. Bull/Side/Bear = compounded return on days of that regime (daily close of the 1h MTM curve).
**Pre-registered test (realistic 0.80%):** (1) net > R1 **2/4** (SOL, BTC14) ✗ · (2) hourly ret/DD > R1 **2/4** (SOL, BTC14) ✗ · (3) ex-best > 0 **4/4** ✓ → **FAIL.**
Same split at 0.40% (2/4, 2/4). 2022 (reported, not tested): worse than R1 on all three 2021-24 coins (-8.7 / -15.6 / -4.8 pp) — would also fail the reviewer's 5 pp rule on ETH and BTC.
- Reading: the ensemble averages the clock lottery, as intended — it lands between the phases: BTC21 and ETH are pulled DOWN by their weak 01:00 copy, SOL and BTC14 pulled UP
  by their strong 02:00/01:00 copy. R1 (00:00) was the lucky phase on BTC21/ETH and an unlucky one on SOL/BTC14; the "true" (phase-averaged) VolSys is
  +37% on BTC21 (vs B&H +222%) and +430% on ETH (above B&H +352% only because of 2021; 2022-24 ETH is roughly flat at -5%). 2024 trails B&H on every coin.
  Ex-best positive 4/4 is the one robust gain: the ensemble no longer rests on one trade in ETH/SOL (but each copy's best trade is still large).
- Round line: Observed R1's result depends on which UTC hour the 3h buckets start (BTC21 +108/+26/-23%) → Learned averaging the three phases removes that luck, but the
  average sits well below R1 on BTC21 and ETH; R1's headline was partly a lucky phase → Changed three 1/3-size copies on 00/01/02 UTC buckets → Net realistic
  +37.1% vs R1 +107.9% (Δ -70.8 pp, BTC 1h(3h)); ETH +429.8% vs +673.0%; SOL +1,133.8% vs +674.1%; BTC14 +398.6% vs +289.8% → **FAIL (2/4, 2/4, 4/4)**
  → per pre-registration: **park VolSys as a bear-protection ingredient** (2022 loss about half of B&H; trails B&H in 2023-24), no more dev tuning, move to the next card.
- Multiple-testing count: +1 version (R10) × 4 markets × 2 costs (+3 phases inside) → card total 17 versions-configs; no 2025/2026 data touched.

### Proposed lessons (for the lead — no IDs)
- FT-VOLSYS · R10 · Phase ensemble (00/01/02 UTC 3h buckets, 1/3 each) vs R1: net 2/4 better (SOL +1,134 vs +674, BTC14 +399 vs +290), 2/4 worse (BTC21 +37 vs +108,
  ETH +430 vs +673); ex-best-trade positive 4/4 · Report the phase-averaged result as the strategy's honest number for any resampled-signal card; a single-phase
  headline that beats the average is luck, not edge (extends L-069) · process / robustness
- FT-VOLSYS · R10 · Averaging phases fixed one-trade dependence (ex-best +15/+289/+574/+254) but not the core gap: 2024 trails B&H on all coins (+3.5/-2.2/+17 vs +121/+46/+86),
  2022 slightly worse than R1 · A fast volatility-breakout long with opposite-signal exit is a bear-year shield, not a bull-year return engine; use it as a
  portfolio component, not a standalone alpha · strategy design / regimes

# FT-03 SUPERTREND — improvement rounds

Card #2 in research/strategy_queue.md. Opened 2026-12-17 (overnight scheduled session, Claude lead).

## Stage 0 · Intake
- **Source:** freqtrade-strategies `user_data/strategies/Supertrend.py` at commit 0e5ccccd543c2b1311b6efe829f419237cb5a26f (the link the Strategy Bible queue cites).
  Author @juankysoriano (credited in header). Licence GPL-3.0 (per queue). F-variant (long/short futures) noted, not used.
- **Bible access:** the HIVE Strategy Bible repo (HIVE717/HIVE-alpha-claude-benchmark, branch docs/alpha-intelligence-source-library) was **not readable**
  from this scheduled run (GitHub access for that repo is not enabled for the session). The Bible's FT-03 card text was therefore not re-read; rules below
  are from the pinned upstream source file itself, which the queue says "runs as-is". Card status per queue: "Reviewed · On hold — pin ATR seed, bands and flips".
- **Original rules (unchanged, long only, 1h native):**
  - Entry: three Supertrend directions all "up" on the completed candle — (multiplier 4, period 8), (7, 9), (1, 8) — and volume > 0.
  - Exit signal: three Supertrends all "down" — (1, 16), (3, 18), (6, 18).
  - ROI table (minutes → min profit incl. fees): 0 → 8.7%, 372 → 5.8%, 861 → 2.9%, 2221 → 0%.
  - Stoploss -26.5%; trailing stop on: trails 26.5% below the high, tightening to 5% once profit > 14.4%.
  - Startup 199 candles. Supertrend = `technical.indicators.supertrend` (ATR = simple mean of true range; standard band-carry and flip logic).
- **Pinned (the card's on-hold item):** ATR seed = TA-Lib TRANGE (first bar NaN) + simple rolling mean; bands and flips ported 1:1 from
  technical 1.5 (installed with Freqtrade 2026.11) into alpha/tools/supertrend_sim.py.
- **Known risk from the source header:** parameters were hyperopted on 1h data from 2021 onward (ShortTradeDurHyperOptLoss) — i.e. *inside* our
  development window. R1 is in-sample for the source author; that makes a weak R1 more telling, not less.

## Engine
alpha/tools/supertrend_sim.py (turtle_sim pattern; runs in ~1 s per case on the laptop VM). Fills at next open; ROI exits at the ROI price clipped to the
candle (Freqtrade rule); stop for a candle = the one known at its open; stop fills at the worst 1-minute low after the cross and pay 0.80% (HIVE R6
standard). One position, 99% of equity, $1,000 start, closed-trade drawdown.
**Freqtrade cross-check (cloud workspace, Freqtrade 2026.11, unchanged Supertrend.py, BTC/USD, 2021-2024, 0.40%):**
| Case | Freqtrade | supertrend_sim | Difference |
|---|---|---|---|
| BTC 1h | 448 trades, -91.4%, DD 94.1%; exits ROI 285 / signal 162 / force 1 | 447 trades, -91.1%, DD 93.9%; ROI 285 / signal 161 / end 1 | +0.3 pp, 1 trade |
| BTC 1d | 121 trades, -25.4%, DD 39.7%; ROI 114 / trailing 3 / signal 3 / force 1 | 121 trades, -26.5%, DD 40.1%; same exit mix | -1.1 pp (stop slippage + 0.80% stop fee) |
Freqtrade counts the ~0% ROI exits as wins (BTC 1h 232 W). Here W = net ≥ +0.1%, BE = |net| < 0.1%, L = rest.

## R1 · Baseline (unchanged source rules), development 2021-01-01 → 2024-12-31 (SOL from 2021-06-17)
Table: supertrend_R1_table.csv · trades: supertrend_R1_trades.csv · charts: supertrend_R1_BTC.png, _ETH.png, _SOL.png
| Market | TF | Trades | W / L / BE | Avg days | Gross | Fees | Net 0.40% | Net 0.80% | Max DD | Ret/DD | Buy & hold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC | 1d | 121 | 46 / 7 / 68 | 6.1 | +$627 | $892 | **-26.5%** | -59.0% | 40.1% | -0.66 | +217.6% |
| BTC | 4h | 242 | 94 / 42 / 106 | 2.6 | +$657 | $1,267 | -61.1% | -88.9% | 69.7% | -0.88 | +217.6% |
| BTC | 1h | 447 | 160 / 162 / 125 | 1.5 | +$412 | $1,323 | -91.1% | -99.3% | 93.9% | -0.97 | +217.6% |
| ETH | 1d | 133 | 56 / 13 / 64 | 5.0 | -$376 | $477 | -85.3% | -93.2% | 88.1% | -0.97 | +345.0% |
| ETH | 4h | 263 | 119 / 35 / 109 | 2.5 | +$442 | $1,123 | -68.1% | -96.4% | 81.6% | -0.83 | +345.0% |
| ETH | 1h | 487 | 208 / 175 / 104 | 1.4 | +$930 | $1,878 | -94.9% | -99.7% | 96.8% | -0.98 | +345.0% |
| SOL | 1d* | 80 | 44 / 9 / 27 | 5.6 | -$222 | $379 | -60.1% | -67.2% | 69.2% | -0.87 | +4.7%* |
| SOL | 4h | 264 | 156 / 31 / 77 | 2.4 | +$3,025 | $2,909 | **+11.6%** | -75.5% | 91.8% | 0.13 | +680.7% |
| SOL | 1h | 463 | 242 / 135 / 86 | 1.3 | +$1,906 | $2,766 | -86.0% | -99.4% | 96.1% | -0.89 | +547.8% |
*SOL 1d needs 199 warm-up days, so it trades only from 2022-01 (B&H over the same window).
- 17 of 18 cases lose; the only positive one (SOL 4h at 0.40%, +11.6%) has a 92% drawdown and turns to -75.5% at 0.80%. Every case trails buy & hold by 200-650 pp.
- Fees are larger than gross profit in 8 of 9 cases at 0.40%: 80-490 trades in 4 years with a profit target of a few %.
- Round line: Observed all 9 market/timeframe cases lose after costs (best SOL 4h +11.6% with 92% DD; native 1h -86% to -95%) → Learned the source's
  fast-ROI design (hyperopted for a cheap-fee venue) cannot pay a 0.8-1.6% round trip → Changed nothing (baseline) → Net -26.5% (BTC 1d) / -91.1% (BTC 1h)
  vs buy & hold +217.6% (Δ -244 / -309 pp) → Keep as reference; explain in R2.

## R2 · Explain (analysis only, Δ N/A) — 0.40% runs, all 3 coins × 3 timeframes
- **Wins vs losses (shape):** mean win +3.4% (1h) to +3.8% (1d); mean loss -5.6% (1h), -12.7% (4h), -25.4% (1d). 315/292/159 trades (1h/4h/1d) end at ~0%
  on the 0% ROI step. Capped upside, uncapped downside.
- **By exit:** ROI exits are the only profitable bucket (e.g. BTC 1h: 285 exits, +1.5% avg); Supertrend exit signals average -4% (1h) to -19% (1d);
  trailing/stop exits average -26% to -30% (on 1d the 26.5% trail is the real exit for losers).
- **Misses (big up-moves ≥30%, list from Turtle R7, 1d):** Supertrend is usually *in* the move (held 67-90% of the days of the BTC 2021 and 2022-24
  trends) but the ROI table sells after a few %. BTC 2022-11 → 2024-12 (+574%): 77 trades, compounded **-1.9%** (Turtle R5 captured +242%).
  ETH 2021 H1 (+471%): 31 trades, -33.6%. Median over all moves: held 19% of move days on 1d, compounded 0%. After a 1d ROI exit, price ran a further
  +9.6% (median max in the next 10 days); 47% of ROI exits were followed by >+10%.
- **Fair skips:** SOL 2021 moves fall in the 199-bar warm-up (data artifact, as in Turtle R7); short spikes (3-16 days) are not entered — fair.
- **Context at decision time — new regime label (signal-day close):** on 1d, bear-regime entries average -2.6% per trade (23), bull -0.5% (272), chop 0.0% (39).
  On 4h: bull +0.0%, chop -0.1%, bear -0.7%. On 1h every regime is negative (bull -0.4%, chop -0.7%, bear -0.6%). By entry year the 2022 crash is worst on every TF
  (1d -5.6%/trade), but 2023-24 (bull) are also flat-to-negative. A regime gate would trim the bear losses but cannot fix a negative-skew exit.
- **Strongest explanation:** the exit stack (ROI 8.7% → 0% within ~37 h, plus a 26.5% trail) is the problem, not the entry: the three-Supertrend entry
  does sit in trends. **Counterexample:** SOL 4h is the only positive case — on SOL the 8.7% first-candle ROI is often hit immediately (high volatility),
  so the cap binds less; still a 92% drawdown.
- Round line: Observed winners capped at a few %, losers -6% to -28%, and the strategy in the market during big trends but selling early → Learned the ROI
  table is the leak; entry timing is acceptable; regime is a secondary factor → Changed nothing (analysis) → Δ N/A → **Test next (R3): remove the ROI table
  (exit only on the source's Supertrend exit signal + stop), one change vs R1, same dates/costs, all 9 cases.** R4 candidate: Turtle's 2xATR stop in place of -26.5%.

---
## Session 2026-12-17 morning (on-demand, Claude lead) — R3, R4, R5, R6
Engine: supertrend_sim.py gained `use_roi` and `atr_k` switches (R1 still reproduces: BTC 1d 121 trades, -26.5%). Script: tools/st_r3_r5.py.
Tables: supertrend_R3_R5_table.csv, supertrend_R6_table.csv (+ trades). Development 2021-2024 only; realistic stops; 0.40% (0.80% in tables).

| Market | R1 original | R3 no ROI | R4 R3+2xATR stop | R5 R4+skip-bear | R6 R3+skip-bear | Buy & hold |
|---|---|---|---|---|---|---|
| BTC 1d | -26.5% | **+168.7%** (16W/8L, 32d, DD 27.9) | +8.1% | +2.3% | +154.3% (DD 27.9) | +217.6% |
| BTC 4h | -61.1% | -3.2% | -46.6% | -29.8% | +1.3% | |
| BTC 1h | -91.1% | -14.2% | -95.0% | -90.5% | +16.9% | |
| ETH 1d | -85.3% | -52.7% | -23.1% | -27.8% | -36.6% | +345.0% |
| ETH 4h | -68.1% | -17.1% | -36.2% | -40.3% | -22.8% | |
| ETH 1h | -94.9% | -65.1% | -98.0% | -95.8% | -71.2% | |
| SOL 1d | -60.1% | -33.1% | -15.6% | -22.6% | -31.5% | |
| SOL 4h | +11.6% | +132.6% (DD 88) | -61.6% | -32.5% | **+298.8%** (39W/22L, 7d, DD 74) | +680.7% |
| SOL 1h | -86.0% | +9.0% | -84.6% | -73.8% | +112.4% (DD 74) | |

## R3 · One change vs R1: remove the ROI table (exit on the source's Supertrend exit signal or the source's stop/trail)
- Observed better in **9 of 9** cases at 0.40% (and 9/9 at 0.80%); trades fall 3-5x (BTC 1d 121 → 24), average hold 6 → 32 days on BTC 1d, drawdown lower in 9/9.
- Round line: Observed every case improves once winners can run → Learned the R2 diagnosis was right: the fast ROI table was the leak, the entry is fine
  → Changed ROI table removed → Net +168.7% vs -26.5% (Δ +195.2 pp, BTC 1d) → **Keep. New base.** Still below buy & hold on every coin except relative DD.

## R4 · One change vs R3: Turtle's 2xATR(14) initial stop instead of the -26.5% stop (ingredient transfer test)
- Observed worse in 7 of 9 (better only ETH/SOL 1d). [Corrected 2026-12-17: originally written as "6 of 9"; error caught by DOTS (cross-model reviewer, qualification T3).] Intraday ATR is tiny, so 2xATR on 1h/4h sits inside normal noise: BTC 1h 227 stop-outs.
  Even on BTC 1d it cut +168.7% to +8.1% (19 stop-outs): Supertrend enters after the flip, when price is already extended, so a tight stop gets hit on pullbacks.
- Round line: Observed the Turtle stop hurts Supertrend on 7/9 cases → Learned an ingredient transfers only under the conditions where it was proven
  (daily breakout entries); entries that buy extension need room → Changed -26.5% stop → 2xATR → Net +8.1% vs +168.7% (Δ -160.6 pp, BTC 1d) → **Drop.**
- R5 (R4 + skip-bear) stacked on a dropped base → recorded for completeness, **dropped**.

## R6 · One change vs R3: skip new entries in the bear regime (Turtle R13 ingredient)
- Observed better than R3 in 6 of 9 (big on SOL 4h +298.8% vs +132.6%, SOL 1h +112.4% vs +9.0%, BTC 1h +16.9% vs -14.2%); worse on BTC 1d (-14.4 pp),
  ETH 4h and ETH 1h. Drawdown lower or equal in 7/9.
- Round line: Observed the regime gate helps most cases but not the best one (BTC 1d) → Learned the regime ingredient transfers better than the stop
  (it targets the environment, not the trade mechanics) → Changed skip-bear gate → Net +154.3% vs +168.7% (Δ -14.4 pp, BTC 1d); +298.8% vs +132.6% (SOL 4h)
  → **Keep as candidate alongside R3**; next decide by market/timeframe, after an exit study.
Next ideas: R7 MISSED (does R3 now ride trends? compare with Turtle R13 on the same moves); exit study (the 26.5% trail is the main exit now: 20-59 per case);
choose the timeframe per coin only via a pre-stated rule, not by picking the best cell (9 cells = luck risk).

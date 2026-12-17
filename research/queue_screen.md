# HIVE Alpha · Queue screen with the recipe book (paper screen, no backtests)

**Prepared 2026-12-17 by the Strategy Library Analyst (subagent, Claude lead).** Read-only screen of the ranked queue in `research/strategy_queue.md` against `lessons.csv` (L-001..L-052) and `research/ingredients.csv`. **No backtest, signal count or engine run was done.** Trade counts are judgment estimates from timeframe and rule selectivity. Nothing here changes a card, scorecard, PAPER or LIVE setting.
Machine-readable table: `research/queue_screen.csv` (one row per card, with scores, the source file and the first 12 hex of the SHA-256 of the file read).

**Sources read**
- Freqtrade: `freqtrade/freqtrade-strategies`, cloned read-only in the cloud workspace at the pinned commit **0e5ccccd543c2b1311b6efe829f419237cb5a26f** (`git log -1` confirmed). Every Freqtrade row below comes from reading `minimal_roi`, `stoploss`, trailing settings, `buy_params`/`sell_params`, `custom_exit` and the entry and exit code in the file. Nothing was executed except one pandas check of how an empty `.loc[()]` behaves (it sets no rows).
- Daily Stock Analysis (DSA) YAMLs at commit `3bf82d42e494e0a52aeadf400747746a4e947c97`, fetched from raw.githubusercontent.com: `bollinger_squeeze.yaml`, `rsi_mean_reversion.yaml` and `vcp_breakout.yaml`.
- YT-QM-01 and YT-AV-01 have no code. They are screened from the queue's description only.
- Skipped because they are already done: Turtle (DSX-TURTLE-DONCHIAN), Supertrend (FT-03) and Volatility System (FTX-VOLATILITYSYSTEM).

**Data we hold:** Kraken BTC/ETH/SOL-USD at 1m, 5m, 15m, 1h, 4h, 12h and 1d (`kraken_ohlcvt/`). There is no order book, no funding, no Fear & Greed index and no ETH/BTC pair. ETH/BTC could be derived from ETHUSD and XBTUSD if a card ever needed it.

## How each card was scored (0-2 per criterion, plus a recipe adjustment)
| Criterion | 2 | 1 | 0 | Lessons |
|---|---|---|---|---|
| Profit cap | none in source | removable ROI or target | structural cap (time exit, ROI is the only exit, tight trail) | L-017/L-019/L-027/L-034 |
| Entry type | early breakout | mid trend cross, or guarded mean reversion | late confirmation, or unguarded falling knife | L-030/L-031/L-036 |
| Cost | ≤15 trades/yr/pair | 15-40 | >40 (drag above 64%/yr at a 1.6% taker round trip) | L-001/L-051/L-052 |
| Bear behaviour | built-in protection | unknown; gate maybe | loses in bear, and MR at short timeframes | L-012/L-021/L-035 |
| Data fit | OHLCV, single pair | adaptation needed | unavailable data | — |
| Determinism | exact code, not hyperopt | hyperopt or prompt translation | degenerate or logic bug | — |
| Novelty vs HIVE runs | new style | partial overlap | duplicate of a tested rule | — |

The recipe adjustment is −1 when a lesson directly contradicts the card (for example L-002 against short-timeframe mean reversion), −2 for a data-mined choice (L-041), and +1 when a proven ingredient transfers under its proven conditions (L-020).
"Cost drag" is estimated trades per year × 1.6% (0.80% taker per side). It is simple arithmetic, not compounded.

## Ranked screen (23 cards)
| Rank | Q# | Card | TF | Cap? | Stop | Entry | Trades/yr/pair | Drag %/yr | Score | One line |
|---:|---:|---|---|---|---|---|---|---|---:|---|
| 1 | 4 | DSX-BOLLINGER-SQUEEZE | 1d | 2R target (removable) | 2×ATR + ATR trail | early breakout | 3-8 | 5-13 | 11 | Early daily breakout with few trades. The Turtle recipe transfers under the exact conditions it was proven in. |
| 2 | 12 | DSX-RSI-MEAN-REVERSION | 1d | BB-mid target (the MR edge) | 2×ATR / swing low | guarded MR | 4-10 | 6-16 | 11 | The only card aimed at our known hole: Turtle and VolSys lose in chop. It has its own bear veto. |
| 3 | 11 | FTX-AWESOMEMACD | 1h (4h, 1d) | ROI +10% | −25% | momentum, mid | 30-60 (1h) / 10-20 (4h) | 48-96 / 16-32 | 10 | Exact code that runs today. One removable cap turns it into an opposite-signal system like VolSys. |
| 4 | 13 | DSX-VCP-BREAKOUT | 1d | none | contraction low / 2×ATR | early breakout | 0-6 | 0-10 | 10 | Good recipe fit, but too few trades to judge alone (L-047). Run it as a variant of #1. |
| 5 | 5 | FTX-HLHB | 4h | trail 1.17% after +1.86% (≈ +0.7% cap) | −32% | double-cross confirm | 5-15 | 8-24 | 9 | Cheap to trade, but once the caps are removed its signal exit almost never fires. |
| 6 | 9 | YT-QM-01 | 1d + 5m | partial TP at 3-5 days | day low | early breakout | 0-12 | 0-19 | 9 | Discretionary. Its partial TP is an anti-ingredient (L-027). |
| 7 | 7 | FTX-AVERAGESTRATEGY (+Reinforced) | 4h | ROI 50% (no cap) | −20% | EMA 8/21 cross | 20-35 | 32-56 | 8 | Passes L-034, but it is near the EMA20/50 4h baseline, which made −2% at 0.80%. |
| 8 | 27 | FTX-FSAMPLESTRATEGY | 1h | ROI 100% (no cap) | −5% | MR turn | 30-60 | 48-96 | 8 | Uncapped, but it is a template mean-reversion rule at 1h (L-002). |
| 9 | 15 | FTX-TDSEQUENTIAL | 1h | none | −5% | falling-knife exhaustion | 30-80 | 48-128 | 7 | Uncapped, but its entry type and its 5% stop under a stretched entry are both recipe warnings. |
| 10 | 10 | FTX-FADXSMA (+AdxSmas) | 1h | ROI 5-10% | −5% | late (ADX>30 at cross) | 20-40 | 32-64 | 7 | Late entry, and an ADX<30 exit that cuts mature trends. |
| 11 | 17 | FTX-ADXMOMENTUM | 1h | **ROI +1%** | −25% | state (late) | 100-200 as shipped | 160-320 | 7 | R1 is a foregone fee loss. Only the uncapped R3 is of interest. |
| 12 | 25 | FTX-PATTERNRECOGNITION | 1d | ROI→0 at 33 days + trail 3.2% | −28.8% | CDLHIGHWAVE −100 | 10-25 | 16-40 | 7 | Daily and cheap, but the pattern was data-mined by hyperopt from about 60 patterns. |
| 13 | 16 | YT-AV-01 | 5m | flatten at session end | ATR | early intraday | 120-240 | 190-380 | 7 | Take its efficiency-ratio filter, not the strategy. |
| 14 | 19 | FTX-MULTIMA | 4h | ROI→0 at ~53h | −34.5% | full MA stack (late) | 10-30 | 16-48 | 5 | Late entry. TEMA(748) needs about a year of warmup. |
| 15 | 18 | FTX-TRENDFOLLOWING | 5m | ROI 15→5% in 1h | −26.5% | EMA20 cross | 300+ (5m) | — | 5 | **Exit logic bug** (see below). |
| 16 | 8 | FT-02 TrendRider | 1h | **24h hard time exit**, ROI→0 at 12.7h | −6% | mixed | 80-200 | 128-320 | 4 | Structurally a capped short-hold scalper. Its hyperopt may have seen 2025 data. |
| 17 | 14 | FTX-FOTT | 1h | ROI caps (typo 75%) | −26.5% | late flip | 50-150 | 80-240 | 4 | A Supertrend clone with an O(n²) loop. |
| 18 | 20 | FTX-HERACLES | 4h | ROI is the only exit | −25.6% | frequent | 30-60 | 48-96 | 4 | A pure ROI machine and hyperopt artifact. |
| 19 | 22 | FTX-CLUC family | 5m | ROI +1% | −5% | MR in downtrend | 200-400 | 320-640 | 4 | Fees kill it. |
| 20 | 26 | FTX-SWINGHIGHTOSKY | 15m | breakeven after 4h | −34% | deep oversold | 60-150 | 96-240 | 4 | Worst skew: a breakeven cap with a 34% stop. |
| 21 | 21 | FTX-BANDTASTIC | 15m | ROI→0 at 9.4h | −34.5% | 1σ dip | 150-300 | 240-480 | 3 | Fees kill it. |
| 22 | 24 | FT-04 UniversalMACD | 5m | ROI→0 at 2.7h; no signal exit | −31.8% | dip | 200-400 | 320-640 | 3 | **Inverted sell band** (see below). |
| 23 | 23 | FTX-MABSTRA | 4h | ROI is the effective exit | −12.8% | always true | churn | — | 2 | **Degenerate. Do not test.** |

## Findings that correct the queue or the intake (from the source code)
1. **UniversalMACD exit never fires.** `sell_umacd_min = -0.00707` is greater than `sell_umacd_max = -0.02323`, so `between(min, max)` is always False. Exits come only from ROI (+21.3% falling to 0 after 164 minutes) or the −31.8% stop. The queue described it as a "band" exit.
2. **mabStra is degenerate.** The entry band [0.295, 2.254] on SMA ratios is true almost every bar. The exit needs a ratio above 2.814 *and* below 1.546, which is impossible. It behaves as "always long, sold by ROI and re-bought on the next candle".
3. **TrendFollowingStrategy's long exit is effectively broken.** It needs the close to cross *below* EMA20 while OBV rises. OBV rises only on an up-close, so this is very rare. Exits are therefore ROI, trailing stop or stop-loss.
4. **PatternRecognition is not degenerate as shipped.** `buy_params` sets `CDLHIGHWAVE == -100`, so the queue's "`buy_vol1=0` default" note applies only to the class default. The pattern was picked by hyperopt (multiple-testing risk, L-041). Its `exit_long` uses an empty `.loc[()]` that sets no rows, so there is no signal exit.
5. **SwingHighToSky as shipped is not "CCI20<100 and RSI26<30".** `buy_params` gives CCI72 < −175, and the RSI36 < 90 condition is always true. The exit needs CCI66 > −106 and RSI45 > 88.
6. **HLHB's RSI uses "hl2" = (open+close)/2**, not (high+low)/2. Both entry and exit need two crosses on the same bar.
7. **TrendRider has a hard 24h time exit** (`custom_exit`: cascade at 2/4/8/16h, then `time_exit_24h`) on top of ROI decaying to 0 after 12.7h. Its parameters were hyperopted on 2026-03-23, so they may include 2025 data. That would contaminate any 2025 semi-blind check for this card.
8. **FOtt's hyperopt comment is copied from Supertrend's** (`--strategy Supertrend`). It contains the 75% ROI typo the queue already flagged, and `ott()` loops over the whole frame for every row (O(n²)), so 1h runs will be slow.
9. **AwesomeMacd computes ADX but never uses it.** This is harmless and recorded for the card.

## Recipe-book summary of the queue
- **Profit caps are the norm.** 15 of the 18 Freqtrade cards screened ship a fast ROI table, a tight trail, a time exit or an ROI-only exit (L-017 pattern). Only 3 let winners run: AverageStrategy (50%), FSample (100%) and TDSequential (500%), plus the VolSys already tested. Of those, only AverageStrategy pairs no cap with a trend entry, and it is close to the baseline we already ran.
- **Cost:** 10 of 23 cards are estimated above 40 trades/yr/pair at their native timeframe even at the low end of the range, and 4 more reach that at the high end. Above 40 trades the drag exceeds 64%/yr at taker cost. That rules them out under L-052 before any edge question.
- **Bear behaviour:** only the two DSA daily cards (#1, #2) and VCP carry their own trend guard. For everything else, R2 return-by-regime must come before a gate decision (L-035).

## Recommended next 3 cards and the head-start rounds to pre-register
All three use the standard plan. Development data is BTC/ETH 2021-01-01→2025-01-01, SOL 2021-06-17→2025-01-01, plus BTC 2014-01-01→2021-01-01 for extra history. Never use 2025 or 2026 data in development. The headline is at **realistic cost**: next-open fills are taker at 0.80% per side, and stops are filled at the 1-minute worst price plus 0.80% (L-006/L-052). Report mark-to-market drawdown (L-023), results by market type and year (2022 bear, 2024 steady, per the owner's choice), and the deciding trades next to every verdict (L-047). "Better" means net return at realistic cost AND mark-to-market ret/DD improve in at least 3 of 4 markets. If a round targets a specific weakness, pre-register it only on the markets where R2 shows that weakness (L-050).

### 1. DSX-BOLLINGER-SQUEEZE (daily volatility-compression breakout)
- **R0 freeze (lead sign-off needed; this is an Alpha adaptation, not a replay):**
  - Squeeze: the prior day's BB(20,2) bandwidth is below the 25th percentile of the prior 60 days.
  - Trigger: today's %B ≥ 0.80 and close > VWAP20 (rolling 20-day volume-weighted close).
  - Filters: volume ≥ 1.5 × the mean of the prior 5 days; ADX14 between 18 and 30 and above yesterday's ADX.
  - Fill at the next open.
  - Exits as in the source: initial stop at entry − 2×ATR14; ATR trail at highest high since entry − 2×ATR14, triggered on a close; 2R target.
  - Use one rule only and drop the `<8%` and "already broken out" OR-branches.
- **Timeframe pre-stated:** 1d primary, because band and bar breakouts belong on the daily scale (L-010/L-037). 4h is a check only. No per-coin timeframe picking.
- **R1:** the frozen rule unchanged.
- **R2:** explain. Cover the exit mix, return by regime, the share of stop-outs, and the **overlap with Turtle R13 entries** (same day ±1). If overlap is above 70%, stop: the card adds no diversification.
- **R3 (head start a, L-019/L-027):** remove the 2R target and keep the ATR trail. Expect it to help. This is the only cap in the source.
- **R4 (head start b, L-021, conditional on L-035):** apply the skip-bear SMA200 gate **only if** R2 shows negative bear-regime returns. Otherwise record "not applicable".
- **R5 (L-030 check, optional):** remove the ADX 18-30 filter. Same-bar filters are not delays, but L-030 found confirmation filters cut winners.
- **Do not pre-register:**
  - stop-width tuning (the Turtle stop budget is exhausted, L-048; if anything is tried, the 1.75× side away from the cliff, L-046);
  - maker entries (L-051);
  - strong-close margins (L-031).
- **Red flags:** prompt-to-rule translation; likely overlap with Turtle; few trades (3-8/yr/pair, so count events first, L-033).

### 2. DSX-RSI-MEAN-REVERSION (daily mean reversion with a falling-knife veto)
- **R0 freeze (lead sign-off needed):**
  - Veto: no entry when ADX14 ≥ 28 and −DI > +DI.
  - Setup: RSI6 < 30 on day t−1 and the low touched or broke the lower BB(20,2) within the last 3 days.
  - Trigger: on day t, RSI6 rises and the close is above the prior close (the source's "stop falling" turn).
  - Fill at the next open.
  - Exits: close ≥ BB mid (the first source target; VWAP20 is dropped as an OR-branch); initial stop at entry − 2×ATR14; exit on a close below that stop.
  - Drop the MFI, KDJ and OBV-divergence OR-branches.
- **Timeframe pre-stated:** 1d primary, 4h check. Mean reversion lost at 1h/4h with hundreds of trades (L-002), so 1d is the only timeframe that gives it a fair cost test.
- **R1:** the frozen rule unchanged.
- **R2:** explain. Report return on **sideways days vs buy & hold and vs Turtle R13 on the same days** (this is the card's purpose, L-024/L-026), plus the stop-out share and the 2022 result.
- **R3 (diversification test, pre-registered pass rule):** a 50/50 equal-risk combination of R13 and this card vs R13 alone. Pass if mark-to-market ret/DD improves in at least 3 of 4 markets **and** sideways-day return improves in at least 3 of 4. The pass rule must be able to fail (L-039): show R13 alone, the card alone and the combination under the same rule.
- **R4 (conditional):** stop placement, 2×ATR vs the source's other option (prior swing low), **only if** R2 shows that 50% or more of losers were stop-outs that later reached BB mid. L-036 says stretched entries need room.
- **Do not pre-register:**
  - removing the BB-mid target (L-027 is a trend-card lesson; for mean reversion the target is the edge);
  - the SMA200 gate on top of the built-in veto (they are redundant; if tested, replace the veto rather than add the gate).
- **Red flags:** L-002 is the strongest contrary evidence in the book; this is a prompt translation; trade counts are small.

### 3. FTX-AWESOMEMACD (exact Freqtrade code; momentum)
- **Source:** `user_data/strategies/berlinguyinca/AwesomeMacd.py` @0e5ccccd, SHA-256 prefix 8872b2351479.
  - Entry: MACD(12,26,9) > 0 and AO crosses above 0. AO is `qtpylib.awesome_oscillator`, SMA5 − SMA34 of the median price.
  - Exit: the mirror condition, MACD < 0 and AO crosses below 0.
  - `minimal_roi {"0": 0.1}`, `stoploss -0.25`, no trailing stop, long only.
- **Timeframes pre-stated:** native 1h primary, with 4h and 1d alongside as separate comparisons (as for VolSys). The rule family is an oscillator zero-cross, so no lesson fixes its timeframe (L-037).
- **R1:** unchanged, including ROI 10% and SL −25%. The expected result is the Supertrend R1 negative-skew pattern (L-017): small capped wins and big losses.
- **R2:** explain the exit mix (ROI vs signal vs stop), fees vs gross, trades per year, and return by regime and year.
- **R3 (head start a, L-019/L-027/L-034):** remove the ROI cap, so exits come only from the mirror signal and SL −25%. Same exit structure as VolSys R1. Expect it to help in 9 of 9 cases, as Supertrend R3 did.
- **R4 (head start b, L-021, conditional on L-035):** skip-bear gate only if R3's bear-regime return is negative.
- **Do not transfer:** the 2×ATR stop (the entry is a mid/late momentum confirmation, L-020/L-036), maker entries (L-051) or entry filters that delay (L-030).
- **Red flags:**
  - At 1h, an estimated 30-60 trades/yr/pair could cost 48-96%/yr. If R1 shows fees above 30% of gross on 1h, R3 should be judged on 4h as well, a timeframe that was pre-stated rather than chosen after the results.
  - The parameters are classic defaults (5/34, 12/26/9), not hyperopt values. That is good for overfit risk.

### Why not the others first
- **VCP (#4):** a near-variant of #1 with 0-6 trades a year. Fold it into #1's R2 overlap check.
- **HLHB (#5):** its caps are removable, but the exit then rarely fires. An exit decision would be an invented change.
- **AverageStrategy (#7):** passes the no-cap screen, but the HIVE EMA 4h baseline already made about −2% at 0.80% with fewer trades.
- **TrendRider:** the 24h hard exit, and possible 2025 contamination.
- **Ranks 14-23:** structural caps, fee load, or logic bugs.

## Proposed records
Proposed lessons (no IDs; for the lead to accept or reject):
- **Screen observation:** 15 of 18 screened Freqtrade cards ship a fast ROI table, a tight trail, a time exit or an ROI-only exit, and 10 of 23 screened cards are estimated above 40 trades/yr/pair even at the low end. The L-034 "no profit cap" screen plus a trade-count screen removes most of the Freqtrade queue before any run. **Lesson:** screen the source config (`minimal_roi`, trailing, `custom_exit`, `buy_params`) before writing a card, and expect community 5m-15m strategies to fail at Kraken taker costs. Applies to intake and all cards.
- **Code-reading observation:** the class `IntParameter` / `DecimalParameter` defaults differed from the shipped `buy_params` or `sell_params` in PatternRecognition and SwingHighToSky. In UniversalMACD and mabStra the shipped exit bands were inverted, so the exit can never fire. **Lesson:** describe a Freqtrade card from `buy_params`/`sell_params` plus the code, never from the class defaults or the intake summary, and test that every exit can fire before R1. Applies to intake and Freqtrade cards.
- **Contamination observation:** TrendRider's parameters were hyperopted on 2026-03-23. **Lesson:** record each source's optimisation date at intake. If it is later than the start of our validation year, that year is not blind for the card. Applies to holdout design.

Proposed ingredient-book note: under "Fixed take-profit", add that the DSA 2R target (Bollinger squeeze) is the next test of L-027 on a non-Turtle daily breakout.

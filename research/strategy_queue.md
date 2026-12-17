# HIVE Alpha: strategy test queue from the source library

**Prepared 2026-12-16 by the Strategy Library Analyst. This is a research queue, not a release.** No backtests were run. Nothing here changes a card, scorecard, PAPER or LIVE setting.

- **Library read:** local clone `hive-alpha-claude-benchmark`, branch `docs-lib`, commit `ae158085d59a320bd5094a2015492ce930a5f57d`. Files: `alpha-intelligence/README.md`, `intake-index.csv` (492 rows), `card-status.csv` (47 cards), `trial-index.csv` (3 trials), `backlog/*`, `research-notes/*`, `cards/*`, `scorecards/*`, `independent-research-reviews.md` and `improvement-playbook.md`.
- **Rules checked against the source:** I read all 68 Freqtrade strategy files at the intake's pinned commit `0e5ccccd543c2b1311b6efe829f419237cb5a26f` (cloned read-only, not executed), looking at timeframe, ROI, stoploss, trailing settings, shorting and the entry and exit code. I also fetched 10 Daily Stock Analysis strategy YAMLs at the pinned commit `3bf82d42…`. Where this file describes a rule, it comes from that source code, not from the intake's one-line summary.
- **Cost assumption:** Kraken Tier 1 is 0.40% maker and 0.80% taker per side, so a round trip costs 0.8–1.6% before slippage. HIVE's own SMA20 5m work found that a subset with positive gross P&L turned negative at 0.8% per side (`scorecards/AF-EXT-001-usd-context-v1.md`). That finding is the main reason this queue prefers 1h–1d holding periods.
- **Trade counts are estimates.** "est. N/pair/mo" is my judgment from the timeframe and how selective the rule is. It is not a measured count.

---

## 1. Census of the 492 intake rows

The buckets are defined as follows.

- **(a) Complete:** a full rule-based strategy with an entry plus an exit, ROI table or stop, runnable on crypto OHLCV.
- **(a\*) Lead:** a named strategy whose rules are not in the intake or not verified, so it cannot be tested yet.
- **(b) Ingredient:** an indicator, signal, filter, pattern, or risk or exit module.
- **(c) Not applicable:** equity fundamentals, a cross-sectional or universe rank, an LLM persona, an accounting model, a workflow or metric, or a deliberate lookahead or negative fixture.

| Platform (intake ID prefixes) | Rows | (a) Complete | (a\*) Lead | (b) Ingredient | (c) Not applicable |
|---|---:|---:|---:|---:|---:|
| VettaQuant (VQ) | 5 | 0 | 5 | 0 | 0 |
| Vibe-Trading Alpha Zoo (VZ, VZX) | 346 | 0 | 0 | 188 | 158 |
| Official Freqtrade strategies (FT, FTX) | 68 | 54 | 0 | 7 | 7 |
| Day Trader Skill (DT, DT-N) | 10 | 0 | 0 | 5 | 5 |
| Daily Stock Analysis (DS, DSX) | 25 | 4 | 0 | 15 | 6 |
| TradingAgents (TR) | 5 | 0 | 0 | 0 | 5 |
| AI Hedge Fund (HF, HF-N) | 8 | 0 | 0 | 0 | 8 |
| Anthropic Financial Services (AN, AN-N) | 9 | 0 | 0 | 0 | 9 |
| LLM Trading Lab (LL, LL-N) | 7 | 0 | 0 | 0 | 7 |
| Trader.dev (TDV) | 6 | 0 | 5 | 0 | 1 |
| *Other: owner YouTube submissions (YT-AV, YT-QM)* | 3 | 2 | 0 | 1 | 0 |
| **Total** | **492** | **60** | **10** | **216** | **206** |

**How each platform was classified:**

- **VettaQuant:** NFIV5, NASOSv5, SampleStrategyV2, ClucHAwerk and CryptoFrogHO are real Freqtrade strategies, but the intake records only audit-page summaries ("exact predicates unverified"). Third-party copies of NASOS-family code exist on GitHub, for example [remiotore/freqtrade nasosv5.py](https://raw.githubusercontent.com/remiotore/freqtrade/44beaeb6a420cd8e9f2e4ea93e11d6cfa192ee03/strategies/nasosv5.py). Their provenance and license are unverified, so these stay as leads. The separate `backlog/vetta-catalog-references.csv` holds 309 catalog listings. Those listings are not intake rows and are not counted here; 29 of them share names with native Freqtrade files.
- **Vibe-Trading:** all rows are factors. I used the `cross_section_flag`, `sector_flag` and `declared_extras` columns in `backlog/vibe-source-variants.csv`.
  - 188 are single-series. Of these, 35 are Qlib-158, 6 are academic, 124 are GTJA-191 and 20 are Alpha101. The CSV labels them "not proven single-pair", so many GTJA and Alpha101 rows still need a semantic check.
  - 133 contain cross-sectional `rank()` or need a sector or market factor. I also moved 5 academic portfolio factors here (BAB, SMB, HML, RMW, CMA) because they are long-short sorts by construction.
  - 20 are equity fundamentals: VZ-05 plus the 19 FUND rows.
- **Freqtrade:**
  - 7 are ingredients: AlmgrenChriss and TWAP (execution slicing), BreakEven, FixedRiskRewardLoss and CustomStoplossWithPSAR (risk and exit modules), and InformativeSample and TechnicalExampleStrategy (demos).
  - 7 are not applicable: DoesNothing, the Freqtrade_backtest_validation fixture, GodStra (a hyperopt search template), and the 4 lookahead fixtures DevilStra, GodStraNew, Zeus and wtc. The lookahead fixtures must never be promoted.
- **Daily Stock Analysis:** 4 DSX YAMLs carry a usable entry, exit and stop: turtle-donchian, bollinger-squeeze, rsi-mean-reversion and vcp-breakout.
  - The ingredients are volume-breakout (stop but no exit), ma-golden-cross, bull-trend, shrink-pullback, bottom-volume, one-yang-three-yin, box-oscillation, chan-theory, wave-theory and momentum-quality, plus DS-01..05.
  - 6 need sectors, news or fundamentals: dragon-head, emotion-cycle, event-driven, expectation-repricing, growth-quality and hot-theme.
  - All DSA "strategies" are LLM-prompt guidance with scoring text. Their quantitative predicates must be translated into fixed rules.
- **Day Trader Skill:** DT-01..05 are scanner signals with no exits. DT-N01..05 are research and risk methods.
- **Trader.dev:** TDV-01..05 are screenshot leads. Formulas such as F19, F36 and F41 are undefined, and code and rights are unknown. TDV-M01 is a version-parity method.
- **AI Hedge Fund, Anthropic Financial Services, TradingAgents and LLM Trading Lab:** these are personas, equity models, workflows and metrics. They are useful for process but contain no candle strategy.
- **No ML strategies:** the intake has no machine-learning trading strategy. The closest items are the Qlib and GTJA factor features, which could feed a model later.

---

## 2. Ranked queue: top 40 complete strategies to test

**How the ranking works:**

1. **Fit:** the strategy uses only Kraken OHLCV, preferably on the same pair.
2. **Costs:** the typical hold should clear 0.8–1.6% round-trip costs. Strategies with a 1h–1d native timeframe and ROI or exit targets well above 2% rank higher.
3. **Determinism:** the rules come from exact code or are close to code.
4. **Style diversity:** near-duplicates are grouped into one row, and their variants are listed in the name cell.
5. **Source reputation and evidence:** a classic published system beats a hyperopt artifact.

**Exclusions:** strategies HIVE has already run are left out of the queue; they are listed in Section 4. 1m scalpers are also left out, as explained under the table. All rows are **untested by HIVE** unless noted otherwise.

**Shared notes for every row:**

- The Freqtrade repository is GPL-3.0. The intake rule is to verify per-file lineage and attribution, and to link rather than mirror the code. Daily Stock Analysis is MIT. YouTube and Qullamaggie material is reference and paraphrase only.
- `FT` stands for `https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/`.
- `DSA` stands for `https://github.com/ZhuLinsen/daily_stock_analysis/blob/3bf82d42e494e0a52aeadf400747746a4e947c97/strategies/`.

| # | Intake ID | Name (grouped variants) | Platform | Source | Style | Native TF | L/S | Trades (est.) | License / reuse note | Why ranked here |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | DSX-TURTLE-DONCHIAN | Turtle Donchian: close > prior 20-bar high; exit on a 10-bar-low break, or entry − 2×ATR14, or chandelier 20H − 2×ATR | Daily Stock Analysis | [DSA turtle_donchian.yaml](https://github.com/ZhuLinsen/daily_stock_analysis/blob/3bf82d42e494e0a52aeadf400747746a4e947c97/strategies/turtle_donchian.yaml) | breakout / trend | 1d (also test 4h) | Long (mirror short later) | est. 1–2/pair/mo at 1d; 3–5 at 4h | MIT; classic public Turtle System-1 rules; ignore the LLM scoring text | Cleanest deterministic trend system in the library, with long holds that easily clear fees and decades of public trend-following evidence. A HIVE card exists (Reviewed · On hold), so it is the fastest path. Pick one exit variant per run. The card notes that prior *highs* differ from DT-01's prior *closes*. |
| 2 | FT-03 (+FTX-FSUPERTRENDSTRATEGY) | Supertrend: three Supertrends agree "up" to enter, three "down" to exit | Freqtrade | [FT Supertrend.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/Supertrend.py) · [F-variant](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/futures/FSupertrendStrategy.py) | trend | 1h | Long; F-variant L/S | est. 4–8 | GPL-3.0; author @juankysoriano credited in header | Native file runs as-is. ROI 8.7%→0 over about 37h, trailing 5% after +14.4%, SL −26.5%. The header warns that the Supertrend implementation is "not validated" and that the parameters were hyperopted on 1h data from 2021 onward, so overfit risk is high. The card is on hold until ATR and band flips are pinned. The F-variant is the natural first short candidate. |
| 3 | FTX-VOLATILITYSYSTEM | Volatility System: close change > 2×ATR14 on a 3h resample → long; < −2×ATR → short | Freqtrade (futures) | [FT futures/VolatilitySystem.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/futures/VolatilitySystem.py) | volatility breakout | 1h (3h resample) | L/S always-in | est. 2–5 | GPL-3.0; header credits TradingView script 3hhs0XbR | Very simple and deterministic, and it acts only on large moves, which keeps fees low. It is also a ready short leg. Spot adaptation: long-only, exit on the down signal, and strip the source's pyramiding (`position_adjustment_enable=True`) and leverage. |
| 4 | DSX-BOLLINGER-SQUEEZE | Bollinger squeeze breakout: prior bandwidth below the 25th percentile of 60 bars (or <8%), %B ≥ 0.75–0.8, volume ratio ≥ 1.5, ADX 18–30 rising; stop entry − 2×ATR, 2R target, ATR trail | Daily Stock Analysis | [DSA bollinger_squeeze.yaml](https://github.com/ZhuLinsen/daily_stock_analysis/blob/3bf82d42e494e0a52aeadf400747746a4e947c97/strategies/bollinger_squeeze.yaml) | volatility breakout | 1d (test 4h) | Long | est. 1–2 at 1d | MIT; prompt-style guidance, so thresholds must be frozen | Distinct compression-to-expansion style. First-batch card exists ("regime observer", on hold). Several OR-alternatives must be reduced to one frozen rule before R1. |
| 5 | FTX-HLHB | HLHB: RSI crosses 50 and EMA5 crosses EMA10, with ADX > 25; mirror exit | Freqtrade | [FT hlhb.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/hlhb.py) | trend / momentum | 4h | Long | est. 1–3 | GPL-3.0; idea from the BabyPips "HLHB" forex system (credited in header) | Named, documented system on a fee-friendly timeframe. Caveat: the trailing stop of 1.17% after +1.86% is tight for 4h crypto and is the obvious first R3 change. ROI 62%→0 over about 3.8 days. |
| 6 | FT-01 | BbandRsi: RSI14 < 30 and close < lower BB(20,2); exit RSI > 70; ROI 10%; SL −25% | Freqtrade (berlinguyinca) | [FT berlinguyinca/BbandRsi.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/BbandRsi.py) | mean reversion | 1h | Long | est. 2–5 | GPL-3.0; check inherited acknowledgment | Simplest classic mean-reversion rule and the best counterweight to the trend picks. AF-EXT-002 took only its entry as a 5m confirmation (on hold); the **full 1h strategy has never been run**. |
| 7 | FTX-AVERAGESTRATEGY (+FTX-REINFORCEDAVERAGESTRATEGY, FTX-FREINFORCEDSTRATEGY) | EMA 8/21 cross in, reverse cross out. The Reinforced variant adds a resampled-SMA trend gate. | Freqtrade | [FT berlinguyinca/AverageStrategy.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/AverageStrategy.py) | trend | 4h | Long; FReinforced L/S at 5m | est. 2–4 | GPL-3.0 | Plain moving-average-cross benchmark for every trend candidate. Moving from the base to the Reinforced version is a ready-made "one change" R3. ROI 50%, SL −20%. |
| 8 | FT-02 | TrendRiderStrategy (full): four long entry branches (trend pullback, EMA50, …), ATR custom stop, time cuts at 2/4/8/16/24h | Freqtrade | [FT TrendRiderStrategy.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/TrendRiderStrategy.py) | trend pullback | 1h (+4h/1d, BTC 1h/4h informative) | Long only | est. 3–8 | GPL-3.0; newest file (ROI hyperopted 2026-03-23 on 5 pairs) | The most complete modern long-only design in the repo. Two adaptations are needed. First, the BTC informative pair is hard-coded as `BTC/USDT:USDT` (futures) and must become BTC/USD. Second, Fear & Greed and funding are **static stubs** (`fng_value = 50`), so no outside data is actually used. AF-EXT-003, the EMA16 reclaim extraction, is a separate card and on hold. |
| 9 | YT-QM-01 | Qullamaggie breakout: prior impulse, then tightening higher lows near rising MAs, then a range break; stop at the known day low, capped by ADR; partial exit after 3–5 days, then trail | Owner YouTube + public write-up | [qullamaggie.com setups](https://qullamaggie.com/my-3-timeless-setups-that-have-made-me-tens-of-millions/) · [HIVE card](../../hive-alpha-claude-benchmark/alpha-intelligence/cards/YT-QM-01-v0.1.md) | breakout / momentum swing | 1d setup + intraday trigger | Long | est. 0–2 | Reference and paraphrase only; no code | Strong practitioner reputation and multi-day holds. On only three pairs it will produce few setups, and the intraday stop needs 5m data. The card is on hold until multi-week data and partial-exit mechanics are bound. |
| 10 | FTX-FADXSMASTRATEGY (+FTX-ADXSMAS) | ADX-gated SMA cross. F-version: SMA12/48 cross with ADX > 30; exit when ADX < 30. AdxSmas: SMA3/6 with ADX > 25 | Freqtrade (futures + berlinguyinca) | [FT futures/FAdxSmaStrategy.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/futures/FAdxSmaStrategy.py) | trend | 1h | F: L/S; AdxSmas: L | est. 3–8 (F); 10–20 (AdxSmas) | GPL-3.0 | Simple regime-gated trend rule. Use the F-version's long leg first; SMA3/6 at 1h is close to noise. |
| 11 | FTX-AWESOMEMACD | Awesome Oscillator crosses above 0 with MACD > 0; mirror exit; ROI 10%; SL −25% | Freqtrade | [FT berlinguyinca/AwesomeMacd.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/AwesomeMacd.py) | momentum | 1h | Long | est. 3–6 | GPL-3.0 | Deterministic two-oscillator momentum rule, different from the MA crosses above. |
| 12 | DSX-RSI-MEAN-REVERSION | RSI/KDJ mean reversion with a trend veto (no longs when ADX ≥ 28 and bearish); oversold (RSI6 < 30, MFI ≤ 25 or J < 15) plus band stretch; exit at BB mid or VWAP20; 2×ATR stop | Daily Stock Analysis | [DSA rsi_mean_reversion.yaml](https://github.com/ZhuLinsen/daily_stock_analysis/blob/3bf82d42e494e0a52aeadf400747746a4e947c97/strategies/rsi_mean_reversion.yaml) | mean reversion | 1d (test 4h) | Long | est. 1–3 | MIT; prompt-style; the OR-branches must be frozen | Mean reversion with an explicit falling-knife guard, a feature #6 lacks. |
| 13 | DSX-VCP-BREAKOUT | VCP: trend template, contraction ratio < 0.70, pivot break on volume; stop at the last contraction low or 2×ATR | Daily Stock Analysis | [DSA vcp_breakout.yaml](https://github.com/ZhuLinsen/daily_stock_analysis/blob/3bf82d42e494e0a52aeadf400747746a4e947c97/strategies/vcp_breakout.yaml) | pattern / breakout | 1d | Long | est. 0–1 | MIT; prompt-style | Minervini-style and close to #9 and #4. Run it as their variant, not as an independent discovery. |
| 14 | FTX-FOTTSTRATEGY | OTT: VAR crosses above or below the Optimized Trend Tracker; exit when ADX > 60 | Freqtrade (futures) | [FT futures/FOttStrategy.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/futures/FOttStrategy.py) | trend | 1h | L/S | est. 3–6 | GPL-3.0 | Distinct trend indicator. The exit signal is rare, so exits come mostly from ROI and trailing. The ROI table is non-monotonic (`"30": 0.75`), which looks like a typo; flag it before R1. |
| 15 | FTX-TDSEQUENTIALSTRATEGY | TD Sequential: buy-setup count > 8 with a bar-6/7 low exceeded; exit on sell count > 8 or high exceeded; SL 5% | Freqtrade (berlinguyinca) | [FT berlinguyinca/TDSequentialStrategy.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/TDSequentialStrategy.py) | pattern / exhaustion reversal | 1h | Long | est. 2–5 | GPL-3.0 | The only DeMark-style count strategy. I read the row loop: it uses past rows only, and I saw no lookahead. It is slow, since it iterates rows. |
| 16 | YT-AV-01 | Intraday noise-band trend breakout: rising trend, break of the prior 8-bar high, efficiency-ratio and 14-session noise-band filters; ATR initial and trailing stops; flatten at session end | Owner YouTube (AlgoVibes) | [YouTube](https://www.youtube.com/watch?v=vP9YNnrftiA) · [HIVE card](../../hive-alpha-claude-benchmark/alpha-intelligence/cards/YT-AV-01-v0.1.md) | intraday breakout / momentum | 5m signals (1m source) | L/S | est. 10–20 | Reference and paraphrase only | Complete rules, but built for Nasdaq sessions; crypto needs a predeclared UTC "session". At most one trade per day per pair, but still fee-heavy. Hermes marked it "not run-ready". |
| 17 | FTX-ADXMOMENTUM | ADX > 25, MOM14 > 0, +DI > 25 and +DI > −DI; mirror exit | Freqtrade (berlinguyinca) | [FT berlinguyinca/ADXMomentum.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/ADXMomentum.py) | momentum / trend | 1h | Long | est. 5–10 | GPL-3.0 | First-batch card exists (on hold). **The native `minimal_roi {"0": 0.01}` takes +1%, which is below the 1.6% taker round trip.** Expect a cost-driven loss unless the run uses maker fills or a changed ROI. |
| 18 | FTX-TRENDFOLLOWINGSTRATEGY | Close crosses EMA20 with OBV rising (long) or falling (short) | Freqtrade (futures) | [FT futures/TrendFollowingStrategy.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/futures/TrendFollowingStrategy.py) | trend | 5m | L/S | est. 30+ at 5m; 5–10 if run at 1h | GPL-3.0 | Clean two-condition rule, but the native 5m version is fee-hostile. Run it first at 1h as a declared R5 timeframe transfer. |
| 19 | FTX-MULTIMA | Monotone stack of MAs at multiples of a window (default 7 MAs, gap 7); exit when any is out of order | Freqtrade | [FT MultiMa.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/MultiMa.py) | trend | 4h | Long | est. 1–3 | GPL-3.0; hyperopt-generated | Fee-friendly timeframe, but the parameters came out of hyperopt. Freeze the defaults and do not retune. |
| 20 | FTX-HERACLES | Lagged Donchian %-band ÷ lagged Keltner width within [0.16, 0.75]; no exit signal (ROI 59.8%→0 over about 5 days; SL −25.6%) | Freqtrade | [FT Heracles.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/Heracles.py) | volatility | 4h | Long | est. 2–5 | GPL-3.0; needs the `ta` package | Hyperopt artifact. Its ROI table is byte-identical to mabStra's and to the GodStraNew lookahead fixture's, so check lineage and treat it as low prior. |
| 21 | FTX-BANDTASTIC | BB lower-band entry with optional RSI/MFI/EMA filters; defaults use the 1σ band with entry filters off; trailing 1% after +5.8%; ROI 16.2%→0 | Freqtrade | [FT Bandtastic.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/Bandtastic.py) | mean reversion | 15m | Long | est. 15–30 | GPL-3.0; hyperopt | Fires often with defaults. Better at 1h, or with RSI/MFI switched on as an R3 change. |
| 22 | FTX-CLUCMAY72018 (+FTX-COMBINEDBINHANDCLUC, FTX-BINHV45) | Cluc family: close < EMA100 and < 0.985×lower BB, with a volume cap; exit at BB mid. BinHV45 uses a band-break/tail rule (1m) | Freqtrade (berlinguyinca) | [FT berlinguyinca/ClucMay72018.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/ClucMay72018.py) | mean reversion | 5m (BinHV45 1m) | Long | est. 20–40 | GPL-3.0 | Well-known community family, and the first-batch card exists. ROI 1% with SL 5% at 5m is fee-hostile, so run it after the higher-timeframe picks. Count the family as one idea. |
| 23 | FTX-MABSTRA | Ratio bands on mojo/fast/slow MAs | Freqtrade | [FT mabStra.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/mabStra.py) | trend | 4h | Long | est. 1–3 | GPL-3.0; hyperopt | Same shared-ROI lineage concern as #20. |
| 24 | FT-04 | UniversalMACD: umacd = EMA12/EMA26 − 1 must lie within a hyperopted entry or exit band | Freqtrade | [FT UniversalMACD.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/UniversalMACD.py) | momentum | 5m | Long | est. 20–40 | GPL-3.0 | **Correction to the intake:** at the pinned commit, the file imports `merge_informative_pair` but never calls it. It is single-pair, so the card's blocker about informative-pair alignment may not apply. ROI 21%→0 over about 2.7h. |
| 25 | FTX-PATTERNRECOGNITION | Enter on one chosen TA-Lib candle pattern; ROI 93.6%→0 over 33 days; trailing | Freqtrade | [FT PatternRecognition.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/PatternRecognition.py) | pattern | 1d | Long | depends on pattern | GPL-3.0 | **The default parameters are degenerate:** `buy_vol1=0` matches "no pattern" on most bars. A pattern and sign must be chosen and frozen before testing. |
| 26 | FTX-SWINGHIGHTOSKY | CCI(20) < 100 and RSI(26) < 30; mirror exit; ROI 27%→0 over about 4h | Freqtrade | [FT SwingHighToSky.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/SwingHighToSky.py) | mean reversion | 15m | Long | est. 5–15 | GPL-3.0; hyperopt | Simple oversold rule, but its 4h ROI decay forces short holds. |
| 27 | FTX-FSAMPLESTRATEGY | RSI crosses 30 with TEMA ≤ BB mid and rising (long); mirror for short | Freqtrade (futures) | [FT futures/FSampleStrategy.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/futures/FSampleStrategy.py) | mean reversion | 1h | L/S | est. 3–6 | GPL-3.0 | Logic matches the Freqtrade template sample. The intake says it is **not** Alpha's Render SampleStrategy, so confirm overlap before spending a slot. |
| 28 | FTX-SMOOTHOPERATOR | Three oversold-reversal branches (CCI, RSI, MFI, smoothed average) with a rising close; ROI 10%; SL 5% | Freqtrade (berlinguyinca) | [FT berlinguyinca/SmoothOperator.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/SmoothOperator.py) | mean reversion | 5m | Long | est. 10–25 | GPL-3.0 | Richer mean-reversion rule than the tested 5m siblings, but still 5m. |
| 29 | FTX-STRATEGY002 | RSI < 30, slowK < 20, close < lower BB, hammer; exit when SAR > close and Fisher RSI > 0.3 | Freqtrade | [FT Strategy002.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/Strategy002.py) | mean reversion / pattern | 5m | Long | est. 1–5 (very selective) | GPL-3.0 | The only untested sibling of Strategy003, 004 and 005, all of which closed with no R3. Low prior. |
| 30 | FTX-CMCWINNER | Prior bar CCI < −100, MFI < 20 and CMO < −50; ROI reaches 0 after 40 min | Freqtrade (berlinguyinca) | [FT berlinguyinca/CMCWinner.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/CMCWinner.py) | mean reversion | 15m | Long | est. 10–20 | GPL-3.0 | A break-even ROI exit after 40 minutes guarantees fee losses on flat trades. |
| 31 | FTX-MULTIRSI | SMA5 ≥ SMA200 and RSI < resampled (8×) RSI − 20; ROI 1% | Freqtrade (berlinguyinca) | [FT berlinguyinca/MultiRSI.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/MultiRSI.py) | mean reversion in uptrend | 5m | Long | est. 10–20 | GPL-3.0 | Nice dip-in-uptrend idea, but a 1% ROI sits below taker costs. |
| 32 | FTX-MULTI-TF | Multi-timeframe RSI dip: own RSI at 5m/30m/1h plus BTC/stake and ETH/BTC 1h RSI | Freqtrade | [FT multi_tf.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/multi_tf.py) | mean reversion | 5m | Long | est. 2–8 | GPL-3.0 | Needs ETH/BTC candles. Check the USD-only rule: using informative data is not a change of quote asset, but needs a decision. |
| 33 | FTX-SIMPLE | MACD > 0 and > signal, upper BB rising, RSI > 70; exit RSI > 80; ROI 1% | Freqtrade (berlinguyinca) | [FT berlinguyinca/Simple.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/Simple.py) | momentum breakout | 5m | Long | est. 20+ | GPL-3.0 | Momentum-chasing style that is otherwise missing, but a 1% ROI at 5m is cost-hostile. |
| 34 | FTX-DIAMOND | Shifted fast MA crosses a scaled slow MA (hyperopt keys) | Freqtrade | [FT Diamond.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/Diamond.py) | trend | 5m | Long | est. 10–30 | GPL-3.0; hyperopt | Hyperopt artifact at 5m. |
| 35 | FTX-STRATEGY001-CUSTOM-EXIT | FT-05 entry with a custom exit | Freqtrade | [FT Strategy001_custom_exit.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/Strategy001_custom_exit.py) | trend | 5m | Long | est. 10–20 | GPL-3.0 | Run only as the one-change follow-up to FT-05 v0.2, which is already "Ready for test". |
| 36 | FTX-REINFORCEDQUICKIE | Quickie family with an EMA/minimum/lower-band branch; ROI 1% | Freqtrade (berlinguyinca) | [FT berlinguyinca/ReinforcedQuickie.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/ReinforcedQuickie.py) | mean reversion | 5m | Long | est. 10–20 | GPL-3.0 | Variant of the already-run Quickie (no scored entries). Low prior. |
| 37 | FTX-MACDSTRATEGY-CROSSED | Actual MACD crossover with a CCI ceiling | Freqtrade (berlinguyinca) | [FT berlinguyinca/MACDStrategy_crossed.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/MACDStrategy_crossed.py) | momentum | 5m | Long | est. 10–20 | GPL-3.0 | Variant of the already-run MACDStrategy. Low prior. |
| 38 | FTX-POWERTOWER | close[t] > close[t−2]^pow, repeated over three lags | Freqtrade | [FT PowerTower.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/PowerTower.py) | momentum | 5m | Long | unknown | GPL-3.0; hyperopt | Exponentiating the price makes the rule depend on price units (the intake flags this). It is effectively price-level-specific, so treat it as low prior. |
| 39 | FTX-HOURBASEDSTRATEGY | Enter and exit purely by hour-of-day windows | Freqtrade | [FT HourBasedStrategy.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/HourBasedStrategy.py) | calendar (control) | 1h | Long | est. ~30 | GPL-3.0 | Not an alpha candidate; it is a **placebo or clock control** for ranking the others. First-batch card exists. |
| 40 | FTX-LOW-BB | Close ≤ 0.98 × lower BB; ROI table; SL −1.5% | Freqtrade (berlinguyinca) | [FT berlinguyinca/Low_BB.py](https://github.com/freqtrade/freqtrade-strategies/blob/0e5ccccd543c2b1311b6efe829f419237cb5a26f/user_data/strategies/berlinguyinca/Low_BB.py) | mean reversion | 1m | Long | est. many at 1m | GPL-3.0 | First-batch card exists, but 1m is outside HIVE's 5m–1d range. Better used as an entry ingredient at 5m or higher. |

**Complete strategies deliberately left out of the 40:**

- **Already run by HIVE (Section 4):** Strategy001 (FT-05), Strategy003, Strategy004, Strategy005, Quickie, BinHV27, CofiBitStrategy, EMASkipPump, MACDStrategy and ASDTSRockwellTrading.
- **1m scalpers:** Scalp, SmoothScalp, ReinforcedSmoothScalp and CCIStrategy. They have 1–2% ROI, need 1m data, and fall outside both the timeframe range and the cost budget.
- **Leads only:** the VettaQuant (VQ-01..05) and Trader.dev (TDV-01..05) strategies stay leads until exact code and rights are pinned. TDV-02, the walk-forward ADX report, is the first one worth chasing (per `research-notes/trader-dev-intake-20261208-v1.md`). For VettaQuant, ClucHAwerk and CryptoFrogHO overlap the Cluc and Heikin-Ashi families above.

**Suggested first wave (style-diverse, fee-friendly):** #1 Turtle (breakout), #2 Supertrend (trend), #3 Volatility System (volatility), #6 BbandRsi (mean reversion), #5 HLHB (momentum-trend), #15 TD Sequential (pattern), with #39 HourBased as the clock control. Run all on BTC/USD first; ETH/USD and SOL/USD are named R5 transfers.

---

## 3. Twenty most promising ingredients for improvement rounds

These are add-ons for R3 one-change tests. Each would be one entry filter, one exit module or one veto, compared against the unchanged strategy.

| # | Intake ID | Ingredient | Type | What it would add | Note / status |
|---:|---|---|---|---|---|
| 1 | YT-AV-01 (component) | Kaufman efficiency ratio and noise-band filter | regime filter | Skip choppy periods, the main source of fee bleed in trend systems | Taken from a strategy row; the efficiency ratio is computable from closes |
| 2 | DSX-BULL-TREND / DS-05 | MA5 ≥ MA10 ≥ MA20 with rising MA20 | trend filter | Long-only gate for mean-reversion and breakout entries | DS-05 reviewed, on hold (interval binding) |
| 3 | VZ-03 (Qlib STD20) | Rolling return volatility | volatility regime | Size, skip or widen stops by volatility regime | Arithmetic verified on held BTC/USD; use not yet specified |
| 4 | VZX-QLIB-RSQR (+RESI, BETA) | R² and slope of a rolling linear fit | trend quality | Separates clean trends from noisy drift; good veto for #2, #5, #7 | BETA has a first-batch card (on hold) |
| 5 | DT-01 | Close > maximum of prior N closes | breakout trigger | Turns MR or trend setups into a confirmation-on-break entry | Synthetic fixtures passed; on hold |
| 6 | DS-01 (+DS-03) | Relative volume against the strictly prior 5 bars | volume confirmation | Confirms breakouts. HIVE's 12-bar variant (AF-EXT-001 H2) cut losses in both windows, but with insufficient power | Reviewed, on hold |
| 7 | VZ-01 (KLEN) | Candle range (H−L)/O, compared with its own percentile rank | range veto | Vetoes outsized candles. HIVE's tests reduced losses and drawdown but stayed net-negative on SMA20 5m | Most-tested ingredient so far |
| 8 | FTX-FIXEDRISKREWARDLOSS | 2×ATR initial stop, R-multiple target, break-even move | exit / risk module | Gives the DSA-style systems a native exit implementation | Freqtrade code; the dummy entry must be replaced |
| 9 | FTX-CUSTOMSTOPLOSSWITHPSAR | Parabolic-SAR trailing stop | exit module | Replaces hyperopted ROI tables (#2, #5, #14) with a market-structure trail | Placeholder entry in the source |
| 10 | FTX-BREAKEVEN | Move the stop to break-even after a trigger | exit module | Cheap protection for multi-day holds | Entries disabled in the source |
| 11 | FTX-INFORMATIVESAMPLE | Higher-timeframe gate (15m close > SMA20), merged on closed bars | MTF filter | Correct closed-bar pattern for adding 4h/1d context to 1h strategies | Implementation example |
| 12 | DSX-SHRINK-PULLBACK | Low-volume pullback to MA5/10 inside ordered MAs | entry timing | Better pullback entries for trend systems (#7, #8) | Prompt-style; must be frozen |
| 13 | DT-02 | Bull flag: prior 10-bar rise > 10% and last-5 span < 5% | pattern | Continuation filter for breakout entries | Equity thresholds are not Alpha defaults |
| 14 | DSX-ONE-YANG-THREE-YIN | Large up candle, three contained quieter bars, then a close above the first | candle pattern | Continuation trigger | First-batch pattern-observer card (on hold) |
| 15 | VZX-QLIB-KMID / KUP / KLOW / KSFT | Candle anatomy: body, wicks and close location | candle features | Entry-candle quality (for example, no long upper wick on breakouts). Relevant to the parked Cofi upper-wick question | Qlib, Apache-2.0 notices |
| 16 | VZX-QLIB-RSV | Close position within the N-bar range (stochastic-like) | oscillator | Overbought/oversold location without RSI's smoothing | First-batch observer card (on hold) |
| 17 | DT-04 | Prior Wilder RSI14 < 30, then an up close | MR confirmation | Avoids catching a falling knife in #6 and #12 | On hold (RSI seed and initialization) |
| 18 | YT-AV-02 | Signed distance from VWAP (session VWAP → rolling or UTC-day for crypto) | context | Stretch measure for mean-reversion exits; used in DSX-RSI-MR exits (VWAP20) | Observer only |
| 19 | VZX-ACADEMIC-HIGH52W (adapted) | Distance from the N-bar high | breakout proximity | Pre-filter for Turtle, VCP and Qullamaggie (only trade near highs) | Single-series; source is daily equity |
| 20 | VZ-02 (Qlib ROC5) / VZX-QLIB-ROC family | Rate of change | momentum gate | Simple momentum confirmation | Arithmetic verified; use not yet specified |

Also considered: VZX-QLIB-CORD/CORR and DS-04 (price–volume correlation), VZX-QLIB-IMXD (Aroon-like timing), VZX-QLIB-CNTP/CNTD (share of up bars), and the TA-Lib hammer used in Strategy002.

---

## 4. Already tested or reviewed by HIVE: do not repeat blindly

### 4a. Actual runs on record

The first three rows are in `trial-index.csv`. The rest come from scorecards, `independent-research-reviews.md` and `improvement-playbook.md`.

| Strategy / card | What ran | Outcome as recorded | Status / reopen condition |
|---|---|---|---|
| SMA20 cross, 15m vs 1h (SC-T1-001) | Historical BTC/USD, 147h window, Nov 2026 | Descriptive only | NO_PROMOTION |
| AF-EXT-001 SMA20 + KLEN veto, native smoke | BTC/EUR 5m, 24h | Control −€6.45 (14 trades); KLEN −€4.96 (13 trades) | NO_PROMOTION; exact KLEN v0.3 card not qualified |
| AF-EXT-001 round 2 / 3 (SMA20 + KLEN with slope H1 / volume H2) | BTC/USD 5m, six-run future-window validation plus development runs | Both filters cut losses and drawdown in both halves; **every arm with trades net-negative** | INSUFFICIENT_POWER; no promotion. Lesson: 5m SMA crosses lose to fees |
| Strategy003 (FTX) | R1 plus bounded R2, BTC/USD 5m | 2 trades, gross +$1.36, net −$1.85 | Monitor, no R3 |
| Quickie | R1 plus bounded R2 | 0 scored entries | Monitor, no R3 |
| Strategy004 | R1 plus bounded R2 | 1 trade, +$1.01 net | Monitor, no R3 (lesson: volume threshold in base units) |
| Strategy005 | R1 plus bounded R2 | 0 trades | Monitor, no R3 |
| BinHV27 | R1 plus bounded R2 | 1 trade, gross +$0.38, fees $1.60, net −$1.22 | Monitor, no R3 |
| CofiBitStrategy | R1 plus R2 (retrieval exception) | 4 trades, −$7.77 net | **Parked** (upper-wick question; reopens only with exact next-open and 15m prices) |
| EMASkipPump | R1 plus R2 | 4 trades, −$6.82 net, negative even before fees | Monitor, no R3 |
| MACDStrategy | R1 plus R2 | Review text reports "2 trades, +$1.36 gross, −$1.85 net", **identical to Strategy003's figures. Likely a copy error in `independent-research-reviews.md` lines 67–71; verify against the Hermes closeout.** | Monitor, no R3 |
| ASDTSRockwellTrading 5m | Approved Dec 14 matched backtests plus a forward-path signal study on BTC/USD | Beat matched ordinary skips in only 4 of 13 pairs; hourly contrast flipped direction | Exploratory closeout: both ideas parked; original strategy unchanged |
| VZ-02 ROC5, VZ-03 STD20 | Arithmetic observer on held BTC/USD | Arithmetic verified | Not a strategy test |
| DT-01 closing-high breakout | Synthetic fixtures | Passed | No market test |

**Pattern across all runs:** every candidate run so far is a 5m strategy, mostly on one short BTC/USD window. Samples were tiny (0–14 trades), and fees decided most outcomes. That evidence supports moving the queue to 1h–1d strategies.

### 4b. Reviewed but not run

Status values are from `card-status.csv`, the card headers and `backlog/first-batch-cards.md`.

| ID | Strategy / ingredient | Status | Blocker named |
|---|---|---|---|
| FT-05 v0.2 | Strategy001 Alpha USD (`FT05_ALPHA_USD_WARMUP288_v1`) | **Reviewed · Ready for test** | Run admission only. Already in HIVE's lane, so it is not repeated in the top 40 |
| FT-01 | BbandRsi (AF-EXT-002 entry-confirmation card) | Reviewed · On hold | May duplicate baseline or remove too many entries. The full 1h strategy is queued as #6 |
| FT-02 | TrendRider (AF-EXT-003 EMA16 reclaim) | Reviewed · On hold; native arms held | Source-ready, no run. The full strategy is queued as #8 |
| FT-03 | Supertrend | Reviewed · On hold | Pin ATR seed, bands and flips |
| FT-04 | UniversalMACD | Reviewed · On hold | Effective source and alignment. Pinned file appears single-pair (see #24) |
| VQ-03 | SampleStrategyV2 | Reviewed · On hold | No permitted original code or license |
| VZ-01 | Qlib KLEN (AF-EXT-001 v0.3) | Reviewed · On hold | Exact card lacks a bound run (variants ran, see 4a) |
| VZ-02 / VZ-03 | ROC5 / STD20 | Reviewed · On hold | Intended use and comparator |
| DT-01..04 | Closing-high breakout, bull flag, SMA20 reclaim, oversold bounce | Reviewed · On hold | Timeframe, initialization and comparator bindings |
| DS-01 / DS-05 | Prior-5 relative volume / SMA 5-10-20 | Reviewed · On hold | Interval and missing-data policy |
| YT-QM-01 | Qullamaggie | Reviewed · On hold · Untested | Multi-week data and partial-exit mechanics |
| First-batch cards | FTX-ADXMOMENTUM, FTX-CLUCMAY72018, DSX-TURTLE-DONCHIAN, FTX-LOW-BB, VZX-A101-006, VZX-QLIB-RSV, VZX-QLIB-BETA, DSX-ONE-YANG-THREE-YIN, DSX-BOLLINGER-SQUEEZE, FTX-HOURBASEDSTRATEGY | Reviewed · On hold · Untested (all 10) | Data, config, cost and risk bindings. 0 released runs |
| FTX futures rows | FAdxSma, FOtt, FReinforced, FSample, FSupertrend, TrendFollowing, VolatilitySystem | Intake disposition "Reviewed · On hold" (derivatives reference) | Funding, leverage and the USD lane are unbound. The long legs are usable on spot (queued #3, #10, #14, #18, #27) |
| DSX (all 20) | Daily Stock Analysis YAML setups | Intake disposition "Reviewed · On hold" | Equity-session and prompt-to-rule translation |
| VZX (306 of 341) | Alpha Zoo factors | Intake disposition "Reviewed · On hold"; 35 "card draft" | Single-pair semantics and cross-sectional scope |

Everything else in `card-status.csv` is "Not reviewed" or parked for scope: VQ-01/02/04/05, VZ-04/05, DS-02..04, DT-05, TR, HF, AN, LL and YT-AV-01/02.

---

## 5. Caveats and open items

- **Rules not confirmed:**
  - The VQ and TDV leads.
  - The DSA YAMLs, which are LLM instructions with several OR-alternatives, so any frozen rule set is an Alpha adaptation, not a replay.
  - The exact Freqtrade behavior under the 2026.10 engine. The backlog says compatibility is "not asserted"; I read the code but did not import or run it.
- **Hyperopt artifacts:** Supertrend, Heracles, mabStra, MultiMa, Diamond, PowerTower, Bandtastic, SwingHighToSky and FOtt have source parameters tuned on 2021-era data. Treat the source values as the frozen R1. Do not re-hyperopt, per the playbook's no-threshold-search rule.
- **Possible repo inconsistencies:**
  - The MACDStrategy review figures duplicate Strategy003's (Section 4a).
  - The intake says UniversalMACD merges an informative pair; the pinned file does not.
  - The README still mentions BTC/EUR in places, although the USD-only rule applies to new work.
- **Licensing:** the Freqtrade strategies repository is GPL-3.0. Keep code linked rather than mirrored, keep attribution, and verify per-file lineage, especially for berlinguyinca files with inherited acknowledgments.

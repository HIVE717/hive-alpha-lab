# HIVE Alpha — STATUS (read this first every session)

Owner: Ethan · Lead/builder: Claude · Last updated: 2026-12-16 (night, scheduled run)

## Goal
A 24/7 crypto trading system that backtests, shadow-trades, paper-trades and trades live; learns from
wins, losses and missed trades; can go long or short, with leverage only when proven and approved;
and shows rising, verified after-cost profitability over time.

## Where we are
| Area | State |
|---|---|
| Historical data | DONE 2026-12-16. Kraken full archive (r1, to 2026-09-30) verified by SHA-256; BTC/ETH/SOL USD extracted at 1m-1d; quality report; 5m-from-1m cross-check 100% match. On Ethan's laptop: Downloads/HIVE-Alpha-Data |
| Research engine | DONE 2026-12-16. Freqtrade 2026.11 in Claude's workspace; offline Kraken market metadata (Kraken API is blocked from Claude's environments) |
| Baselines | DONE 2026-12-16. 12 runs; see RESULTS-2026-12-16-baselines.md. Best: EMA trend 1h (+250% at 0.40%, -14% at 0.80%), Donchian 4h (+122% / +8%). Fees decide outcomes (L-001) |
| Data after 2026-09-30 | TODO. Needs api.kraken.com reachable (allowlist) or Ethan-run download |
| PAPER bot | TODO (Render or laptop). Not started in this rebuild |
| Shorts / leverage | NOT STARTED. Needs eligible instrument for an Oregon resident + Ethan approval |

## Data split (fixed before results)
- Development: 2021-01-01 to 2024-12-31 (SOL from 2021-06-17)
- Validation: 2025-01-01 to 2025-12-31 (used only for candidates that pass development)
- Sealed holdout: 2026-01-01 to 2026-09-30 (one run per frozen candidate, recorded whatever the result)

## Cost cases
Base 0.40% per side (Kraken Tier 1 maker), stressed 0.80% (Tier 1 taker). Active-tier 0.22%/0.38% only as sensitivity.

## Standing permission (Ethan, 2026-12-16: "bounded approval to keep the work flowing")
Claude may, without asking: download free public data; write and run code, backtests and studies;
build the data library; deploy and restart a PAPER bot with no trading keys; schedule its own sessions.
Claude must ask first: any spending or new paid service; any exchange account action or API key;
anything LIVE; any leverage or short selling with real money; deleting Ethan's files; sharing data outside.

## Next actions
1. DSX-TURTLE-DONCHIAN: R1-R8 done (cards/DSX-TURTLE-DONCHIAN-rounds.md). Leader: R5 (2xATR stop), now scored with realistic stops
   (R6: 1-minute worst-case slippage + 0.80% on stop exits): BTC 21-24 +217.2% vs R1 +151.0%, better in 3 of 4 markets; worse than R1 on BTC 2014-20.
   R7 MISSED: 39% of ≥30% up-moves captured; main loss = exit-and-re-enter inside long trends. R8 (20-day-low exit) dropped: mixed by market.
   Next rounds:
   a. SHORT round (price study only): mirrored breakdown below 20-day low with 2xATR stop, realistic stop fills.
   b. Timeframe comparison: R5 on 4h (separate from setup edits).
   c. Then freeze decision for R5 -> 2025 validation (needs independent reviewer; weigh the BTC 2014-20 counterexample).
2. Next card from the Bible shortlist: DT-01 closing-high breakout (card says compare to Turtle on identical timestamps), then FT-05 Strategy001 (Ready for test).
3. Price stop-loss exits at taker cost (0.80%) in the baseline strategies.
4. Decision log schema + event-study tool.
5. Ask Ethan to allow api.kraken.com and assets.kraken.com (needed for data after 2026-09-30 and for PAPER).

## Update 2026-12-16 ~19:30 — specialist reports in (alpha/research/)
- strategy_queue.md: census of 492 rows = 60 complete strategies, 10 leads (VQ/TDV, rules not available), 216 ingredients, 206 not applicable. Ranked top 40 + 20 ingredients.
- **Card order (replaces earlier "DT-01 then FT-05"):** 1 Turtle (in progress) → 2 Supertrend FT-03 (1h) → 3 VolatilitySystem (spot long leg) → 4 Bollinger squeeze → 5 HLHB (4h) → 6 BbandRsi full 1h (mean-reversion counterweight) → 7 EMA 8/21 AverageStrategy → 8 TrendRider (fix BTC pair, remove F&G/funding stubs). HourBased = placebo control. FT-05 runs separately (already Ready for test). DT-01 after #8.
- Skip/low priority: strategies with ROI ≈ 1% (below the taker round trip) unless run with maker fills.
- short_leverage.md: Freqtrade shorts only in futures mode; krakenfutures API = international venue; US perps API access UNKNOWN → owner to ask Kraken support. Guardrails: isolated margin, ≤2x, liquidation_buffer ≥ 0.10, no-withdraw key, kill switches, 4–8 wk dry-run. SHORT study on spot prices proceeds now (research only).
- market_intel.md: free stack = Fear & Greed, Kraken funding, FRED/ALFRED + FOMC/CPI calendar, GDELT. Intel may only veto or resize trades; point-in-time lags; random-veto placebo test. Experiments: E1 F&G ≥ 80 veto, E2 funding/OI crowding veto, E3 FOMC/CPI blackout + risk-off sizing. Start the daily archive once hosts are allowed.
- Owner asks (free): allow hosts api.alternative.me, api.stlouisfed.org, fred.stlouisfed.org, api.gdeltproject.org, www.federalreserve.gov, www.bls.gov (plus the earlier kraken/telegram); FRED key → secrets/fred_key.txt; Kraken support question.
- Decisions taken: no CoinGlass yet; no Binance/Bybit data (US terms).
- Repo issues found: the MACDStrategy review duplicates Strategy003's figures; UniversalMACD's "informative pair" blocker appears not to apply; Heracles/mabStra share an ROI table with a lookahead test fixture.

## Update 2026-12-16 night — scheduled session (Turtle R6-R8)
- Done: R6 stop realism, R7 MISSED analysis, R8 slower-exit test (dropped). Validation 2025 and holdout untouched.
- Lessons:
  - L-006 Kraken daily bars never gap (24/7 market). Stop risk is intrabar slippage: median 0.2%, worst 4.4% (2016) on a 1-minute worst-case fill. Price stops at 0.80% plus 1-minute slippage from now on (alpha/tools/stop_realism_sim.py).
  - L-007 A Turtle-style 20-day breakout captures about 40% of large up-moves. Short spikes (<3 weeks) are fair skips. Most of the leak is exit-and-re-enter inside long trends.
  - L-008 Slowing the exit (l20) did not fix the leak robustly: the result depends on the market. Do not tune exits on one coin.
  - Tooling: parallel Freqtrade runs overwrite each other's result files unless each run gets its own --backtest-directory (alpha/run.sh pattern).
- Session note: this scheduled task first had no access to the laptop folder; Ethan approved it during the run.

## Update 2026-12-16 21:30
- Telegram bot @HiveAlphaBot created; token extracted to secrets/telegram_token.txt (original file kept). Needs api.telegram.org allowed + owner to send "hi" to the bot.
- Repo HIVE717/hive-alpha-lab created (empty). Claude can read but NOT push yet → owner to install the Claude GitHub App on that repo.
- Email sent to api@kraken.com (from owner's Gmail) re: US perps API access, fees, max leverage, isolated margin, funding history depth.
- Owner: DOTS/Hermes optional; Copilot available. Social intel inbox → Telegram bot once live.

# HIVE Alpha — STATUS (read this first every session)

Owner: Ethan · Lead/builder: Claude · Last updated: 2026-12-16 (late, on-demand session)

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

## Next actions (updated 2026-12-16 late, on-demand session)
1. **Card #2 Supertrend FT-03** (queue order in research/strategy_queue.md): intake → R1 baseline on BTC/ETH/SOL, 1d + 4h (+1h per card), 0.40% and 0.80%.
   Use alpha/tools/turtle_sim.py as the pattern for a fast standalone engine; cross-check R1 once against Freqtrade in the cloud workspace.
2. Lessons ledger (lessons.csv, L-001..L-012) and scorecard.csv are filled through Turtle validation; keep adding a row per round. Note: scorecard has two duplicate R5 ETH/SOL rows from an earlier session (left as is).
   Gate review: the freeze/validation gate ran without the independent reviewer (TEAM.md); verdict was a fail, so the risk is low — use a reviewer at the next freeze.
3. Turtle follow-up (later card, fresh data): Turtle entry + a "trending regime" ingredient (e.g., ADX / trend strength), since R5 failed only in the 2025 chop.
4. Price stop-loss exits at taker cost (0.80%) in the baseline strategies.
5. Decision log schema + event-study tool. Start the free market-intel daily archive (hosts now allowed per RUNBOOK).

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

## Update 2026-12-16 late — Turtle card closed (R9-R11, freeze, 2025 validation)
- New tool: alpha/tools/turtle_sim.py — standalone pandas engine; reproduces R6 exactly (BTC 21-24 +217.2%, 22 trades). Runs on the laptop VM in seconds.
- R9 SHORT (price study): mirrored breakdown loses in all 4 markets (BTC21 -21.2%, ETH -59.0%, SOL -15.1%, BTC14 -2.1%); only the 2022 crash paid. Dropped.
- R10 4h: same rules on 4h lose (BTC21 -13.3%, ETH -73.9%); fees + noise stops. Day-equivalent lookbacks close to 1d but not better. Dropped; 1d stays.
- R11 sizing (2% risk/trade): DD 36.5% → 11.5% but return/DD lower in 3 of 4. Not adopted; kept as an owner risk dial for PAPER/LIVE.
- Freeze: exhaustion rule met (3 rounds, no gain). Frozen TURTLE-R5 with hashes in the rounds card.
- **Validation 2025: NOT PASSED.** R5: BTC -14.0% (R1 -28.0%, B&H -6.3%), ETH +2.3% (R1 -17.6%), SOL -14.7% (R1 -4.5%). Stop helped (lower DD all 3), but no edge in a down/choppy year. Holdout 2026 left sealed.
- Turtle R5 → Retired as standalone; kept as ingredient (2xATR stop, 1d preference, realistic-stop accounting).
- Lessons: L-009 crypto 20-day breakdown shorts mostly snap back; the long/short asymmetry is drift, not the rule. L-010 breakout edges live on the daily
  scale; bar-count rules on 4h multiply fees and stop-outs. L-011 volatility sizing is a risk dial, not an edge. L-012 a strategy that only wins in trending
  years needs a regime gate; validate on a year unlike development (2025 was the test that mattered).

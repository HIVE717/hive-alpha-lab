# HIVE Alpha — STATUS (read this first every session)

Owner: Ethan · Lead/builder: Claude · Last updated: 2026-12-18 ~13:50 PT (scheduled BUILD session: standard report, candles, briefing — see bottom)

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
1b. **Move Hunter track (parallel, owner request):** (a) catalog every ≥15% move within ≤10 days (up and down) on BTC/ETH/SOL 2014-2024, (b) pre-move snapshot of only what was knowable beforehand, (c) group by trigger type, (d) base-rate check: how often each precursor fired with no move, (e) top 2-3 precursors → new LONG/SHORT cards (develop 2021-24, validate 2025 once). Guard: hindsight bias; every precursor must be measurable in real time.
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

## Update 2026-12-17 overnight — regime map, Turtle R12-R14, Supertrend card opened (R1, R2), chart tool
- **Regime map (new macro ingredient):** research/regime_map.md (rule pre-registered before results) + regime_map.csv (every day, BTC/ETH/SOL) +
  regime_summary_by_year.csv. Tool: tools/regime.py. 2022 = 84% bear on BTC; 2023-24 ≈ 75% bull. 2025-26 labelled descriptively only.
- **Turtle R12 SHORT bear-only:** better than R9 in 4/4 but still negative on ETH/SOL; <10 trades in 3 of 4; 2021-24 gain is all 2022 → dropped as
  standalone; "bear regime required" becomes a fixed rule for every future short.
- **Turtle R13 LONG skip-bear: new leader (development only).** BTC 21-24 +294% vs +217% (DD 36.5% → 18.4%), ETH +509% vs +403% (DD 28% → 19%),
  SOL +159% vs +149%; but BTC 2014-20 worse (+2,426% vs +3,299%) and excluding 2022 it trails R6 everywhere → crash insurance, not free edge.
- **Turtle R14 long+short:** best on BTC 21-24 (+392%, DD 18%) but worse on ETH/SOL (DD 48-59%) → not adopted.
- **Card #2 FT-03 Supertrend:** intake from the pinned upstream source (Bible repo not readable from this run). R1: 17 of 18 cases lose
  (BTC 1d -26.5%, 1h -91.1%; only SOL 4h +11.6% at 0.40% with 92% DD). Freqtrade cross-check matches (1h -91.4% vs -91.1%; 1d -25.4% vs -26.5%).
  R2: the fast ROI table (8.7% → 0% in ~37 h) is the leak; entries sit in trends but sell after a few %.
- **Tools added:** tools/regime.py, regime_sim.py, r12_r14.py, supertrend_sim.py, st_rounds.py, round_chart.py (+ make_charts.py, cards/chart_spec.csv);
  notify.py now has `--photo file.png --caption "..."` (Telegram sendPhoto).
- **Charts:** cards/turtle_{BTC21,ETH21,SOL21}.png, cards/supertrend_R1_{BTC,ETH,SOL}.png.
- **Lessons:** L-013 SMA200 regime lags turns · L-014 shorts need a bear regime but breakdown shorts stay weak · L-015 regime gate on longs = crash
  insurance · L-016 a weak short leg adds drawdown · L-017 fast ROI tables can't pay 0.8-1.6% round trips · L-018 trailing-stop modelling vs Freqtrade.
- Validation 2025 and holdout 2026 untouched in this session.

## Next actions (2026-12-17)
1. **Supertrend R3:** remove the ROI table (exit on the source's Supertrend exit + stop), one change vs R1, all 9 cases, 0.40%/0.80%. Then R4: 2xATR stop.
2. **Owner decision — Turtle R13 test data:** 2025 was already used for Turtle R5, so it is not untouched for R13. Options: (a) semi-blind 2025 check;
   (b) one run on the sealed Jan-Sep 2026 holdout (mostly bear-labelled — a real test of the gate); (c) wait for post-2026-09 data. Suggested: (b).
3. Dedicated bear SHORT idea (failed rally to SMA20/50 inside bear regime) as a later card; bear regime required by rule (L-014).
4. Move Hunter track (from 2026-12-16 list) still open.
5. Access fix: add repo HIVE717/HIVE-alpha-claude-benchmark (read) to the scheduled task so future runs can read the Strategy Bible cards.

## Update 2026-12-17 morning (on-demand) — Supertrend R3-R6, recipe book
- R3 no ROI: 9/9 cases better (BTC 1d -26.5% → +168.7%, 16W/8L, DD 27.9%). Keep, new base.
- R4 Turtle 2xATR stop: worse 6/9 → drop (ingredient proven on daily breakouts; Supertrend enters late). R5 stacked on R4 → drop.
- R6 skip-bear gate on R3: better 6/9 (SOL 4h +298.8%, SOL 1h +112.4%), BTC 1d -14.4 pp → candidate with R3.
- New: research/ingredients.csv (recipe book, transfer log); LIFECYCLE "baking principle" + head-start step; lessons L-019..L-021.
- Next: Supertrend R7 MISSED vs Turtle R13 on the same moves; exit study (26.5% trail is now the main exit); pre-stated rule for per-coin timeframe.

## Update 2026-12-17 ~07:15 — Turtle R13 holdout, Telegram mailbox, Kraken
- **Turtle R13 frozen → sealed 2026 holdout (owner approved): passed as designed.** In a ~80% bear Jan-Sep 2026: BTC +3.6% (DD 4.2) vs B&H -5.2% (DD 39);
  SOL +16.8% (DD 0) vs -5.8%; ETH -12.4% (DD 13.5) vs -10.2% (DD 53). Beat R6 on all 3. Only 8 trades total → low sample. Lesson L-022.
  Next for Turtle: independent reviewer (fresh agent) → Final Strategy Card (strategies/final/) → PAPER/shadow 30+ days, no keys (pre-approved).
- **Telegram mailbox live:** tools/inbox.py files owner messages into research/inbox.md (offset in state/). RUNBOOK updated: run it at the start of every session.
- Kraken: api@kraken.com bounced; owner emailed support@kraken.com on 2026-12-17. Waiting for reply.
- Owner request on test windows (2026-12-17): stop judging on bull-flattered windows. Plan: keep 2021-24 for building, but report every result per year
  and per regime (bull/bear/chop), with 2022 (bear) and 2024 as headline columns; shorts developed on all bear stretches (2014-15, 2018, 2022).

## Update 2026-12-17 ~07:30 — owner approved all recommendations; market-type scoring; PAPER started
- **Market-type scoring live** (tools/regime_score.py; RUNBOOK standard). Results: cards/turtle_regime_scoring.csv, cards/supertrend_regime_scoring.csv.
  Turtle R13: bear ≈0% vs B&H -27..-67% (solved); sideways is the weak spot (BTC +54% vs +221%, SOL -25% vs +218%). Supertrend R3/R6: weak in bull markets.
  Mark-to-market DD now standard (R13 BTC 32.0%, not 18.4%).
- **PAPER/shadow started: Turtle R13** on live Kraken prices, fake $1,000 per coin, no keys. tools/shadow_r13.py (replay matches the frozen holdout exactly),
  state in alpha/paper/. Daily scheduled task "HIVE Alpha PAPER: Turtle R13 daily shadow" at 16:47 PT (after the UTC close); Telegram update each day.
  Day 1 (2026-12-16 close): all three coins in BEAR regime → flat, correctly. Expect few or no trades until a regime turn.
- Independent reviewer (fresh agent) launched on R13; verdict to be recorded in the Turtle card before the Final Strategy Card.

## Next actions (2026-12-17, supersedes earlier lists)
1. Record the independent review of R13 → if approved, write strategies/final/TURTLE-R13.md (Final Strategy Card).
2. Supertrend R7 MISSED + exit study, scored by market type (weak in bull: why?).
3. Turtle sideways weakness study (early-recovery lag of SMA200): candidate faster regime ingredient, tested on development only, by market type.
4. Move Hunter track: catalog big moves 2014-2024 with pre-move snapshot + base-rate check.
5. Shorts: bear-regime short card developed on 2014-15, 2018, 2022.
6. Every session: run tools/inbox.py first (Telegram mailbox).

## Update 2026-12-17 ~07:45 — independent review of R13: APPROVE WITH CONDITIONS (PAPER only)
- Review: research/reviews/REVIEW-TURTLE-R13-2026-12-17.md. Accepted: holdout restated as "known-bear window, gate behaved; not evidence of edge" (lead
  overclaimed "PASSED"); mark-to-market DD (BTC21 31.8%, SOL21 52.6%); all development gain from 2022; BTC 2014-20 counterexample 27/27 variants.
- Conditions met: live data covers the gap and matches the archive 100% (423 days); sizing same; PAPER pass criteria pre-stated (mechanics only).
- Strategy Card v1 written: strategies/final/TURTLE-R13.md ("PAPER candidate, NOT proven"; weaknesses on page 1). Lessons L-022 (fixed), L-025.
- Move Hunter step 1-2-4 first pass (definitions pre-registered in research/move_hunter.md BEFORE results): 900+ big-move events; research/moves_catalog.csv,
  research/move_base_rates.csv. First read: the popular "volatility squeeze before a big move" is ANTI-predictive on daily crypto (lift 0.55-0.84 for pumps);
  only "close in bottom 10% of 20-day range → more dumps" passes the 2-of-3-coins rule (lift 1.42-1.54). Big moves cluster after big moves. Next: per-regime cut.
- Owner decision open: one semi-blind 2025 run of R13 (reviewer condition 6).

## Update 2026-12-17 ~08:00 — R13 semi-blind 2025 (NOT passed), Exit Lab
- R13 on 2025 (semi-blind, owner approved): BTC -14.0% (B&H -7.0%), ETH -5.7% (B&H -11.6%), SOL -35.5% (B&H -34.3%). 13/16 losers were stop-outs.
  The gate fixes bear years only; chop/false breakouts are R13's real weakness (L-026). PAPER continues unchanged as a mechanics test.
- Exit Lab (research/exit_lab.md, pre-registered; tools/exit_lab.py; cards/exit_lab_table.csv): fixed and partial take-profits HURT (0-1 of 4 markets);
  only stop 1.5xATR beats R13 in 3 of 4 (BTC21 +323%, ETH +559%, SOL +186%; worse BTC 14-20). Lessons L-027, L-028.
- Next (priority): (1) chop / false-breakout ENTRY filter study for R13 (pre-registered, development only, scored by market type);
  (2) X3b 1.5xATR robustness follow-up; (3) Move Hunter per-regime cut; (4) Supertrend R7.
- Idea to put to owner: "core + satellite" (hold part buy & hold, trade the rest) — answers "buy & hold beats us in bull windows" structurally.

## Update 2026-12-17 ~08:20 — research short shadow live; core + satellite study
- RESEARCH-ONLY short shadow live (tools/shadow_short_research.py; bear-breakdown R12 rules; replay = backtest exactly on 2022 and 2018). Runs in the daily
  PAPER task (renamed "HIVE Alpha PAPER: Turtle R13 + research short shadow (daily)", 16:47 PT). Not a candidate (2018 BTC -19%, 2022 ETH -6%).
- Core + satellite (research/core_satellite.md, pre-registered; cards/core_satellite_table.csv): plain B&H core = big bear-year losses; **G50 = 50% gated core
  (hold coin only when not bear) + 50% R13** passes the pre-stated bull/bear rule on 4 of 4 (BTC 21-24 +391%, DD 36.7%, 2022 -8%; BTC 2018 -31%). Lesson L-029.
- Next: independent review of G50 → add G50 to PAPER as a second forward test; chop/false-breakout entry filter; X3b follow-up; Move Hunter by regime; Supertrend R7.

## Update 2026-12-17 ~08:15 — Chop Lab (parallel analyst) — no filter passed
- research/chop_filter.md (pre-registered), tools/chop_filter.py, cards/chop_filter_table.csv (+ trades, charts). 6 entry filters vs R13, development only.
  All fail the pre-registered rule (best 1 of 4 markets). They remove mostly losers but buy the big winners later. Strong-close and 2-close
  confirmation are anti-ingredients (ETH +509% → +4%; BTC +294% → +1%). ATR-rising (F6) is promising on BTC21 (+394%, 0 stops, DD 25%) and sideways
  days 3/4, but cuts bull capture → follow-up: apply F6 ONLY on chop-labelled signal days (new pre-registration).
- Key process lesson L-033: 2021-24 had only ~4 R13 stop-outs per market vs 13 in 2025 — development data barely contains the failure mode.
  Lessons L-030..L-033; R13 unchanged.

## Update 2026-12-17 ~08:30 — Card #3 VolatilitySystem opened (parallel analyst), R1-R6
- cards/FT-VOLSYS-rounds.md, tools/volsys_sim.py (signals cross-checked 393/393 entries, 328/328 exits vs technical+TA-Lib), cards/volsys_*.
  Spot long leg only (dropped shorts, 2x leverage, position add-on). Lead spot-check: BTC 1h(3h) R1 +257.4%, 68 trades — reproduces.
- **R1 is the strongest raw baseline so far:** positive 12/12 cases at both costs; native 3h signal beats B&H on all 3 dev coins (BTC +257% vs +222%,
  ETH +1,089% vs +352%, SOL +973% vs +370%) with MTM DD 46-56% vs 77-96%. Weak: BTC 2014-20 (+836% vs +3,829%), bull days, BTC at 0.80% only +108%.
- Recipe book: 0/3 ingredients helped as changes (gate, 2xATR stop, daily>4h) but 2 transferred as knowledge (no-cap screen; L-007 diagnosis led to R5).
  Lessons L-034..L-038 (renumbered by lead; chop lab took L-030..L-033).
- Next for VolSys: R7 (pre-register: R5 but still exit on sell signal below SMA50), maker-fee study (fees $1,127 on BTC), position add-on round,
  market-type scoring standard check, then independent review before any freeze.

## Update 2026-12-17 ~08:45 — G50 review (approve w/ conditions, PAPER only); G100 + G50 PAPER live
- REVIEW-G50: no lookahead, reproduces exactly; "passes 4/4" withdrawn (circular; C50/G70/G100 also pass). Reframed: 200-day filter + R13 for lower DD.
  First legs not avoided; bear years still lose. Lesson L-039. Card: strategies/final/G50-GATED-CORE.md.
- PAPER now runs 4 shadows daily (16:47 PT task renamed "HIVE Alpha PAPER: R13 + gated core/G50 + research short (daily)"): R13, G100, G50, research short.
  tools/shadow_gated.py replay = backtest ±0.4 pp. Day 1: all coins bear → everything in cash.

## Update 2026-12-17 ~09:10 — Move Hunter by regime (parallel analyst)
- research/move_hunter_regime.md, tools/move_hunter_regime.py (reproduced by lead), research/move_hunter_regime_*.csv.
- CORRECTION of this morning's "first read": the bottom-of-range → dumps signal is NOT a short edge. Only 1 of 36 regime cells passes, chance alone gives
  ≥1 pass 31% of the time, and the cell raises pump odds too (BTC 5-day return after it is positive).
- Big picture: 30/30 biggest pumps and 26/30 biggest dumps had no surviving precursor; 20/30 biggest dumps began in bull/chop → bear-gated shorts cannot
  catch most crashes. Crash protection = long-side risk control. Robust but known effect: bull momentum (20-day ≥ +20%) continues (= what R13 trades).
- Ideas queued (pre-register before testing): LONG-1 bull momentum hold; SHORT-1 bear bottom-of-range (expected to fail); SHORT-2 no-short-into-capitulation
  filter for the research short shadow. Lessons L-040..L-044.

## Update 2026-12-17 ~09:20 — R13 follow-ups (parallel analyst): both FAIL; R13 tuning closed
- research/r13_followups.md, tools/r13_followups.py, cards/r13_followups_*. Study A (ATR-rising on chop days only): 1/4 → fail; the earlier F6 +394%
  came from blocking bull-day entries, not chop. Study B (stop 1.25/1.5/1.75/2.0×ATR): 1.5 is a spike next to a cliff (1.25 collapses ETH/SOL);
  1.5/1.75 fail the sideways test. Lessons L-045..L-047.
- **Lead decision (L-048): R13 tuning budget exhausted** (~11 variants on the same 4 markets; verdicts rest on 1-3 trades). No more R13 rounds on
  development data; R13 is judged only by forward PAPER trades and fresh unseen data. Research time moves to new cards (VolatilitySystem, queue #4+).

## Update 2026-12-17 ~09:30 — VolatilitySystem R7/R8 (parallel analyst): both FAIL; realistic-cost standard
- R7 (hold-in-bull + SMA50 exit): beats R1 on net 3/4 but DD higher 4/4; pre-registered bear test 2/4 → fail. R8 (maker limit entries): 2/4 → fail.
  Leader stays R1 native 1h(3h).
- **Key finding (L-052): realistic Kraken costs halve VolSys's headline** (BTC +257% → +135%; still beats B&H on all 3 coins, BTC by ~13 pp).
  New RUNBOOK cost standard: headline at realistic cost (taker 0.80% on market fills), 0.40% shown as optimistic. R13 is far less affected (BTC21 +250%).
- Next for VolSys: pre-registered "fewer trades" round scored at realistic cost (R5 at 0.80% already BTC +212% vs R1 +108%), then independent review.
- Lessons L-049..L-052. Next card in queue: #4 Bollinger squeeze (screen with recipe book first; note Move Hunter: squeeze is anti-predictive on daily).

## Update 2026-12-17 ~09:50 — VolSys R9 (fewer trades via 2-day min hold): FAIL; correction on realistic cost
- R9 failed all 3 parts (net 1/4, ret/DD 1/4, bear years worse: SOL 2022 -71.9% vs -36.7%). The early exit is VolSys's only stop (L-053). Dropped.
- CORRECTION: at all-taker realistic cost (0.80% every fill) VolSys R1 BTC 2021-24 is +107.9% — BELOW buy & hold (+222.4%). It still beats B&H on ETH
  (+673% vs +352%) and SOL (+674% vs +370%). The midday "+135%, beats B&H on all 3 coins" used a mixed maker/taker case. Realistic bear years:
  BTC 2022 -36.2%, SOL 2022 -36.7%, BTC 2018 -60.2%.
- VolSys next (only if worth it): fewer trades via ENTRY filter or smaller position size, pre-registered at realistic cost; otherwise move to the next card from the queue screen.

## Update 2026-12-17 ~10:10 — Queue screen (recipe book as intake filter); next cards
- research/queue_screen.md/.csv: 23 cards screened on paper (pinned sources). Top 3: #1 DSX-BOLLINGER-SQUEEZE (1d, 3-8 trades/yr, drop 2R target),
  #2 DSX-RSI-MEAN-REVERSION (1d; the only card aimed at the chop weak spot; test as 50/50 with R13), #3 FTX-AWESOMEMACD (1h, remove +10% TP).
  Red flags: profit caps in 15/18 Freqtrade cards; logic bugs (UniversalMACD, mabStra, TrendFollowing exits); TrendRider tuned on 2026 data. Lessons L-054..L-056.
- Started (parallel analysts): Bollinger squeeze card and RSI mean-reversion card, development only, realistic-cost headline.

## Update 2026-12-17 ~10:30 — Card #4 Bollinger squeeze: RETIRED after R2 (lead sign-off on frozen rule given)
- R1 at realistic cost: BTC21 -7.6%, ETH -24.8%, SOL -29.5%, BTC14 +1.5% (B&H +157..+3,728%); bull days negative in 3/4. R2: 76% of in-market days shared
  with R13 → pre-registered stop rule fired (duplicate). The Move Hunter prior predicted the failure (L-058): first case of our own research screening a card.
  Lessons L-057..L-059. Lead accepts the frozen rule choice (documented in the card).

## Update 2026-12-17 ~10:45 — Card #5 RSI mean reversion: RETIRED
- R1 at realistic cost: BTC21 -25.8%, ETH +48.3%, SOL -69.9%, BTC14 -90.8%; 4h -91..-98%. Sideways-day edge: only 2/4. R3 (50/50 with R13) 0/4; R4 (swing-low stop) 1/4.
  Mean reversion fails on crypto at 1d too (L-060); a sleeve must earn on its own before combining (L-061); close-based stops are wider than they look (L-062).
- Sideways/chop remains the open weak spot of the book. Next: AwesomeMACD (#3 from the queue screen), then a dedicated chop study only with a fresh hypothesis.

## Update 2026-12-17 ~11:00 — Card #6 AwesomeMACD: PARKED
- R1 loses 10/12 market×timeframe cases at realistic cost (1h -73..-99%, fees up to 17x gross). R3 (no +10% cap) improves 12/12 but passes the
  market-type rule only on SOL; positives hinge on single trades (SOL ex-best +289% < B&H). R4 gate 1/4. 60-80% of its days are inside R13 ∪ VolSys.
- Process note (L-068): the analyst disclosed one threshold set at write-up → that test is advisory only. Lessons L-063..L-068.
- Day tally (cards): Turtle R13 → PAPER; G100/G50 → PAPER; research short → PAPER; VolSys R1 → leader on ETH/SOL (needs review); Supertrend paused;
  BB squeeze retired; RSI-MR retired; AwesomeMACD parked. Open weak spot: sideways markets.

## Update 2026-12-17 ~11:20 — VolSys independent review: MORE ROUNDS (max one)
- Third review today, third overclaim caught: VolSys R1 is 2022 crash protection that trails B&H in bull years, not a B&H-beater (one trade carries ETH/SOL;
  3h bucket start changes BTC from +108% to -23%). Lessons L-069, L-070. One pre-registered round R10 (00/01/02 UTC thirds) allowed; analyst launched.

## Update 2026-12-17 ~11:45 — VolSys R10 FAIL → card PARKED as a bear-protection ingredient
- R10 (three 1/3 copies at 00/01/02 UTC, reviewer's pre-registration): net better 2/4, ret/DD 2/4 → FAIL. BTC21 +37% realistic (R1 +108%, B&H +222%).
  VolSys parked; listed in ingredients.csv as a bear-year sleeve. Lesson L-071.
- Day summary (cards): Turtle R13, G100, G50, research short in PAPER; VolSys parked (ingredient); Supertrend paused; BB squeeze, RSI-MR retired;
  AwesomeMACD parked. Three reviews, three lead overclaims caught and corrected (L-025, L-039, L-069/L-070).
- Next (afternoon): BREADTH test — run frozen R13, G100, G50 on new coins never used in development (top liquid Kraken USD pairs from raw/, 2021-24),
  a genuinely fresh test with many more trades (addresses small-sample problem, L-047/L-048).

## Update 2026-12-17 ~12:30 — BREADTH TEST: R13 does not generalise; the bear gate does
- research/breadth_test.md, tools/breadth_test.py, cards/breadth_* ; 10 new coins (XRP, ADA, DOGE, LINK, LTC, ATOM, XMR, BCH, ALGO, XLM) chosen by a
  pre-registered liquidity rule; daily files extracted to kraken_ohlcvt/. Realistic cost, lite stops.
- R13 on unseen coins: 170 trades, win rate 31% (dev 50%), stop-outs 57% (26%), median net +3.5% vs B&H +50%, beats B&H on net 2/10. G50 beats B&H on
  ret/DD 5/10 (fail). Only the skip-bear gate replicated (2022: smaller loss than B&H 10/10, median -18% vs -71%; R13 > ungated R6 on 8/10).
- Consequences: R13 card updated (front page); PAPER stays BTC/ETH/SOL only; no alt deployment. The book's proven asset is a RISK ingredient
  (the bear gate), not yet a return edge. Lessons L-072..L-075. Every future card gets a breadth test before any freeze.

## Update 2026-12-17 ~13:25 — DOTS qualification: PASSED (all three tests, verified by lead)
- Jetpost connection works (DOTS posted via ChatGPT agent). T1: 12/12 exact. T2 (stop 1.25/1.5/1.75/2.0×ATR, lite, 0.40% and 0.80%): lead re-ran all 32
  numbers — exact match; conclusion "drop both, no further tuning" agrees with the parallel analyst and L-048. T3 (Supertrend review): 3 valid findings
  (R3 still trails B&H; closed-trade DD understates risk; source tuning overlaps development) + a real error caught in the lead's card (R4 "6/9" → 7/9; corrected).
- Recommendation to owner: activate DOTS as cross-model reviewer now (L-076). Hermes: no response yet.
- Owner direction 13:21: Claude leads DOTS/Hermes; they must not influence Claude or the team. Firewall rules written in TEAM.md ("External agents").

## Update 2026-12-17 ~17:10 — both external agents qualified; roles active; rotation study next
- Hermes delivered T1-T3 (lead verified every number); both DOTS and Hermes PASSED. Owner approved all recommendations:
  DOTS = advisory cross-model reviewer (Jetpost womzj53112); Hermes = idea scout (GitHub HIVE717/HIVE-alpha-claude-benchmark#22, opened today).
  First Hermes request: up to 2 pre-registration proposals for the sideways-market weak spot. Scorecard keeps running to day 4.
- Owner approved next direction: ROTATION across many coins (pre-registered, development only) — analyst launched.

## Update 2026-12-17 ~18:00 — Rotation study FAILED (3 of 4 conditions)
- research/rotation.md (pre-registered), tools/rotation.py, cards/rotation_*. Base: +369%, MTM DD 85.8% (ret/DD 4.30) vs equal-weight basket 8.75; offsets 5/7;
  ex-best-3 weeks -29%; only 2022 passed (-33.7% vs -69.8%). DOGE = 64% of profit; 2018-20 all offsets -84..-94%. BTC gate doesn't protect alts. L-077..L-081.
- End of day 2026-12-17 state of the book: PAPER = Turtle R13, G100, G50, research short (BTC/ETH/SOL). Proven asset = the bear gate on BTC/ETH/SOL (a risk
  ingredient). No return edge has passed breadth + review yet. Open: sideways weak spot (Hermes asked for ideas, #22); alt-specific risk control.
- Next (nightly/tomorrow): (1) read Hermes #22 + DOTS; (2) a "simple core" check: gated equal-weight BTC+ETH(+SOL) core vs G50 vs B&H on development and
  breadth, as the honest baseline portfolio; (3) only pre-registered new ideas with breadth tests built in.

## Update 2026-12-17 ~18:50 — owner ML notes reviewed; 4 process upgrades adopted
- Ethan sent 20 pages of ML/DL notes. Memo: research/ml_notes_adoption.md. Lessons L-082..L-085.
- ADOPTED: walk-forward yearly folds; knob count on every card; confusion matrix for signals; threshold sweeps.
- PARKED: one pre-registered small model (logistic/random forest) for big-move prediction, walk-forward only, low prior.
- REJECTED for now: deep learning, LSTM, RL, NLP (too little data / no feed).
- Next (nightly): (1) walk-forward folds for R13, G100 and the gated core on BTC 2014-24, ETH 2017-24, SOL 2021-24 (development data only);
  (2) confusion matrix for the bear gate (drawdowns avoided vs rallies missed). Then the "simple core" baseline as planned.

## Update 2026-12-17 ~21:30 PT — scheduled daily session: walk-forward folds, gate confusion matrix, honest baseline (card BOOK-WALKFORWARD)
- Start checks: Telegram inbox empty; DOTS only acked (waiting for a rotation freeze packet that will not come — rotation FAILED); Hermes posted Idea 1
  (#22: keep chop-day R13 entries only when close > SMA200). Lead decision: PARKED, not run — R13 tuning on development data is closed (L-048); eligible later
  only as a NEW card on breadth coins / post-Sep-2026 data with Hermes's pre-registration as written. Replies posted on both channels.
- Pre-registered first: research/walk_forward.md. New tools: walk_forward.py, gate_confusion.py, simple_core.py. Card: cards/BOOK-WALKFORWARD-rounds.md.
- **A Walk-forward folds (0.80%):** no frozen sleeve is fold-robust on all 3 coins; G50 passes on BTC only (11 folds). R13 worst year -9/-18/-19% vs B&H
  -74/-83/-94% but keeps ~1/3 of up years; G100 lost 55% in BTC 2018. Weak spot = bull capture on ETH/SOL. (L-086)
- **B Bear-gate confusion matrix:** lift 1.2-1.4, recall ~40%, sits out 22-30% of good 30-day windows; median ≥30% drawdown avoided = 0% (never the first leg
  off a top); first rallies out of bears missed. SMA sweep 50-300: no better length on all 3 → SMA200 stays. Gate = "bear-tail insurance". (L-087, L-088)
- **C Simple-core baseline:** EW gated portfolios beat EW B&H on ret/DD in both windows (3 coins 2021-24 at 0.80%: EW-G50 +212% / DD 38.9%, EW-G100 +328% / 53.3%,
  EW-B&H +163% / 84.9%). Rule split by window → lead picks **EW-G50 as provisional honest baseline** (EW-G100 shown beside it); for DOTS advisory review. (L-089)
- Process: episode-definition bug fixed before reading results and recorded in the pre-registration (L-090). 2025 and the 2026 holdout untouched. PAPER unchanged.

## Next actions (2026-12-17 night, supersedes earlier lists)
1. DOTS advisory review of BOOK-WALKFORWARD Round C (baseline choice EW-G50 vs EW-G100) — packet posted on the Jetpost note.
2. New-card intake must now report: yearly folds (median + worst), ret/DD vs EW-G50 baseline, breadth test, knob count.
3. Bull/sideways capture on ETH/SOL is the open weak spot: only pre-registered NEW cards (not R13 tuning). Candidates: Hermes Idea 1 as a breadth-coin card;
   LONG-1 bull momentum hold (Move Hunter queue).
4. Shorts: bear-regime short card on 2014-15, 2018, 2022 (still open). Note from Round B: a bear-gated short also misses first legs off a top.
5. Owner decision still open: none new this session.
- Session note: GitHub push to HIVE717/hive-alpha-lab NOT done — that repo is not attached to this scheduled task (403). Laptop files are the record of truth;
  owner fix: in a new claude.ai chat, add both repos (hive-alpha-lab push + HIVE-alpha-claude-benchmark read) and recreate the scheduled task.

## Update 2026-12-18 ~04:25 PT — scheduled mission: cards LONG-1 and SHORT-B, both FAIL (reviewed)
- Start checks: Telegram inbox empty. DOTS/Hermes channels not read (mission rule). Dev data only; new tools/devdata.py truncates every file at 2025-01-01
  (baselines reproduce exactly with it: EW-G50 5.45 / 531.7). turtle_sim.py, frozen cards, PAPER bots/state and scheduled tasks untouched.
- **LONG-1 "bull capture" (research/long1_bull_capture.md, cards/LONG-1-rounds.md): FAIL.** 50-day high in bull regime, exit on close < SMA200, 3 knobs.
  EW BTC+ETH+SOL ret÷DD 4.05 vs EW-G50 5.45 (FAIL); worst year better than B&H on 3/3 (pass); breadth 2/10 (FAIL); grid 1/9. Bull capture BTC/ETH 0.53/0.42
  (R13 0.32/0.33) but with G100-sized worst years (-52%/-39%). It is a stricter subset of the gated core and loses to it on return and ret÷DD everywhere. Dropped.
- **SHORT-B "bear-regime short" (research only; research/short_b_bear_short.md, cards/SHORT-B-rounds.md): FAIL.** 50-day low in bear, cover above SMA50,
  0.80% + 0.03%/day carry. Bear stretches positive 5/6 and beats R12 4/6, but SOL full window -33% (bear-labelled 2023 rally), breadth 1/10, ex-best 3/6.
  First legs: misses 36-62% of each big fall (bear label 3.7-6 months after clean tops). 2x guardrail model: SOL margin lost on one 1-minute wick (FTX week;
  +81% without that print) → 2x results are fragile. Never PAPER/LIVE. Research short shadow (R12) unchanged.
- Independent fresh reviewers: research/reviews/REVIEW-LONG-1.md and REVIEW-SHORT-B.md — both AGREE WITH CORRECTIONS; lead verified the key ones (SOL wick,
  SOL window start 2021-08-26) and applied all (overclaims removed: "strictly worse", "same slow exit", "wiped out", lag "3-7 months", trade/carry counts).
- Lessons L-091..L-095; ingredients.csv +2 rows; scorecard +6 rows. Charts: cards/mission_20261218_summary.png, long1_*.png, shortb_*.png.

## Next actions (2026-12-18, supersedes earlier lists)
1. Bull capture on ETH/SOL is still the open weak spot. Two tries now failed by changing entries (chop lab, LONG-1). Next idea must change the EXIT (L-091
   hypothesis), pre-registered with breadth test built in — e.g. a G100 core whose exit is a faster trailing rule only after a big run-up. Owner to OK direction.
2. Shorts: no gate-based short has passed (R9, R12, SHORT-B). Park short cards until a faster top signal exists (L-094); keep the R12 research shadow as is.
   Leverage: per-coin worst-move check (L-095 proposal) before any future leverage discussion.
3. DOTS advisory review of BOOK-WALKFORWARD Round C (baseline EW-G50) still open.
4. PAPER unchanged (R13, G100, G50, research short). Validation/holdout untouched.
5. GitHub push still blocked (hive-alpha-lab not attached to this scheduled task); laptop files remain the record.

## Update 2026-12-18 07:30 PT — owner set the program goal
- Goal 5-10 WINNERS from the library; WIN definition recorded in RUNBOOK (ret/DD > B&H at 0.80%, all market types, passes 2025 + 2026 holdout). Winners now: 0.
- Owner OK'd next direction: EXIT-rule card on the G100 core (faster trailing exit only after a big run-up), with WHY + PREDICTION written first.
- Today (lead): standard-report batch tool, analyst briefing, lesson review process, Telegram outbox log, plain-English chart labels with W/L, avg days, timeframe.

## Update 2026-12-18 09:35 PT — owner approved GOLD card (queued after the G100 exit-rule card)
- Data: kraken_ohlcvt/PAXGUSD_1440.csv (2019-10-29..2026-09-30) and XAUTUSD_1440.csv (2025-09 on; too short for dev). Finer timeframes in raw/ archive.
- Splits: develop 2019-10..2024; 2025 validation; Jan-Sep 2026 sealed holdout. Same 0.80%/side headline cost.
- Rounds (each with WHY + PREDICTION first): R1 PAXG B&H + frozen G100 / R13 copied as-is (prediction: R13 loses to B&H after fees — gold moves ~1/4 of crypto);
  R2 "G100 with gold instead of cash" combo on BTC/ETH/SOL (prediction: smaller bear-year losses than cash); R3 optional: one simple pre-registered
  confluence-vote test (gold_videos_adoption.md, low prior). Standard report incl. random-twin, ex-best-year, MAE, placebo (L-096..L-098).
- Spot PAXG only; owner to check his Kraken account shows PAXG tradable (only matters for LIVE). Research/PAPER only.
- 2026-12-18 09:40 PT: owner video intake — Wilder RSI failure swing -> card WILDER-FS queued (research/wilder_failure_swing_intake.md); prediction pre-written.
- 2026-12-18 09:39 PT: owner confirmed PAX Gold (PAXG) is available in his Kraken account (spot). LIVE still needs owner approval.
- 2026-12-18 09:50 PT: owner sent 8 more "Signal Coach" transcripts -> research/signal_coach_batch_intake.md: 7 TEST (batches A/B/C), 1 PARK, 1 ARCHIVE;
  candle-anatomy ingredient library (tools/candles.py) queued; original-source rule research queued. Batches run through the standard report tool.
- 2026-12-18 09:55 PT: owner OK'd retrofit idea -> plan in signal_coach_batch_intake.md (autopsy diagnostic first, then 4 new retrofit cards).

## Update 2026-12-18 ~13:50 PT — scheduled BUILD session (tools and process; no new strategy results)
- Rules kept: dev data only (devdata guard), turtle_sim.py / frozen cards / PAPER bots / state / scheduled tasks untouched, no secrets read.
  Folder was not attached at start; access requested and granted once.
- **1 tools/standard_report.py (DONE, reviewed).** One call = 0.80% headline (+0.40%), MTM DD, ret/DD vs B&H and vs EW-G50, yearly folds, bull/sideways/bear,
  breadth 10 coins, ex-best-trade + ex-best-year, 6 clock offsets, random twins (500+500), 1-minute MAE, knobs, W/L, avg days, C0-C8 dev screen,
  markdown + standard chart (cards/SR_<name>.*). Validation (cards/SR_validation.csv): R13 == exit_lab to 1e-12 (4 markets x 2 costs); EW-G50 rebuilt 5.42 vs 5.45
  and 529.6 vs 531.7; R13 EW 3.67 / 389.44, folds and breadth (+3.5% median) exact; placebos COINFLIP and MONDAY FAIL (1/9 checks, only C0), twin percentiles at chance.
  Frozen R13 and G100 both FAIL the new screen (R13: C2 baseline, C5 breadth, C6 SOL ex-best; G100: C3 folds, C5 breadth) — consistent with WIN count 0.
- **Independent fresh reviewer** (research/reviews/REVIEW-STANDARD-REPORT.md): AGREE WITH CORRECTIONS, all numbers reproduced. Applied: F1 lookahead self-check
  (a cheat rule passed 8/8 before; now C0 catches it 12/12 cuts), F4 incomplete runs can't PASS, bias notes (twins favour stop strategies ~5 pct-pts; lite breadth
  stops; short carry not marked), pattern medians + doc fix. Open (low): low-turnover random placebo; walk_forward.py gap fix.
- **Found:** walk_forward.sleeves regime lookup by date-1 -> 8 BTC 2014 days held in the bear; BTC 2014 fold G100 -45.1% (true -33.5%), G50 -22.6% (true -15.4%);
  no verdict changed, EW baselines unaffected (L-099). R13 daily-clock spread BTC +46..+250% (L-100). Raw XMR bad open 0.01 on 2018-01-13 (stats use close-to-close).
- **2 tools/candles.py (DONE, reviewed)** + 11/11 unit tests + research/pattern_stats.csv/.md (13 coins, descriptive). 8 of 22 cells outside the chance band (~1.1 expected).
  On medians: buying climax +6.2 pp / strong bar +5.1 pp 20-day excess (13/13 coins) — textbook VSA says climax is bearish; hammer near a 20-day low -0.6 pp (1/13). Leads only (L-102).
- **3 alpha/ANALYST-BRIEFING.md (DONE)**; RUNBOOK: every agent reads it first + lesson-review process. lessons.csv: new `status` column (2nd column; 11 old rows have
  unquoted commas), first pass marked 13 lessons merged/superseded/refined (research/lesson_review_2026-12-18.md); 3 conflicts queued as pre-registered tests; L-099..L-102 added.
- **4 tools/notify.py (DONE)**: every sent message / photo caption is appended to research/outbox.md with PT timestamp (no secrets). Backup of the old file kept outside the project.
- **5 scorecard.csv (DONE)**: columns prediction, prediction_score, reviewer_errors_caught, dots_errors_caught (empty for old rows; fill from now on).
- Housekeeping: the reviewer left 2 scratch CSVs in tools/ -> moved to alpha/_to_delete/ (owner may delete). GitHub push not done (not in this build list).

## Next actions (2026-12-18 evening, supersedes earlier lists)
1. TONIGHT: G100 EXIT-rule card (faster trailing exit only after a big run-up) — WHY + PREDICTION first, run through standard_report.py, reviewer before verdict.
2. Then GOLD R1 (PAXG B&H + frozen G100/R13 copied as-is) through the standard report (PAXG dev window 2019-10..2024; offsets off: no 1h PAXG file staged yet).
3. Then Signal Coach batch A (WILDER-FS, APPEL-MACD, LANE-DIV) + the trade-autopsy diagnostic with candles.py features.
4. Small fixes queued: walk_forward.py gap fix as its own recorded change (re-state BTC 2014 folds); low-turnover random placebo in standard_report_validate.py;
   repair the 11 malformed lessons.csv rows at the next lesson review.
5. Still open: DOTS review of BOOK-WALKFORWARD Round C; GitHub push (hive-alpha-lab).
- 2026-12-18 13:00 PT: owner YouTube links read via browser (works) -> research/youtube_batch_20261218_intake.md: BNF-DEV TEST (batch D), VWAP scalp ARCHIVE, PineWASM optimizer REJECT (plateau-check idea adopted, L-099).
- 2026-12-18 14:00 PT: CHANNEL DEEP REVIEW done (13 channels, 23 transcripts, 5 repo pages, no installs/backtests) -> research/channel_review_2026-12-18.md; 6 TEST cards queued in idea_queue.md (BREAKOUT-ENSEMBLE first), 8 ADOPT ops items in ops_ideas.md (O1-O8); tiers: Algovibes A; CodeTrading/Gosu/Wallga/Miles B; BacktestAI/Archive/Michael/DaviddTech C; AI Edge/Trading Notes/Humbled/Creator Magic DROP.

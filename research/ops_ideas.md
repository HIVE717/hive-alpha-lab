# Ops, tools & whole-Alpha ideas (owner request 2026-12-18: look beyond strategies)
Anything from channels/links that could improve how Alpha runs — tools, repos, data sources, automation, risk/process, research methods,
monitoring, reporting, learning — goes here with one line: source, idea, how it would help Alpha, verdict (ALREADY HAVE / DON'T NEED /
CONFLICTS / BAD IDEA / PARK / TRY / ADOPT), effort, risk. Lead reviews with Ethan; nothing installed or signed up for without approval.

## Channel deep review 2026-12-18 (sources: research/channel_review_2026-12-18.md)
| # | Source | Idea | How it helps Alpha | Verdict | Effort | Risk |
|---|---|---|---|---|---|---|
| O1 | Algovibes 7Gaksh4yHOQ, Miles hKstXh-zT7c | Exposure-matched buy & hold baseline (hold X% of coin where X = strategy's average time in market) next to full B&H | Separates timing skill from simply holding less; part-time strategies currently look good on DD for free (L-073) | ADOPT (standard_report column) | S | none |
| O2 | Miles hKstXh-zT7c | Calibrate every C0-C8 check by its pass rate on random twins; keep/upweight checks that remove more randoms than reals (his neighbour-settings check: reals 770 left vs randoms 396) | Tells us which checks actually discriminate; fewer false passes | ADOPT (one-off study in standard_report_validate.py) | M | none |
| O3 | Algovibes 5JrP-Abm0bg, bueZxg43aHg | Signal-delay test (enter 1 bar later; edge left %) + random-calendar placebo for calendar/weekday rules + shuffled-ranking placebo for cross-sectional rules (ROTATION) | Cheap robustness checks; a real edge should decay smoothly, not vanish | ADOPT (add delay check to standard_report; shuffled ranking when ROTATION reopens) | S | none |
| O4 | Algovibes 7Gaksh4yHOQ / bueZxg43aHg | Pre/post-publication split for strategies from papers or dated sources; independent rebuild from the written spec only; truncation re-run (cut data at a past date, no earlier position may change) | Post-publication = the one window nobody tuned; independent rebuild catches code bugs | ADOPT (extends L-056; truncation test = C0 variant) | S | none |
| O5 | BacktestAI v2aSv2ZZYsk | Spec-vs-code diff: before reading results, list every rule in the code and match it to the written spec (AI coder silently added a trend filter) | Stops spec drift by analyst agents | ADOPT (checklist line in ANALYST-BRIEFING at next lesson review) | S | none |
| O6 | CodeTrading xYoBPmJBYUw | Same-bar stop/target priority check (which fills first when both touched) | Known bug class in bar backtests; we mostly have no targets but G100/gold may | ADOPT (one assert in standard_report) | S | none |
| O7 | CodeTrading n0QgTjuQbP8 (paid course titles) | Monte-Carlo: random trade-skip bootstrap ("missed trades"), randomized/clustered slippage on event days | Shows how fragile results are to missed fills and bad days | TRY (after O1-O3) | M | none |
| O8 | CodeTrading 6l2irMURKzQ | Any ML/AI model: report spread across random seeds (Kronos -3%..+40% by seed) | Required for the predictive-model phase | ADOPT (phase-2 rule) | S | none |
| O9 | Miles PXFkyJP2xCc -> github tradermonty/claude-trading-skills (MIT, ~11k stars) ; Livermore -30% stop rule; Donchian 15% equity breaker | PAPER risk layer: drawdown circuit breaker, pre-trade discipline gate, trade journal + signal post-mortem | Process design for PAPER bots; breakers change returns, so test as ingredient before use | TRY as READ-ONLY design reference (no install, no keys); breaker rule -> test card later | M | low |
| O10 | Miles/CodeTrading -> github shiyu-coder/Kronos (MIT, ~44k stars, AAAI 2026) | Candle foundation model forecasts | Phase-2 candidate; demo has no costs | PARK (un-park when phase 2 starts; seeds x walk-forward x 0.80%) | L | med (HF weights download) |
| O11 | Miles -> github TauricResearch/TradingAgents (Apache-2.0, ~126k stars) | Multi-agent LLM research analyst | LLM opinions, no backtest/costs; install is curl-pipe-to-shell; data to Tauric | DON'T NEED | - | high |
| O12 | Michael yQkmDp1X5oI (Signum MCP), DaviddTech (TradingView/broker MCPs) | Let Claude place trades via exchange/broker MCP | - | CONFLICTS (no keys / LIVE without owner; account risk, DaviddTech himself warns) | - | high |
| O13 | CodeTrading (CoinQuant), BacktestAI (Wick), DaviddTech (TradingKit), TradingNotes (NinjaTrader) | No-code AI backtest platforms | We have our own validated engine; affiliate sign-up funnels | DON'T NEED | - | med |
| O14 | DaviddTech -> nansen-cli | On-chain "smart money" data | New data source; needs paid API key | PARK (owner decision on paid data) | M | low |
| O15 | Miles PXFkyJP2xCc (last30days skill, HKUDS Vibe-Trading, daily_stock_analysis) | Research brief from Reddit/X/HN/Polymarket; plain-English backtest agent; daily per-asset report to Telegram | market_intel sentiment brief idea; Vibe-Trading page could not be read this run | PARK (re-check repo pages next scan; equity focus) | M | low |
| O16 | Algovibes r3p1r4jwF9c | Random twins, 1-minute MAE, ex-best-year, reject-placebo | - | ALREADY HAVE (L-096..L-098) | - | - |
| O17 | Michael yQkmDp1X5oI | Claude scheduled tasks instead of TradingView alerts | - | ALREADY HAVE | - | - |
| O18 | AIEdge 1srF9izfP5g | Business repos (Ghost, Chatwoot, AnythingLLM, Activepieces) | Not Alpha (maybe HIVE Media) | DON'T NEED | - | - |

## Lead decisions 2026-12-18 14:30
- O1-O4 ADOPTED: add to tools/standard_report.py (exposure-matched B&H column; signal-delay check; random-twin calibration of checks;
  spec-vs-code diff + independent rebuild + truncation re-run; pre/post-publication split for paper/dated sources). Next build session.
- O9 tradermonty/claude-trading-skills: owner OK to read as design reference (read-only, no install). O14 Nansen paid data: not now (no spending; no edge shown).
- O10 Kronos: HOLD until phase 2.

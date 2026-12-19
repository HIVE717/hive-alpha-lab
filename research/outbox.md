# Telegram outbox — every message HIVE Alpha sent to Ethan (written by tools/notify.py)

## 2026-12-18 12:52 PT — message

HIVE Alpha build session done (tools only, no new strategy results).
1) Standard report tool: one call now runs a strategy through every check (0.80% fees, worst drop, vs buy & hold and the honest baseline, yearly folds, bull/sideways/bear, 10 unseen coins, without best trade/year, 6 clock start times, 1,000 random twins, 1-minute worst dips). It reproduces R13 exactly and the baseline (5.42 vs 5.45). Dumb test rules (coin flip, buy every Monday) fail as they should. An independent reviewer agreed and found 2 fixes, both applied (it now catches rules that peek at tomorrow).
2) Candle library + first pattern table on 13 coins. Surprise: the 'bearish' buying-climax candle was followed by gains on 13/13 coins; the 'bullish' hammer near a low was weak. Leads only, not strategies.
3) One-page analyst briefing, lesson clean-up (13 old lessons marked replaced, history kept), Telegram outbox log, prediction columns in the scorecard.
Found a small old bug: BTC 2014 gated-core numbers were off (no verdict changes).
NEXT: tonight G100 exit-rule card, then gold R1, then Signal Coach batch A + trade autopsy.
HELP: none needed.
HOLD: PAPER bots unchanged; no LIVE.

## 2026-12-18 14:00 PT — message

Channel deep review done (13 channels, 23 transcripts, 5 GitHub pages read-only; no installs, no backtests).
Tiers: A Algovibes | B CodeTrading (was A), Gosu, Wallga, Miles | C BacktestAI, Archive, Michael, DaviddTech | DROP AI Edge, Trading Notes, Humbled, Creator Magic.
Top 5 strategy ideas (all TEST, predictions written): 1 BREAKOUT-ENSEMBLE (Zarattini paper multi-lookback breakout + vol sizing, BTC SMA200 gate) 2 VOL-TARGET sizing on frozen R13/G100 3 PYRAMID (Livermore 10/20/30/40 adds) 4 CONFIRMED-BREAKOUT batch (volume/ADX/strong-bar) 5 PULLBACK-MA (Testa 5/25/75, low prior).
Top 5 ops/tools: 1 ADOPT exposure-matched buy&hold baseline 2 ADOPT calibrate each report check on random twins 3 ADOPT delay-1-bar + independent rebuild + post-publication split 4 ADOPT spec-vs-code diff before reading results 5 TRY tradermonty/claude-trading-skills (MIT) as read-only design for PAPER risk layer (circuit breaker, journal, post-mortem).
Avoid: TradingAgents (curl|sh install, LLM opinions), any exchange/broker/TradingView MCP (keys), no-code platforms (affiliate).
NEXT: slot BREAKOUT-ENSEMBLE + VOL-TARGET after batch D; add O1-O3 to standard_report. HELP: OK to read tradermonty repo as design reference? Paid on-chain data (Nansen) yes/no? HOLD: Kronos until phase 2.
Report: alpha/research/channel_review_2026-12-18.md

## 2026-12-18 16:51 PT — message

📈 HIVE PAPER · Turtle R13 (fake $1k/coin, live Kraken prices)
BTC: flat, waiting · regime bear · 20d high 61,457.40 · equity $1,000.00
ETH: flat, waiting · regime bear · 20d high 1,724.84 · equity $1,000.00
SOL: flat, waiting · regime bear · 20d high 74.17 · equity $1,000.00

## 2026-12-18 16:51 PT — message

🛡️ PAPER · gated core (G100) + G50 mix (50% gated core + 50% R13), fake $1k/coin
BTC: gated core in cash (today's regime bear → cash next open) · equity $1,000.00
ETH: gated core in cash (today's regime bear → cash next open) · equity $1,000.00
SOL: gated core in cash (today's regime bear → cash next open) · equity $1,000.00
G50: BTC $1,000.00 · ETH $1,000.00 · SOL $1,000.00

## 2026-12-18 16:51 PT — message

🔬 RESEARCH-ONLY short shadow (bear breakdown, fake $1k/coin; not a candidate)
BTC: flat, waiting · regime bear · 20d low 40,702.60 · equity $1,000.00
ETH: flat, waiting · regime bear · 20d low 1,240.01 · equity $1,000.00
SOL: flat, waiting · regime bear · 20d low 52.92 · equity $1,000.00


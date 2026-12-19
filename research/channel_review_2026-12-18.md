# Channel deep review — 2026-12-18 (scheduled, owner-approved one-time)
Scope: the 13 channels added 2026-12-18 (Signal Coach / Axe Labs / Prime Trader / ChartMaker / Justin Dehorty skipped as instructed).
Method: built-in browser; RSS feed (latest 15) + /videos page (30 titles) per channel; 29 videos opened, 23 transcripts read (cap 35; several picks were shorts/course lessons with no transcript),
5 GitHub repo pages read (read-only fetch; Vibe-Trading page could not be read). Nothing installed, signed up for, downloaded or run. No backtests.
Working notes (rules + short notes per video, no transcripts): research/reviews/channel_review_notes_20261218.md.
Lens: whole of Alpha — (a) strategies -> research/idea_queue.md; (b)-(d) testing methods, tools, process -> research/ops_ideas.md (O1-O18).

## Per channel
| Channel | Tier (was) | Why | Best ideas | Red flags |
|---|---|---|---|---|
| Algovibes | **A** (A) | Best testing-method source in the library: rebuilds paper strategies, random twins, post-publication window, independent rebuild, delay test | BREAKOUT-ENSEMBLE (Zarattini et al. 2025: multi-lookback N-day-high + rising trailing stop + vol sizing; rebuild 31%/yr DD 19%, post-pub -4% vs BTC -32%) TEST; exposure-matched B&H (O1) ADOPT; delay/random-calendar/shuffled-ranking placebos (O3) ADOPT | Paid community funnel on every video; many day-trading/guru roast titles (skip those) |
| CodeTrading (CodeTradingCafe) | **B** (A) | Real Python content but feed is now mostly shorts cut from CoinQuant-sponsored videos | MTF-HMA (4h HMA16/65 + RSI>52 + daily LinReg50 filter) TEST low prior; ML seed-spread rule (O8); Monte-Carlo course method list (O7) | CoinQuant affiliate in most videos; results from a black-box platform |
| BacktestAI | **C** (B) | Product channel for its own AI EA builder; intraday gold | Spec-vs-code diff (its AI silently added a rule) (O5) ADOPT | Product funnel, <100-view shorts, intraday only |
| 주식고수들의 매매법 | **B** (B) | Clear rule write-ups of named methods | CONFIRMED-BREAKOUT A/B (Donchian20 + volume + LWTI or ADX, wait for retest) TEST | Cherry-picked KR stock examples; loose attributions; "free guide in pinned comment" |
| 월가의 매매노트 | **B** (B) | Best rule write-ups of the Korean set | PYRAMID-LIVERMORE (10/20/30/40 adds) TEST; PULLBACK-MA Testa (5>25>75 pullback, trailing) TEST; Minervini VCP PARK (L-058) | Same cherry-picking; profit-legend titles |
| 매매법아카이브 | **C** (B) | Mostly 2h/intraday and paid-indicator promos | Variant C of CONFIRMED-BREAKOUT (SMA20/50 + ADX rising + largest-body bar) | "94% win rate" titles; $1,000/month indicator pitch |
| Michael Automates | **C** (B) | Gaussian Channel rules never stated; sells masterclass + Signum MCP | Nothing new (Claude schedules = ALREADY HAVE) | Forward test = 9 trades in a bull; exchange-connected AI (CONFLICTS) |
| Miles Deutscher Finance | **B** (B) | One strong methods video; repo lists useful for ops | 10,000-strategy test (breakouts beat twins most) -> BREAKOUT-ENSEMBLE; GARCH vol-target sizing -> VOL-TARGET TEST; check-calibration on twins (O2) ADOPT; tradermonty skills (O9) TRY read-only | Hype titles ($89k bots), Skool + affiliate links |
| AI Edge | **DROP** (C) | Business/AI-news repos; same company as Miles | — | Hype |
| Trading with DaviddTech | **C** (C) | Tools lens only | Nansen on-chain data PARK (O14); TV/broker MCPs CONFLICTS | Own product (TradingKit), "INSANE" bot titles |
| Trading Notes | **DROP** (C) | Discretionary SMC + NinjaTrader affiliate | — | Sign-up funnel |
| Humbled Trader | **DROP** (C) | Memes/shorts/broker promos (15 titles checked) | — | — |
| Creator Magic | **DROP** (C) | AI video tools, not Alpha (maybe HIVE Media) | — | — |

Verdict count: TEST 6 strategy cards (11 source ideas merged), ADOPT 8 ops/method items, TRY 2, PARK 9, DON'T NEED / CONFLICTS / ALREADY HAVE ~15.

## Top 10 for Ethan
| # | Idea | Type | Verdict | One-line reason |
|---|---|---|---|---|
| 1 | BREAKOUT-ENSEMBLE (Zarattini paper + Miles 80-vote ensemble, BTC SMA200 gate) | Strategy | TEST (first in this batch) | Two independent sources say breakouts beat random twins and the edge is in exit+sizing; ensemble attacks our single-lookback/clock luck (L-100) |
| 2 | VOL-TARGET sizing overlay on frozen R13/G100 | Strategy ingredient | TEST | Claimed DD 81%->63%, worst month 40%->19% at similar return; no new entry rule, 2 knobs |
| 3 | Exposure-matched buy & hold baseline | Method | ADOPT | Part-time strategies get DD credit for free today (L-073); this baseline makes "timing skill" measurable |
| 4 | Calibrate each C-check on random twins | Method | ADOPT | Keeps only checks that actually reject luck (neighbour-settings check removed 2x more randoms than reals) |
| 5 | PYRAMID-LIVERMORE sizing layer | Strategy ingredient | TEST | We always enter full size; scaling in only when right targets our few-big-trends P&L shape (L-065) |
| 6 | Delay-one-bar + independent rebuild + post-publication split | Method | ADOPT | Cheap; real edges decay smoothly, bugs and luck vanish |
| 7 | Spec-vs-code diff before reading results | Process | ADOPT | An AI coder silently added a rule in BacktestAI's demo — same risk with our analyst agents |
| 8 | CONFIRMED-BREAKOUT batch (volume/ADX/strong-bar confirm, wait for retest) | Strategy | TEST | Uses the new candles.py "strong bar" lead (L-102); joins Signal Coach batch A |
| 9 | PAPER risk layer design (drawdown circuit breaker, pre-trade gate, journal, post-mortem) from tradermonty/claude-trading-skills (MIT) | Ops | TRY read-only | Good blueprint for PAPER bots; copy ideas, install nothing, no keys |
| 10 | PULLBACK-MA (Testa 5/25/75) | Strategy | TEST (low prior) | First pure pullback entry; may lower overlap with R13 |
Also noted: Kronos PARK for phase 2 (seed spread -3..+40%); TradingAgents DON'T NEED (curl|sh install, LLM opinions); any exchange/broker/TradingView MCP CONFLICTS.

## What's left
- Backfill (tier A Algovibes): ~55 older titles not reviewed; next run = paper/backtest titles only, skip roasts/day-trading.
- Vibe-Trading repo page unread (fetch blocked) -> next weekly scan.
- Gosu/Wallga: 1 more transcript each was budgeted but skipped (formulaic; Livermore/Dennis already covered elsewhere).

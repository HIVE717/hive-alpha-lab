# Lesson review — first pass (2026-12-18, build session)

Process (now in RUNBOOK): weekly + at every card close. Merge duplicates, mark superseded lessons in the `status` column of lessons.csv
(`active`, `merged:L-xxx`, `superseded:L-xxx`, `refined:L-xxx`); never delete a row (history kept). Conflicts become small pre-registered tests.
Note: lessons.csv now has `status` as its 2nd column (11 older rows contain unquoted commas, so a trailing column would not parse; repair those rows at the next review).

## Status changes (13 of 98; all kept in the file)
| Lesson | New status | Why |
|---|---|---|
| L-003 judge on risk-adjusted return | superseded:L-089 | The bar is now ret/DD vs the EW-G50 honest baseline, not vs B&H alone |
| L-004 model missed maker fills | superseded:L-005 | L-005 measured it (1/5-1/3 of return); L-052 then moved the headline to 0.80% |
| L-010 breakout edge lives on daily | refined:L-037 | Holds for bar-count breakouts only, not ATR-scaled volatility rules |
| L-012 trend needs a regime gate | refined:L-026 | The gate fixes bear years only; chop needs its own ingredient |
| L-013 SMA200 lags turns | refined:L-087 | Quantified: recall ~40%, first legs never avoided ("bear-tail insurance") |
| L-019 let winners run (Supertrend) | merged:L-027 | Same rule confirmed on 2 cards; L-027 is the master |
| L-020 ingredients transfer only where proven (stops) | refined:L-036 | Stops transfer only when the entry is not already stretched |
| L-022 holdout chosen by its regime | merged:L-025 | Same R13 holdout overclaim; L-025 holds the process fix (reviewer before verdict); "pick windows before knowing their regime" kept in the briefing |
| L-028 stop 1.5xATR candidate | superseded:L-046 | Neighbour test: 1.25 is a cliff; prefer the side away from it (1.75) |
| L-034 VolSys beat B&H 3/3 | refined:L-071 | Headline was partly clock luck; the "no profit cap" intake screen stays valid |
| L-059 capped target + full stop | merged:L-027 | Third confirmation of "never cap trend winners" |
| L-066 gate hurts momentum (AwesomeMACD) | merged:L-035 | Third confirmation of L-035 |
| L-070 ex-best-trade before "beats B&H" | merged:L-065 | Same rule; L-065 is the master, now built into the standard report |

## Conflicts -> small pre-registered tests (no test run today)
1. **L-030 (filters that delay entry cost the winners) vs Signal Coach "wait for confirmation".** Test = retrofit #3 (Supertrend R6 + close above signal-candle high within 3 days) and HOMMA-3DAY in batch B, prediction already written in signal_coach_batch_intake.md. L-030 predicts: fewer trades, lower bull capture.
2. **L-102 (buying climax is followed by strength, 13/13 coins) vs VSA-WILLIAMS exit "sell on buying climax".** Pre-register inside batch C: climax exit vs plain 20-bar-low exit, same entries. Prediction: climax exit cuts winners and loses.
3. **L-102 (hammer near a 20-day low weak, 1/13) vs HOMMA-3DAY entry.** Prediction (batch B): hammer entries underperform long-bull-candle entries; Homma's confirmation step is the only part that might help.

## New lessons from this session: L-099 (walk_forward gap bug), L-100 (R13 clock offsets on 1d), L-101 (engine checks cannot see signal lookahead; C0 added), L-102 (pattern medians; textbook directions wrong).

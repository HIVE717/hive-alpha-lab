# Owner reference: two gold-strategy videos (2026-12-18) — intake

## Video 1: reviewer audit of a 5-signal gold daily strategy
Rules (as described): daily gold; 5 signals (EMA stack, StochRSI, volume flow, ATR trailing line, support/resistance);
>=3 of 5 agree -> long/short next open; stop = trailing line; target = 1R; flip on opposite signal. Exact settings not public (paid community).
Reviewer findings: code real; but next-open "virtual" exits gave ~45% of profit; real stops sit ~3x farther; pre-tuning years ~nothing;
most profit = longs in the 2023-26 gold rally (one year = 31% of profit); 40 of 222 rejected variants also "great" -> suspect simulator.
- ADOPT (process, into the standard report):
  A1 Random-twin test: same trade count, holding time, stops/targets, random entry days (all-random and long-only-random, 500 each).
     Strategy must beat >=95% of long-only random twins. Separates real timing from "the market went up".
  A2 Ex-best-YEAR: share of profit from the best year; report result without it (extends ex-best-trade).
  A3 Max adverse excursion: how far each trade went against us before closing (with 1-minute data), vs planned risk.
  A4 Placebo check: run 2-3 deliberately dumb rules through any new engine; if they look good, fix the engine before trusting it.
- PARK (strategy): "confluence vote" as an ingredient. Low prior: 1R target = profit cap (Exit Lab + queue screen: caps hurt trends),
  5 indicators = many knobs, edge only proven in a gold bull run. Eligible only inside the gold card, after the PAXG baseline, pre-registered,
  with our own simple settings (we don't have theirs). Crypto: same verdict; 1R cap expected to underperform R13 in trends.

## Video 2: AI rebuild of an MT5 gold scalper EA (H1 swing-high/low breakout, pending orders, trailing stop, 1-2 min holds)
- REJECT (strategy), archive. Reasons: holds minutes -> impossible at Kraken 0.40-0.80%/side (L-001); results came from MT5 1-minute-OHLC
  interpolation (a commenter's real-tick test: Sharpe 95 -> ordinary; original EA lost 37% out of sample 2024-25). We also don't copy
  commercial products.
- ADOPT (lesson only): any rule that acts inside a bar must be tested on finer data with real order placement; already our 1-minute
  worst-fill rule. Small useful hint: long breakouts of swing highs had a tiny edge, shorts none — consistent with our long-side findings.

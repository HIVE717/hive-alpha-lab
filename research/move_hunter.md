# Move Hunter — pre-registered definitions (written 2026-12-17 BEFORE any results)
Scope: BTC (2014-2024), ETH (2016-2024), SOL (2021-06 → 2024), daily UTC candles. 2025/2026 untouched.
**Big move:** from day t's close, price reaches ≥ +15% (PUMP) or ≤ -15% (DUMP) of that close within the next 10 days (using daily highs/lows).
  Events are de-duplicated: after an event starts at t, the next event of the same direction can start only after the move's extreme day.
**Pre-move snapshot (all knowable at day t's close):** regime (SMA200 rule), 20-day return, 5-day return, ATR14% of price and its percentile over the
  prior 365 days ("squeeze" = bottom 20%), volume vs 20-day average, distance to SMA200, close position vs the 20-day range, day of week.
**Base-rate test (the false-alarm check):** for each pre-stated precursor, P(big move in next 10 days | precursor) vs P(big move) on all days,
  per coin and per regime. A precursor is only interesting if the lift is ≥1.5x AND it held on at least 2 of 3 coins AND ≥30 events.
Pre-stated precursors: (P1) volatility squeeze, (P2) volume surge ≥2x, (P3) 20-day return ≤ -20% (capitulation), (P4) 20-day return ≥ +20% (momentum),
  (P5) close in the top 10% of the 20-day range, (P6) close in the bottom 10%. Direction-specific: report lifts for pumps and dumps separately.
Multiple testing note: 6 precursors × 2 directions × 3 regimes = 36 cells; expect ~2 lucky "hits" at random — require the 2-of-3-coins rule.

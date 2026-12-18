# Regime map — macro ingredient (bull / bear / chop)

## Rule (written 2026-12-17 07:20 UTC, BEFORE any results were computed)
Pre-registered by Claude for the overnight mission approved by Ethan on 2026-12-16. Fixed; not tuned after seeing results.

On daily (1440m Kraken) closes, for each day t, using only data known at that day's close:
- SMA200[t] = mean of the last 200 daily closes up to and including t.
- slope_up   = SMA200[t] > SMA200[t-20];  slope_down = SMA200[t] < SMA200[t-20]
- **bull** = close[t] > SMA200[t] AND slope_up
- **bear** = close[t] < SMA200[t] AND slope_down
- **chop** = everything else (price and slope disagree, or equal)
- **warmup** = first 219 bars of each coin (not enough history); never used for trading decisions.

Use in strategies: the label of the *signal* day's close decides the trade (entry at the next open), so there is no lookahead.
Coins: BTC (Kraken XBTUSD, labelled from data start; summary 2014 to Sep 2026), ETH, SOL (from data start).
2025 and Jan-Sep 2026 are labelled for description only. No strategy is tested on 2025 or 2026 in this mission.

## Results (computed after the rule above was written; tool: alpha/tools/regime.py)
Files: `regime_map.csv` (coin, date, close, sma200, regime — every day), `regime_summary_by_year.csv`.
First labelled day: BTC 2014-05-15, ETH 2016-03-18, SOL 2022-01-22 (SOL data starts 2021-06-17, so SOL 2021 is warm-up).
Data note: BTC daily file has 11 non-24h steps and ETH 5 (all early years); SMA is over rows, effect negligible.

### Days per regime by year (% of labelled days)
| Year | BTC bull / chop / bear | ETH bull / chop / bear | SOL bull / chop / bear |
|---|---|---|---|
| 2014 (from May) | 2 / 24 / 75 | – | – |
| 2015 | 23 / 19 / 58 | – | – |
| 2016 | 100 / 0 / 0 | 76 / 13 / 10 (from Mar) | – |
| 2017 | 100 / 0 / 0 | 85 / 7 / 8 | – |
| 2018 | 18 / 26 / 55 | 28 / 22 / 50 | – |
| 2019 | 39 / 30 / 30 | 25 / 41 / 34 | – |
| 2020 | 65 / 12 / 23 | 74 / 10 / 16 | – |
| 2021 | 63 / 33 / 3 | 97 / 3 / 0 | warm-up |
| 2022 | 0 / 16 / 84 | 1 / 18 / 81 | 0 / 17 / 83 (from Jan 22) |
| 2023 | 75 / 22 / 3 | 63 / 27 / 10 | 36 / 26 / 38 |
| 2024 | 74 / 22 / 4 | 64 / 19 / 17 | 76 / 21 / 3 |
| 2025 (descriptive only) | 73 / 17 / 10 | 31 / 29 / 40 | 29 / 29 / 42 |
| 2026 Jan-Sep (descriptive only) | 10 / 5 / 84 | 10 / 18 / 72 | 10 / 6 / 84 |

### Major bull and bear periods (≥60 days; same-label runs joined across chop gaps <30 days)
- BTC: bear 2014-06 → 2015-06 · bull 2015-10 → 2018-03 · bear 2018-06 → 2019-04 · bull 2019-05 → 2019-11 · bear 2019-12 → 2020-04 ·
  bull 2020-05 → 2021-05 · bull 2021-08 → 2021-12 · **bear 2022-02-28 → 2023-01-12** · bull 2023-01 → 2023-08 · bull 2023-10 → 2025-11 · bear 2025-11 → 2026-08 (descriptive).
- ETH: bull 2016-03 → 2016-10 · bull 2017-02 → 2018-03 · bear 2018-07 → 2019-04 · bear 2019-11 → 2020-04 · bull 2020-04 → 2022-01 ·
  **bear 2022-03 → 2023-01** · bull 2023-01 → 2023-08 · bull 2023-11 → 2024-07 · bear 2024-09 → 2024-11 · (2025-26 descriptive: bear 2025-02 → 07, bull 2025-07 → 11, bear 2026-02 → 08).
- SOL: **bear 2022-03 → 2023-04** · bull 2023-10 → 2025-02 · (descriptive: bear 2025-03 → 08, bear 2025-11 → 2026-08).

### Known weakness (observed in Turtle R13 on BTC 2014-20)
SMA200 lags: the first weeks of every new bull are still labelled bear (e.g. BTC 2019-03-30, 2020-04-07). A bear gate on longs skips
those trend-turn entries. Any change to the rule (faster SMA, price-only test) is a new pre-registered version, not a tweak of this one.

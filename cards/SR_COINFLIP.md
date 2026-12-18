# Standard report — COINFLIP

PLACEBO: random coin-flip entries and exits (10%/day)

Timeframe 1d · knobs 0 · variants tried 1 · dev data only (to 2024-12-31) · headline cost 0.80%/side, optimistic 0.40%.

**Verdict: FAILS dev screen**

| Check | Result |
|---|---|
| C0 no lookahead (signals stable when later bars are added) | PASS |
| C1 ret/DD > B&H on >=2/3 coins | FAIL |
| C2 EW 3-coin ret/DD > EW-G50 | FAIL |
| C3 folds bear+median ok on 3/3 | FAIL |
| C4 market types ok on >=2/3 | FAIL |
| C5 breadth ret/DD > B&H on >=6/10 | FAIL |
| C6 ex-best-trade>0 3/3 & ex-best-year>0 2/3 | FAIL |
| C7 twins >=95th pct on >=2/3 | FAIL |
| C8 all clock offsets >0 on >=2/3 | FAIL |

## Per coin, 2021-24 (0.80%/side; 0.40% in brackets)

| | BTC | ETH | SOL |
|---|---|---|---|
| Net % | +44% (+145%) | -69% (-42%) | +100% (+223%) |
| Worst drop (MTM) | 59% | 81% | 88% |
| Return / worst drop | 0.73 | -0.85 | 1.14 |
| Buy & hold net / drop / ratio | +217% / 77% / 2.83 | +345% / 79% / 4.35 | +158% / 96% / 1.65 |
| Honest baseline G50 net / drop | +355% / 37% | +488% / 41% | +366% / 66% |
| Trades, W/L, avg days | 67, 31/36, 10.0d | 78, 33/45, 9.5d | 60, 32/28, 11.8d |
| Net without best trade | +9% | -76% | +3% |
| Best year (share of gain) / net without it | 2023 (127.0%) / -9% | 2024 (nan%) / -73% | 2023 (237.0%) / -61% |
| Bull days: strat vs B&H (capture) | +52% vs +75% (0.7) | +5% vs +472% (0.01) | +224% vs +338% (0.66) |
| Sideways days: strat vs B&H | -2% vs +221% | -9% vs +6% | +39% vs +77% |
| Bear days: strat vs B&H | -4% vs -44% | -67% vs -27% | -55% vs -67% |
| Yearly folds: median / worst (B&H worst) | +47% / -57% (-74%), n=11 | -16% / -90% (-82%), n=8 | +49% / -85% (-94%), n=3 |
| Fold bull capture | 0.37 | 0.06 | 0.51 |
| Random twins: pct vs same-dir / all-random | 94 / 99 (twin median -46%) | 23 / 75 (twin median -44%) | 89 / 95 (twin median -37%) |
| MAE 1-min: median / worst (planned stop; trades >0.5pp past it) | -4.8% / -28.3% (None; None) | -4.4% / -64.2% (None; None) | -7.6% / -67.2% (None; None) |
| Clock offsets 0/4/8/12/16/20 UTC net | +44/-38/-33/-71/-49/-36 | -69/-82/-37/+11/+2/-80 | +100/-93/+27/-30/-20/-20 |

## Equal-weight portfolios (quarterly rebalance) vs honest baseline

| Universe | Strategy net / drop / ratio | EW-G50 | EW-G100 | EW-B&H |
|---|---|---|---|---|
| BTC+ETH+SOL 2021-24 | +53% / 70.1% / **0.76** (0.40%: 2.25) | 5.45 | 6.15 | 1.92 |
| BTC+ETH 2017-24 | +109% / 85.0% / **1.28** (0.40%: 7.03) | 531.69 | 483.56 | 442.31 |

## Breadth: 10 unseen coins 2021-24 (lite stops) — beats B&H ret/DD on 0/10; median net -41% vs B&H +50%

| Coin | Net | Drop | Ratio | B&H ratio | Trades W/L |
|---|---|---|---|---|---|
| XRP | +161% | 83% | 1.93 | 9.97 | 27/44 |
| ADA | -55% | 88% | -0.62 | 3.89 | 30/42 |
| DOGE | +3841% | 91% | 42.41 | 70.73 | 39/43 |
| LINK | -93% | 98% | -0.95 | 0.83 | 23/41 |
| LTC | -79% | 89% | -0.89 | -0.21 | 26/36 |
| ATOM | -9% | 94% | -0.09 | -0.06 | 27/46 |
| XMR | -28% | 76% | -0.37 | 0.28 | 32/41 |
| BCH | -60% | 86% | -0.7 | 0.26 | 29/45 |
| ALGO | -25% | 82% | -0.31 | -0.03 | 31/46 |
| XLM | -74% | 94% | -0.79 | 1.72 | 34/53 |

Notes: B&H pays one entry and one exit fill. Fold table uses B&H without fees (as walk_forward.py). Stops on breadth coins fill at the stop (no 1-minute files).
Random twins: same trade count, holding times and stop distances, random entry days (and random side for all-random), priced with daily bars; the strategy is repriced the same way.
Known biases (review 2026-12-18): twins shuffle stop distances between trades, which favours strategies WITH stops by ~5 percentile points (treat C7 near 95 as borderline);
breadth stops fill at the stop price (optimistic); short equity does not mark accrued carry until exit. Placebos fail mostly on costs: a low-turnover random rule is the harder control.
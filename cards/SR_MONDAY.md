# Standard report — MONDAY

PLACEBO: buy every Monday, sell Friday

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
| Net % | -93% (-64%) | -92% (-57%) | -96% (-83%) |
| Worst drop (MTM) | 96% | 96% | 98% |
| Return / worst drop | -0.97 | -0.96 | -0.98 |
| Buy & hold net / drop / ratio | +217% / 77% / 2.83 | +345% / 79% / 4.35 | +158% / 96% / 1.65 |
| Honest baseline G50 net / drop | +355% / 37% | +488% / 41% | +366% / 66% |
| Trades, W/L, avg days | 209, 80/129, 4.0d | 209, 85/124, 4.0d | 175, 76/99, 4.0d |
| Net without best trade | -94% | -94% | -97% |
| Best year (share of gain) / net without it | 2024 (None%) / -90% | 2021 (None%) / -93% | 2021 (None%) / -96% |
| Bull days: strat vs B&H (capture) | -83% vs +75% (-1.11) | -62% vs +472% (-0.13) | -10% vs +338% (-0.03) |
| Sideways days: strat vs B&H | +8% vs +221% | -44% vs +6% | -56% vs +77% |
| Bear days: strat vs B&H | -63% vs -44% | -62% vs -27% | -90% vs -67% |
| Yearly folds: median / worst (B&H worst) | -52% / -88% (-74%), n=11 | -48% / -95% (-82%), n=8 | -33% / -92% (-94%), n=3 |
| Fold bull capture | -0.27 | 0.02 | -0.21 |
| Random twins: pct vs same-dir / all-random | 51 / 85 (twin median -94%) | 50 / 90 (twin median -92%) | 18 / 67 (twin median -90%) |
| MAE 1-min: median / worst (planned stop; trades >0.5pp past it) | -3.5% / -35.9% (None; None) | -4.5% / -63.8% (None; None) | -7.1% / -62.6% (None; None) |
| Clock offsets 0/4/8/12/16/20 UTC net | -93/-91/-95/-92/-94/-94 | -92/-82/-92/-91/-93/-94 | -96/-87/-91/-91/-94/-90 |

## Equal-weight portfolios (quarterly rebalance) vs honest baseline

| Universe | Strategy net / drop / ratio | EW-G50 | EW-G100 | EW-B&H |
|---|---|---|---|---|
| BTC+ETH+SOL 2021-24 | -93% / 94.3% / **-0.98** (0.40%: -0.83) | 5.45 | 6.15 | 1.92 |
| BTC+ETH 2017-24 | -98% / 99.8% / **-0.98** (0.40%: -0.38) | 531.69 | 483.56 | 442.31 |

## Breadth: 10 unseen coins 2021-24 (lite stops) — beats B&H ret/DD on 0/10; median net -98% vs B&H +50%

| Coin | Net | Drop | Ratio | B&H ratio | Trades W/L |
|---|---|---|---|---|---|
| XRP | -84% | 94% | -0.89 | 9.97 | 74/135 |
| ADA | -96% | 99% | -0.98 | 3.89 | 70/139 |
| DOGE | -93% | 100% | -0.93 | 70.73 | 81/128 |
| LINK | -98% | 99% | -0.99 | 0.83 | 79/130 |
| LTC | -99% | 99% | -1.0 | -0.21 | 86/123 |
| ATOM | -99% | 99% | -1.0 | -0.06 | 88/121 |
| XMR | -99% | 100% | -1.0 | 0.28 | 73/136 |
| BCH | -98% | 99% | -1.0 | 0.26 | 82/127 |
| ALGO | -100% | 100% | -1.0 | -0.03 | 80/129 |
| XLM | -98% | 99% | -0.99 | 1.72 | 74/135 |

Notes: B&H pays one entry and one exit fill. Fold table uses B&H without fees (as walk_forward.py). Stops on breadth coins fill at the stop (no 1-minute files).
Random twins: same trade count, holding times and stop distances, random entry days (and random side for all-random), priced with daily bars; the strategy is repriced the same way.
Known biases (review 2026-12-18): twins shuffle stop distances between trades, which favours strategies WITH stops by ~5 percentile points (treat C7 near 95 as borderline);
breadth stops fill at the stop price (optimistic); short equity does not mark accrued carry until exit. Placebos fail mostly on costs: a low-turnover random rule is the harder control.
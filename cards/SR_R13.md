# Standard report — R13

Turtle 20-day breakout, 10-day exit, 2xATR stop, skip bear (frozen)

Timeframe 1d · knobs 4 · variants tried 14 · dev data only (to 2024-12-31) · headline cost 0.80%/side, optimistic 0.40%.

**Verdict: FAILS dev screen**

| Check | Result |
|---|---|
| C0 no lookahead (signals stable when later bars are added) | PASS |
| C1 ret/DD > B&H on >=2/3 coins | PASS |
| C2 EW 3-coin ret/DD > EW-G50 | FAIL |
| C3 folds bear+median ok on 3/3 | PASS |
| C4 market types ok on >=2/3 | PASS |
| C5 breadth ret/DD > B&H on >=6/10 | FAIL |
| C6 ex-best-trade>0 3/3 & ex-best-year>0 2/3 | FAIL |
| C7 twins >=95th pct on >=2/3 | PASS |
| C8 all clock offsets >0 on >=2/3 | PASS |

## Per coin, 2021-24 (0.80%/side; 0.40% in brackets)

| | BTC | ETH | SOL |
|---|---|---|---|
| Net % | +250% (+294%) | +453% (+509%) | +134% (+159%) |
| Worst drop (MTM) | 34% | 33% | 54% |
| Return / worst drop | 7.31 | 13.67 | 2.48 |
| Buy & hold net / drop / ratio | +217% / 77% / 2.83 | +345% / 79% / 4.35 | +158% / 96% / 1.65 |
| Honest baseline G50 net / drop | +355% / 37% | +488% / 41% | +366% / 66% |
| Trades, W/L, avg days | 17, 9/8, 34.5d | 14, 9/5, 33.4d | 15, 5/10, 23.7d |
| Net without best trade | +101% | +161% | -29% |
| Best year (share of gain) / net without it | 2021 (58%) / +70% | 2021 (88%) / +23% | 2023 (138%) / -28% |
| Bull days: strat vs B&H (capture) | +139% vs +75% (1.85) | +337% vs +472% (0.71) | +256% vs +338% (0.76) |
| Sideways days: strat vs B&H | +48% vs +221% | +26% vs +6% | -29% vs +77% |
| Bear days: strat vs B&H | -1% vs -44% | +0% vs -27% | -8% vs -67% |
| Yearly folds: median / worst (B&H worst) | +30% / -9% (-74%), n=11 | +11% / -18% (-82%), n=8 | +0% / -19% (-94%), n=3 |
| Fold bull capture | 0.32 | 0.33 | 0.01 |
| Random twins: pct vs same-dir / all-random | 99 / 100 (twin median -8%) | 100 / 100 (twin median -22%) | 87 / 96 (twin median -6%) |
| MAE 1-min: median / worst (planned stop; trades >0.5pp past it) | -2.8% / -9.2% (7.5; 1) | -3.8% / -11.1% (8.4; 3) | -7.4% / -14.3% (11.2; 2) |
| Clock offsets 0/4/8/12/16/20 UTC net | +250/+94/+180/+207/+46/+89 | +453/+530/+505/+93/+467/+360 | +134/+439/+453/+86/+377/+147 |

## Equal-weight portfolios (quarterly rebalance) vs honest baseline

| Universe | Strategy net / drop / ratio | EW-G50 | EW-G100 | EW-B&H |
|---|---|---|---|---|
| BTC+ETH+SOL 2021-24 | +109% / 29.7% / **3.67** (0.40%: 4.7) | 5.45 | 6.15 | 1.92 |
| BTC+ETH 2017-24 | +16928% / 43.5% / **389.44** (0.40%: 513.47) | 531.69 | 483.56 | 442.31 |

## Breadth: 10 unseen coins 2021-24 (lite stops) — beats B&H ret/DD on 2/10; median net +3% vs B&H +50%

| Coin | Net | Drop | Ratio | B&H ratio | Trades W/L |
|---|---|---|---|---|---|
| XRP | -11% | 90% | -0.13 | 9.97 | 5/17 |
| ADA | +156% | 91% | 1.71 | 3.89 | 4/9 |
| DOGE | +301% | 85% | 3.53 | 70.73 | 6/11 |
| LINK | -78% | 91% | -0.86 | 0.83 | 5/17 |
| LTC | -69% | 84% | -0.83 | -0.21 | 5/13 |
| ATOM | -17% | 76% | -0.22 | -0.06 | 5/14 |
| XMR | -16% | 57% | -0.29 | 0.28 | 8/9 |
| BCH | +46% | 51% | 0.9 | 0.26 | 7/12 |
| ALGO | +933% | 57% | 16.35 | -0.03 | 5/4 |
| XLM | +18% | 70% | 0.26 | 1.72 | 3/11 |

Notes: B&H pays one entry and one exit fill. Fold table uses B&H without fees (as walk_forward.py). Stops on breadth coins fill at the stop (no 1-minute files).
Random twins: same trade count, holding times and stop distances, random entry days (and random side for all-random), priced with daily bars; the strategy is repriced the same way.
Known biases (review 2026-12-18): twins shuffle stop distances between trades, which favours strategies WITH stops by ~5 percentile points (treat C7 near 95 as borderline);
breadth stops fill at the stop price (optimistic); short equity does not mark accrued carry until exit. Placebos fail mostly on costs: a low-turnover random rule is the harder control.
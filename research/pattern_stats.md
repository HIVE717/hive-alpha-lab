# Pattern stats (descriptive only — NOT a strategy claim)

Built 2026-12-18 by tools/candles.py stats. Dev data only (2017-01-01 or listing .. 2024-12-31; devdata guard). Coins: BTC, ETH, SOL + 10 breadth coins.
Event = pattern on day t (known at the close). Forward return = close t -> close 5 / 20 days later (close-to-close) (overlapping windows, correlated coins: counts overstate evidence, L-075).
Excess = pattern-day mean minus the same coin's all-day mean. Null = 1,000 draws of the same number of random days per coin; null_pct = where the pattern sits in that null (50 = chance).
Chance baseline (L-041): 22 cells; at a 95% two-sided band about 1.1 would fall outside by luck. Observed outside: 8.

Means are dominated by tails (review 2026-12-18: 20-day mean +7.8% but median +0.1%), so the median columns are shown too; a lead must hold on medians.

| Pattern | Days ahead | Events (coins +) | Mean fwd % | All days % | Excess pp | Median excess pp | Hit % vs all | Null pct |
|---|---|---|---|---|---|---|---|---|
| Hammer (long lower wick) | 5 | 1561 (4/13) | +0.61 | +1.75 | -1.14 | -0.46 | 49 vs 51 | 2 |
| Hammer near a 20-day low | 5 | 355 (0/13) | -1.97 | +1.75 | -3.75 | -0.65 | 47 vs 51 | 0 |
| Long green candle | 5 | 3772 (10/13) | +4.41 | +1.75 | +2.69 | +0.05 | 51 vs 51 | 100 |
| Long red candle | 5 | 3293 (8/13) | +2.46 | +1.75 | +0.70 | +0.92 | 56 vs 51 | 88 |
| Strong bar (big volume+range, close high) | 5 | 876 (10/13) | +4.39 | +1.75 | +2.63 | +0.59 | 54 vs 51 | 96 |
| Buying climax (new high, big volume, weak close) | 5 | 386 (12/13) | +5.49 | +1.75 | +3.62 | +1.37 | 57 vs 51 | 93 |
| Close in top third | 5 | 11216 (10/13) | +1.99 | +1.75 | +0.26 | -0.32 | 49 vs 51 | 82 |
| Close in bottom third | 5 | 9272 (5/13) | +1.56 | +1.75 | -0.21 | +0.33 | 52 vs 51 | 31 |
| Close above last 3-bar swing high | 5 | 2473 (10/13) | +2.54 | +1.75 | +0.87 | -0.07 | 50 vs 51 | 91 |
| Close above last 5-bar fractal high | 5 | 1649 (10/13) | +2.97 | +1.75 | +1.28 | +0.12 | 51 vs 51 | 92 |
| OBV breaks its last pivot high | 5 | 2590 (11/13) | +2.08 | +1.75 | +0.35 | -0.04 | 51 vs 51 | 74 |
| Hammer (long lower wick) | 20 | 1552 (6/13) | +6.88 | +7.82 | -0.96 | +0.38 | 51 vs 50 | 30 |
| Hammer near a 20-day low | 20 | 351 (1/13) | +1.10 | +7.82 | -6.87 | -0.60 | 48 vs 50 | 0 |
| Long green candle | 20 | 3766 (13/13) | +13.38 | +7.82 | +5.69 | +2.65 | 55 vs 50 | 100 |
| Long red candle | 20 | 3268 (7/13) | +7.89 | +7.82 | +0.03 | +0.93 | 52 vs 50 | 53 |
| Strong bar (big volume+range, close high) | 20 | 875 (13/13) | +14.68 | +7.82 | +6.77 | +5.09 | 59 vs 50 | 99 |
| Buying climax (new high, big volume, weak close) | 20 | 386 (13/13) | +21.92 | +7.82 | +13.59 | +6.16 | 60 vs 50 | 100 |
| Close in top third | 20 | 11155 (5/13) | +7.67 | +7.82 | -0.02 | -0.08 | 50 vs 50 | 51 |
| Close in bottom third | 20 | 9183 (5/13) | +7.30 | +7.82 | -0.61 | +0.09 | 50 vs 50 | 20 |
| Close above last 3-bar swing high | 20 | 2463 (11/13) | +9.80 | +7.82 | +2.35 | +0.38 | 51 vs 50 | 97 |
| Close above last 5-bar fractal high | 20 | 1646 (12/13) | +10.96 | +7.82 | +3.40 | +0.29 | 50 vs 50 | 99 |
| OBV breaks its last pivot high | 20 | 2578 (10/13) | +8.10 | +7.82 | +0.36 | +0.25 | 51 vs 50 | 61 |

Reading guide: a pattern is only worth a pre-registered card if it sits outside the null band at BOTH horizons, on most coins (coins +), and the excess survives costs (0.80%/side ~ 1.6 pp per round trip).
Overlapping 20-day windows and the common 2021/2024 rallies make the null band too narrow; treat any single cell as a lead, not evidence.
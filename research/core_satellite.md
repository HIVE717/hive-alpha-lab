# Core + satellite study (owner approved 2026-12-17). Pre-registered BEFORE results. Development data only (BTC/ETH/SOL 2021-24, BTC 2014-20).
Owner's point: buy & hold only works in bull markets — so every mix is judged on BEAR markets as much as on the total.
Portfolio = CORE (long-term holding) + SATELLITE (frozen Turtle R13). Rebalanced to target weights at the start of each calendar quarter
(0.40% fee on the traded amount). Fake $1,000 start.
| ID | Core | Satellite |
|---|---|---|
| S100 | none | 100% R13 |
| C30 / C50 / C70 | 30 / 50 / 70% plain buy & hold | 70 / 50 / 30% R13 |
| B100 | 100% buy & hold | none |
| G50 | 50% GATED core: holds the coin only when the previous day's regime is not bear (sells at the next open when bear starts, re-buys when it ends; 0.40% per switch) | 50% R13 |
| G100 | 100% gated core (reference) | none |
Judged on: total net, mark-to-market max drawdown, bull / sideways / bear days, and bear years 2022 (all coins), 2014 and 2018 (BTC).
Pass idea: a mix is interesting if it keeps ≥70% of buy & hold's bull-day gain AND loses less than half of buy & hold in bear days, on ≥3 of 4 markets.

## Results 2026-12-17 (development only; cards/core_satellite_table.csv; tools/core_satellite.py)
| Market | B&H net / DD | R13 only | 50/50 plain | **G50 gated core + R13** | G100 gated core |
|---|---|---|---|---|---|
| BTC 21-24 | +222% / 76.7% | +294% / 31.8% | +315% / 53.8% | **+391% / 36.7%** | +451% / 53.7% |
| ETH 21-24 | +352% / 79.3% | +509% / 32.1% | +552% / 50.0% | **+535% / 40.9%** | +481% / 57.3% |
| SOL 21-24* | +163% / 96.3% | +159% / 52.6% | +375% / 75.5% | **+409% / 65.7%** | +626% / 79.0% |
| BTC 14-20 | +3,829% / 83.6% | +2,426% / 51.2% | +4,346% / 62.3% | **+4,460% / 52.3%** | +5,259% / 67.7% |
| Bear years (2022 BTC/ETH/SOL, 2018 BTC) | -64 / -67 / -94 / -74 | -8 / 0 / 0 / -6 | -38 / -33 / -65 / -45 | **-8 / -15 / -24 / -31** | -7 / -28 / -47 / -55 |
*SOL window starts 2021-08-26 for every mix (R13 warm-up), so SOL B&H here is +163%, not +370%.
- Pass rule (pre-stated): G50 keeps 72-159% of B&H's bull-day gain AND loses ≤5% on bear days vs B&H -27 to -67% → passes 4 of 4. (C30 passes 3 of 4.)
- Honest caveats: bear-day losses are ~0, but bear YEARS still lose (2018 -31%) because the 200-day rule turns "bear" late — the first leg of each crash is
  labelled bull/sideways. Drawdowns are still 37-66%. 7 mixes tested (luck risk). The gate rule is the one the reviewer flagged as "chosen with prior knowledge".
- Round line: Observed plain buy & hold as a core adds big bear-year losses, while a gated core keeps most of the bull run and avoids most of the bear →
  Learned the "core" must itself sit out bear markets → Changed core = gated buy & hold, 50/50 with R13 → Net +391% vs B&H +222% / R13 +294% (BTC 21-24),
  2022 -8% vs -64% → **Candidate. Next: independent review, then add to PAPER as a second forward test.**

## Independent review (2026-12-17): APPROVE WITH CONDITIONS, PAPER only — research/reviews/REVIEW-G50-2026-12-17.md
RESTATEMENT (lead): "G50 passes 4 of 4" is withdrawn as evidence. The bear-day test is close to circular (bear days are defined by the same label that
switches gated sleeves off), and C50, G70 and G100 also pass 4 of 4 under the same rule. Accepted framing: **G50 = a 200-day trend filter on the coin
(G100 supplies most of the return) + R13 to lower drawdown** (net ÷ DD better than G100 in 3 of 4).
Front-page facts: first legs of crashes are NOT avoided (peak → first bear label: BTC 21-22 G50 -30% vs B&H -34%; SOL -47% vs -63%; BTC 2018 -50% vs -66%;
BTC 2019-20 G50 -48% vs B&H -39% — worse). Bear years still lose (2018 -31%). Drawdowns 37-66%. Short bear flags miss rebounds (ETH Mar-Apr 2022 +34% missed).
Robustness: G50 beats B&H in 31/36 and R13-only in 33/36 settings; weight 30/50/70 all similar (50% not special); 1-day extra label lag ETH 535% → 449%.
Conditions met today: G100 runs beside G50 in PAPER; PAPER spec written in tools/shadow_gated.py (fill timing + logged open-vs-close slippage, mid-trade
rebalance approximation, same-coin exposure); PAPER = mechanics only; no LIVE without a fresh unseen non-bear window. Replay: shadow G100 = backtest ±0.4 pp.

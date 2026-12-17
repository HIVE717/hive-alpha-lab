# Breadth test — frozen R13 / G100 / G50 on 10 coins never used in development
Analyst: strategy research analyst (parallel), 2026-12-17. Code: tools/breadth_test.py. Cards: cards/breadth_*.

## 1. Pre-registration (written BEFORE any strategy was run on these coins)
**Purpose.** Fresh-data test of the FROZEN rules (no tuning, no parameter changes) with many more trades than the ~15-25 per market behind current verdicts (L-047/L-048).

**Coin selection rule (fixed before looking at any data result except availability/volume):** Kraken USD-quoted spot pairs (daily `_1440` files in raw/Kraken_OHLCVT_Full.zip) with
continuous daily data from ≤ 2020-07-01 through 2024-12-31 (allows ≥ 200-day SMA warm-up before 2021). "Continuous" = no gap > 5 days in that span.
Rank by median daily USD volume (close × volume) over 2021-01-01..2024-12-31; take the top 10 excluding BTC/XBT, ETH, SOL, stablecoins
(USDT, USDC, DAI, PAX/USDP, TUSD, BUSD, PYUSD, UST…), fiat (EUR, GBP, CHF, AUD, CAD, JPY…), wrapped/tokenized (WBTC, xStocks, ETH2.S-style staked
tokens) and gold tokens (PAXG). Ties/ambiguities decided by the rule, not by results.

**Window.** Development window only: 2021-01-01 → 2025-01-01. Never 2025/2026.

**Strategies (all frozen, unchanged code paths):**
- R13: tools/exit_lab.run default (20-day breakout, 10-day exit, 2×ATR stop, enter only if signal-day regime ≠ bear).
- R6 (ungated reference): same engine with long_ok = bull/chop/bear.
- G100: gated core (hold when previous day's regime ≠ bear; switch at next open) — same formula as tools/core_satellite.py.
- G50: 50% G100 + 50% R13, quarterly rebalance (core_satellite.portfolio logic).
- Buy & hold (daily mark-to-market from the first open of the window).

**Stops — LITE approach (disclosed):** these coins have no 1-minute files, so stops fill AT the stop price (or the open if it gaps through), as in
onboarding kit lite.py. This is optimistic vs the lab's worst-1m-fill; the 0.80% stop fee is still charged.

**Costs:** headline REALISTIC = 0.80% per side on every market fill (entries, exits, stops, gate switches, rebalancing turnover). Optimistic 0.40% also shown.

**Per coin report:** trades, W/L, net %, MTM max DD, ret/DD, net ex-best-trade (R13, R6), 2022 return, bull/sideways/bear-day returns vs B&H.

**Pre-registered summary questions (realistic cost) — each answer is a count out of 10, stated without spin:**
1. In how many of 10 coins does R13 beat R6-ungated on net return? (Development claim to test: the gate helps. A fresh-data "yes" needs ≥ 6/10.)
2. In how many does R13 have a smaller MTM max drawdown than B&H? (Claim: R13 roughly halves DD. "Yes" needs ≥ 8/10.)
3. In how many does G50 beat B&H on ret/DD (net % / MTM DD %)? ("Yes" needs ≥ 6/10.)
4. Pooled over all 10 coins: is R13's win/loss pattern consistent with BTC/ETH/SOL development (win rate ~30-45%, a few large winners carry net,
   average loss small vs average win)? Report pooled trades, win rate, avg win, avg loss, payoff ratio, share of gross profit from top 10% of trades,
   and pooled ex-best-trade-per-coin result.
Extra (not pass/fail): count of coins where R13 / G50 beat B&H on net; ex-best-trade check (L-065/L-070) before any "beats B&H" claim.
Every threshold above was written before running; each can fail (L-039).

## 2. Coins selected (rule applied mechanically; cards/breadth_universe.csv has all 760 USD pairs)
Eligible + ranked by 2021-24 median daily USD volume, after removing USDT, XBT, ETH, USDC, EUR, GBP, DAI:
**XRP ($5.3M/day), ADA, DOGE (Kraken XDG), LINK, LTC, ATOM, XMR, BCH, ALGO, XLM ($0.60M/day).** Next in line would have been TRX, EOS.
SOL/DOT etc. not eligible by the ≤2020-07-01 start rule (SOL excluded anyway). Only gap found: LSKUSD (56 d) — not near the top 10 anyway.
Data: daily files read directly from the split zip with a streaming multi-part reader (no reassembly; scratch outside the user folder);
written as new files kraken_ohlcvt/{XRP,ADA,XDG,LINK,LTC,ATOM,XMR,BCH,ALGO,XLM}USD_1440.csv. No gaps > 1 day in 2020-07..2024-12.

## 3. Engine check (before results)
breadth_test.py re-uses exit_lab.run (R13/R6) and the core_satellite formulas with the fee as a parameter. On BTC 2021-24 at 0.40% it gives
G100 +451% / DD 53.7% (card: +451 / 53.7, exact), G50 +399% (card +391), R13 +306% (card +294; the gap = lite stops vs 1-min worst fill).
R13 BTC at 0.80% lite: +254.8% (lab worst-fill +250%). So lite stops flatter results by a few points; all new-coin numbers carry that optimism.
B&H here pays one 0.80% entry and one exit fill.

## 4. Results — realistic cost 0.80%/side (cards/breadth_table.csv has 0.40% too; trades in breadth_trades.csv)
| Coin | B&H net / DD | R6 net / DD | R13 net / DD | R13 trades W-L | R13 ex-best | G100 net / DD | G50 net / DD | 2022: B&H · R13 · G50 |
|---|---|---|---|---|---|---|---|---|
| XRP | +831 / 83 | -18 / 91 | -11 / 90 | 22: 5-17 | -74 | +727 / 75 | +249 / 82 | -59 · -34 · -37 |
| ADA | +357 / 92 | +18 / 94 | +156 / 91 | 13: 4-9 | +6 | +587 / 84 | +712 / 68 | -81 · 0 · 0 |
| DOGE | +6,542 / 92 | +526 / 83 | +301 / 85 | 17: 6-11 | +4 | +8,609 / 83 | +3,613 / 83 | -59 · -17 · -24 |
| LINK | +75 / 90 | -86 / 92 | -78 / 91 | 22: 5-17 | -89 | -6 / 93 | -31 / 88 | -71 · -31 · -43 |
| LTC | -19 / 89 | -79 / 89 | -69 / 84 | 18: 5-13 | -76 | -53 / 89 | -56 / 85 | -52 · -20 · -15 |
| ATOM | -6 / 92 | +9 / 73 | -17 / 76 | 19: 5-14 | -64 | +51 / 78 | +25 / 75 | -71 · -44 · -51 |
| XMR | +22 / 79 | -36 / 67 | -16 / 57 | 17: 8-9 | -38 | -68 / 93 | -37 / 78 | -36 · -13 · -40 |
| BCH | +25 / 94 | +17 / 52 | +46 / 51 | 19: 7-12 | -16 | +291 / 75 | +176 / 64 | -78 · 0 · 0 |
| ALGO | -2 / 96 | +604 / 67 | +933 / 57 | 9: 5-4 | +267 | +301 / 78 | +640 / 65 | -90 · -23 · -44 |
| XLM | +156 / 90 | -42 / 86 | +18 / 70 | 14: 3-11 | -70 | +137 / 88 | +142 / 77 | -73 · 0 · 0 |
| **median** | **+50 / 91** | **-5 / 84** | **+3.5 / 80** | | | **+214 / 83** | **+159 / 77** | **-71 · -18 · -31** |
Market-type (R13 vs B&H, same days): bear days — R13 small (0 to -14%) vs B&H -12..-77% on 8/10 (XMR, LINK B&H were up on "bear" days).
Sideways days — R13 ≥ B&H on only 2/10 (ADA, LINK). Bull days — R13 captures ≥ half of B&H on only 4/10. R13 2022 better than B&H 10/10.

## 5. Pre-registered answers (realistic 0.80%; 0.40% in brackets)
1. **R13 beats R6 on net: 8/10 [8/10] → YES (≥6).** The gate's 2022 protection replicates on fresh coins. Caveat: it beats R6 mostly by losing less;
   median R13 is only +3.5% over 4 years.
2. **R13 MTM DD < B&H: 8/10 [9/10] → passes the count (≥8) but FAILS the claim behind it.** Median R13 DD is 80% (B&H 91%); 7/10 coins have R13 DD
   ≥ 57%; XRP/LINK/ADA ~90%. On BTC/ETH (31-33%) R13 cut DD by more than half; on these coins it does not. My threshold was too easy (L-039 again).
3. **G50 ret/DD > B&H: 5/10 [5/10] → NO (needed ≥6).** G50 beats B&H on net 4/10 [5/10]; G100 beats B&H on net 5/10 [7/10].
   G50 DD < B&H on 10/10, but by little (median 77% vs 91%).
4. **Pooled R13 pattern is NOT consistent with development.** 170 trades on the new coins (R6: 232) vs 46 on BTC/ETH/SOL (same lite engine):
   win rate 31% vs 50%; avg loss -12.9% vs -7.5%; avg win +52.9% vs +34.1%; payoff 4.1 vs 4.6; median trade -9.7% vs -0.3%; stop-outs 57% vs 26%
   of trades; top 10% of trades = 82% of gains (dev 67%). **Remove each coin's single best trade and the pooled mean trade goes from +7.7% to -1.5%.**
   The biggest winners cluster in one event (Nov-2024 alt rally: XLM +295%, XRP +248%, ADA +143%, DOGE +157%, ALGO +125%).
Extra: R13 beats B&H on net 2/10 (BCH, ALGO); after ex-best only ALGO. R13 net > 0 on 5/10.

## 6. Reading (lead to review)
- The fair, many-trade test says R13 is **a BTC/ETH-shaped result**: the 2×ATR stop on altcoins with wider swings turns most breakouts into stop-outs.
  Its one robust property is the bear gate (2022 loss much smaller on 10/10; beats R6 8/10). It is not a return engine on alts and not a DD halver there.
- G100 (the 200-day filter) carries the book on alts as on BTC; G50 does not beat B&H on risk-adjusted terms often enough (5/10).
- Nothing here was tuned. Results are optimistic in one known way (lite stops). 2025/2026 untouched.
- Implication for PAPER: keep R13/G50 PAPER on BTC/ETH/SOL only; do not extend R13 to alts. Any alt version would be a NEW card (e.g. ATR-scaled
  stop width or volatility-scaled size), pre-registered, tested first on these 10 coins' data only after a fresh hold-out is set aside.

## 7. Proposed lessons (no IDs; lead to assign)
- Breadth test: on 10 never-used coins, R13's pooled win rate fell from 50% to 31%, stop-outs rose from 26% to 57% and the mean trade turned negative
  without each coin's best trade → results built on 3 large-cap coins do not transfer to alts; always run a breadth test before calling a rule robust.
- "Smaller DD than B&H" is a near-certain pass for any part-time strategy (B&H DD ~90% on alts); pre-register DD tests as a ratio (e.g. ≤ 0.6× B&H), not a count.
- The skip-bear gate is the one ingredient that replicated out of sample (2022 better 10/10, beats ungated 8/10) — treat it as a reusable ingredient,
  independent of the breakout engine.
- Big winners across coins are correlated (Nov-2024 alt rally); pooled trade counts overstate independent evidence — count events, not trades.

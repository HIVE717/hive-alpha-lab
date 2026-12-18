# Rotation study — hold the strongest 3 coins of a 13-coin universe when BTC is not in bear, else cash
Analyst: strategy research analyst, 2026-12-17. Code: tools/rotation.py. Cards: cards/rotation_*.
Status: PRE-REGISTRATION written before any rotation result was computed (only data availability/gaps were checked).

## 1. Pre-registration (frozen; no tuning after results)
**Why.** Single-coin indicator cards failed the hard tests; on 10 unseen coins Turtle R13 did not generalise but the skip-bear gate did
(L-072, L-074). Rotation uses that gate and is tested on 13 coins from the start.

**Universe (fixed).** BTC, ETH, SOL + the 10 breadth coins chosen by the pre-registered liquidity rule in research/breadth_test.md:
XRP, ADA, DOGE(XDG), LINK, LTC, ATOM, XMR, BCH, ALGO, XLM. Kraken USD daily candles (kraken_ohlcvt/*_1440.csv).
A coin is eligible on a signal day only if it has a candle that day and 84 days earlier (so SOL joins in Sept 2021).
Missing candles (≤2-day gaps, 2018-01 only) are forward-filled with the last close (no trading on a missing day).

**Windows.** Development (judged): 2021-01-01 → 2025-01-01. Extra history (reported, NOT part of the pass rule):
2018-01-01 → 2021-01-01, dynamic universe — 6 eligible coins at start (BTC, ETH, XRP, LTC, XMR, BCH), XLM/ADA/ATOM/LINK/DOGE/ALGO join as
they reach 84 days of history (12 coins by mid-2020). Never 2025/2026.

**Base design (ONE design).**
- Signal day: every SUNDAY (UTC daily close). Rank eligible coins by 84-day (12-week) return = close_t / close_{t-84} − 1.
- Hold the top 3, equal weight (1/3 each). No absolute-momentum filter, no volatility weighting.
- Market gate: BTC regime label of the signal day (tools/regime.py: bear = close < SMA200 and SMA200 falling vs 20 days ago).
  If bear → 100% cash until the next signal day. Gate and ranking are both evaluated weekly only (one clock).
- Fills: next day's OPEN (Monday). At each signal the book is reset to the target weights (full rebalance to 1/3 each, or to cash);
  fee 0.80% per side on every traded amount (REALISTIC headline; market orders). 0.40% shown as the optimistic case.
- Mark-to-market daily at the close; cash earns 0.
- Robustness (L-069): the same design is also run with the signal day on each of the 7 weekdays (offsets Mon..Sun).

**Benchmarks (same window, same 0.80% fee).**
- EW B&H: equal-weight buy & hold of all eligible universe coins, rebalanced monthly (last close of each month → next open), fees on traded amounts;
  new coins join at the first monthly rebalance after they become eligible.
- BTC B&H (one entry fill, one exit fill).
- G100 on BTC (hold BTC when the previous day's regime ≠ bear; switch at next open) — formula of tools/breadth_test.sleeves.

**Pass rule (all four must hold; at 0.80%; development window 2021-24).**
1. Base (Sunday) rotation MTM ret/DD (net % / MTM max DD %) > EW B&H ret/DD AND > BTC B&H ret/DD.
2. Condition 1 holds for ≥ 6 of the 7 weekday offsets.
3. Ex-best-3-periods: remove the base rotation's 3 best holding periods (weekly signal-to-signal returns), recompute equity and MTM DD;
   its ret/DD must still be > EW B&H AND > BTC B&H ret/DD.
4. Bear year: base rotation's 2022 loss ≤ half of EW B&H's 2022 loss (a 2022 gain passes).
Any failure → FAIL (no re-scoring, no parameter change in this study).

**Reported (not pass criteria):** net, MTM DD, ret/DD, trades, turnover (traded notional / average equity per year), fees paid,
per-year 2021-24, BTC-regime columns bull/chop/bear (label of the previous day, as breadth_test), ex-best-3, offset spread (min/median/max),
coin contribution (concentration; share of total P&L per coin) and an ex-top-coin rerun (universe without the biggest contributor),
2018-20 extra-history window, DD ratio vs EW B&H (L-073). Benchmarks G100 on BTC shown alongside.

---
## 2. Results (computed after the pre-registration above; nothing was changed after results)
Run: `python3 tools/rotation.py` then `python3 tools/rotation.py charts` (~10 s). Files: cards/rotation_table.csv (all windows, both fees, all offsets),
rotation_concentration.csv, rotation_trades_2021.csv / _2018.csv (base design holdings), rotation_equity_2021_24.csv, rotation_net.png,
rotation_offsets.png, rotation_regime.png. Sanity: BTC B&H 2021-24 +217.3% here vs +222.4% in STATUS (different first-fill convention; same order).

### VERDICT: FAIL (3 of 4 pass conditions fail)
| Condition (2021-24, 0.80%) | Result | |
|---|---|---|
| 1. Base ret/DD > EW B&H and > BTC B&H | ROT Sun 4.30 vs EW B&H **8.75** and BTC B&H 2.83 | **FAIL** (beats BTC only) |
| 2. Holds on ≥ 6/7 weekday offsets | 5/7 (Mon, Wed, Thu, Fri, Sat pass; Tue 7.94 and Sun 4.30 fail) | **FAIL** |
| 3. Ex-best-3 holding periods still ahead | −29.1% net, ret/DD −0.34 | **FAIL** |
| 4. 2022 loss ≤ half of EW B&H 2022 loss | −33.7% vs EW −69.8% (limit −34.9%) | pass (by 1.2 pp) |

### Headline table — development 2021-01-01 → 2025-01-01, REALISTIC 0.80% per side (0.40% optimistic in brackets)
| Strategy | Net | MTM DD | ret/DD | 2021 | 2022 | 2023 | 2024 | Bull | Chop | Bear | Fees $ (of $1,000 start) | Turnover x/yr |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EW B&H 13 coins (monthly) | +711% (+739%) | 81.3% | 8.75 | +470 | −70 | +126 | +109 | +756 | +73 | −45 | 300 | 2.4 |
| BTC B&H | +217% (+220%) | 76.7% | 2.83 | +58 | −64 | +156 | +119 | +75 | +221 | −44 | 34 | 0.7 |
| G100 on BTC | +427% (+448%) | 54.5% | 7.83 | +30 | −7 | +110 | +107 | +75 | +211 | −3 | 177 | 2.6 |
| **ROTATION base (Sun)** | **+369% (+536%)** | **85.8%** | **4.30** | +104 | −34 | +57 | +121 | +481 | −3 | −17 | **1,347** | **21.0** |
| ROT Sun ex-best-3 periods | −29% | 85.8% | −0.34 | −45 | −34 | +57 | +24 | | | | | |
| ROT Sun, universe without DOGE | +110% | 83.7% | 1.31 | +6 | −34 | +59 | +89 | | | | 732 | 21.3 |
Bull/Chop/Bear = compounded return over days labelled by BTC's regime on the previous day (2021-24: 775 bull, 341 chop, 345 bear days).

**Base design activity:** 209 weekly rebalances, 103 coin holdings (W/L 48/55 by price, 47% win), average holding 33 days.
Fees ate $1,347 against a final profit of $3,691; going from 0.40% to 0.80% costs 167 pp (+536% → +369%). Turnover ~21x equity per year
(weekly full re-weighting to 1/3 each plus ~1 coin switch per week).

**Offset spread (L-069):** net +369% (Sun) … +636% (Tue) … +2,722% (Fri); median ret/DD 9.56 (Wed) vs EW B&H 8.75.
The spread comes almost entirely from 2021 (Sun +104% vs Thu +787% / Fri +1,264%): which day the April-2021 DOGE/alt spike was caught.
A 7x spread in final value from the weekday alone = the headline is decided by the clock, not the rule.

**Concentration (base, 0.80%):** DOGE contributed 64% of total P&L from 5 holdings (one holding 2021-02-01→2021-07-19, price +391%);
ADA 26%, XLM 26%, SOL 16%; XRP −37%, ALGO −13%, LTC −7%, ETH −6%. Best 3 holding periods: 2021-04-12 +112%, 2024-11-18 +78%, 2021-02-01 +75%
— two in the 2021 alt mania and one in the Nov-2024 alt rally (the same correlated event as L-075). Remove DOGE from the universe → +110%, ret/DD 1.31.

**Why the gate did not protect the rotation (drawdown 85.8%, worse than EW B&H's 81.3%):** peak 2021-05-07 → trough 2023-08-17.
The May-2021 alt crash (holdings XRP −56%, ADA −43%) happened while BTC was still labelled bull/chop (L-013 lag), and in 2022-23 the
58 chop days of 2022 plus the bull-labelled 2023 months kept re-entering last quarter's winners, which then fell. The gate cut the 2022
loss to −34% (EW −70%), but losses in chop and bull-labelled weeks after the top kept the drawdown at B&H level.
Momentum ranking adds turnover and single-coin risk; it did not add return over simply owning all 13 (EW B&H beats the base on net, DD and ret/DD).

### Extra history 2018-01-01 → 2021-01-01 (dynamic universe 6 → 12 coins; reported, not part of the pass rule)
| | Net | MTM DD | ret/DD | 2018 | 2019 | 2020 |
|---|---|---|---|---|---|---|
| EW B&H | −31% | 89.4% | −0.35 | −83 | +11 | +257 |
| BTC B&H | +104% | 81.4% | 1.28 | −74 | +94 | +301 |
| G100 BTC | +65% | 63.7% | 1.02 | −56 | +44 | +158 |
| ROT Sun | −84% | 91.0% | −0.92 | −78 | −38 | +19 |
All 7 offsets lose 84-94% in 2018-20 (every offset below both benchmarks). 2018: BTC was labelled chop (not bear) during the Jan-Mar alt crash,
so the rotation held the falling alts; 2019: momentum on few coins whipsawed (−34..−44% while BTC +94%).

### Caveats (disclosed)
- Universe was chosen by 2021-24 liquidity (breadth rule) — coins that stayed liquid to 2024 (survivorship). This flatters both the rotation and
  EW B&H in 2021-24; it does not explain the failure.
- Holding W/L uses price return entry-open→exit-open per coin holding (fees not included; weekly re-weighting trims not counted as separate trades).
- Ex-best-3 replaces the 3 best weekly holding periods with flat (cash) days and recomputes equity and MTM DD. Its turnover column is not meaningful.
- Cash earns 0. Daily candles, next-open fills, no slippage beyond the 0.80% fee.

### What this means for the book
- Pre-registered rotation (top 3 by 12-week return, BTC skip-bear gate, weekly) FAILS: it is a noisier, costlier version of holding the basket.
- The bear gate again did what it does (2022 −34% vs −70%), but on alts the 200-day BTC label is too slow for alt crashes that start in BTC
  bull/chop (May 2021, Jan 2018). Consistent with L-013, L-029, L-074.
- G100 on BTC remains the best risk-adjusted benchmark here except EW B&H (7.83 vs 8.75; DD 54% vs 81%).
- No further rounds on this card from this study (no tuning after results). If the lead wants a follow-up, it needs a NEW pre-registration
  (e.g. gated EW basket = "G100 on the basket", which is a different design, not a rescue of this one).

## 3. Proposed lessons (no IDs; lead to assign)
1. ROTATION | 13 coins 2021-24 0.80% | Weekly top-3 momentum rotation with BTC skip-bear gate: ret/DD 4.30 vs EW basket 8.75; 64% of P&L from DOGE;
   ex-best-3 periods −29% | Cross-sectional momentum on a small crypto universe is a bet on catching one or two mania coins; it does not beat
   simply holding the basket | rotation / momentum / all multi-coin cards
2. ROTATION | offsets | Same rule with 7 signal weekdays: +369% … +2,722% (7x), all from 2021 | Weekly-rebalanced multi-coin strategies carry the
   same hidden clock parameter as resampled candles (extends L-069): report all 7 offsets before any claim | robustness / process
3. ROTATION | gate on alts | Gated rotation MTM DD 85.8% > EW B&H 81.3%; May-2021 and Jan-2018 alt crashes started while BTC was bull/chop |
   A BTC SMA200 gate protects against BTC bear years only; alt-specific crashes start earlier — an alt sleeve needs its own (faster) risk control | regime ingredient / alts
4. ROTATION | costs | Weekly full re-weighting = ~21x turnover/yr; fees $1,347 on a $1,000 start (+536% → +369% from 0.40% to 0.80%) |
   Rebalance-to-equal-weight every week is a fee engine at taker cost; any rotation redesign must trade only on membership changes or bands | costs / rotation
5. ROTATION | 2018-20 | All 7 offsets lost 84-94% in 2018-20 while BTC B&H +104% | A rule that only works in 2021-24 alt mania fails the
   "judge across several bear and bull transitions" standard (L-025) | process / extra history

# Independent review — VolatilitySystem R1 (card #3, spot long leg, native 1h with 3h signal)
Reviewer: fresh agent, no prior context. 2026-12-17. Read-only on project files; scratch in `scratch_volsys/` (rv.py, run1-3.py, grid.csv). Development data only (< 2025-01-01).

## Verdict: MORE ROUNDS (at most one, pre-registered) — do NOT freeze, do NOT start PAPER yet
The code is correct and has no lookahead. The claim "beats buy & hold on ETH and SOL" is not robust, though. At realistic cost, each of those wins rests on **one 2021 trade**. The result also swings by hundreds of points when the 3h buckets start at 01:00 or 02:00 UTC instead of 00:00, with the rule otherwise identical. What *is* robust is crash insulation in 2022. That is a risk property, not alpha over buy & hold.

## What I ran
- Wrote an independent re-implementation: groupby 3h buckets, with an assert that every value becomes visible only on the 1h candle that closes at or after the bucket's end. Entry/exit signals match `volsys_sim.signals` **0 mismatches** in all 4 markets. Net, trade counts and fees reproduce exactly (BTC21 +107.9% realistic, 68 trades).
- Hourly mark-to-market drawdown, net excluding the best 1-3 trades, worst trade and gap, and returns by year vs B&H, all at 0.80% per side.
- Ran a 29-configuration grid at realistic cost: ATR period {10, 14, 20} × multiple {1.5, 2.0, 2.5} × signal TF {2h, 3h, 4h}, plus 3h bucket phase {+1h, +2h} and signal lag {−1h (deliberate lookahead, sanity check), +1h, +2h}.
- Checked the source history with a git clone. Nothing ran on 2025 or 2026.

## Findings (most severe first)

**1. The B&H win on ETH and SOL depends on one trade each (High).** All figures at realistic cost:

| | Net | Ex-best-1 | Ex-best-3 | B&H | Ret/DD (hourly MTM) | B&H ret/DD |
|---|---|---|---|---|---|---|
| BTC21 | +107.9 | +41.2 | −20.0 | +222.4 | 1.9 | 2.9 |
| ETH21 | +673.0 | **+249.6** | +41.1 | +352.1 | 12.1 | 4.5 |
| SOL21 | +674.1 | **+163.5** | −41.9 | +369.7 | 10.9 | 3.9 |
| BTC14 | +289.8 | +105.0 | −4.8 | +3,828.5 | 4.5 | — |

- The deciding trades are ETH 2021-01-02 (+122%) and SOL 2021-08-15 (+196%). Without them, both coins fall below B&H on net.
- Ex-best-1, ETH's ret/DD equals B&H (4.5).
- At this cost, three of the four markets are **negative** without their best 3 trades.

**2. Knife-edge on bucket alignment and parameters (High).** The same rule with 3h buckets shifted by 1h or 2h gives:
- BTC21: +26% and −23% (vs +108%)
- ETH21: +70% and +547% (vs +673%)
- SOL21: +662% and +2,065% (vs +674%)

Multiplier 1.5 loses in 10 of 12 cases. The 2h signal timeframe is mostly negative at ×2.0. Across the 29 configurations, R1 beats B&H in 0% (BTC14), 14% (BTC21), 45% (ETH21) and 62% (SOL21). There is no plateau. The source default sits in a noisy landscape, and which 3h bars get grouped together moves the outcome as much as the rule does. The 1h-lookahead run gives BTC21 +927%, which shows how much the timing matters; the engine's timing is the correct one. A +1h/+2h delay keeps results similar (ETH 676/734, SOL 840/880), which is good news for live latency.

**3. It trails B&H in both non-crash dev years, and in 2024 on every coin (High; this is the owner's 2022/2024 test).**

| Year | BTC (strategy / B&H) | ETH (strategy / B&H) | SOL (strategy / B&H) |
|---|---|---|---|
| 2023 | +47 / +156 | +2 / +91 | +233 / +922 |
| 2024 | +37 / +121 | +21 / +46 | +1 / +86 |
| 2022 | −36 / −64 | +13 / −68 | −36 / −94 |

ETH 2022-24 compounded is about +38% vs B&H about −9%. That gap comes from 2022 alone. 2022 is the one place the edge is consistent.

**4. Headline mixes cost cases (Medium).** "MTM DD ~46-60%" is the 0.40% figure; at realistic cost it is 55.5-64.9% daily / 55.7-65.1% hourly (B&H 77-96%). "12/12 positive" includes 1d (2-7 trades) and 4h; only 4 native cases are the leader. Fees = 30-45% of gross.

"12/12 positive" counts the 1d variant (2-7 trades) and 4h. Only the 4 native cases are the leader. Fees run 30-45% of gross.

**5. Tail and gap risk (Medium).** No stop; exit needs a 3h drop > 2×ATR. Worst trade −25%, worst intra-trade excursion −43% (SOL), worst 1h move in position −22% and worst exit gap −8.3% (both BTC14; 2021-24 gaps ≤ 0.43%). A slow bleed is never exited (L-053).

Lesson L-053 is right: the fast exit is the only stop. A slow bleed (no single large 3h bar) is never exited.

**6. Selection (Medium-Low).** Parameters are fixed constants (no hyperopt), credited to TradingView. But the file entered freqtrade-strategies on **2023-01-08** (commit f8b9700), after 2021-22 existed: possible hindsight inclusion. R1 is the untouched default (little in-card selection); 16 configurations were tested on the same data.

**7. Lookahead / warm-up: none found (OK).** Kraken 1h ts = bar open; bucket [00,03) lands on the 02:00 candle (closes 03:00), fill at the 03:00 open; matches the library 393/393. Warm-up 800 1h bars is ample. Minor: BTC21/BTC14 end with an open trade marked at window close.

**8. Validation and PAPER readiness (Medium).** 2025 is untouched for VolSys (all trade files end 2025-01-01) but semi-blind (`regime_map.md` describes it), and per finding 3 a grinding bull is where R1 should trail B&H. 1h data ends 2026-09-30; PAPER needs a live hourly Kraken feed and a 1h engine (current PAPER is daily). ~1-2 trades/coin/month → 30 days tests plumbing only.

## Conditions / recommendation
1. Rewrite the card claim as: "crash-insulated long exposure. 2022 loss is about half of B&H, and it beats B&H on ETH 2022. Trails B&H in 2023 and 2024 on all coins. B&H beat on ETH/SOL 2021-24 rests on one 2021 trade each; ex-best-1 below B&H." Also fix L-034 and the scorecard.
2. Allow at most ONE more round, pre-registered before running: a **phase ensemble** (three 1/3-size sub-books on 00/01/02 UTC bucket origins) at realistic cost. Its job is to remove the alignment lottery in finding 2.
   - Pass only if net and hourly mark-to-market ret/DD beat R1 phase-0 in at least 3 of 4 markets, ex-best-1 is still positive in at least 3 of 4, and 2022 is no worse than R1 by more than 5 pp.
   - It is judged against B&H on ret/DD, not net.
   - If it fails, park the card as a "bear-insurance component" for portfolio work and move to the next card. No more dev tuning.
3. If a version passes, then:
   - freeze with code and data hashes;
   - pre-register 2025 (semi-blind) criteria that expect underperformance vs B&H on return, and test drawdown and 2025-Q1/Q2 drawdown behaviour;
   - run it once and record the result whatever it is.
4. PAPER only after the hourly feed exists, with a replay-vs-live signal agreement check. Use the same sizing on both sides. Make no performance claim from fewer than about 20 trades.

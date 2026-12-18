# SHORT-B "bear-regime short" — rounds card (RESEARCH ONLY — never PAPER or LIVE)
Opened 2026-12-18 04:08 PT (scheduled mission session; STATUS next action 4). Pre-registration: research/short_b_bear_short.md (before results;
one 2x-model fix recorded there after the first run). Tool: tools/short_b.py (devdata guard: files truncated at 2025-01-01).
Charts: cards/shortb_<cell>.png (6), cards/mission_20261218_summary.png. Data: cards/shortb_{cells,continuous,folds,breadth,first_legs,trades}.csv.
Independent review: research/reviews/REVIEW-SHORT-B.md — AGREE WITH CORRECTIONS (all applied 2026-12-18 ~04:40 PT). R12 comparison uses
R12's closed-trade DD from a different engine (net is comparable, DD is not).
Spot prices as a proxy for a perp/margin short. Costs 0.80% per side on notional + 0.03%/day carry. Knobs: 4 (50-day low, SMA50 cover, SMA200, slope 20).

## Verdict: FAIL (3 of 5 pre-registered rules failed). Research record only.
| Rule (1x, 0.80% + carry) | Needed | Result | |
|---|---|---|---|
| (a) net > 0 in bear cells | ≥ 5/6 | 5/6 (only BTC 2022 -5.5%) | pass |
| (b) continuous full-window net > 0 | 3/3 | BTC +68.7%, ETH +34.4%, **SOL -33.0%** | FAIL |
| (c) beats R12-with-carry | ≥ 4/6 | 4/6 (loses BTC 2022, SOL 2022) | pass |
| (d) breadth: net > 0 on unseen coins 2021-24 | ≥ 6/10 | **1/10** (ATOM +80%); median about -30% | FAIL |
| (e) ex-best-trade net > 0 | ≥ 4/6 | **3/6** (BTC14-15, ETH18, SOL22 +0.7%) | FAIL |

## R1 — bear cells (separate runs, flat at start), 0.80%/side + carry
| Cell | B&H (long) | R12 short (old; closed-trade DD) | **SHORT-B 1x** net / MTM DD / trades W-L / avg days | SHORT-B 2x guardrail model | SHORT-B ex-best |
|---|---|---|---|---|---|
| BTC 2014-15 | -41.5% | +39.7% | **+45.3% / 20.8% / 3: 2-1 / 59 d** | +95.5% / 32.1% | +17.2% |
| BTC 2018 | -73.6% | -21.1% | **+18.7% / 14.5% / 2: 1-1 / 40 d** | +31.6% / 27.4% | -9.4% |
| ETH 2018 | -82.4% | +56.3% | **+63.9% / 21.3% / 2: 2-0 / 66 d** | +142.2% / 31.9% | +19.0% |
| BTC 2022 | -64.2% | +35.4% | **-5.5% / 38.2% / 3: 1-2 / 43 d** | -22.7% / 63.9% | -28.4% |
| ETH 2022 | -67.5% | -8.4% | **+10.5% / 37.9% / 3: 1-2 / 53 d** | +7.1% / 63.2% | -22.4% |
| SOL 2022 | -94.1% | +77.7% | **+50.3% / 45.6% / 3: 2-1 / 46 d** | -98.5% / 99.7% (margin lost 2022-11-10 on ONE 1-minute wick; without it +81%, DD 75%) | +0.7% |
- 0.40% optimistic: changes each cell by +1..+3 pp; verdict unchanged. Carry paid: $22-$61 per $1,000 per cell. Drawdowns are close-to-close mark-to-market.
- Only 16 trades across the 6 cells: each verdict rests on 1-3 trades (L-047).
- Continuous runs (all bear stretches + everything between): BTC 2014-24 +68.7% (9 trades, DD 38.2%), ETH 2017-24 +34.4% (6, DD 38.8%; ex-best -5.7%),
  SOL 2021-24 **-33.0%** (7, DD 58.5%): SOL 2023 fold -55.6% — 4 shorts (Mar, May, Jun, Sep 2023) opened on bear labels during a +900% year (same failure as L-016).
  Yearly folds: outside 2014-15, 2018 and 2022 it earned only in BTC 2020 (+8.8%, the March crash); losses outside bear years: SOL 2023 -56% (4 new shorts); ETH 2019-20 -7%/-15% (one trade spanning both years); BTC 2019 -5% and ETH 2023 -7% are tails of
  bear-year trades closed in early January.
- 2x guardrail model: one SOL short entered at the 2022-11-10 open lost the whole margin on a SINGLE 1-minute Kraken wick (16:07 UTC high 21.99 = +57%;
  the next-highest minute was 19.49 = +39%, below the +45% level). Without that one print SOL 2x 2022 is +81% (DD 75%). So the 2x result is fragile to one
  print either way, not proof of a structural wipe-out. BTC/ETH 2x never reached the guardrail level. (Not checked: other venues' / perp mark prices.)
- Breadth (10 unseen coins, 1x, stops at level): net > 0 on 1/10 although 2022 alone was positive on 7/10 — by year the 10 coins were negative on 3/10 in 2021, 9/10 in 2023 and 7/10 in 2024.

## First legs off the top (Round B's finding, measured)
| Top | Decline to trough | First bear label | First SHORT-B entry | Share of the fall (log) before first entry |
|---|---|---|---|---|
| BTC 2013-11-29 | -85% | 2014-06-18 | 2014-08-14 | 41% |
| BTC 2017-12-16 | -84% | 2018-06-13 | 2018-06-14 | 62% |
| BTC 2021-11-08 | -77% | 2022-02-28 | 2022-05-06 | 42% |
| ETH 2018-01-13 | -94% | 2018-07-03 | 2018-08-08 | 46% |
| ETH 2021-11-08 | -79% | 2022-03-03 | 2022-05-09 | 41% |
| SOL 2021-11-06 | -96% | 2022-03-22 | 2022-05-08 | 36% |
A bear-gated short misses 36-62% of every big decline (log terms). For BTC 2013 and SOL 2021 part of the lag is data warm-up (labels exist only from
2014-05-15 / 2022-01-22); on the 4 clean tops the bear label came 3.7-6 months after the top. As predicted in the pre-registration.

**Round line R1:** Observed: a slow bear-regime short (50-day low in bear, cover above SMA50) earned in 5 of 6 bear stretches and beat R12 in 4 of 6, but lost
over the full SOL window, on 9 of 10 unseen coins and without its best trade in 3 of 6 stretches; it misses 36-62% of each fall -> Learned: a slower cover
fixes some of R12's snap-back losses, but bear-labelled recovery stretches (SOL 2023, alts 2023-24) take the gains back; the gate-based short is
paid only in deep, persistent bears; at 2x one alt wick can decide the outcome -> Changed: nothing (one pre-registered rule set)
-> Net (sum of 6 cells) +183 pp vs R12 +180 pp vs B&H long -423 pp; full-window SOL -33% -> **Drop. Research record only; the research short shadow (R12) stays as is.**

## Lessons (lessons.csv)
- L-093 A slower bear short (cover above SMA50) earns in deep bears (5/6 stretches) but bleeds in bear-labelled recoveries (SOL 2023 -56%, breadth 1/10):
  bear regime + breakdown is still not an edge on its own (extends L-014/L-016).
- L-094 On clean tops the bear label arrives 3.7-6 months after the top; a gated short misses 36-62% of each big decline. Short timing off tops needs a faster, separate
  signal (not the SMA200 gate).
- L-095 A 2x SOL short with a +45% guardrail lost its whole margin on one 1-minute wick (FTX week); without that print it made +81%. A 2x alt short's
  outcome can hinge on a single print. Proposal (untested): set leverage per coin from its worst one-minute/one-day adverse move.

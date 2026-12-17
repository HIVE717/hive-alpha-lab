# Chop Filter Lab — entry filters against false breakouts for frozen Turtle R13
Pre-registration written 2026-12-17 BEFORE any filter was run. Development data only. Code: tools/chop_filter.py. Table: cards/chop_filter_table.csv.

## Why
R13 lost on all 3 coins in choppy 2025; 13 of its 16 losers were stop-outs (L-026). Exit Lab showed take-profits hurt (L-027), so the fix is tried on the
ENTRY side: skip breakouts that are likely to fail. Each filter is ONE change vs frozen R13 (everything else identical: 20-day close breakout, not-bear
regime gate, 10-day-low exit, 2×ATR(14) stop, 99% sizing, 0.40%/side, 0.80% + worst 1-minute fill on stops). Engine = copy of tools/exit_lab.run with one
extra boolean entry mask; base must reproduce exit_lab "R13 base" exactly (checked before results are read).

## Candidates (all measured on the signal day t, using data up to t's close only)
| ID | Filter (added to R13's entry condition) | Why chosen / prior evidence |
|---|---|---|
| F1 | ADX(14) ≥ 20 (Wilder smoothing) | Classic trend-strength gate; chop = low ADX. Known risk: ADX lags, may skip first leg (like EMA50 in R3, which delayed entries). |
| F2 | Kaufman Efficiency Ratio(20) ≥ 0.30: abs(C[t]-C[t-20]) / sum abs(daily close changes over those 20 days) | Directly measures "net move vs noise" — the definition of chop. Not lag-based on price level. |
| F3 | Breakout strength: C[t] ≥ H20 + 0.5×ATR(14)[t] (close clearly above the 20-day high, not just above) | False breakouts often barely poke above the level. Counter-evidence: R2 found winners had SMALLER breakouts (median 0.9% vs 1.6%) on BTC — so this may hurt; included as a fair test of the idea. |
| F4 | Confirmation: C[t] > H20[t] AND C[t-1] > H20[t-1] (two consecutive closes above the prior-20-day high); enter next open | Filters one-day pokes. Cost: enters one day later on every real breakout. |
| F5 | Turtle System-2 style: C[t] > highest high of prior 55 days (instead of 20) — exit/stop unchanged | Bigger range break = less likely to be noise inside a range. |
| F6 | No-squeeze / volatility expansion: ATR14[t] > ATR14[t-10] (ATR rising) | Move Hunter: volatility squeeze is anti-predictive of big moves (lift 0.5-0.8); a breakout with expanding ATR should be a real move. |
Not tested (stated reason): retest entry (needs limit-order modelling; L-004/L-005 fill risk), close-location filter (move_hunter evidence is about dumps, not breakout quality).
Parameters are the textbook/round values above and will NOT be tuned after seeing results.

## Markets and costs
BTC/ETH/SOL 2021-01-01 → 2025-01-01 and BTC 2014-01-01 → 2021-01-01. NEVER 2025 or 2026. Base cost 0.40%; stress 0.80% per side (stops 0.80%+worst fill in both).

## Reported per market
trades, W/L, stop-outs, fees, net %, mark-to-market max DD (daily), ret/DD (= net ÷ MTM DD), bull / sideways / bear day returns (regime label of the day,
compounded, as in exit_lab), avg days held; and the false-breakout count: R13 trades REMOVED by the filter (no filter trade enters inside the R13 trade's
holding window), split into removed stop-outs / removed losers / removed winners (+ sum of their net %).

## Pass rule (pre-registered)
A filter PASSES development if, at 0.40%, in at least 3 of 4 markets each:
 (a) ret/DD > R13 ret/DD, AND (b) sideways-day return > R13 sideways-day return,
 AND in every market bull-day return ≥ 75% of R13's bull-day return (no more than 25% bull capture lost; if R13 bull ≤ 0 this test is waived for that market).
Also required: the verdict on (a) does not flip at 0.80% stress in more than 1 market.
Passing = "candidate for an R15 round + independent review", never adoption. No 2025 run here; any 2025 check is a later owner/lead decision.

## Multiple-testing note
6 filters × 4 markets = 24 comparisons. With 4 markets each having only ~14-60 trades, 1 of 6 filters could pass 3-of-4 by luck. A pass must also
remove more stop-outs than winners in aggregate, or it is reported as a likely fluke. All 6 results are logged whatever they show.

---
# RESULTS (run 2026-12-17 after the pre-registration above; nothing tuned)
Engine check: base reproduces exit_lab "R13 base" exactly on all 4 markets (net, MTM DD, trades asserted). Full table incl. 0.80%: cards/chop_filter_table.csv.
Charts: cards/chop_filter_{BTC21,ETH21,SOL21,BTC14}.png.

## Main table (0.40%; net % · W/L · stop-outs · MTM DD · ret/DD · bull/sideways/bear-day % · avg days)
| Variant | BTC 21-24 | ETH 21-24 | SOL 21-24 | BTC 14-20 |
|---|---|---|---|---|
| R13 base | +294 · 9/8 · 4 st · DD 31.8 · **9.25** · 158/53/0 · 34d | +509 · 9/5 · 4 · 32.1 · **15.85** · 372/29/0 · 33d | +159 · 5/10 · 4 · 52.6 · **3.03** · 275/-25/-8 · 23d | +2,426 · 12/14 · 7 · 51.2 · **47.4** · 1552/41/8 · 36d |
| F1 ADX≥20 | +269 · 9/6 · 3 · 38.0 · 7.07 · 151/47/0 | +400 · 7/5 · 2 · 33.8 · 11.84 · 334/15/0 | +114 · 3/8 · 3 · 48.9 · 2.34 · 215/-27/-8 | +1,279 · 11/15 · 10 · 48.4 · 26.4 · 1055/19/0 |
| F2 ER20≥0.30 | +167 · 5/8 · 5 · 33.3 · 5.00 · 141/11/0 | +299 · 8/4 · 3 · 27.2 · 11.01 · 253/13/0 | +119 · 4/7 · 3 · 47.1 · 2.53 · 219/-31/0 | +2,313 · 12/10 · 5 · 42.5 · **54.4** · 1277/62/8 |
| F3 close ≥ H20+0.5ATR | +46 · 8/9 · 7 · 37.5 · 1.22 · 1/45/0 | +4 · 4/9 · 5 · 61.8 · 0.07 | +59 · 3/8 · 3 · 55.3 · 1.07 | +1,695 · 12/13 · 8 · 55.0 · 30.8 |
| F4 two closes above | +1 · 6/7 · 4 · 30.3 · 0.02 · -35/55/0 | +75 · 6/4 · 2 · 61.8 · 1.21 | +30 · 2/10 · 4 · 59.0 · 0.50 | +993 · 8/10 · 6 · 41.8 · 23.8 |
| F5 55-day high | +167 · 6/7 · 4 · 33.4 · 5.01 · 112/25/1 | +432 · 9/2 · 1 · 29.4 · 14.71 · 305/31/0 | +187 · 3/5 · 1 · 45.6 · **4.10** · 288/-26/0 | +801 · 11/12 · 10 · 44.7 · 17.9 |
| F6 ATR rising (10d) | **+394 · 8/2 · 0 · 25.0 · 15.75 · 167/77/4 · 50d** | +338 · 8/3 · 1 · 28.9 · 11.69 · 217/38/0 | +107 · 5/8 · 6 · 47.5 · 2.25 · 280/-41/-8 | +1,034 · 11/13 · 9 · 43.1 · 24.0 · 618/58/0 |

## Pass rule check (pre-registered)
| Filter | (a) ret/DD beats R13 | (b) sideways beats R13 | bull ≥ 75% of R13 in all 4 | Verdict |
|---|---|---|---|---|
| F1 ADX | 0/4 | 0/4 | no (BTC14 68%) | FAIL |
| F2 ER | 1/4 (BTC14) | 1/4 (BTC14) | no (ETH 68%) | FAIL |
| F3 strong close | 0/4 | 2/4 (SOL, BTC14) | no (BTC21 1%, ETH 3%) | FAIL |
| F4 confirmation | 0/4 | 1/4 (BTC21) | no (BTC21 negative) | FAIL |
| F5 55-day | 1/4 (SOL) | 2/4 (ETH, BTC14) | no (BTC21 71%, BTC14 34%) | FAIL |
| F6 ATR rising | 1/4 (BTC21) | **3/4** | no (ETH 58%, BTC14 40%) | FAIL |
Stress 0.80%: ret/DD results identical in every cell; only F5 sideways rises to 3/4 (SOL) — verdicts unchanged.

## False breakouts removed vs winners hurt (R13 trades with no filter entry inside their window)
Every filter removed mostly losers (rm winners: 0 in 22 of 24 cells; max 1). E.g. F6 removed 4 BTC21 stop-outs (7 losers, -44 pp) and 0 winners.
**But every filter cut the winners' total in all 4 markets** (sum of winning-trade net %, R13 → filter: BTC21 227 → 68..207, ETH 278 → 89..249,
SOL 305 → 213..281, BTC14 570 → 427..529). Mechanism: the filter does not skip the big runs, it DELAYS the entry (e.g. BTC 2024-02-08 +38.5% became
2024-02-13 +23.0% under F1/F6) or blocks the first breakout so the run is entered later on a weaker re-break. The money saved on false breakouts
(R13 losers total only -33 to -95 pp per market) is smaller than the money lost on delayed winners. In 2021-24 R13 only had 4 stop-outs per market —
there is little false-breakout loss to remove on development data; 2025's 13 stop-outs are the out-of-sample problem.

## Round lines
- F1 ADX≥20: Observed removes 1-4 losers per market but delays winners; 0/4 on ret/DD → Learned ADX lags like EMA50 (R3) — a lagging trend gate taxes entries → Changed ADX(14)≥20 → Net +269% vs +294% (Δ -25 pp, BTC21) → Drop.
- F2 ER≥0.30: Observed best on BTC 2014-20 (ret/DD 54 vs 47, sideways +62 vs +41) but cuts BTC21 to +167% → Learned efficiency ratio is coin/era dependent → Changed ER20≥0.30 → Net +167% vs +294% (Δ -128 pp) → Drop (1/4).
- F3 close ≥ H20+0.5ATR: Observed worst of all (ETH +4%, DD 62%) → Learned R2 was right: strong-close breakouts are exhaustion entries; good breakouts start small → Changed breakout margin → Net +46% vs +294% (Δ -248 pp) → Drop; record as anti-ingredient.
- F4 2-close confirmation: Observed one day of delay alone costs BTC21 -293 pp → Learned entry timing on day 1 of a breakout is where the Turtle edge lives → Changed confirmation day → Net +0.7% vs +294% (Δ -294 pp) → Drop; anti-ingredient.
- F5 55-day high: Observed fewer stop-outs (SOL 4→1, ETH 4→1), better SOL ret/DD, but BTC14 +801% vs +2,426% → Learned longer lookback trades quality for missed legs → Changed 20→55 entry → Net +187% vs +159% (SOL, Δ +28 pp); +167% vs +294% BTC21 → Drop (1/4).
- F6 ATR rising: Observed the only filter that helps sideways days (3/4) and BTC21 (+394%, 0 stop-outs, DD 25) but halves bull capture on ETH and BTC14 → Learned volatility expansion is a real chop signal (consistent with Move Hunter: squeeze anti-predictive) but as a hard gate it blocks too many bull legs → Changed ATR14 > ATR14[10d ago] → Net +394% vs +294% (Δ +100 pp, BTC21); +338% vs +509% ETH → Drop as hard filter; test next ONLY as a chop-regime-only gate (apply F6 just on 'chop'-labelled days, bull days unchanged) — a new pre-registration, not a tweak of this one.

## Honest caveats
- 24 comparisons; the isolated "wins" (F2 BTC14, F5 SOL, F6 BTC21) are what chance alone would produce. Nothing passes; nothing adopted.
- Development years have few false breakouts (4 stop-outs/market), so the entry-filter idea is under-powered here; the 2025 chop problem is not well represented in 2021-24.
- Avg days rise under most filters (fewer, longer trades); fees fall (e.g. F6 BTC21 $214 vs $358) — fee savings never offset delayed winners.

---
# Proposed records (for the lead to integrate — not written to lessons.csv / scorecard.csv / ingredients.csv)
Proposed lessons:
L-030,2026-12-17,DSX-TURTLE-DONCHIAN,CHOP-LAB,"6 pre-registered entry filters (ADX, ER, strong close, 2-close confirm, 55d high, ATR rising) all failed; each removed mostly losers but cut winners' total in 4/4 markets",On daily breakouts the edge is entering on day 1; filters that delay entry cost more on winners than they save on false breakouts,breakout entries / all trend cards
L-031,2026-12-17,DSX-TURTLE-DONCHIAN,CHOP-LAB,"Close ≥ H20+0.5ATR: ETH +509%→+4%; 2-close confirmation: BTC21 +294%→+1%",Strong-close or confirmed breakouts are late/exhaustion entries — anti-ingredients (confirms R2: winners start with small breakouts),breakout entries
L-032,2026-12-17,DSX-TURTLE-DONCHIAN,CHOP-LAB,"ATR-rising filter improved sideways days 3/4 and BTC21 (+394%, 0 stops, DD 25) but cut bull capture to 40-58% on ETH/BTC14",Volatility expansion separates real breakouts from chop (matches Move Hunter squeeze result) but must be scoped to chop regime only,chop / regime ingredients
L-033,2026-12-17,ALL,CHOP-LAB,R13 had only ~4 stop-outs per market in 2021-24 vs 13 in 2025,Development windows can under-represent the failure mode you are fixing; count the target events in-sample before running a filter study,process / test design
Proposed scorecard rows (strategy,round,market,net_pct,vs_r13,ret_dd,verdict):
DSX-TURTLE-DONCHIAN,CHOP-F1 ADX,BTC21/ETH21/SOL21/BTC14,+269/+400/+114/+1279,-25/-109/-45/-1147,7.07/11.84/2.34/26.4,drop
DSX-TURTLE-DONCHIAN,CHOP-F2 ER,…,+167/+299/+119/+2313,-128/-210/-40/-113,5.00/11.01/2.53/54.4,drop
DSX-TURTLE-DONCHIAN,CHOP-F3 strong close,…,+46/+4/+59/+1695,-248/-505/-100/-731,1.22/0.07/1.07/30.8,drop (anti-ingredient)
DSX-TURTLE-DONCHIAN,CHOP-F4 2-close,…,+1/+75/+30/+993,-294/-434/-130/-1434,0.02/1.21/0.50/23.8,drop (anti-ingredient)
DSX-TURTLE-DONCHIAN,CHOP-F5 55d,…,+167/+432/+187/+801,-127/-77/+28/-1625,5.01/14.71/4.10/17.9,drop
DSX-TURTLE-DONCHIAN,CHOP-F6 ATR rising,…,+394/+338/+107/+1034,+100/-171/-52/-1392,15.75/11.69/2.25/24.0,drop; follow-up chop-only gate
Proposed ingredients.csv rows:
ADX(14)>=20 entry gate,—,—,DSX-TURTLE R13 Chop Lab,hurt 4/4 ret/DD,BTC14 +2426%->+1279%,L-030
Breakout margin close>=H20+0.5ATR,—,—,DSX-TURTLE R13 Chop Lab,hurt 4/4 (anti-ingredient),ETH21 +509%->+4%,L-031
2-close breakout confirmation,—,—,DSX-TURTLE R13 Chop Lab,hurt 4/4 (anti-ingredient),BTC21 +294%->+1%,L-031
ATR rising (ATR14>ATR14 10d ago),—,—,DSX-TURTLE R13 Chop Lab,helped sideways 3/4 + BTC21; hurt bull capture,BTC21 +294%->+394%; ETH21 -171 pp,L-032
Next suggested pre-registration: F6 applied ONLY on chop-labelled signal days (bull-labelled entries unchanged), same 4 markets, same pass rule.

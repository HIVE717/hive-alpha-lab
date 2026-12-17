# R13 follow-ups — Study A (F6 chop-only gate) and Study B (stop-width robustness)
Pre-registration written 2026-12-17 BEFORE any new variant was run. Frozen Turtle R13 unchanged. Development data only:
BTC/ETH/SOL 2021-01-01 → 2025-01-01 and BTC 2014-01-01 → 2021-01-01. NEVER 2025/2026. Code: tools/r13_followups.py. Tables: cards/r13_followups_*.csv.
Engine = tools/chop_filter.run (copy of exit_lab.run + entry mask); base must reproduce exit_lab "R13 base" exactly (asserted before results are read).
Costs: base 0.40%/side; stress 0.80%/side (stops 0.80% + worst 1-minute fill in both). Buy & hold (B&H) reported on the same days (net, MTM DD, bull/sideways/bear).

## Study A — F6-chop-only
Rule: R13, but on a signal day t whose regime label (tools/regime.py, data to t's close) is 'chop', also require ATR14[t] > ATR14[t-10].
Bull-labelled signal days are unchanged (bear days are already blocked by R13). One change vs R13; no parameter changes.
Pass rule (identical to research/chop_filter.md): at 0.40%, in ≥3 of 4 markets (a) ret/DD > R13 AND (b) sideways-day return > R13 sideways-day return;
AND in every market bull-day return ≥ 75% of R13's (waived if R13 bull ≤ 0); AND the (a) verdict flips at 0.80% in ≤1 market.
Also reported side by side: F6-all (the chop-lab hard filter) and R13. Fluke guard (as chop lab): a pass must also remove more stop-outs than winners in aggregate.
This rule CAN fail (L-039): sideways days are defined by the SMA200 label, not by the filter itself; the filter can still lose on those days by blocking winners
or entering later; bull capture can fall if chop-day blocks delay a run that later becomes bull.

## Study B — stop width 1.25 / 1.5 / 1.75 / 2.0 × ATR14 (2.0 = R13)
One change vs R13: initial stop = entry open − k × ATR14[signal day]. All 4 markets, market-type split.
Honesty note: 1.5 and 2.0 were already run (Exit Lab, 1.5 beat 2.0 on ret/DD in 3 of 4); 1.25 and 1.75 are new. This is a robustness check of a seen
result, not an independent test.
"Plateau" pre-defined: 1.5 is a PLATEAU if, at 0.40%, in ≥3 of 4 markets BOTH neighbours (1.25 and 1.75) have ret/DD ≥ 0.80 × the 1.5 ret/DD.
Otherwise it is a SPIKE. Additionally, "the tighter-stop finding is robust" only if 1.25, 1.5 and 1.75 EACH beat 2.0 on ret/DD in ≥3 of 4 markets.
Each width is also scored with the Study A pass rule vs R13 (bull ≥75%, sideways better, ret/DD better in ≥3/4).
Plateau is judged only to decide whether 1.5 is a candidate for an R15 round + independent review — never adopted from this study.

## Detectability (L-033) — counted BEFORE running variants (from R13 base trade lists, already known results)
Counted with `python3 tools/r13_followups.py count` (cards/r13_followups_event_counts.csv) BEFORE any variant was run:
| Market | R13 trades | stop-outs | losers (sum pp) | entries on chop-labelled days | of which stop-outs / losers / winners | chop entries with ATR NOT rising (directly blocked by A): losers / winners (winner pp) |
|---|---|---|---|---|---|---|
| BTC 21-24 | 17 | 4 | 8 (-49.7) | 8 | 1 / 3 / 5 | 4: 3 / 1 (+20.4) |
| ETH 21-24 | 14 | 4 | 5 (-33.3) | 5 | 1 / 1 / 4 | 1: 1 / 0 |
| SOL 21-24 | 15 | 4 | 10 (-82.1) | 9 | 3 / 7 / 2 | 5: 4 / 1 (+22.6) |
| BTC 14-20 | 26 | 7 | 14 (-95.2) | 9 | 3 / 5 / 4 | 4: 3 / 1 (+20.5) |
**Can Study A detect an effect?** Barely. Only 14 R13 trades in total (1 on ETH) are directly blocked; 10 are losers, 3 winners. A single delayed or
re-entered winner can swing a market's result. ETH cannot show anything except knock-on effects. A pass would be weak evidence; a fail mostly says
"no detectable effect on 2021-24", not "no effect in chop" (2025-type chop is under-represented, L-033).
**Study B:** 19 stop-outs across 4 markets at 2.0×ATR; a tighter stop converts more winners into early stop-outs too, so the effect mainly shows through
many trades changing at once (all trades' stops move) — better powered than A, but still ~14-26 trades per market.

## Multiple testing
Study A: 1 new variant × 4 markets. Study B: 2 new widths × 4 markets (+2 already seen). Across today's R13 labs ~11 variants have now been tried on the
same 4 markets; one 3-of-4 pass in ~11 is about what chance gives. Any pass = "candidate for review", not evidence of edge. No tuning after results.

---
# RESULTS (run 2026-12-17 after the pre-registration and event counts above; nothing tuned)
Engine check: R13 base reproduces exit_lab exactly on all 4 markets (asserted); stop 1.5×ATR reproduces Exit Lab X3b (BTC21 +323.2, ETH +559.2, SOL +186.1).
Full table incl. 0.80% and B&H: cards/r13_followups_table.csv; trades: cards/r13_followups_trades.csv; charts: cards/r13_followups_studyA.png, _studyB.png
(net bars B&H gray first, R13 blue, variants light; labels net · W/L · avg days · 1d · MTM DD; second row = bull/sideways/bear-day returns).

## Main table (0.40%; net % · W/L · stop-outs · fees $ · MTM DD · ret/DD · bull/sideways/bear-day %)
| Variant | BTC 21-24 | ETH 21-24 | SOL 21-24 | BTC 14-20 |
|---|---|---|---|---|
| Buy & hold | +220 · DD 76.7 · 2.87 · 76/221/-44 | +348 · 79.3 · 4.39 · 474/7/-27 | +161 · 96.3 · 1.67 · 339/77/-67 | +3,784 · 83.6 · 45.3 · 4615/36/-39 |
| R13 (2.0×ATR) | +294 · 9/8 · 4 st · $358 · 31.8 · **9.25** · 158/53/0 | +509 · 9/5 · 4 · $585 · 32.1 · **15.85** · 372/29/0 | +159 · 5/10 · 4 · $228 · 52.6 · **3.03** · 275/-25/-8 | +2,426 · 12/14 · 7 · $1,463 · 51.2 · **47.4** · 1552/41/8 |
| A: F6-all (chop lab) | +394 · 8/2 · 0 · $214 · 25.0 · 15.75 · 167/77/4 | +338 · 8/3 · 1 · $255 · 28.9 · 11.69 · 217/38/0 | +107 · 5/8 · 6 · $201 · 47.5 · 2.25 · 280/-41/-8 | +1,034 · 11/13 · 9 · $678 · 43.1 · 24.0 · 618/58/0 |
| A: F6-chop-only | +309 · 9/6 · 4 · $345 · 35.4 · 8.72 · 161/57/0 | **+552 · 9/4 · 3 · $550 · 32.1 · 17.19 · 372/38/0** | +107 · 5/9 · 6 · $219 · 47.5 · 2.24 · 280/-41/-8 | +2,015 · 11/14 · 7 · $1,241 · 52.3 · 38.5 · 1240/58/0 |
| B: stop 1.25×ATR | +343 · 9/8 · 6 · $406 · 29.3 · 11.71 · 170/64/0 | +190 · 8/6 · 5 · $264 · 64.5 · 2.94 · 119/32/0 | +85 · 5/12 · 9 · $229 · 50.5 · 1.69 · 198/-38/0 | +1,911 · 12/16 · 10 · $1,203 · 47.3 · 40.4 · 1259/37/8 |
| B: stop 1.5×ATR | +323 · 9/8 · 5 · $381 · 30.1 · 10.74 · 166/59/0 | +559 · 9/5 · 4 · $603 · 28.8 · 19.42 · 411/29/0 | +186 · 5/10 · 6 · $271 · 47.8 · 3.89 · 281/-25/0 | +1,801 · 12/16 · 10 · $1,164 · 48.8 · 36.9 · 1185/37/8 |
| B: stop 1.75×ATR | +307 · 9/8 · 5 · $371 · 30.5 · 10.06 · 163/55/0 | +542 · 9/5 · 4 · $597 · 29.9 · 18.14 · 398/29/0 | +169 · 5/10 · 5 · $248 · 50.6 · 3.33 · 281/-25/-6 | +1,747 · 12/16 · 9 · $1,135 · 49.6 · 35.2 · 1175/34/8 |
0.80% stress (net · ret/DD): R13 +250·7.30 / +453·13.65 / +134·2.48 / +2,011·38.0; F6-chop-only +269·7.18 / +495·14.90 / +89·1.82 / +1,681·31.1;
1.25 +296·9.40 / +164·2.54 / +68·1.30 / +1,574·32.0; 1.5 +277·8.50 / +499·16.63 / +160·3.25 / +1,482·29.3; 1.75 +262·7.98 / +484·15.60 / +143·2.75 / +1,431·27.8.
Headline years (0.40%): 2022 = 0 to -9% for every variant on BTC21 (B&H -64%); ETH/SOL 0% (gate flat; B&H -67/-94%). 2024: BTC 1.5 +55 vs R13 +51 (B&H +120);
SOL every variant negative in 2024 (-14 to -32%; B&H +85%) — R13's sideways/early-bull weakness is untouched by either study.

## Study A — pass rule check (F6-chop-only vs R13, 0.40%)
| Market | (a) ret/DD > R13 | (b) sideways > R13 | bull ≥ 75% of R13 |
|---|---|---|---|
| BTC21 | no (8.72 vs 9.25) | yes (57 vs 53) | yes (102%) |
| ETH21 | **yes (17.19 vs 15.85)** | yes (38 vs 29) | yes (100%) |
| SOL21 | no (2.24 vs 3.03) | no (-41 vs -25) | yes (102%) |
| BTC14 | no (38.5 vs 47.4) | yes (58 vs 41) | yes (80%) |
**Verdict: FAIL** — (a) 1 of 4 (needs 3). Bull capture is preserved this time (80-102%, vs F6-all 40-58%), and sideways days improve 3/4, but ret/DD falls 3/4.
Stress 0.80%: (a) unchanged in every market (no flips). Removed R13 trades: 5 in total, all losers (0 winners), but BTC14 lost -412 pp: the gate blocked
the 2014-05-21 breakout (+20.5%) and the run was entered 5 days later on a re-break that stopped out (-9.1%) — the same delay mechanism as L-030.
Key reading: F6-all's BTC21 jump (+394%) came mostly from blocking BULL-labelled entries, not chop ones; restricted to chop it is +309%, DD worse (35.4).
So the chop-lab "promising" BTC21 result was not a chop effect. Detectability was low (14 directly blocked trades, 1 on ETH) — the ETH "win" is one trade.

## Study B — plateau check (pre-defined: both neighbours ≥ 0.80 × the 1.5 ret/DD in ≥3 of 4)
| Market | 1.25 / 1.5 / 1.75 / 2.0 ret/DD | 1.25 ≥ 0.8× | 1.75 ≥ 0.8× |
|---|---|---|---|
| BTC21 | 11.71 / 10.74 / 10.06 / 9.25 | yes | yes |
| ETH21 | 2.94 / 19.42 / 18.14 / 15.85 | **no (0.15×)** | yes |
| SOL21 | 1.69 / 3.89 / 3.33 / 3.03 | **no (0.43×)** | yes |
| BTC14 | 40.4 / 36.9 / 35.2 / 47.4 | yes | yes |
**Verdict: SPIKE by the pre-stated definition (2 of 4).** Shape: smooth on the wide side (1.5 → 1.75 → 2.0 degrades gently, 4/4), a CLIFF on the tight side
for ETH and SOL. 1.5 sits 0.25 ATR from that cliff. "Tighter stop is robust" test: 1.25 beats 2.0 in 1/4, 1.5 in 3/4, 1.75 in 3/4 → NOT robust.
Cliff mechanism = single trades: ETH 1.25 turns the 2021-01-03 entry from +115% into a -10.8% stop-out; SOL 1.25 turns 2024-02-29 +45% into -8.6%.
The 1.5 vs 2.0 edge is a handful of SMALLER stop-out losses on the same trades (ETH: 3 stop-outs each 1.5-4 pp smaller, e.g. 2024-04-09 -12.2% → -8.0%;
SOL: 4 stop-outs 2.5-3.5 pp smaller, 2 exits turned into slightly worse stops); no winner changed. BTC14 prefers 2.0 at every width.
Pass rule vs R13 per width (0.40%): 1.25 FAIL ((a) 1/4; ETH bull 32%); 1.5 FAIL ((a) 3/4 but (b) sideways better only 1/4 — ETH/SOL equal, BTC14 worse);
1.75 FAIL (same pattern). Note: a stop width barely changes sideways-day returns, so (b) is hard for any stop variant to meet — stated, not changed.
Stress 0.80%: (a) counts unchanged for all widths (1.5 and 1.75 still 3/4; no flips). Fees: tighter stops add stop-outs and slightly more fees ($381 vs $358 BTC21);
fee drag is not the driver — the cliff is.

## Round lines
- A F6-chop-only: Observed bull capture kept (80-102%) and sideways better 3/4, but ret/DD worse 3/4; only 5 R13 trades removed, BTC14 -412 pp from one delayed winner → Learned the F6 BTC21 gain was a bull-day effect, not chop; chop-labelled entries are too few in 2021-24 to judge (14) → Changed ATR-rising required only on chop-labelled signal days → Net +309% vs +294% (BTC21, Δ +15 pp); +552 vs +509 ETH; +107 vs +159 SOL; +2,015 vs +2,426 BTC14 → Drop (1/4).
- B stop 1.25×ATR: Observed ETH +509% → +190% (DD 64.5) and SOL +159 → +85, each from one big winner stopped out early → Learned below 1.5 ATR the Turtle entry gets shaken out of its best trades → Changed stop 2.0→1.25 ATR → Net +190% vs +509% (ETH, Δ -319 pp) → Drop; marks the cliff.
- B stop 1.5×ATR: Observed ret/DD beats R13 3/4 (reproduces Exit Lab), neighbours 1.75 similar but 1.25 collapses on ETH/SOL → Learned 1.5 is on a one-sided plateau next to a cliff; sideways days unchanged → Changed stop 2.0→1.5 ATR → Net +559% vs +509% (ETH, Δ +50 pp); +1,801 vs +2,426 BTC14 → Keep as candidate only, NOT adopted; if ever adopted, 1.75 is the safer side of the plateau (3/4, never near the cliff).
- B stop 1.75×ATR: Observed ret/DD beats R13 3/4 with smaller gains (+13/+33/+10 pp) and loses BTC14 (-680 pp) → Learned gains shrink smoothly toward 2.0; no cliff → Changed stop 2.0→1.75 ATR → Net +307% vs +294% (BTC21, Δ +13 pp) → Candidate only, NOT adopted.

## Honest caveats / multiple testing
- ~11 R13 variants have now been tried today on the same 4 markets; 3-of-4 "wins" (1.5, 1.75) are within what chance plus a few trades can produce, and both fail the
  full pass rule. BTC 2014-20 prefers 2.0 at every width — the extra-history market disagrees with the 2021-24 ones.
- Every "difference" in this study traces to 1-3 trades per market. The development data cannot separate 1.5 / 1.75 / 2.0 with confidence; it CAN show that 1.25 is too tight.
- R13 stays frozen. Neither study touches R13's real weakness (2025-style chop, SOL 2024 losses).

---
# Proposed records (for the lead to integrate — not written to lessons.csv / scorecard.csv / ingredients.csv)
Proposed lessons (no IDs):
2026-12-17,DSX-TURTLE-DONCHIAN,R13-FOLLOWUP-A,"F6 ATR-rising applied only on chop-labelled signal days kept bull capture (80-102%) but ret/DD fell 3/4 (BTC14 +2426%→+2015%); F6-all's BTC21 +394% came from blocking bull-day entries",Check WHERE a filter's gain comes from (which regime's trades it removed) before scoping a follow-up; the 'chop' story for F6 was wrong,process / chop
2026-12-17,DSX-TURTLE-DONCHIAN,R13-FOLLOWUP-B,"Stop 1.25/1.5/1.75/2.0xATR: wide side degrades smoothly, 1.25 collapses ETH +509%→+190% and SOL +159%→+85% (one big winner each stopped out)",A parameter that wins next to a cliff is a spike; test both neighbours and prefer the side away from the cliff (1.75 over 1.5),stops / robustness
2026-12-17,ALL,R13-FOLLOWUP,"Only 14 R13 trades in 4 markets were affected by the chop-only gate; every Δ in both studies traced to 1-3 trades",With ~15-25 trades per market a 3-of-4 rule is decided by single trades; report the deciding trades next to every verdict,process / test design
Proposed scorecard rows (strategy,round,market,net_pct,vs_r13,ret_dd,verdict):
DSX-TURTLE-DONCHIAN,FOLLOWUP-A F6-chop-only,BTC21/ETH21/SOL21/BTC14,+309/+552/+107/+2015,+15/+43/-52/-412,8.72/17.19/2.24/38.5,drop (1/4)
DSX-TURTLE-DONCHIAN,FOLLOWUP-B stop 1.25xATR,…,+343/+190/+85/+1911,+49/-319/-74/-515,11.71/2.94/1.69/40.4,drop (cliff)
DSX-TURTLE-DONCHIAN,FOLLOWUP-B stop 1.5xATR,…,+323/+559/+186/+1801,+29/+50/+27/-626,10.74/19.42/3.89/36.9,candidate only; spike by pre-stated rule; fails sideways test
DSX-TURTLE-DONCHIAN,FOLLOWUP-B stop 1.75xATR,…,+307/+542/+169/+1747,+13/+33/+10/-680,10.06/18.14/3.33/35.2,candidate only; fails sideways test
Proposed ingredients.csv rows:
ATR rising on chop-labelled days only,—,—,DSX-TURTLE R13 follow-up A,hurt ret/DD 3/4; kept bull capture,BTC14 +2426%->+2015%; ETH +509%->+552%,(new lesson A)
Initial stop 1.25xATR (Turtle 20d breakout),—,—,DSX-TURTLE R13 follow-up B,hurt 3/4 (cliff),ETH21 +509%->+190%,(new lesson B)
Initial stop 1.75xATR (Turtle 20d breakout),—,—,DSX-TURTLE R13 follow-up B,helped ret/DD 3/4 small; BTC14 worse,BTC21 +294%->+307%,(new lesson B)

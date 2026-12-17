# FTX-AWESOMEMACD — rounds (development only: BTC/ETH/SOL 2021-24, BTC 2014-20; no 2025/2026 touched)

**Verdict after R1-R4: PARK / do not promote.** The shipped rule (R1) loses on 10 of 12 market×timeframe cases at realistic cost and never beats buy & hold.
Removing the +10% take-profit (R3) helped 12/12 (L-019 confirmed a 3rd time), but on the judged timeframe (4h) it beats R1 yet still fails the
market-type rule in 3/4 markets, and its good cases (SOL 4h, BTC14 4h, 1d everywhere) are decided by one trade each (L-047). Skip-bear gate (R4)
fails its pre-registered rule on 4h (1/4). Overlap with leaders was below the stop line (max 66% with VolSys R1, 46% with R13 for R1), so the card ran to R4.

## Intake
- **Source:** freqtrade/freqtrade-strategies @0e5ccccd543c2b1311b6efe829f419237cb5a26f, `user_data/strategies/berlinguyinca/AwesomeMacd.py`.
  SHA-256 `8872b23514791b1e81a67e9d486e4efdd20fc08732ee5c0bf87312a82ff8a4c7` (matches queue_screen prefix 8872b2351479). Author: Gert Wohlgemuth
  (port of sthewissen/Mynt `AwesomeMacd.cs`). Licence: repo GPL-3.0. No hyperopt params / no buy_params in the file (L-055: shipped = code); no optimisation date → not a contamination risk.
- **Rules (shipped):** AO = SMA5 − SMA34 of (high+low)/2 (qtpylib); MACD line = EMA12 − EMA26 (TA-Lib, SMA-seeded EMA; signal/hist and ADX computed but unused).
  Entry: MACD > 0 and AO > 0 and AO[−1] < 0. Exit: MACD < 0 and AO < 0 and AO[−1] > 0. `minimal_roi {"0": 0.10}`, `stoploss −0.25`, no trailing, 1h, long only.
- **Engine:** tools/awesomemacd_sim.py (volsys_sim pattern). Signal on closed bar → next-open fill; exit signal → next open; stop on low with 1-minute worst fill
  (turtle_sim.worst_fill) at 0.80%; ROI on high at freqtrade's close-rate-for-roi (open×(1+0.10+fee)/(1−fee) → net +9.9% per ROI win), gap-open fills at open, entry
  candle counts ROI only if it closes above; stop before ROI in the same candle. 99% equity, one position, compounding. 800-bar indicator warm-up (source has none).
  Headline = REALISTIC 0.80%/side on every fill (ROI exits also charged taker: conservative); 0.40% shown as `net_040`. Regime at signal = label of the last completed daily close.
- **Every exit can fire (L-055), checked before reading results:** exit-signal bars in window, e.g. BTC21 1h 434, 4h 103, 1d 12; ROI, signal and stop exits all occur in R1
  (BTC21 1h: 26 ROI / 239 signal / 1 stop). Stop −25% is rare (1-4 per case) — effectively a crash stop.
- **Runner / outputs:** cards/amacd_run.py (`R1 R3`, `explain`, `overlap`, `R4`), cards/amacd_R1_R3_table.csv, amacd_R1_R3_trades.csv, amacd_R2_explain.csv,
  amacd_R2_overlap.csv, amacd_R4_table.csv, amacd_R4_trades.csv, chart cards/amacd_rounds.png (cards/amacd_chart.py).
- Markets: BTC21, ETH21, SOL21 (from 2021-06-17, first data), BTC14 (2014-2020). Timeframes pre-stated: 1h native (primary), 4h, 1d.

## Pre-registered rules (written before each run)
- **R1:** unchanged. Expected (queue_screen): Supertrend-R1 negative skew (L-017). Red-flag rule: if 1h fees > 30% of gross, judge R3 on 4h too (pre-stated TF).
- **R2 stop rule:** stop after R2 if > 70% of the card's in-market days overlap EITHER R13 (regime_sim long_ok bull/chop, 0.80%) or VolSys R1 (1h3h, 0.80%) and it adds nothing.
- **R3:** remove ROI only (mirror signal + SL −25%). Pass: net at 0.80% > R1 in ≥ 3/4 markets on the judged TF; then score with the RUNBOOK market-type rule
  (a) bear days better than B&H, (b) sideways days ≥ 0, (c) a fair share of bull days. [Disclosure: R1 and R3 ran in one batch; the R3 change and its 9/9-style
  expectation were pre-stated in queue_screen; the numeric reading of (c) as "≥ 1/3 of B&H bull" is mine, set at write-up.]
- **R4 (conditional, L-035):** only if R3 bear-regime return is negative somewhere → it was (1h 4/4, 4h BTC21, 1d ETH/SOL). R4 = R3 + no new longs when the signal-time
  regime is bear. Pass (written before running): R4 ≥ R3 on BOTH net (0.80%) and ret/DD in ≥ 3/4 markets on 4h (decision TF); 1h reported with the same test.
  Not judged on bear-day columns (circular for a gated version, L-039).

## R1 · Baseline (unchanged), realistic 0.80% (0.40% in brackets)
| Market | TF | Trades (/yr) | W/L | Avg d | Fees % of gross | Net | MTM DD | ret/DD | B&H (DD) | Bull vs B&H | Side vs B&H | Bear vs B&H | 2022 vs B&H | 2024 vs B&H |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC21 | 1h | 267 (67) | 60/207 | 2.7 | gross<0 | −98.9 (−88.8) | 99.1 | −1.00 | +222 (77) | −89 vs +78 | −51 vs +221 | −82 vs −44 | −89 vs −64 | −28 vs +121 |
| ETH21 | 1h | 267 (67) | 51/216 | 2.2 | 1737% | −98.9 (−92.6) | 99.1 | −1.00 | +352 (79) | −91 vs +477 | −74 vs +7 | −55 vs −27 | −80 vs −68 | −49 vs +46 |
| SOL21 | 1h | 226 (64) | 77/149 | 2.0 | 167% | −73.3 (+62.8) | 90.6 | −0.81 | +370 (96) | +69 vs +341 | −41 vs +218 | −73 vs −67 | −76 vs −94 | +5 vs +86 |
| BTC14 | 1h | 376 (54) | 118/258 | 2.9 | 166% | −83.0 (+124.2) | 87.7 | −0.95 | +3829 (84) | −12 vs +4634 | −61 vs +37 | −52 vs −39 | 2018: −50 vs −74 | — |
| BTC21 | 4h | 72 (18) | 24/48 | 8.0 | gross<0 | −72.5 (−45.3) | 81.1 | −0.89 | +222 | −48 vs +78 | −8 vs +221 | −44 vs −44 | −59 vs −64 | +18 vs +121 |
| ETH21 | 4h | 72 (18) | 29/43 | 6.6 | 202% | −51.8 (+27.2) | 70.3 | −0.74 | +352 | −23 vs +477 | −12 vs +7 | −29 vs −27 | −43 vs −68 | −28 vs +46 |
| SOL21 | 4h | 67 (19) | 32/35 | 3.5 | 103% | −3.5 (+40.7) | 59.6 | −0.06 | +370 | −30 vs +341 | +71 vs +218 | −18 vs −67 | −30 vs −94 | −41 vs +86 |
| BTC14 | 4h | 97 (14) | 41/56 | 7.2 | 109% | −9.1 (+80.8) | 55.7 | −0.16 | +3829 | −12 vs +4634 | −25 vs +37 | +38 vs −39 | 2018: −24 vs −74 | — |
| BTC21 | 1d | 12 (3) | 9/3 | 28.9 | 45% | +30.0 (+33.1) | 34.9 | 0.86 | +222 | −30 vs +78 | +46 vs +221 | +27 vs −44 | +10 vs −64 | −27 vs +121 |
| ETH21 | 1d | 16 (4) | 8/8 | 23.0 | gross<0 | −46.7 (−43.5) | 56.5 | −0.83 | +352 | −58 vs +477 | +40 vs +7 | −12 vs −27 | −7 vs −68 | −4 vs +46 |
| SOL21 | 1d | 8 (2) | 6/2 | 15.4 | 85% | +2.1 (+3.5) | 38.5 | 0.05 | +370 | +8 vs +341 | 0 vs +218 | −5 vs −67 | 0 vs −94 | +21 vs +86 |
| BTC14 | 1d | 21 (3) | 13/8 | 13.1 | 995% | −31.0 (−27.0) | 37.5 | −0.83 | +3829 | −19 vs +4634 | −27 vs +37 | +15 vs −39 | 2018: −30 vs −74 | — |
- Red flag fired: 1h fees are 166-1737% of gross (gross negative on BTC/ETH) at 54-67 trades/yr/pair → R3 judged on 4h (pre-stated).
- Round line: Observed exact source loses 10/12 at 0.80% (1h −73 to −99%, 4h −4 to −73%), never near B&H → Learned the L-017 negative-skew pattern holds:
  ROI wins capped at +9.9%, signal/stop losses −2.5 to −13% avg, stops −26 to −36% → Changed nothing (baseline) → Net BTC21 1h −98.9% vs B&H +222.4% (Δ −321 pp) → test R3.

## R2 · Explain (analysis only, no bar) — cards/amacd_R2_explain.csv, amacd_R2_overlap.csv
- **Exit mix (R1):** ROI exits all = +9.9% net (by construction). Signal exits are the loss engine: avg −2.5 to −6.8% (1h/4h), −11.5 to −21% (1d); e.g. BTC21 1h
  239 signal exits = −$1,550 vs 26 ROI = +$608. Stops: 1-4 per case but −26 to −36% each (SOL 4h 2024-01-02 −36.4%, gap through the stop).
- **Why signal exits lose:** the exit needs MACD < 0 AND a fresh AO down-cross. 46% of AO down-crosses happen while MACD is still > 0 and are ignored (BTC21 1h 372/806, 4h 88/191); the position
  then waits for the NEXT AO down-cross after MACD turns negative — i.e. it exits late, after the reversal. Entries are also late (MACD > 0 already = trend
  confirmed; AO cross confirms again), so the trade buys the middle and sells after the turn. Win rate 23-36% on 1h/4h.
- **Fees vs gross:** 1h 166-1737% of gross, 4h 103-248%, 1d 45-995%. Trades/yr: 1h 54-67, 4h 14-19, 1d 2-4.
- **Regime at signal (R1, avg net per trade):** 1h bear-signal trades negative in 4/4 (−0.65 to −2.28%), bull-signal negative or ~0 in 3/4, chop negative 3/4 —
  the 1h version loses everywhere, not just in bear. 4h: bear signals −3.6% BTC21, −1.25% ETH21, −0.1% SOL, +2.0% BTC14 (mixed).
- **Deciding trades (R1):** losses are a broad bleed (hundreds of small signal exits), not 1-3 trades; best trades are all identical +9.9% ROI exits. No
  single trade decides R1's sign. 1d (8-21 trades): BTC21 +30% decided by the 2024-04-09 stop (−26.4%) vs nine +9.9% ROI wins.
- **Overlap with leaders (L-057; card days inside the leader's in-market days, R1):** vs R13 27-47%; vs VolSys R1 48-66%; vs either 60-80%.
  Entries made while VolSys was already long: 1h 59-61%, 4h 60-72%. R3 4h BTC21 reaches 71% vs VolSys (borderline). **Stop rule not triggered** (no single
  leader > 70% on R1), so R3 ran — but note the card is mostly a slower, later version of VolSys's momentum days and adds 53-362 "new" days, which are not profitable.
- Round line: Observed losses come from late mirror-signal exits and fees, spread over hundreds of trades; 60-80% of days already held by R13/VolSys → Learned the
  cap is not the only problem (late exit + high frequency) → Changed nothing → Net N/A → test R3 (remove cap), judge on 4h.

## R3 · Remove +10% take-profit (mirror signal + SL −25% only), 0.80% (0.40%)
| Market | TF | Trades | W/L | Avg d | Net | vs R1 | MTM DD | ret/DD | Bull vs B&H | Side vs B&H | Bear vs B&H | 2022 vs B&H | 2024 vs B&H |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC21 | 1h | 242 | 50/192 | 3.1 | −97.3 (−81.4) | +1.6 | 97.9 | −0.99 | −81 vs +78 | −34 vs +221 | −80 vs −44 | −88 vs −64 | −13 vs +121 |
| ETH21 | 1h | 234 | 42/192 | 2.9 | −94.8 (−66.8) | +4.1 | 97.5 | −0.97 | −80 vs +477 | −70 vs +7 | −20 vs −27 | −66 vs −68 | −22 vs +46 |
| SOL21 | 1h | 180 | 55/125 | 3.4 | +36.1 (+464) | +109 | 87.1 | 0.41 | +177 vs +341 | +51 vs +218 | −69 vs −67 | −85 vs −94 | −29 vs +86 |
| BTC14 | 1h | 319 | 93/226 | 4.0 | +21.0 (+1412) | +104 | 76.4 | 0.27 | +249 vs +4634 | −47 vs +37 | −36 vs −39 | 2018 −46 vs −74 | — |
| **BTC21** | **4h** | 58 | 18/40 | 13.4 | **−39.5** (−4.8) | +33 | 83.7 | −0.47 | +21 vs +78 | −12 vs +221 | −44 vs −44 | −60 vs −64 | +118 vs +121 |
| **ETH21** | **4h** | 53 | 19/34 | 13.3 | **+17.7** (+78.8) | +70 | 66.2 | 0.27 | +12 vs +477 | −5 vs +7 | +9 vs −27 | −1 vs −68 | +3 vs +46 |
| **SOL21** | **4h** | 47 | 16/31 | 12.8 | **+1652.8** (+2439) | +1656 | 65.4 | 25.27 | +304 vs +341 | +233 vs +218 | +32 vs −67 | −55 vs −94 | +31 vs +86 |
| **BTC14** | **4h** | 70 | 24/46 | 15.1 | **+629.8** (+1170) | +639 | 48.1 | 13.09 | +232 vs +4634 | +40 vs +37 | +58 vs −39 | 2018 −20 vs −74 | — |
| BTC21 | 1d | 6 | 3/3 | 164 | +392.2 (+416) | +362 | 49.9 | 7.86 | +100 vs +78 | +101 vs +221 | +25 vs −44 | −27 vs −64 | +73 vs +121 |
| ETH21 | 1d | 11 | 4/7 | 82 | −24.5 (−18.6) | +22 | 83.1 | −0.29 | −5 vs +477 | +27 vs +7 | −38 vs −27 | −56 vs −68 | +47 vs +46 |
| SOL21 | 1d | 6 | 2/4 | 113 | +347.4 (+367) | +345 | 65.2 | 5.33 | +341 vs +341 | +11 vs +218 | −7 vs −67 | 0 vs −94 | +71 vs +86 |
| BTC14 | 1d | 13 | 8/5 | 87 | +1019.4 (+1137) | +1050 | 64.6 | 15.78 | +849 vs +4634 | +14 vs +37 | +5 vs −39 | 2018 −51 vs −74 | — |
- **Pass vs R1:** net better 12/12 (4h 4/4) → R3 beats R1 (expected; L-019/L-027/L-034 confirmed). Fees fall but 1h stays fee-dominated (BTC 515% of gross).
- **Market-type rule on 4h:** (a) bear better than B&H 3/4 (BTC21 tie −44 vs −44 fails); (b) sideways ≥ 0 in 2/4 (BTC21 −12, ETH21 −5 fail);
  (c) bull share ≥ 1/3 of B&H 2/4 (ETH 12 vs 477, BTC14 232 vs 4634 fail). All three: **SOL21 only (1/4) → fails**. vs B&H total: beats only SOL21 4h.
- **Deciding trades (L-047):** SOL21 4h +1653% — best trade 2023-09-29 +182% ($6.0k of $16.5k P&L); ex-best still +289% (< B&H +370%).
  BTC14 4h +630% — 2020-10-08 window-end trade +161% = $4.5k of $6.3k; ex-best +181%. ETH21 4h +17.7% → ex-best −26.6%.
  1d (6-13 trades): BTC21 2023-01-10 +233% (ex-best +49%), SOL21 2023-10-01 +545% (ex-best −30%), BTC14 2017-04-06 +658% (ex-best +49%). 1d results are single-trade results.
- Round line: Observed removing the cap helped 12/12 and lifted 4h to +18%…+1653% (BTC21 still −40%) → Learned the cap was the biggest fault but the late mirror exit
  still bleeds in chop and misses most of the bull; good cases ride 1 outsized trade → Changed ROI 10% → none → Net BTC21 4h −39.5% vs −72.5% (Δ +33 pp); SOL21 4h
  +1652.8% vs −3.5% → Keep R3 as the card's best version, but it fails the market-type rule 3/4 → test R4 (bear losses present).

## R4 · R3 + skip-bear gate (no new longs when signal-time regime = bear), 0.80% (0.40%)
| Market | TF | Trades | W/L | Net | vs R3 | MTM DD | ret/DD (R3) | 2022 vs B&H | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| BTC21 | 4h | 44 | 16/28 | +6.2 (+49.6) | +46 | 73.2 | 0.08 (−0.47) ✓ | −22 vs −64 | +100 |
| ETH21 | 4h | 42 | 15/27 | +1.3 (+41.0) | −16 | 68.6 | 0.02 (0.27) ✗ | −8 vs −68 | +7 |
| SOL21 | 4h | 31 | 11/20 | +1120.7 (+1457) | −532 | 50.7 | 22.10 (25.27) ✗ | −22 vs −94 | +18 |
| BTC14 | 4h | 52 | 16/36 | +298.4 (+501) | −331 | 54.7 | 5.46 (13.09) ✗ | 2018 −7 vs −74 | — |
| BTC21 | 1h | 185 | 43/142 | −89.6 | +8 | 91.4 | −0.98 (−0.99) ✓ | −35 | −17 |
| ETH21 | 1h | 182 | 32/150 | −95.0 | −0.2 | 97.3 | −0.98 (−0.97) ✗ | −49 | −36 |
| SOL21 | 1h | 115 | 38/77 | +347.3 | +311 | 45.6 | 7.62 (0.41) ✓ | −10 | −32 |
| BTC14 | 1h | 240 | 71/169 | +74.0 | +53 | 66.7 | 1.11 (0.27) ✓ | 2018 +3 | — |
| 1d | — | BTC21 +290 (−102), ETH21 −39 (−15), SOL21 = R3 (no bear entries), BTC14 +1289 (+270) | | | | | | | |
- **Pre-registered test (4h): 1/4 → FAIL, drop gate.** As L-035 predicts, 4h bear-signal trades earned (SOL/BTC14 bear-rally wins removed). On 1h it passes
  3/4 (BTC21 by −89.6 vs −97.3, a loss either way), which only moves a fee-dominated timeframe from terrible to bad — 1h is not a candidate.
- Deciding trades: SOL21 4h −532 pp and BTC14 4h −331 pp come from losing bear-regime winners (the R3 BTC14 2020-10-08 trade survives; SOL loses its 2023 bear-label entries).
- Round line: Observed gate cut 2022 losses on all 4h markets but removed bear-rally winners (SOL −532 pp, BTC14 −331 pp) → Learned L-035 again: AO/MACD momentum
  entries, like VolSys, earn in bear rallies on 4h; the gate only helps the 1h version that loses everywhere → Changed + skip-bear → Net BTC21 4h +6.2% vs −39.5%
  (Δ +46 pp), SOL21 4h +1120.7% vs +1652.8% (Δ −532 pp) → Drop.

## Status and next
- Best version: R3 4h (no cap). Fails market-type rule 3/4; beats B&H only on SOL21 (single-trade-led); mostly overlaps VolSys momentum days (60-72% of entries while VolSys is long).
- **Recommendation: PARK.** Do not freeze, no 2025 validation, no paper. Ideas not run (would be invented changes beyond the source): exit on the AO down-cross
  alone (earlier exit) — it is a candidate only as an ingredient study, and it would move the card closer to VolSys.
- No other file changed. Chart: cards/amacd_rounds.png (B&H gray, R1/R3/R4 light gray; no version adopted).

## Proposed records
**Proposed lessons (no IDs):**
1. FTX-AWESOMEMACD · R3 · Removing the +10% ROI cap helped 12/12 market×TF cases (BTC21 1d −72.5…+30 → −39.5…+392) but the best 4h version still failed the
   market-type rule in 3/4 · Removing a cap is necessary, not sufficient: a mirror exit that needs two confirmations (MACD < 0 AND AO down-cross) exits after the turn and
   bleeds in sideways markets · exits / Freqtrade cards.
2. FTX-AWESOMEMACD · R2 · Signal exits averaged −2.5…−6.8% on 1h/4h while ROI wins were capped at +9.9%; 1h fees were 166-1737% of gross at 54-67 trades/yr ·
   A 1h oscillator zero-cross with 2-confirmation entries cannot pay 1.6% round trips; the trade-count screen (> 40/yr) should retire such 1h cards at intake · intake / costs.
3. FTX-AWESOMEMACD · R3 · Every positive 1d case and SOL/BTC14 4h were led by one trade (+182% to +658%); three of six turn negative or below B&H without it ·
   Report "net ex-best-trade" next to every verdict when n < 70 (extends L-047) · process / test design.
4. FTX-AWESOMEMACD · R4 · Skip-bear gate on 4h failed 1/4 (SOL −532 pp, BTC14 −331 pp) and passed 3/4 only on a losing 1h version · Third confirmation of L-035 on a
   momentum-entry card · regime ingredient.
5. FTX-AWESOMEMACD · R2 · 60-72% of 4h entries happened while VolSys R1 was already long; 60-80% of in-market days inside R13 ∪ VolSys · Add a combined "inside
   any leader" overlap number to the L-057 stop rule (single-leader > 70% missed a card that is 80% inside the book) · intake / portfolio.

**Proposed scorecard rows** (strategy,version,stage,coin,timeframe,period,trades,wins,losses,net_pct,max_dd_pct,fee_side,notes):
```
FTX-AWESOMEMACD,R1,dev,BTC/USD,1h,2021-2024,267,60,207,-98.9,99.1,0.80% realistic,source unchanged; parked
FTX-AWESOMEMACD,R1,dev,BTC/USD,4h,2021-2024,72,24,48,-72.5,81.1,0.80% realistic,source unchanged; parked
FTX-AWESOMEMACD,R3,dev,BTC/USD,4h,2021-2024,58,18,40,-39.5,83.7,0.80% realistic,no ROI cap; best version; parked
FTX-AWESOMEMACD,R3,dev,ETH/USD,4h,2021-2024,53,19,34,17.7,66.2,0.80% realistic,no ROI cap; ex-best -26.6%; parked
FTX-AWESOMEMACD,R3,dev,SOL/USD,4h,2021-2024,47,16,31,1652.8,65.4,0.80% realistic,no ROI cap; ex-best +288.6% < B&H; parked
FTX-AWESOMEMACD,R3,dev,BTC/USD,4h,2014-2020,70,24,46,629.8,48.1,0.80% realistic,no ROI cap; ex-best +180.9%; parked
FTX-AWESOMEMACD,R4,dev,BTC/USD,4h,2021-2024,44,16,28,6.2,73.2,0.80% realistic,skip-bear gate failed 1/4; dropped
```
**Proposed ingredient rows** (ingredient,proven_on,conditions_where_proven,tried_on,result,net_effect,lesson):
```
Remove fixed take-profit / ROI cap,FT-03 SUPERTREND R3; DSX-TURTLE EXIT-LAB,trend/momentum entries with signal exits,FTX-AWESOMEMACD R3,helped 12/12 but card still fails market-type rule 3/4,BTC21 4h -72.5% -> -39.5%; SOL21 4h -3.5% -> +1652.8%,(proposed 1)
Skip-bear regime gate (SMA200 label),DSX-TURTLE R13,daily 20-day breakout that loses in bear,FTX-AWESOMEMACD R4 (4h),failed 1/4; removed bear-rally winners,SOL21 4h +1652.8% -> +1120.7%,L-035 (proposed 4)
```

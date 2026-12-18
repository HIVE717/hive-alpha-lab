# BOOK-WALKFORWARD — yearly walk-forward folds, bear-gate confusion matrix, simple-core baseline

Opened 2026-12-17 ~20:40 PT (scheduled session). Source of the method: owner ML notes adoption (research/ml_notes_adoption.md, L-082..L-085).
Pre-registration: research/walk_forward.md (Studies A, B, C written BEFORE results; one episode-definition bug fix recorded there before reading
episode results). Development data only: BTC 2014-2024, ETH 2017-2024, SOL 2021-06-17..2024. **2025 validation and the Jan-Sep 2026 holdout untouched.**
Sleeves are frozen (no parameter changed): R13 (Turtle 20/10 + 2xATR stop + skip-bear gate), G100 (gated core), G50 (50/50, quarterly rebalance).
Headline cost = realistic 0.80%/side on every fill (L-052); 0.40% optimistic in the CSVs. Knobs tuned this session: 0. Variants tried: 0 (sweep in B is descriptive).
Tools: tools/walk_forward.py, tools/gate_confusion.py, tools/simple_core.py. Charts: cards/walk_forward_folds.png, cards/simple_core_portfolios.png.

## Round A — walk-forward yearly folds (Study A)
Files: cards/walk_forward_folds.csv, cards/walk_forward_summary.csv. One continuous run per coin, sliced into calendar years (positions carry over).
Sanity check: R13 BTC 2014-20 compounded from the folds at 0.40% = +2,437% vs +2,426% in the earlier card (same rules; tiny start-state difference).

| 0.80%/side | folds | R13 median / worst | G100 median / worst | G50 median / worst | B&H median / worst | bull capture R13 / G100 / G50 | fold-robust |
|---|---|---|---|---|---|---|---|
| BTC 2014-24 | 11 | +29.7 / -9.0 | +54.3 / **-55.4** (2018) | +67.8 / -31.5 | +94.2 / -73.6 | 0.32 / 0.80 / 0.60 | **G50 only** |
| ETH 2017-24 | 8 | +11.0 / -18.4 | +26.6 / -38.8 | +20.3 / -20.1 | +68.6 / -82.5 | 0.33 / 0.47 / 0.36 | none |
| SOL 2022-24 | 3 | 0.0 / -19.4 | +51.4 / **-47.1** | +13.6 / -23.7 | +85.5 / -94.1 | 0.01 / 0.44 / 0.21 | none |

Whole-window totals at 0.80% (gross / fees / net / trades / mark-to-market max DD):
- R13: BTC gross ≈ +9,054%, fees $15,180 on $1,000, net **+7,536%**, 42 trades (20W/22L, 11 stops), MTM DD 52.9%. ETH net +31,408%, fees $58,809, 29 trades (16W/13L),
  DD 59.1%. SOL net +134%, fees $392, 15 trades (5W/10L), DD 53.9%.
- G100: BTC +24,618% (DD 68.0%, 45 switches), ETH +36,538% (85.1%), SOL +573% (79.7%). G50: BTC +18,003% (53.6%), ETH +43,309% (69.9%), SOL +366% (66.5%).
- B&H: BTC +12,566% (83.6%), ETH +41,052% (94.1%), SOL +163% (96.3%).

**Round line A:** Observed: across 22 full yearly folds R13 never lost more than 19% in a year (B&H worst -74/-83/-94%) but kept only about a third of B&H
in up years; G100 keeps 0.80 of BTC's up years but lost 55% in BTC 2018 and 47% in SOL 2022; G50 sits between -> Learned: by the pre-stated rule no sleeve is
fold-robust on all three coins; G50 passes on BTC (11 folds) only; ETH/SOL fail on bull capture, not bear protection -> Changed: nothing (analysis round,
rules frozen) -> Net BTC 2014-24 G50 +18,003% vs B&H +12,566% (Δ +5,437 pp; MTM DD 53.6% vs 83.6%); ETH G50 +43,309% vs +41,052% (Δ +2,257 pp); SOL G50 +366% vs +163% (Δ +203 pp)
-> Keep all three in PAPER unchanged; do not call any of them robust; the open weak spot is bull/sideways capture on ETH/SOL.

## Round B — bear gate confusion matrix + SMA-length sweep (Study B)
Files: cards/gate_confusion_days.csv, cards/gate_confusion_episodes.csv, cards/gate_confusion_episode_summary.csv.
Gate OUT on day t = day t-1 labelled bear (SMA200 below and falling). BAD = forward 30-day return ≤ -15%; GOOD = ≥ +15%.

| SMA200 | days OUT | base rate BAD | precision (OUT→BAD) | lift | recall of BAD | GOOD days spent OUT | ≥30% drawdowns: median / mean share avoided | ≥50% rallies: median share captured |
|---|---|---|---|---|---|---|---|---|
| BTC | 28% | 16% | 22% | 1.38 | 39% | 22% | 0% / 27% (17 episodes) | 92% (12) |
| ETH | 27% | 21% | 28% | 1.31 | 35% | 30% | 0% / 31% (19) | 83% (14) |
| SOL | 34% | 27% | 33% | 1.22 | 41% | 23% | 0% / 32% (16) | 90% (9) |

- Avoided fully: the long bear legs (BTC Nov-14→Jan-15, Jul→Dec-18, Mar→Nov-22; ETH Sep→Dec-18, 2022 x3; SOL four 2022 legs).
- Missed fully: every first leg off a top (BTC Jan→Feb-18 -60%, Apr→Jul-21 -53%, Nov-21→Jan-22 -48%; ETH May-21 -50%; SOL Nov-21→Jan-22 -65%).
- Rallies lost: first rallies out of a bear (ETH Dec-18 +88%, ETH Jun→Aug-22 +99%, SOL Jun→Aug-22 +63%, SOL Dec-22→Feb-23 +172%: 0% captured).
- Sweep (descriptive, L-085): lift BTC 1.06-1.38, ETH 0.92-1.37, SOL 0.92-1.22 across SMA 50..300. SMA200 is best or near best on each coin; no length
  is better on all three. SMA200 stays (L-048); no new card.

**Round line B:** Observed: the gate is OUT ~30% of days; when OUT, a ≥15% 30-day drop follows 22-33% of the time vs 16-27% base (lift 1.2-1.4), it catches
~40% of bad days, and it sits out 22-30% of good ones; median big drawdown avoided = 0% -> Learned: the gate is a weak day-level signal but a reliable
"deep-bear" filter: it removes the long grind of a bear market, never the first leg off a top, and it costs the first rally out of a bear -> Changed: nothing
-> Net n/a (signal study, no backtest bar) -> Keep SMA200; describe the gate as "bear-tail insurance", never "crash protection".

## Round C — simple-core honest baseline (Study C)
Files: cards/simple_core_table.csv, cards/simple_core_folds.csv. Equal weight, quarterly rebalance, 0.80% on traded amount.

| 0.80%/side | EW-B&H | EW-G100 | EW-R13 | EW-G50 |
|---|---|---|---|---|
| BTC+ETH 2017-24: net / MTM DD / ret÷DD / worst year | +39,001% / 88.2% / 442 / -77% | +35,523% / 73.5% / 484 / -47% (fails bear test) | +16,928% / 43.5% / 389 / -11% | **+29,480% / 55.4% / 532 / -26%** |
| BTC+ETH+SOL 2021-24 | +163% / 84.9% / 1.92 / -78% | **+328% / 53.3% / 6.15 / -28%** | +109% / 29.7% / 3.67 / -3% | +212% / 38.9% / 5.45 / -16% |

- Rule result: SPLIT. 2017-24 → EW-G50 (only passer within 10% of best ret÷DD). 2021-24 → EW-G100 (best and simpler; EW-G50 is 11% below, just outside the band).
- Lead decision (judgement call, flagged for DOTS advisory review): **provisional honest baseline = EW-G50** (the only portfolio passing bear and median tests in
  both windows; the 2021-24 window has only 3 full folds). EW-G100 shown next to it on every future card. Nothing changes in PAPER.

**Round line C:** Observed: equal-weight gated portfolios beat equal-weight buy & hold on return per unit of drawdown in both windows (BTC+ETH ret÷DD 532 vs 442;
3 coins 5.45-6.15 vs 1.92) with worst year -16..-28% vs -77/-78% -> Learned: the honest bar for any new card is not single-coin B&H but an equal-weight gated
book (EW-G50, EW-G100 beside it) -> Changed: baseline definition only -> Net 3-coin 2021-24 EW-G50 +212% vs EW-B&H +163% (Δ +49 pp; DD 38.9% vs 84.9%);
BTC+ETH 2017-24 EW-G50 +29,480% vs +39,001% (Δ -9,521 pp; DD 55.4% vs 88.2%) -> Keep as baseline; every future card must beat EW-G50 on ret÷DD AND bear folds.

## Caveats
- All results are in-sample for the gate's design (SMA200 picked before this project but tested on these same years); folds are not independent of
  earlier card work (R13 was frozen after looking at 2021-24).
- Lite 1-minute stop model; SOL folds start inside SMA200 warm-up; one start per year (no start-date offsets).

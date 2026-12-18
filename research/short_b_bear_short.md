# Card SHORT-B "bear-regime short" — pre-registration (RESEARCH ONLY, never PAPER or LIVE)
Written 2026-12-18 04:08 PT BEFORE any SHORT-B result was computed. Development data only; every bar/minute file truncated at
2025-01-01 by the tool. Spot prices used as a proxy for a perp/margin short (no exchange data, no accounts).

## Hypothesis
R12 (20-day breakdown short, 10-day-high cover, 2xATR stop, bear only) lost on ETH/SOL because bear-market snap-back rallies hit its
tight stop and fast cover (L-009, L-014, L-043). A slower bear-regime short — enter on a 50-day low inside a bear regime, cover only when
price closes back above the 50-day average — may ride the long bear grind (the part the gate is good at, L-087) and pay in 2014-15, 2018
and 2022. Known risks stated in advance: (i) it cannot catch the first leg off a top, because the bear label arrives late (Round B);
(ii) bear rallies of +60..+100% (ETH Jun-Aug 2022) can hurt a short badly; (iii) all its gains may sit in one year (2022).

## Rules (ONE rule set)
- Daily UTC candles; signal on close t, fill at open t+1 (0.80% per side on notional).
- ENTRY (flat): regime(t) == bear (close < SMA200 and SMA200 falling vs 20 days earlier) AND close(t) < lowest low of the prior 50 days.
- COVER: close(t) > SMA50(t) -> next open.
- Guardrail stop (models the owner-approved <=2x isolated-margin guardrail with liquidation buffer 0.10): forced cover intrabar if the high
  reaches entry x (1 + 0.9/leverage), filled at the worst 1-minute high after the cross (BTC/ETH/SOL; breadth coins: at the level), 0.80%.
  At 1x that is +90%, at 2x +45%.
- Carry 0.03% of notional per day held (borrow/funding estimate, as R12).
- Sizing: notional = leverage x 99% of equity. HEADLINE 1x; 2x shown as the guardrail model (descriptive).
- Knobs: 4 — entry lookback 50, cover SMA 50 (new), SMA200 + slope 20 (inherited regime). Variants tried before results: 0.

## Windows and measures
Bear stretches (cells): BTC 2014-01-01..2016-01-01 (labels start ~May 2014 after warm-up), BTC 2018, ETH 2018, BTC 2022, ETH 2022, SOL 2022 = 6 cells.
Each cell is a separate run (flat at the start). Also one continuous run per coin on the full development window (BTC 2014-24, ETH 2017-24,
SOL 2021-24) for yearly folds and bleed outside bears. Comparison: R12 with carry (tools/regime_sim, unchanged) on the same cells; B&H.
Report: net, MTM DD, trades W-L, avg days, carry paid, ex-best-trade, folds median + worst, bear/sideways/bull-day split (regime_score),
breadth on the 10 unseen coins 2021-24.

## Pass rules at 1x, 0.80% + carry (all required; each can fail)
(a) Net > 0 in at least 5 of the 6 bear cells.
(b) Continuous full-window net > 0 on 3 of 3 coins (it must not bleed outside the bear stretches).
(c) Net better than R12-with-carry in at least 4 of the 6 cells.
(d) Breadth: net > 0 on at least 6 of 10 unseen coins (2021-24).
(e) Ex-best: net with each cell's single best trade removed is > 0 in at least 4 of 6 cells.
PASS (research) only if (a)-(e) all hold. Even a PASS stays research-only (no short has real-money approval; venue unknown).

## First-leg note (descriptive, from Round B's finding)
For each cycle top (BTC 2013-11 / 2017-12 / 2021-11, ETH 2018-01 / 2021-11, SOL 2021-11): share of the peak-to-trough decline (log terms)
that happened before SHORT-B's first entry, and the first bear-label date. Expected: a large share is missed (stated in advance).

## Model fix recorded after the first run (2026-12-18 04:30 PT) — affects the descriptive 2x model only
The first run let a 2x short lose more than its margin (SOL 2022-11-10, FTX week: entry 13.98, same-day spike; worst 1-minute fill after the
+45% guardrail level was +57%, trade -119% of stake, equity negative). Isolated margin cannot lose more than the posted margin, so a trade's loss is
now capped at -100% of its stake and labelled "liquidated_margin_lost". 1x results (the pass rules) are unchanged by this fix (no 1x trade reached
its +90% level). Nothing else was changed.

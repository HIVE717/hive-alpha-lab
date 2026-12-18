# Card LONG-1 "bull capture" — pre-registration
Written 2026-12-18 04:07 PT (scheduled mission session) BEFORE any LONG-1 result was computed. Development data only:
BTC 2014-2024, ETH 2017-2024, SOL 2021-06-17..2024, breadth coins 2021-2024. 2025 and Jan-Sep 2026 are NOT touched
(the tool truncates every bar file at 2025-01-01 before computing anything).

## Hypothesis
R13 keeps only ~1/3 of B&H's up years on ETH/SOL (L-086) because its 10-day-low exit and 2xATR stop throw it out of long trends
(L-007). A slow trend hold that enters only in a confirmed bull regime and stays until price closes below the 200-day average
should keep a larger share of bull years while still sitting out bear years (gate replicated out of sample, L-074).
Known risk written down in advance: exiting on a close below SMA200 gives back a lot from the top (first legs are never avoided, L-087),
so drawdown may be close to G100's, and the result may simply be "a stricter G100".

## Rules (ONE rule set, chosen before results)
- Daily UTC candles. Signal on the completed close of day t; fill at the open of day t+1 (market order, 0.80%).
- Regime as in research/regime_map.md: bull = close > SMA200 and SMA200 > SMA200 of 20 days earlier.
- ENTRY (flat): regime(t) == bull AND close(t) > highest high of the prior 50 days (days t-50..t-1).
- EXIT (in position): close(t) < SMA200(t). (A bear flip always implies this; a bull->chop flip by slope alone does not exit.)
- No stop, no take-profit, no pyramiding. One position, 99% of equity, $1,000 start. Re-entry only via a new ENTRY signal.
- Knobs: 3 — breakout lookback 50, SMA length 200, slope lookback 20 (the last two inherited unchanged from the regime map). Variants tried before results: 0.

## Costs and measures
Headline realistic 0.80% per side on every fill (L-052); 0.40% optimistic beside it. Mark-to-market daily drawdown.
Daily returns built like walk_forward.py (entry day open->close, exit day prev close->open).
Report: per coin total net / MTM DD / ret÷DD / trades W-L / avg days; yearly folds (median + worst, full folds = ≥180 days, same rule as
tools/walk_forward.py); bull capture (median ratio in B&H up years); ex-best-trade; bull / sideways / bear-day split (tools/regime_score.py);
EW portfolio (tools/simple_core.ew, quarterly rebalance) vs EW-G50 and EW-B&H; breadth test on the 10 unseen coins (lite: no stops anyway).

## Pass rules (all three required; each can fail; written before results)
1. EW-LONG-1 on BTC+ETH+SOL 2021-06-17..2024-12-31 at 0.80% has a higher ret÷DD than EW-G50 in the same window (card value 5.45).
   Secondary check (reported, does not decide PASS): BTC+ETH 2017-24 ret÷DD vs EW-G50 (531.7). If PASS but the secondary fails,
   the verdict reads "PASS (one window only)".
2. On EACH of BTC, ETH and SOL: LONG-1's worst full yearly fold is better (less negative) than B&H's worst full fold.
3. Breadth: LONG-1 ret÷DD > B&H ret÷DD on at least 6 of the 10 unseen coins (2021-2024, 0.80%).
Otherwise FAIL, written plainly.

## Pre-registered robustness grid (descriptive; cannot rescue a FAIL, can only downgrade a PASS)
Breakout lookback {30, 50, 100} × SMA length {150, 200, 250} (slope 20 fixed) = 9 cells, rule 1 metric only.
If fewer than 5 of 9 cells beat EW-G50 on ret÷DD, a PASS is labelled "fragile". No cell other than 50/200 can be adopted from this card.

## Extra (not pass/fail)
Bull capture vs R13 per coin (the weak spot this card targets); share of in-market days overlapping G100 (is it just a stricter G100?).

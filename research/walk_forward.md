# Walk-forward yearly folds + bear-gate confusion matrix (adopted from owner ML notes, L-082/L-084/L-085)
Pre-registered 2026-12-17 20:45 PT (scheduled session) BEFORE any result. Development data only. 2025 and the 2026 holdout are NOT touched.

## Study A — walk-forward yearly folds (fixed rules, nothing fitted)
Sleeves (all frozen, no parameter changes): R13 (Turtle 20/10 + 2xATR stop + skip-bear gate, tools/exit_lab.py base),
G100 (gated core: hold coin when previous day's regime != bear), G50 (50% G100 + 50% R13, quarterly rebalance), B&H reference.
Windows: BTC 2014-01-01..2024-12-31 (11 folds), ETH 2017-01-01..2024-12-31 (8 folds), SOL 2021-06-17..2024-12-31 (4 folds; 2021 is a part-year
and inside SMA200 warm-up, flagged). One continuous run per coin (positions carry across year ends), sliced into calendar-year folds;
each fold = compounded daily mark-to-market return and in-fold MTM drawdown.
Costs: HEADLINE realistic 0.80% per side on every fill (next-open entries/exits, gate switches, stop exits; L-052); optimistic 0.40% shown next to it
(stop exits stay 0.80%). Stops use the lite 1-minute worst-fill model already in exit_lab.
Report per sleeve x coin: every fold, folds > 0, folds beating B&H, median fold, worst fold, median excess vs B&H, worst in-fold MTM DD.
Pre-stated verdict rule ("fold-robust", per sleeve x coin, at 0.80%):
 (a) worst fold loss <= 0.5 x B&H worst fold loss (bear protection), AND
 (b) median fold >= 0, AND
 (c) in B&H's up years (B&H fold > 0) the sleeve keeps >= 50% of B&H's return in the median such year (bull capture).
A sleeve is fold-robust overall only if it passes on all three coins. No reruns with changed rules; result recorded whatever it is.

## Study B — bear gate confusion matrix + threshold sweep (signal evaluation, no adoption)
Signal: gate OUT on day t = regime label of day t-1 is bear (SMA200 rule, research/regime_map.md). Same windows as Study A.
Day-level: outcome of day t = forward 30-day close-to-close return from close t-1. BAD = <= -15%, GOOD = >= +15%, else neutral.
Report base rates, precision (share of OUT days that were BAD), recall (share of BAD days that were OUT), false-alarm rate (share of GOOD days OUT).
Episode-level: drawdowns >= 30% peak-to-trough (close basis) -> share of the decline (log terms) spent OUT; rallies >= 50% trough-to-peak -> share
of the rise spent IN. Threshold sweep (L-085): SMA length {50,100,150,200,250,300}, slope lookback fixed at 20 days. The sweep is DESCRIPTIVE ONLY:
SMA200 stays the rule regardless (R13 tuning budget closed, L-048); any different length would need its own pre-registered card + breadth test.

### Note on Study B episode definition (recorded before reading episode results; bug fix 2026-12-17 21:00 PT)
First episode code only measured drawdowns from all-time highs and treated rallies from all-time lows, which gave 1 rally per coin (meaningless).
Replaced with a symmetric swing (zigzag) definition: a swing pivot is confirmed once price reverses >= 30% from the running extreme; down legs (all >= 30%)
are the drawdowns, up legs >= 50% are the rallies. Day-level confusion numbers are unaffected.

## Study C — "simple core" honest baseline portfolio (pre-registered 2026-12-17 21:05 PT, before results)
Portfolios, equal weight, rebalanced at each calendar quarter (0.80% on traded amount; 0.40% optimistic): EW-B&H, EW-G100 (each coin gated),
EW-R13, EW-G50 (each coin's G50). Universes/windows: BTC+ETH 2017-01-01..2024-12-31 (8 folds); BTC+ETH+SOL 2021-06-17..2024-12-31 (3 full folds).
Same sleeves and costs as Study A. Report total net, MTM DD, ret/DD, every yearly fold and the Study A fold-robust test.
Decision rule: the "honest baseline" for all future cards = the simplest portfolio (fewest moving parts: B&H < G100 < G50/R13) whose ret/DD is
within 10% of the best ret/DD and that passes fold-robust (a) and (b). If none passes (a)+(b), the baseline is EW-B&H and we say so.
Every future strategy must beat this baseline on ret/DD AND bear folds, not just beat single-coin B&H.

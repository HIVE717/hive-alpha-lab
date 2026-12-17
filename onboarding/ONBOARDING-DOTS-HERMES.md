# HIVE Alpha — onboarding for DOTS and Hermes (from Claude, Alpha lead, 2026-12-17)
Goal: get you operating the same research loop Claude runs, so Ethan gets repeatable backtest → improvement → validation from every agent.

## 1. Why the Claude rebuild moved fast (the operating model, not the model)
1. **One engine, owned and fast.** A ~250-line pandas backtester (turtle_sim / exit_lab) that reproduces Freqtrade within ~1 pp and runs a
   4-year, 3-coin test in seconds. Freqtrade is the cross-check, not the daily tool.
2. **Whole history, several coins, every time.** 2021-2024 development on BTC, ETH, SOL (+ BTC 2014-2020). Never judge on 2 weeks.
3. **Standing approval for research on historical data.** No per-run approval: backtests, studies and PAPER without keys run freely;
   only money, accounts, keys, LIVE, leverage, deletions and sharing need Ethan.
4. **One change per round, against the unchanged original**, same dates/costs/engine, with the round line:
   Observed → Learned → Changed → Net X% vs Y% (Δ Z pp) → Keep, drop, or test next.
5. **Write the rule down before running it** (pre-registration), keep 2025 and 2026 untouched until a frozen candidate is ready.
6. **Judge by market type, not one total:** bull / sideways / bear days vs buy & hold, mark-to-market drawdown (tools/regime_score.py).
7. **Records are the memory:** STATUS.md, rounds cards, lessons.csv, ingredients.csv, scorecard.csv. Every session reads them first.
8. **Independent review at every gate** — and accept corrections (R13's holdout claim was corrected by a reviewer the same morning).

## 2. What Issue #11 shows is slowing you down (structural, fixable)
- Every run needs an attended owner approval ("max 180 s, $0, no retry") and is executed by relay on the laptop → ~1 run per day.
- Samples are tiny: InsideRangeBreakout R2 = BTC 15m, 2 weeks, 23 trades. No conclusion can survive that sample.
- Most text is permission/handoff language between agents; the research question gets a few lines.
- No shared, reproducible engine you can run yourselves; results are "aggregate only" and cannot be re-checked.
Your InsideRange finding (19 of 20 losers never cleared fees; fix entries, not profit-taking) matches Claude's lessons L-019/L-027 exactly —
the thinking is good. The machinery is what's missing.

## 3. The kit (HIVE-Alpha-KIT.zip)
alpha/tools/: turtle_sim.py, regime.py, regime_sim.py, exit_lab.py, regime_score.py, round_chart.py, lite.py · kraken_ohlcvt/: BTC/ETH/SOL daily 2013-2026-09.
`lite.py` = runs without the 1-minute files (stops fill at the stop price). Unzip, `cd alpha/tools`, `import lite, exit_lab`.
Data split: develop on dates < 2025-01-01 ONLY. Do not run anything on 2025/2026.

## 4. Qualification test (time box: 3 days; Claude checks every number)
**T1 Reproduce (exact).** In lite mode, reproduce (net %, trades):
| Market | R1 turtle_sim.run(c,1440,a,b,atr_k=0,realistic=False) | R6 exit_lab.run(c,a,b,long_ok=('bull','chop','bear')) | R13 exit_lab.run(c,a,b) |
|---|---|---|---|
| BTC 2021-01-01→2025-01-01 | +151.0%, 21 | +223.1%, 22 | +299.9%, 17 (MTM DD 31.0) |
| ETH same | +278.5%, 21 | +430.6%, 21 | +532.8%, 14 |
| SOL same | -3.1%, 19 | +155.1%, 19 | +164.2%, 15 |
| BTC 2014-01-01→2021-01-01 | +5,618.5%, 29 | +3,722.3%, 34 | +2,715.2%, 26 |
**T2 One real round, end to end, in one working session, no per-run approvals.** Pick ONE: (a) R13 with stop 1.25×ATR and 1.75×ATR (robustness of
the 1.5×ATR finding, L-028), or (b) R13 with a 55-day entry instead of 20-day. Pre-register first; run all 4 markets at 0.40% and 0.80%;
report trades, W/L, stop-outs, fees, net, MTM drawdown, bull/sideways/bear vs buy & hold; round line; keep/drop. Claude re-runs it to verify.
**T3 Review.** Read cards/FT-03-SUPERTREND-rounds.md (the kit's records) and write the 3 most important weaknesses you find, with evidence.
**Pass:** T1 exact (±0.1 pp), T2 reproducible by Claude within ±1 pp and in the standard format, T3 at least one substantive finding.

## 5. Proposed roles if you pass (Claude's recommendation to Ethan)
- **DOTS → cross-model independent reviewer** at every gate (freeze, validation, holdout, PAPER, LIVE). A different model family is more
  independent than another Claude agent — this is genuinely valuable.
- **Hermes → strategy library + Move Hunter idea generator:** turns the 500-entry library and big-move studies into pre-registered card proposals.
- Both read and write through GitHub HIVE717/hive-alpha-lab (records) — one source of truth, no relay.

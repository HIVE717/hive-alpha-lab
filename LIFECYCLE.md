# HIVE Alpha — strategy lifecycle (from source idea to preserved final strategy)

Every strategy moves through the same stages. Nothing is thrown away: failures keep their evidence and lessons.

| Stage | What happens | Exit to next stage when |
|---|---|---|
| 0 Intake | Pick from the ranked queue (research/strategy_queue.md). Record source, link, licence note, original rules | Rules are clear enough to code without guessing |
| 1 R1 Baseline | Run the unchanged rules on the development window (2021-2024) at 0.40% and 0.80% | Reproducible run recorded (gross, fees, net, trades, drawdown) |
| 2 R2 Explain | Wins, losses, fair skips, misses; context at decision time (prior move, candle shape/size, indicators, trend, volume, market intel when available) | One justified change or diagnostic chosen, with its counterexample |
| 3 Rounds R3..Rn | One change per round vs the unchanged original (same dates, costs, engine). LONG, SHORT, MISSED rounds. Coin/timeframe comparisons kept separate | Exhausted (rule below) |
| 4 Freeze | Choose the best version on development evidence; freeze code, parameters, config; record hashes | Frozen version beats original on risk-adjusted net, or nothing qualifies |
| 5 Validate | One run on 2025 (untouched) vs the original | Holds up: same sign, no collapse in drawdown or trade count |
| 6 Holdout | One run on Jan-Sep 2026, recorded whatever the result | Recorded |
| 7 Final Strategy Card | Preserved: rules in plain words, code, config, data versions, all round lines, scorecard, lessons, known weaknesses | Card stored in repo `strategies/final/` |
| 8 PAPER / shadow | Runs 24/7 on paper with decision log; compared with backtest | 30 days within tolerance |
| 9 LIVE (owner approval) | Small capital, hard limits, kill switch | Ethan's written approval |
| Retired | Strategy that failed at any stage | Evidence and lessons kept; lessons feed the next card |

## When a strategy is "exhausted" (stop rounds, move to stage 4)
- 10 meaningful rounds reached, or
- 3 rounds in a row with no gain in risk-adjusted net (net return per unit of max drawdown) above 5%, or
- every remaining idea in R2 has been tested or ruled out with a stated reason.

## What carries forward
- Lesson ledger (lessons.csv): every lesson gets an ID, scope (coin, timeframe, regime) and the cards that later reused it.
- Ingredient library: filters, exits and context features that improved any strategy are tried early on the next card.
- Scorecard (scorecard.csv): one row per round across all strategies, so progress over time is visible.

## Owner direction 2026-12-16 21:23 (added)
- **Ingredient Lab (core philosophy):** the 9 sources are ingredients, not finished dishes. Every agent builds
  expertise on each ingredient (what it measures, when it helps, when it hurts), tries it in combinations and
  scenarios, and logs every result in lessons.csv / ingredients library. The end product is Alpha's OWN proven strategy.
  Guard against lucky flukes: every combo tried is logged (counted against multiple-testing), judged on untouched data.
- **Every backtest covers several coins AND timeframes** (min BTC/ETH/SOL; 1d + 4h, 1h where relevant; more coins
  once the top-20 pairs are extracted). Report per coin, per timeframe, with W/L counts and hold times.
- **Holdout ≠ shadow.** Holdout = one-time backtest on sealed 2026 history. PAPER/shadow = live forward run on
  real-time prices with fake money (Freqtrade dry-run on an always-on server, Render), 30 days minimum.
- **Shorts:** master LONG for a few weeks first. After several consistent strong long strategies, start SHORT futures
  with small capital for learning (guardrails approved 2026-12-16: isolated, ≤2x, liq buffer, no-withdraw key, kill switches).
- Report format to owner: casual, plain words, visuals, end with NEXT / HELP / HOLD.

## Owner definition of "smarter" (2026-12-17) — the baking principle
Ethan: get better round after round on one cookie, then carry those learnings into the next cookie (head start), become a cookie expert,
then carry it into bread, and so on. In practice:
- **Recipe book** = lessons.csv + research/ingredients.csv. Every ingredient records WHERE it was proven (card, coin, timeframe, entry type).
- **Head-start step (new, right after R2 on every card):** check the card against the recipe book: (1) profit caps / ROI tables (L-019),
  (2) realistic cost and stop accounting (L-006), (3) regime gate (L-021), (4) proven stops only if the entry type matches (L-020).
  Test each as its own one-change round; log every transfer result (helped / hurt / where) in ingredients.csv.
- **Learning scoreboard:** rounds needed per card to beat its R1 by a clear margin; share of transferred ingredients that helped; fair-test pass rate.
  First data point: Supertrend reached +195 pp over R1 in its first test round (R3) thanks to R2 + L-017; Turtle needed 4 rounds (R5).

## Every round: WHY + PREDICT before running (owner rule 2026-12-18)
Before a round runs, the card must state, in writing:
1. WHY this change: which lesson(s) / ingredient(s) it uses and what problem it targets.
2. PREDICTION: "I think it will do X" — expected net %, ret/DD vs EW-G50, and where it should win or lose (coin / market type).
After the round: score the prediction (right / partly / wrong) and write what that teaches. Prediction accuracy is tracked in scorecard.csv
as the measure of whether the team's judgment is improving. If an approach fails, the next idea must say how it uses that failure.
Keep going until results are good or the options are honestly exhausted — and say which.

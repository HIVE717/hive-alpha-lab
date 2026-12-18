# Owner reference (2026-12-18): "Signal Coach" channel, 8 transcripts (+ Wilder from earlier) — intake
Common pattern in all 9: daily candles; DON'T buy the obvious signal, WAIT for confirmation; exits let winners run; 2% risk sizing;
shorts only while BTC is below its 200-day MA (= our gate). Evidence quality: hand-picked examples; their "24 coins since 2017" stats only
show the naive version losing — no full backtest of their own rule is shown. Free indicator at the end = sign-up funnel (we code our own).

| # | Name (source author) | Entry (long) | Stop | Exit | Knobs (defaults) | Decision |
|---|---|---|---|---|---|---|
| 1 | WILDER-FS (Wilder RSI failure swing) | already queued (wilder_failure_swing_intake.md) | | | 4 | TEST (batch A) |
| 2 | APPEL-MACD | MACD(12,26,9) golden cross BELOW zero | 20-bar low | 2nd dead cross above zero (skip 1st); exit if MACD back below 0 | 3 + rule | TEST (batch A) |
| 3 | LANE-DIV (stochastic 9,3,3) | %D bottom <=20, then lower price low with higher %D (+10 bounce), buy on %K>%D | 2nd price low, trailed up at each new %D bottom | trailing stop | 4 | TEST (batch A) |
| 4 | GANN-SWING | close above last 3-bar swing high | last swing low, trailed up at each new 2-bar low | trailing stop | 2 | TEST (batch B) + exit ingredient |
| 5 | GRANVILLE-OBV | OBV breaks prior 5-bar pivot high first, then price closes above prior swing high | nearest price swing low | OBV closes below prior OBV swing low | 1 | TEST (batch B) |
| 6 | HOMMA-3DAY | hammer (wick>=2x body) or long bull (body>=1.5x avg) within 3 days of a 20-bar low; buy if close > its high within 3 days; cancel if close < its low | lowest low of wait | close < 10-bar low | 5 | TEST (batch B) |
| 7 | VSA-WILLIAMS | strong bar: vol>=2x 20-avg, range>=1.5x avg, close in top third; buy close above its high within 5 bars | strong-bar low | buying climax (new high, vol>=2x, close lower half) or close < 20-bar low | 5 | TEST (batch C) |
| 8 | ALLIGATOR-FRACTAL (Bill Williams) | price breaks an up-fractal above the red line | nearest down-fractal | lips close below teeth | 6 | PARK (many smoothed lines; close cousin of MA-cross baseline) |
| 9 | CARTER-SQUEEZE | first bar BB(20,2) leaves KC(20,1.5); momentum>0 | 10-bar low | close < 20 SMA | 4 | ARCHIVE: card #4 BB squeeze retired (76% overlap with R13); Move Hunter: squeeze anti-predictive |

## Predictions (written before any test)
- Batch A (bottom-confirmation family: WILDER-FS, APPEL-MACD, LANE-DIV): alone, each below B&H in bull years; real value = early re-entry after bears
  (bear-gate blind spot L-087/088). Expect APPEL-MACD the best of the three (fewest knobs, slow exit). As a G100 add-on: beats plain G100 on ret/DD on >=2 of 3 coins.
- Batch B (GANN-SWING, GRANVILLE-OBV, HOMMA-3DAY): GANN-SWING ~ Turtle-like (expect high overlap with R13 trades, ~50%+); its swing-low trailing exit
  is the useful part — test it as an exit on the G100 core. OBV: small edge at best; Homma: too few signals on 3 coins, judge mainly on breadth coins.
- Batch C (VSA): Kraken single-exchange volume is noisy; expect fail.
- Multiple-testing warning (L-096/098): 8 rules tested -> one may look good by luck. Required: random-twin test, breadth 10 coins, 2025 validation.

## Candle-anatomy ingredient library (owner request: agents learn candle shapes/patterns)
Build tools/candles.py once, used by every card: body, upper/lower wick ratios, close location in range (top/bottom third),
range vs 20-bar average, volume vs 20-bar average, hammer / long-body / climax flags, swing pivots (Gann 3-bar, fractal 5-bar), OBV pivots.
Also log, per pattern, its base rate on all coins (next 5/20-day return vs random) -> a "pattern stats" table the team reuses.

## "Look further" (owner request)
Research the ORIGINAL sources' exact rules (public summaries of: Wilder 1978 New Concepts; Appel MACD books; Lane 1984 stochastics article;
Granville OBV 1963; Gann 45 Years in Wall Street; Bill Williams Trading Chaos; Tom Williams Undeclared Secrets/VSA; Carter Mastering the Trade).
Where the channel's settings differ from the originals, test the ORIGINAL as written. No sign-ups / indicator downloads (account creation = owner decision).

## Retrofit plan: new ingredients on past strategies (owner request 2026-12-18)
Rule: frozen/closed cards are NOT re-tuned (L-048). Each retrofit = a NEW pre-registered card (WHY + PREDICTION), judged on yearly folds,
breadth coins and random twins, then 2025 once. Count every retrofit as a tested variant (multiple-testing log).
0. DIAGNOSTIC first (no tuning): "trade autopsy" — tag every past R13, Supertrend and LONG-1 trade with candle-anatomy features at entry
   (close location, volume ratio, OBV-first?, confirmation within N days?). Question: would a confirmation rule have skipped the losers and kept the winners?
   Only patterns that separate winners/losers on BTC/ETH/SOL AND breadth coins become retrofit cards.
1. G100 + early re-entry on a confirmed bottom (Appel / Lane / Wilder) — targets bear-gate blind spot. Predict: helps on >=2/3 coins.
2. R13 + Gann swing-low trailing exit — Exit Lab tried take-profits/ATR trails, not structure trails. Predict: small gain on ETH/SOL bull capture, worse in chop.
3. Supertrend R6 + Homma-style confirmation (close above signal-candle high within 3 days) — Supertrend's problem was whipsaw. Predict: fewer trades, better ret/DD, still < G50.
4. R13 entries + OBV-first filter — a 7th chop filter with a new mechanism (Chop Lab 0/6). Low prior. Predict: fail.
Not retrofitted: shorts (parked, L-094), RSI mean reversion (replaced by batch A), VolSys, BB squeeze, rotation.

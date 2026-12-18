# Owner YouTube links (2026-12-18, read via built-in browser; matched owner's pasted transcripts) — intake
Links: PYdMBZD2wj0 (PineWASM optimizer, 113 segs), H82q1Dk1IjI (BNF 25-day deviation, 186 segs), S-ygNZTL0Zw (Robert VWAP scalping, KR, 87 segs).

## 1. BNF 25-day MA deviation bounce -> TEST (card BNF-DEV, batch D)
Rules (as described; video says sourced from BNF's own forum post/interviews — provenance not verified):
candidate = close >=20% below SMA25 (deeper in bear / for volatile coins: 30-35%); entry = capitulation sign that day: volume spike (>=2x 20-avg)
AND long lower wick -> buy at the close; stop = just below that candle's low; exit = deviation back near 0 (price near SMA25); hold ~1-7 days.
Bonus idea (sector laggard catch-up) -> PARK (rotation card failed; small universe).
WHY it may matter: it's mean reversion on DEEP dislocations only, with a ~10-15% target, so 1.6% round-trip fees hurt far less than in our failed RSI2/RSI-MR (small dips, 1h/4h).
Uncorrelated with our trend book (it buys crashes; trend rules are flat then) -> possible portfolio diversifier.
Fits our ingredients: regime map sets the threshold (bull/chop 20%, bear 30-35% — pre-registered, not tuned); candles.py has wick + volume flags.
Knobs: 5 (SMA25, 20/35 thresholds, 2x volume, wick rule) — all fixed from the source.
PREDICTION: few signals on BTC/ETH/SOL (~1-3/coin/yr), win rate 50-60%, avg win > avg loss; profits concentrated in crash bounces
(e.g. Mar-2020, May-2021, Jun-2022, Nov-2022); worst in 2018/2022 repeated legs down. Judge mostly on 10 breadth coins (more samples) + random twins.
As a sleeve beside G50: improves combined ret/DD a little (diversification), not alone a WIN.

## 2. "Robert" VWAP scalping, 1-minute Nasdaq futures -> ARCHIVE
1-minute scalps with ~1:1.1 reward:risk can't survive 0.40-0.80%/side (L-001). Claims (75-90% win rate on a 1-year backtest, own indicator,
sign-up funnel) are unverifiable and the setting is futures intraday, not our spot daily setup. Kept: nothing new (VWAP as support is a
known intraday idea; "stop after one win per day" is a discretionary-trader habit, irrelevant to rule-based daily systems).

## 3. PineWASM + AI Edge Optimizer (tool, not a strategy) -> REJECT tool, ADOPT one idea
Tool: fast Pine Script backtests in the browser + ML search over thousands of settings. We don't use Pine; our Python engines are fast enough
for daily data; and mass parameter search is exactly the overfitting our rules forbid (its own demo "doubled P&L by changing settings" is
in-sample only, no out-of-sample check). Note: buy & hold beat the demo strategy.
ADOPT (into standard report): PLATEAU CHECK — show a small heat map of the result at neighbouring settings (+/-20-30% per knob).
A real edge sits on a broad plateau; a spike next to a cliff is luck (our 1.5x ATR lesson). Report it, never use it to pick settings.
PARK: if a library strategy exists only in Pine Script, PineWASM (open source) could run it as a cross-check engine.

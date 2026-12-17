# Baseline grid — development window 2021-01-01 to 2024-12-31

Kraken BTC/USD, ETH/USD, SOL/USD (SOL from 2021-06-17). Spot, long only, max 3 open trades, $3,000 start,
limit orders filled at next candle open (optimistic about maker fills). Freqtrade 2026.11.

| Strategy | Timeframe | Fee per side | Trades | Total return | Max drawdown | Win rate |
|---|---|---|---|---|---|---|
| EMA trend (20/50, above EMA200) | 1h | 0.40% | 536 | +250.2% | 36.5% | 30.4% |
| EMA trend | 1h | 0.80% | 536 | -13.8% | 67.4% | 27.1% |
| EMA trend | 4h | 0.40% | 130 | +36.8% | 48.1% | 27.7% |
| EMA trend | 4h | 0.80% | 130 | -2.0% | 54.7% | 27.7% |
| Donchian breakout (20/10, above EMA200) | 1h | 0.40% | 1,149 | -79.1% | 87.8% | 30.2% |
| Donchian breakout | 1h | 0.80% | 1,149 | -99.0% | 99.2% | 24.2% |
| Donchian breakout | 4h | 0.40% | 276 | +122.4% | 37.8% | 35.5% |
| Donchian breakout | 4h | 0.80% | 276 | +8.4% | 54.3% | 33.0% |
| RSI(2) dip in uptrend | 1h | 0.40% | 2,170 | -99.5% | 99.5% | 25.1% |
| RSI(2) dip | 1h | 0.80% | 1,366 | -99.9% | 99.9% | 10.8% |
| RSI(2) dip | 4h | 0.40% | 553 | -80.3% | 81.3% | 43.9% |
| RSI(2) dip | 4h | 0.80% | 553 | -95.5% | 95.6% | 25.3% |

Benchmark, equal-weight buy and hold from 2021-06-17: +190%, max drawdown 88% (BTC +145%/-77%, ETH +41%/-79%, SOL +383%/-96%).

Reproducibility: EMA trend 4h at 0.40% run twice, identical (130 trades, +36.8%).

## Lessons (L-001 to L-004)
- L-001 Fees decide the outcome. Same EMA 1h rules: +250% at 0.40% per side, -14% at 0.80%. Execution cost is the first thing to improve: maker fills, fewer trades, Kraken volume tiers.
- L-002 Trend following survives costs on 4h (EMA, Donchian); short-term mean reversion (RSI2) loses badly on crypto at these costs on both 1h and 4h.
- L-003 No baseline beat buy-and-hold on return in a rising 2021-2024 market, but the two trend strategies cut maximum drawdown from 88% to 37-48%. Judge candidates on risk-adjusted return, not raw return.
- L-004 Backtests here fill limit orders at the next open, which assumes maker fills always happen. Before trusting the 0.40% cases, model missed fills (next: fill-probability study).

## Candidates for the next stage (validation 2025 NOT yet touched)
- EMA trend 1h and Donchian 4h, after a realistic maker-fill model.

## Maker-fill re-test (same window, fee 0.40%, minute-by-minute fills with --timeframe-detail 1m)
Limit order posted 0.05% better than the reference price; cancelled if unfilled within one candle.

| Strategy | Always-filled result | Realistic maker fills | Missed entries | Max drawdown |
|---|---|---|---|---|
| EMA trend 1h | +250.2%, 536 trades | +197.4%, 447 trades | 84 (16%) | 36.1% |
| Donchian breakout 4h | +122.4%, 276 trades | +81.5%, 273 trades | 35 (11%) | 42.2% |

- L-005 Realistic maker fills cost about a fifth to a third of the always-filled return, because the trades that
  never fill are often the ones that run away fastest. Both candidates stay clearly positive at 0.40%.
- Caveat: stop-loss exits are charged the maker fee here; real stops are market orders at 0.80%. Next test
  must price stops at taker cost.

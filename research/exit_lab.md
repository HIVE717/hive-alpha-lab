# Exit Lab — take-profit / stop-loss study (owner request 2026-12-17). Pre-registered BEFORE results.
Base: frozen Turtle R13 (entries unchanged). Development only: BTC/ETH/SOL 2021-2024 + BTC 2014-2020. 2025/2026 not used.
Each variant changes ONE exit idea vs R13. Fees: take-profit fills as limit orders at the target (0.40%); stops 0.80% with 1-minute worst fill.
Same-candle rule (conservative): if the stop and the target are both touched in one daily candle, assume the stop hit first.
| ID | Idea | Exact rule |
|---|---|---|
| X1a/b/c | Fixed take-profit (sell all) | sell 100% at +10% / +20% / +30% from entry |
| X2 | Partial take-profit | sell 50% at +15%, move the rest's stop to breakeven, rest rides normal exits |
| X3a/b | Tighter stop | 1.0 x ATR / 1.5 x ATR (R13 uses 2.0) |
| X4 | Breakeven stop | once a close is ≥ +1 x ATR above entry, stop moves up to entry |
| X5 | Trailing stop | stop trails 3 x ATR below the highest close since entry (on top of R13's exits) |
Judged by: net after fees, fees paid, number of stop-outs, mark-to-market max drawdown, bull/sideways/bear days, and on ALL 4 markets.
A variant earns a follow-up only if it beats R13 on return per unit of (mark-to-market) drawdown in ≥3 of 4 markets. 9 variants = luck risk; no fine-tuning after.

# Strategy Card · G50 (v1, 2026-12-17) — 200-day trend filter + Turtle R13 · PAPER candidate, NOT proven
Status: development-only evidence · independent review APPROVE WITH CONDITIONS (PAPER only) · PAPER started 2026-12-17 beside G100 · LIVE: not eligible.
## Read this first
- Most of the return is the 200-day filter (G100); R13's job here is lowering drawdown. "Passes 4 of 4" was circular and is withdrawn.
- It does NOT avoid the first leg of a crash: BTC 2018 peak→bear label -50% (B&H -66%); BTC 2019-20 -48% (B&H -39%, worse). Bear years still lose (2018 -31%).
- Drawdown (daily, mark-to-market) 37-66%. Whipsaws on short bear flags miss rebounds (+30-34%).
## Rules
Two sleeves, 50/50, rebalanced at each calendar quarter start (0.40% on turnover). Gated core: hold the coin when the previous day's regime is not bear
(close vs SMA200 and its 20-day slope), else cash; switch at the next open, 0.40%. Satellite: frozen Turtle R13 (strategies/final/TURTLE-R13.md).
## Evidence (development; net / MTM DD)
| | B&H | R13 only | C50 plain 50/50 | G50 | G100 |
|---|---|---|---|---|---|
| BTC 21-24 | +222% / 76.7 | +294% / 31.8 | +315% / 53.8 | +391% / 36.7 | +451% / 53.7 |
| ETH 21-24 | +352% / 79.3 | +509% / 32.1 | +552% / 50.0 | +535% / 40.9 | +481% / 57.3 |
| SOL 21-24 | +163% / 96.3 | +159% / 52.6 | +375% / 75.5 | +409% / 65.7 | +626% / 79.0 |
| BTC 14-20 | +3,829% / 83.6 | +2,426% / 51.2 | +4,346% / 62.3 | +4,460% / 52.3 | +5,259% / 67.7 |
## PAPER (mechanics only) — tools/shadow_gated.py, daily 16:47 PT with R13 and the research short
Pass criteria: runs daily; switches match a replay of the same days; logged open-vs-prior-close slippage ≈ 0 (Kraken 24/7); G50 = mix of the two PAPER sleeves.
## Promotion
No LIVE without a fresh unseen window that includes a non-bear stretch, ≥20 forward R13 trades or equivalent evidence, a second review, and Ethan's written approval.

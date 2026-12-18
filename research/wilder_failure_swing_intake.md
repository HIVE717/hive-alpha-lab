# Owner reference (2026-12-18): Korean video on Wilder's RSI "failure swing" — intake

## Rules as described (daily, RSI 14, Wilder defaults; no tuning)
LONG: 1) RSI closes below 30 -> record FIRST BOTTOM (lowest RSI while below 30). Do NOT buy here.
2) RSI rises back above 30 -> record PEAK (highest RSI). 3) Pullback of >=5 RSI points from the peak; the SECOND BOTTOM must stay above the first.
4) BUY at the close of the day RSI closes above the PEAK. Stop = lowest PRICE from first bottom to entry.
EXIT: mirror pattern at the top: RSI tops above 70, pulls back, makes a lower top, then closes below the pullback low -> sell. (No exit just for RSI>70.)
SHORT: mirror of everything, only while BTC daily is below its 200-day SMA (same as our R12 rule). Sizing in video: 2% account risk per trade.
Video claims are anecdotes (DOT Aug-2024, BTC Nov-2022, DOGE, XRP) — cherry-picked; it admits small stop-outs outnumber big wins and stops can be >20% away.

## Disposition: ADOPT AS TEST CANDIDATE (card WILDER-FS), queued after the G100 exit card and gold R1
WHY it is different from our retired RSI cards: it waits for a confirmed bottom instead of buying the dip, and the exit lets winners run (no 70 cap).
WHY it may matter to us: our bear gate misses the first rally out of a bear (L-087/L-088); this is an early-re-entry signal for exactly that spot.
Knobs: 4 (RSI 14, 30/70 levels, 5-point pullback) all fixed at Wilder/video defaults -> low overfit risk.
PREDICTION (written before any test): long-only on BTC/ETH/SOL daily dev data: few trades (~2-4/coin/yr), win rate 35-45%, net positive but below B&H
in bull years; worst losses in 2018 and 2022 (failure swings repeat inside bears). Most useful as an ingredient: "G100 + early re-entry on a failure swing"
should beat plain G100 on ret/DD by catching first rallies. Shorts: research only, expect weak (all gate-based shorts so far failed).
Tests: full standard report (folds, breadth 10 coins, ex-best-trade/year, random twins, MAE). Also run on PAXG inside the gold card.
We code it ourselves from the rules; we do not use the video's indicator.

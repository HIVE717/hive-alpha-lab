# Review — SHORT-B "bear-regime short" (independent reviewer, 2026-12-18)
Scope: research/short_b_bear_short.md, cards/SHORT-B-rounds.md, tools/short_b.py, cards/shortb_*.csv.
Harness: scratch_shortb/rev.py (+ run1-3.py), written from scratch; it does not import short_b, turtle_sim or regime. It computes its own
regime labels, 50-day low, SMA50, sizing, fees, carry, guardrail stop, 1-minute worst fill and MTM equity. Every file is cut at ts < 1735689600 (2025-01-01).

## Verdict: AGREE WITH CORRECTIONS — FAIL stands
Every pass-rule number reproduces exactly: the 6 cells, the 3 continuous runs, ex-best, breadth 1/10 (median -30.0%) and the 0.40% variant.
(b) SOL -33.0% and (d) 1/10 fail by wide margins, so the FAIL does not depend on any borderline call. The errors below are in the card's
explanation text and lessons, not in the verdict.

## Findings (most severe first)
1. **The 2x "whole margin lost" event (L-095, bold line in R1) comes from ONE 1-minute Kraken spot wick.** SOL 2022-11-10, 16:07 UTC: the
   minute opened 17.79, went as high as 21.99 and closed 17.84. It is the only minute that day at or above the +45% level (20.27). The next-highest
   minute high was 19.49 (+39%), and the highest minute close was 19.11. Take out that one print and the 2x SOL 2022 cell is **+81.1% (MTM DD 74.9%)**,
   not -98.5%. The model applied the pre-registered rule correctly. But "a ≤2x short ... can still be wiped out in one day" and "alt shorts at 2x are
   not safe even with a liquidation buffer" rest on a single spot print. A perp venue liquidates on a mark/index price, which may not have
   followed that wick. Suggested wording: "one +57% 1-minute spot wick would have triggered the guardrail. Even without it, the trade went +39% against us
   intraday (-78% of margin) and the 2x MTM DD was 75%. 2x on alts is fragile, and whether one exchange's wick causes a liquidation depends on the venue's mark price (unknown)."
   "Leverage limits must be set per coin by worst one-day move" is a reasonable idea. One event does not establish it, so call it a proposal.
2. **Breadth explanation is wrong.** The card says "the 2021 and 2023 bear-labelled rallies took it back". By year, the 10 coins were negative on 3/10 in 2021,
   9/10 in 2023 and 7/10 in 2024 (2024 had most of the large losses: ADA -43, LINK -46, XMR -40, ALGO -37, XRP -33). Correct to "2023 and 2024".
   (2022 positive on 7/10 is correct.)
3. **Fold list counts trade tails and double-counts one trade.** Of the "recovery years labelled bear" losses: BTC 2019 -5.3% is the tail of the
   2018-11-15 short (covered 2019-01-07), with no 2019 entry. ETH 2019 -6.7% and ETH 2020 -14.9% are ONE trade (2019-12-18 to 2020-01-07, -20.9%).
   ETH 2023 -7.4% is the tail of the 2022-11-10 short (no 2023 entry). Only SOL 2023 (4 entries: Mar, May, Jun, Sep, not just "early 2023") and the one ETH Dec-2019
   trade are true shorts opened in recovery stretches. About a fifth of the SOL 2023 loss is the tail of the 2022-11-10 short (SOL +34% in early Jan).
   Rewrite: "outside bear years it opened 2 losing campaigns (ETH Dec 2019 -21%; SOL 2023 four shorts, about -45%) and 1 winner (BTC Mar 2020 +9%);
   the other off-year losses are tails of bear-year trades covered in early January."
4. **First-leg lag partly comes from data warm-up.** SMA200+20 labels can only exist from 2014-05-15 (BTC) and 2022-01-22 (SOL). For the BTC 2013 and SOL 2021
   tops, the "lag" and missed share are partly caused by when the data starts, not by the gate. On the 4 clean tops (BTC 2017 and 2021, ETH 2018 and 2021),
   the label came 3.7-6 months after the top and the missed share was 41-62%. Shares and dates reproduce exactly. Add a warm-up footnote to the table and to L-094.
5. **Count and range errors.** "Only 15 trades across the 6 cells" should be **16** (3+2+2+3+3+3). "Carry paid $22-$56 per $1,000 per cell" should be **$22-$61** (BTC 2014-15 $60.8).
6. **MTM DD is measured on closes only.** The 1x SOL 2022 third short saw a +57% intraday wick (the same minute), while the reported MTM DD is 45.6%. The worst
   intraday adverse move on any 1x trade was 57.3% (SOL) and 42% (XLM breadth). All stayed below the +90% level. Say "close-to-close MTM DD".
7. **R12 comparison (rule c):** costs match (0.80% both sides, 0.03%/day carry), so comparing net is fair enough. The engines differ slightly (R12 sizes qty = stake*(1-fee),
   SHORT-B uses full notional) and R12's DD is closed-trade, so the DD columns in R1 are not comparable (the card does label this). Rule (c) passes narrowly
   (BTC 2014-15 +5.6 pp, ETH 2018 +7.6 pp); that does not change the outcome. The sum-of-cells line (+183 vs +180 vs -423 pp) is arithmetic only, not compounded.

## Checked and found correct
- No lookahead: label and 50-day low (shift 1) use data up to close t; fills at open t+1; cover on close > SMA50, filled next open. Short P&L = q*(entry - exit).
- Fee 0.80% on notional at entry and exit; carry 0.03%/day on entry notional (on a stop, charged to the end of the stop day, which slightly overstates it).
- The guardrail stop is checked on the entry day (and every day). The fill is max(open, level), then the first crossing 1-minute high, matching the pre-registration.
- No 2025+ data: devdata.guard truncates bars and minutes and asserts; my harness truncates independently and matches to 0.1 pp.
- Rules (a)-(e) applied as written: a 5/6 pass, b 2/3 FAIL, c 4/6 pass, d 1/10 FAIL, e 3/6 FAIL (SOL 2022 ex-best is only +0.7%).
  At 0.40% the outcome is unchanged (+1.7..+3.0 pp per cell).
- The post-run 2x fix (loss capped at -100% of stake) cannot have affected any pass rule. No 1x trade in cells, continuous runs or breadth reached its +90% level
  (max 57.3%), and my capped and uncapped 1x runs are identical. The SOL "2021-24" window starting 2021-06-17 is simply where Kraken SOL data starts.
- Continuous-run trade counts, DDs, ETH ex-best -5.7%, "outside 2014-15/2018/2022 earned only in BTC 2020 +8.8%", B&H and R12 cell figures all reproduce.

## Not checked
- regime_score bull/chop/bear day split (in the CSVs, not used in the card's claims). R12 numbers were read from the CSV and not re-run in my own engine.
- Whether Kraken's 16:07 print also appeared on other venues or in perp mark prices (no such data in the project).

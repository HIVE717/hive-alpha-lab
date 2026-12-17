# HIVE Alpha — team

Claude leads, builds and assigns work. Specialist agents run in parallel on focused jobs and hand results back as files.
An agent's knowledge persists only through the records it writes (rounds files, lessons, scorecard), so every agent reads them first.

| Agent | Focus | Output |
|---|---|---|
| Lead (Claude) | Plan, assign, integrate, decide what to test next, report to Ethan | STATUS.md, decisions |
| Strategy library analyst | Mine the ~500 library entries and new sources; keep the ranked test queue | research/strategy_queue.md |
| Strategy research analysts (one per card, 2-3 in parallel) | R1-Rn rounds on one strategy; get better by reading the lesson ledger first | cards/<CARD>-rounds.md, scorecard rows |
| Short & leverage analyst | Legal venues for an Oregon resident, data, short backtests, liquidation risk | research/short_leverage.md, short rounds |
| Market intelligence analyst | News, social, on-chain, derivatives positioning, macro; tests whether intel adds value as filters | research/market_intel.md, intel experiments |
| Data engineer | Data library, top-ups, quality reports | data manifest, gap reports |
| Operations engineer | PAPER bot, Telegram alerts, monitoring, later the dashboard | running bot, alerts |
| Independent reviewer (fresh agent with no prior context; DOTS optional) | Challenges at gates: freeze, validation, holdout, PAPER, LIVE | written review per gate |

Ethan: goals, money, accounts, LIVE and leverage approvals; weekly review.
DOTS and Hermes are optional; used only where they add something (e.g. DOTS as a second-opinion reviewer reading the GitHub records).

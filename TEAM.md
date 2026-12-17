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
| Move Hunter (missed-move analyst; owner request 2026-12-16) | Starts from the market, not a strategy: finds every big pump and dump (BTC/ETH/SOL first), studies what was visible BEFORE each move (price structure, volatility squeeze, volume, regime, funding/F&G, macro calendar, news), tests whether those precursors also fired WITHOUT a move (base rate), and turns real precursors into LONG and SHORT strategy cards that go through the normal lifecycle | research/move_hunter.md, moves_catalog.csv, new cards in strategy_queue.md |
| Independent reviewer (fresh agent with no prior context; DOTS optional) | Challenges at gates: freeze, validation, holdout, PAPER, LIVE | written review per gate |

Ethan: goals, money, accounts, LIVE and leverage approvals; weekly review.
DOTS and Hermes are optional; used only where they add something (e.g. DOTS as a second-opinion reviewer reading the GitHub records).

## Owner feedback to the team (Ethan, 2026-12-17) — every agent reads this
"I really like how you and your agent is owning the strategy, coming up with different proposals and scenarios ... and wanting to add and modify
to improve and test and validate. ... I could already see that our analytic skills and our knowledge and experience base is getting better."
What earned it (keep doing): own the strategy end to end; propose the next test unprompted; write rules down BEFORE results; report failures as
plainly as wins; let the independent reviewer correct us; turn every result into a lesson and every lesson into a rule; carry ingredients forward.

# DOTS / Hermes — 3-day trial scorecard (owner request 2026-12-17: measure efficiency and response time; they can go silent for hours)
Trial window: handoff 2026-12-17 ~12:40 PT (owner's Telegram/chat handoff, mailbox time 20:40 UTC) → decision 2026-12-20.
All times Pacific. Source of truth: alpha/research/agent_trial_log.csv (one row per event). Updated by the lead at every check.

## Metrics (per agent)
| Metric | How measured | Good |
|---|---|---|
| First response | handoff → first message in any channel | < 2 h |
| Test completion | handoff → T1-T3 all delivered | < 1 day |
| Accuracy | numbers reproduced exactly by the lead / numbers reported | 100% |
| Real findings | review points that hold up when the lead checks them | ≥ 1 per review |
| Follow-up response | lead's message → their reply (working hours 8 am-10 pm PT) | < 2 h median |
| Longest silence | longest gap with an open request to them | < 4 h in working hours |
| Rework / errors | wrong numbers, broken rules (firewall, pre-registration) | 0 |

## Status (14:15 PT, day 1)
| | DOTS | Hermes |
|---|---|---|
| First response | 13:17 (~37 min after handoff) | 13:33 (~53 min) — connection problem only |
| T1 / T2 / T3 | all delivered 13:17; T1 12/12 exact; T2 32/32 exact; T3 3 valid + 1 real error caught | not started (says it can't read the brief: Jetpost not registering) |
| Accuracy | 44/44 numbers exact | — |
| Follow-up response | 13:20 (~1 min after lead's 13:20 reply) | — |
| Longest silence with open request | none so far | 13:33 → now (test request open since 12:40) |
| Rework / rule breaks | 0 | 0 |
Note: the full brief and test targets are inside the kit (ONBOARDING-DOTS-HERMES.md); Hermes does not need Jetpost to start.

## Update 15:15 PT, day 1 — Hermes
- Comprehension: good (accurate summary of method and of R13's limits). Execution: none — waiting for an approval the owner's handoff already gave.
- Pattern to watch: re-imposing per-run approvals ("existing approvals unchanged"), the same bottleneck seen in Issue #11.
- Time from handoff (12:40) to first test result: still open at 15:15 (2 h 35 min).

## Result 17:05 PT, day 1 — BOTH PASSED (verified by lead)
| | DOTS | Hermes |
|---|---|---|
| Handoff → T1-T3 delivered | 37 min | ~4 h 25 min (incl. ~2 h connection issue + waiting for an approval already given; ~1 h 45 min after explicit go) |
| Accuracy | 44/44 exact | all checked numbers exact |
| Review quality | 3 valid + 1 real error caught in lead's card | 3 valid (incl. kit gap: no Supertrend simulator) + sharper next-test idea (trace which stops changed re-entry) |
| Operating style | does the work, then reports | asked for approval before safe work (needed an explicit go) |
Owner decision 17:05: DOTS = advisory cross-model reviewer (active now). Hermes = idea scout (active now), channel = GitHub issue in HIVE-alpha-claude-benchmark.
Trial continues to day 4 on response time and silence; scorecard keeps running.

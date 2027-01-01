# NeverTwice — judge summary, 60 seconds

Presenter: **Leodes Wesley**
Theme: ContextCon Challenge 7, Show Your Work / Best Auditability.

**Problem.** Agents repeat the same failure, burn the same wrong
fixes, and leave no record a stranger can check.

**Road.** Agent A diagnoses 48 real failing functions, seals
cause + fix + evidence + rollback, and writes 48 records to live
Meko shared memory (`memory_add`). Agents B and C search Meko
first (`memory_search`), verify the seal on read, run the fix on
related inputs, and reuse only a verified match. Novel failures
with no exact-signature match bypass reuse and get full diagnosis.

**Counted through live Meko twice, identical counts.**
Tools 49. First solved 48 of 48, wrong tried 46, writes 48 per
run, searches 96 per run, hits 96 of 96, seal verified every read.

| Road | Solved | Reused | Steps | Token proxy | Wrong |
|---|---:|---:|---:|---:|---:|
| No-memory baseline | 48 of 48 | 0 | 142 | 1820 | 46 of 94 candidate executions (48.9%) |
| Shared live Meko | 48 of 48 | 48 of 48 | 96 | 364 | 0 of 48 repeats (0.0%) |
| Third agent, shared | 48 of 48 | 48 of 48 | — | — | 0 |

Saved 1456 token-proxy units (80.0%) and 46 steps. Baseline
denominator is 94 because that road executes 46 wrong plus 48
passing candidates; shared denominator is 48 repeats with 0
candidate executions because verified reuse bypasses diagnosis.

**Proof roads.** Refusals 4 of 4 (tamper, replay, stale,
downgrade), records kept 48. Audit 192 of 192 (48 records x cause,
fix, evidence, rollback), under 2 minutes, clickable static
`audit_view.html`, external links 0. Reality verifier VERIFIED 48;
tampered REFUSED; sealed-but-wrong UNVERIFIED; claim beyond
evidence REFUSED. Tests 18 of 18, twice. Telemetry 55 events.

**Honest limits.** Token counts are a whitespace-token proxy,
counted the same on both roads, not a model bill and not live LLM
token usage; the saving counts only at solved 48 of 48, reused
48 of 48, wrong 0, audit 192 of 192. 48 deterministic failures,
candidate fixes supplied per failure. World-unique proved 0.
Winning not guaranteed.

**Recount it.** `python3 src/bigger_job.py` and
`python3 -m unittest discover -s tests -v` — no account, no payment.

Held for owner approval of exact material. Nothing posted or entered.

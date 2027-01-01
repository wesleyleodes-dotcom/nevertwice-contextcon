# NeverTwice — ContextCon entry draft, exact material. Submitted and published Jan 1, 2027.

Presenter: **Leodes Wesley**

Theme: Challenge 7, Show Your Work / Best Auditability.

Title: NeverTwice — never solve the same failure twice, prove why.

## The problem

Agents repeat failures. Each agent diagnoses alone, tries the same
wrong fixes again, and leaves no record a stranger can check. Shared
memory only helps if the memory itself can be trusted and audited.

## What NeverTwice does

Three agents share one sealed memory through Meko. Agent A meets 48
real failing functions, diagnoses each, runs its tests, and seals
cause + fix + evidence + rollback into Meko shared memory. Agents B
and C search Meko before acting and reuse only a fix whose seal
verifies and which passes related inputs. Tampered, replayed, stale,
and downgrading records are refused plainly and logged. A reality
verifier recomputes each verdict from evidence in hand, and a static
clickable audit view answers why the agent acted.

## Measured through live Meko, twice, identical counts

Meko tools available: 49. Failures 48. Agent A solved 48 of 48,
wrong fixes tried 46, live writes 48, records sealed 48.

No-memory baseline repeat: steps 142, token proxy 1820, wrong 46.
Shared live Meko repeat: reused 48 of 48, steps 96, token proxy 364,
wrong 0. Saved 1456 token-proxy units (80.0%) and 46 steps. Third
agent reused 48 of 48. Searches 96 per run, hits 96 of 96, seal
verified on every read before reuse.

Refusals 4 of 4. Audit questions 192 of 192 under 2 minutes. Reality
verifier VERIFIED 48, UNVERIFIED 0, REFUSED 0 on the job. Tests 18 of
18, run twice. Telemetry 55 events kept.

## Meko use

Write road: Meko `memory_add` stores each sealed record. Search road:
Meko `memory_search` finds the record by failure signature before the
repeat agent acts. Reuse happens only after seal verification and a
related-input test pass. The same interface runs locally with no
account for judges who want to recount every number first.

## Honest limits

Token counts are a whitespace-token proxy, counted the same way on
both roads. The proxy is not a model bill and not live LLM token
usage. The job is 48 deterministic failures, not an open-world agent
benchmark. World-unique proved 0. Winning not guaranteed.

## Fields still missing before submission

Public repository URL, hosted demo video URL under 5 minutes, demo
link, and presentation upload are listed on the exact approval sheet.
Nothing is posted or entered until the owner approves this exact
material.

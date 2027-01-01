# NeverTwice

**Never solve the same failure twice — and prove why.**

Presenter: **Leodes Wesley**

Theme: ContextCon Challenge 7, Show Your Work / Best Auditability.

Agents waste work when each one meets the same failure alone: the same
diagnosis, the same wrong fixes, and no record a stranger can check.
NeverTwice gives three agents one sealed shared memory. Agent A meets
48 real failing functions, diagnoses each one, runs its tests, and seals
cause + fix + evidence + rollback into shared memory. Agents B and C
search shared memory before acting and reuse only a fix whose seal
verifies and which passes related inputs. Tampered, replayed, stale,
and downgrading records are refused plainly, every refusal is logged,
and a clickable audit view answers why the agent acted.

## Live Meko result, counted twice

The 48-case job ran through live Meko shared memory twice on
2026-12-31, identical counts both runs. Meko tools available: 49.

| Road | Solved | Reused | Steps | Token proxy | Wrong fixes |
|---|---:|---:|---:|---:|---:|
| Agent A, first pass | 48 of 48 | — | — | — | 46 tried |
| No-memory baseline repeat | 48 of 48 | 0 | 142 | 1820 | 46 |
| Shared live Meko repeat | 48 of 48 | 48 of 48 | 96 | 364 | 0 |
| Third agent, shared | 48 of 48 | 48 of 48 | — | — | 0 |

Saved against the baseline: **1456 token-proxy units (80.0%)** and
**46 steps**. Live writes 48 per run; searches 96 per run, hits 96 of
96, each returned record seal-verified before reuse.

Token counts are a whitespace-token proxy, counted the same way on both
roads. The proxy is not a model bill and not live LLM token usage.

## What makes it different in the hand, not in a slogan

- **Search before acting.** Memory is checked first, not after a repeat
  failure has already burned the same wrong fixes.
- **Sealed cause, not just a fix.** Every record carries why it failed,
  the fix, the test evidence, and the rollback road.
- **Refusal is a feature.** Tamper, replay, stale, and downgrade records
  are refused 4 of 4 by four distinct roads; the 48 good records stay.
- **A reality verifier, not a rubber stamp.** Each record is recomputed:
  VERIFIED 48, UNVERIFIED 0, REFUSED 0 on the job; a tampered record is
  REFUSED, a sealed-but-wrong fix is UNVERIFIED, and a claim beyond the
  evidence in hand is REFUSED.
- **Audit a stranger can click.** `audit_view.html` is static, needs no
  account, and carries zero external links. Audit questions answered:
  192 of 192, under 2 minutes.
- **Telemetry kept.** 55 events: 48 records sealed, baseline, shared
  repeat, third agent, and 4 refusals.

## Run it, no account and no payment

```sh
python3 src/bigger_job.py
python3 src/audit_view.py
python3 -m unittest discover -s tests -v
```

Expected: 48 of 48 solved, reused 48 of 48, token proxy 1820 to 364,
wrong 46 to 0, refusals 4 of 4, audit 192 of 192, tests 18 of 18.

Standard 12-case road: `python3 src/never_twice.py` — token proxy
397 to 69, wrong 11 to 0, reused 12 of 12.
Harder 12-case road: `python3 src/harder_job.py` — token proxy
619 to 123, wrong 12 to 0, reused 12 of 12.

## Run it through live Meko

Set your own Meko key in the environment, never in a file:

```sh
MEKO_API_KEY=your_key_here python3 src/run_meko.py
```

The write road calls Meko `memory_add`; the search road calls Meko
`memory_search`. Without an accepted key the runner refuses plainly and
prints no counts. No key, secret, or private project material is in
this repository; `.env.example` values are empty.

## Honest limits

48 deterministic failures. Token proxy, not a model bill. World-unique
proved 0. Winning not guaranteed. See `docs/limitations.md`,
`docs/benchmark-methodology.md`, and `docs/auditability.md`.

Approved by Leodes Wesley on 2027-01-01 for contest placement.
Final 48-case demo video: 3 minutes 10 seconds, NeverTwice_Demo_Final_20270101.mp4, under the five-minute limit.

Evidence definitions: see `EVIDENCE_PACKET.md` (18 tests listed, 48 cases two live Meko rounds, token proxy, wrong counting, 192 audit criteria, live/scan/world-unique definitions, secrets out 0).

Wrong denominators, side by side: baseline 46 wrong of 94 candidate
executions (48.9%) across 48 repeats; shared 0 wrong of 48
verified-match repeats (0.0%), 0 candidate executions because
verified reuse bypasses diagnosis. Judge one-page summary:
`JUDGE_60_SECOND.md`.

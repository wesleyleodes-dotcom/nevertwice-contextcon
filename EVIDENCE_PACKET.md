# NeverTwice evidence packet — every count, defined

Presenter: Leodes Wesley

This packet answers, in one place, what each number means, how it was
counted, and what it does not claim. World-unique proved 0. Winning
not guaranteed. Published ContextCon submission Jan 1, 2027. This packet matches the published entry.

## The 18 tests, listed

Run: `python3 -m unittest discover -s tests -v` — 18 of 18, twice,
exit code 0.

Standard/harder road (`tests/test_never_twice.py`, 10 tests):
1. test_broken_really_fails — every broken version really fails first.
2. test_first — first agent solves and seals the standard 12.
3. test_baseline_vs_shared — no-memory baseline vs shared counts.
4. test_third_agent_shared — third agent reuses 12 of 12.
5. test_refusals — tamper/replay/stale/downgrade refused.
6. test_audit — audit questions answered from records.
7. test_meko_plain_blocked — no key, plain refusal, no fake success.
8. test_harder_job — harder 12: baseline 619, shared 123, wrong 12 to 0.
9. test_meko_write_read_roundtrip — adapter write/read shape round-trips.
10. test_meko_tampered_record_refused — tampered Meko record refused.

48-case road (`tests/test_strong.py`, 8 tests):
11. test_all_broken_really_fail — all 48 broken versions really fail.
12. test_first_solved_and_sealed — 48 of 48 solved, 48 sealed, 48 unique seals.
13. test_baseline_exact — baseline exactly 1820 / 142 steps / 46 wrong.
14. test_shared_exact_and_third — shared exactly 364 / 96 steps / 0 wrong,
    reused 48 of 48; third agent reused 48 of 48.
15. test_refusals_and_audit — refusals 4 of 4, records kept 48, audit 192 of 192.
16. test_reality_verifier — VERIFIED 48; tampered REFUSED; sealed-but-wrong
    UNVERIFIED; claim beyond evidence REFUSED.
17. test_telemetry_and_summary — telemetry 55 events, summary counts match.
18. test_audit_view_static — audit view static, external links 0.

## 48 cases, two live Meko rounds

48 deterministic failing functions: 12 standard + 12 harder + 24 more.
Live Meko, 2026-12-31, two full rounds, identical counts both rounds:
tools available 49; first solved 48 of 48, wrong fixes tried 46;
live writes 48 per round; searches 96 per round, hits 96 of 96
(second + third agent); every read seal-verified and filtered to the
round marker so older records could not inflate reuse.
Round times 125.74s and 133.43s, network included.
Local rebuild rerun 2027-01-01 matched every count exactly; it was
not a new live run, and the material says so.

## Token proxy method

Whitespace-separated units in broken code, test text, candidate
fixes, signature, and reused fix, counted identically on both roads.
Baseline 1820, shared 364, saved 1456 (80.0%). The proxy is not a
model bill and not live LLM token usage. It measures repeated
diagnosis text avoided, nothing more.
Quality floor (one line): the proxy saving counts only at solved 48 of 48, reused 48 of 48, wrong 0, and audit 192 of 192 — cheaper but wrong or unverified does not count.

## Wrong measurement, same conditions

A "wrong" is a candidate fix executed against the failure's tests
that does not pass. Same failures, same candidate sets, same diagnose
road, same counting on baseline and shared roads; the only difference
is shared memory search before acting. Baseline wrong 46, shared
wrong 0, first pass wrong 46. Denominator: baseline 46 wrong of 94 candidate executions (46 wrong + 48 passing) across 48 repeats; shared 0 wrong of 48 repeats, with 0 candidate executions because verified reuse bypassed diagnosis. Candidate fixes are supplied per
failure; the saving measured is avoiding repeated diagnosis through
verified shared memory, not inventing fixes from nothing.

## 192 audit criteria

192 = 48 records × 4 questions each: cause, fix, evidence (tests
passed, wrong tried), rollback road. All 192 answered from the sealed
records / clickable static audit view, measured under 2 minutes.
Refusals 4 of 4 (tamper, replay, stale, downgrade) logged, records
kept 48. Reality verifier: VERIFIED 48, UNVERIFIED 0, REFUSED 0 on
the job. Telemetry 55 events recountable in benchmarks/.
Negative audit (corrupted proof must fail closed): the 192 of 192 is positive records only; separate corrupted-proof probes must not pass — a tampered fix without a matching seal is REFUSED (`tamper_probe`, `test_meko_tampered_record_refused`, tamper road in refusals 4 of 4), and a sealed-but-wrong fix is UNVERIFIED, not VERIFIED (`test_reality_verifier`). A corrupted record that still passed would break the audit claim.

## Verified-match reuse; novel failures bypass reuse

Reuse happens only on a verified match: exact failure signature found in shared memory, seal recomputed and verified on read, then the reused fix is run on related inputs before a solved claim. A novel failure with no exact-signature match bypasses reuse entirely — no borrowed fix — and goes through full diagnosis (`reused: False`); a different signature is not treated as a match.

## "Live" definition

Live means the records were written to and read back from the hosted
Meko shared-memory service over the network during the run (writes 48,
searches 96, hits 96 of 96 per round), not a local store. Local runs
are labeled local. Live hearing, live phone, and live self-start are
separate claims and are not made here.

## Scan label: secrets/private-name text scan (this copy): 0 hits

Use that full label, not a bare "scan 0". It means a text search of this
copy found zero hits for key values, passwords, and private project
material (private names, seal internals, payment handles).
`.env.example` values are empty. Scan 0 covers this copy's files; it
is not a claim about any other system.

## World-unique 0 meaning

Direction is very unique, exquisite, beyond unique. Proof that no
one else in the world has done this is a separate claim; it has not
been proved, so the count stated everywhere is world-unique proved 0
and winning is not guaranteed.

## Secrets out

Secrets out 0: no private project code or seal material, no keys, no payment
handles in this contest copy. Presenter name Leodes Wesley appears
only where the owner directed it (presenter lines).

## Double back check, 2027-01-01

Wrong rates side by side, denominators explicit: baseline 46 wrong of
94 candidate executions (48.9%) across 48 repeats, versus shared
0 wrong of 48 verified-match repeats (0.0%), with 0 candidate
executions on the shared road. The baseline denominator is 94
because the no-memory road executes 46 wrong candidates plus 48
passing candidates, while the shared road executes no candidates
because verified reuse bypasses diagnosis. Do not state this as
"46 errors eliminated on the same 48 runs"; state the two
denominators as above.

Token wording safeguard: always "token proxy" for 1820 to 364,
saved 1456 (80.0%), never "API tokens billed" and never a model
bill. Quality floor stands: solved 48 of 48, reused 48 of 48,
wrong 0, audit 192 of 192.

Demo timing note: `DEMO_SCRIPT.md` spoken words alone run about
2.5 to 2.8 minutes at normal speaking pace; the script timestamps
to about 4:45 include the live run, screen changes, and pauses to
show counts. Total recorded target stays under the 5:00 limit.

Presentation note: `NeverTwice_Presentation.pdf` is 7 slides,
882,311 bytes, image-based; the same counts and limits are in text
in `README.md`, `RESULTS.md`, `ENTRY_DRAFT.md`, and this packet so
a judge can read and search every number without the images.

Double back check rerun 2027-01-01: tests 18 of 18 twice, exit
code 0 both; 48-case local job matched baseline 1820 / 142 steps /
46 wrong and shared 364 / 96 steps / 0 wrong, reused 48 of 48,
refusals 4 of 4, audit 192 of 192, verifier VERIFIED 48.
Secrets/private-name text scan (this copy): 0 hits. Audit view
external links 0, script tags 0. Published ContextCon submission Jan 1, 2027. This packet matches the published entry.

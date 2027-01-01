# NeverTwice results — exact material, held, not posted, not entered

Presenter: **Leodes Wesley**

## Live Meko 48-case job, run twice, identical counts

Counted 2026-12-31 through live Meko shared memory. Meko tools: 49.

- Failures: 48 = 12 standard + 12 harder + 24 more. Every broken
  version really fails its tests first.
- Agent A first pass: solved 48 of 48, wrong fixes tried 46, live
  Meko writes 48, records sealed 48, unique seals 48.
- No-memory baseline repeat: solved 48, steps 142, token proxy 1820,
  wrong fixes 46.
- Shared live Meko repeat: solved 48 of 48, reused 48 of 48, steps 96,
  token proxy 364, wrong fixes 0.
- Saved: 1456 token-proxy units (80.0%) and 46 steps.
- Third agent: solved 48, reused 48 of 48, wrong 0. Shared, not local.
- Searches 96 per run, hits 96 of 96. Reads were filtered to the run
  marker and every returned record's seal was verified before reuse.
- Run times, network included: 125.74 seconds and 133.43 seconds.
- Conversation IDs: `14d03359948343869ba652979e88415e` and
  `e4c9e6317e6141b184680ab0a0df75e1`.

Token counts are a whitespace-token proxy, counted the same way on both
roads. The proxy is not a model bill and not live LLM token usage.

## Local rebuild check, 2027-01-01

The strong copy was rebuilt from the durable workspace repo after the
temporary copy was lost in a restart, then rerun locally. Local counts
match the live counts exactly: baseline 1820 token proxy, 142 steps,
wrong 46; shared 364 token proxy, 96 steps, wrong 0, reused 48 of 48;
third agent reused 48 of 48.

- Tests: 18 of 18 passed, twice, exit code 0.
- Refusals: tamper, replay, stale, downgrade refused 4 of 4; records
  kept 48.
- Audit questions: 192 of 192, under 2 minutes.
- Reality verifier: VERIFIED 48, UNVERIFIED 0, REFUSED 0 on the job.
  Tampered record REFUSED; sealed-but-wrong fix UNVERIFIED; claim
  beyond evidence REFUSED.
- Telemetry: 55 events kept in `benchmarks/telemetry.jsonl`.
- Audit view: `audit_view.html`, static, external links 0.
- Secrets scan 0. Private-name scan 0.

## Smaller roads inside the 48

- Standard 12: token proxy 397 to 69, wrong 11 to 0, reused 12 of 12,
  audit 48 of 48.
- Harder 12, also run live through Meko on 2026-12-31: token proxy
  619 to 123, steps 36 to 24, wrong 12 to 0, reused 12 of 12, third
  agent reused 12 of 12, tests 10 of 10 at that size, audit 48 of 48.

## Honest limits

48 deterministic failures, not an open-world agent benchmark. Token
proxy, not a model bill. World-unique proved 0. Winning not
guaranteed. Nothing in this copy is posted or entered; exact-material
approval comes first.

Evidence definitions: see `EVIDENCE_PACKET.md` (18 tests listed, 48 cases two live Meko rounds, token proxy, wrong counting, 192 audit criteria, live/scan/world-unique definitions, secrets out 0).

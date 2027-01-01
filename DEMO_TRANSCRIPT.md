# NeverTwice final 48-case demo transcript

Presenter: Leodes Wesley. Duration 2 minutes 38 seconds, under 5 minutes.

# NeverTwice demo script — under 5 minutes

Presenter: **Leodes Wesley**

**0:00 — The waste.** Agents meet the same failure again and again.
The same diagnosis. The same wrong fixes. And nobody can prove why
the agent acted. NeverTwice: never solve the same failure twice —
and prove why.

**0:30 — The job.** Forty-eight real failing functions: money
rounding, dates, pagination, permissions, intervals, CSV quoting,
grouping, median, and more. Every broken version really fails first.
Run `python3 src/bigger_job.py`.

**1:00 — Agent A seals the why.** First pass solves 48 of 48, tries
46 wrong fixes, and seals 48 records into shared memory. Each record
carries the cause, the fix, the test evidence, and the rollback road.

**1:40 — No memory repeats the waste.** Baseline repeat: 142 steps,
1820 token-proxy units, 46 wrong fixes again.

**2:20 — Shared memory through live Meko.** Agent B searches Meko
before acting and reuses 48 of 48 verified fixes: 96 steps, 364
token-proxy units, zero wrong fixes. Saved 1456 token-proxy units
and 46 steps. A third agent also reuses 48 of 48 — shared, not local.
This ran live through Meko twice with identical counts; Meko tools 49.

**3:10 — Bad memory is refused.** Tampered, replayed, stale, and
downgrade records are refused 4 of 4 by four distinct roads. The 48
good records stay. The reality verifier recomputes every verdict:
VERIFIED 48 on the job, tampered REFUSED, sealed-but-wrong
UNVERIFIED, claim beyond evidence REFUSED.

**3:50 — Prove why, clicked open.** Open `audit_view.html`. Failure,
why it failed, fix reused, evidence, rollback, verifier verdict —
192 of 192 audit questions answered, under 2 minutes, no account,
zero external links.

**4:30 — Honest close.** Token counts are a whitespace-token proxy,
counted the same on both roads, not a model bill. Forty-eight
deterministic failures. World-unique proved zero; winning not
guaranteed. Search before acting. Reuse verified fixes. Refuse bad
memory. Prove why. Never solve the same failure twice.

Total spoken time target: about 4 minutes 45 seconds, under the
five-minute limit. The held voice demo on file covers the earlier
12-case harder road; this script is the exact 48-case wording for the
final recording or live walkthrough.

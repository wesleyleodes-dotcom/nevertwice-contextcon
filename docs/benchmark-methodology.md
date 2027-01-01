# Benchmark methodology

Presenter: Leodes Wesley

## The job

48 deterministic failing functions: 12 standard, 12 harder multi-step
(money rounding, dates, pagination, permissions, intervals, CSV
quoting, grouping, median), and 24 more (leap year, discount, slug
class logic, flattening, initials, factorial, and similar). Every
broken version is executed against its tests first and really fails;
that check is itself a test.

## The three roads, same counting

1. **First pass.** Agent A diagnoses each failure by trying candidate
   fixes against the tests, counting wrong fixes, then seals cause +
   fix + evidence + rollback into shared memory.
2. **No-memory baseline.** Agent B repeats the same 48 failures with
   memory disabled, using the identical diagnose road. Steps, wrong
   fixes, and token proxy are counted the same way as the shared road.
3. **Shared repeat.** Agent B searches shared memory before acting,
   verifies the seal, runs the fix on related inputs, and reuses it.
   Agent C repeats the same search to prove the memory is shared, not
   local to one agent.

## Token proxy, stated plainly

Token counts are whitespace-separated units in the broken code, test
text, candidate fixes, signature, and reused fix, counted identically
on both roads. Baseline 1820, shared 364, saved 1456 (80.0%). The
proxy is not a model bill and not live LLM token usage. It measures
how much repeated diagnosis text the shared road avoids, nothing more.

## Live Meko counting

The 48-case job ran through live Meko twice on 2026-12-31 with
identical counts: writes 48 per run, searches 96 per run, hits 96 of
96, seal verified on every read, reads filtered to the run marker so
older records could not inflate reuse. Meko tools available: 49.
Local rerun on 2027-01-01 matched every count exactly.

## Recount it yourself

```sh
python3 src/bigger_job.py
python3 -m unittest discover -s tests -v
```

Tests assert the exact counts: 48 of 48, baseline 1820 / 142 steps /
46 wrong, shared 364 / 96 steps / 0 wrong, audit 192 of 192,
refusals 4 of 4, verifier VERIFIED 48.

# Auditability — why did it act, answered in under 2 minutes

Presenter: Leodes Wesley

## One record, every answer

Each sealed record carries: failure signature, cause, fix, evidence
(tests passed and wrong fixes tried), rollback road, agent, sequence,
version, and seal. Nothing is reused on trust; the seal is recomputed
on every read, and the fix must pass related inputs before reuse.

## The clickable audit view

`audit_view.html` is one static page: no account, no scripts, zero
external links. A judge opens it and reads, per failure, why it
failed, what fix was reused, the evidence, the rollback, and the
reality-verifier verdict. Audit questions answered from the view:
192 of 192 (48 records × cause, fix, evidence, rollback), measured
under 2 minutes.

## Refusals are logged, not hidden

Four bad-memory roads are refused and recorded: tampered seal,
replayed sequence, stale version, and downgrade version. Refused
4 of 4; the 48 good records are kept. The refusal list prints at the
end of the audit view.

## Reality verifier verdicts

- VERIFIED: seal checks and the fix passes related tests. Job: 48.
- UNVERIFIED: seal checks but the fix fails related tests. A
  sealed-but-wrong fix lands here and is not trusted.
- REFUSED: seal fails, or the claim reaches beyond the evidence in
  hand. A tampered record lands here.

## Telemetry a judge can recount

`benchmarks/telemetry.jsonl` holds 55 events: 48 record-sealed
events, the baseline, the shared repeat, the third agent, and the
4 refusals. `benchmarks/bigger_summary.json` and
`benchmarks/results_bigger.csv` carry the same counts in machine
form. `benchmarks/live_meko_48_20261231.json` records the two live
Meko runs.

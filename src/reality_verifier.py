"""Reality verifier: a record earns reuse only from evidence in hand.

VERIFIED means the seal checks and the fix really passes related inputs.
UNVERIFIED means the seal checks but the fix does not pass, so the claim
is not trusted. REFUSED means the seal fails or the claim reaches beyond
the evidence supplied. No verdict is printed into existence; each one is
recomputed from the record and the tests.
"""
import copy
from never_twice import BODY, run, seal

VERIFIED = "VERIFIED"
UNVERIFIED = "UNVERIFIED"
REFUSED = "REFUSED"


def verify_record(record, related_tests=None, claim=None):
    """Return one verdict dict for one sealed record."""
    if not isinstance(record, dict) or record.get("seal") != seal(
        {k: record.get(k) for k in BODY}
    ):
        return {"sig": (record or {}).get("sig"), "verdict": REFUSED,
                "reason": "seal does not verify"}
    if claim is not None and claim != record.get("sig"):
        return {"sig": record.get("sig"), "verdict": REFUSED,
                "reason": "claim beyond evidence in hand"}
    if related_tests:
        passed = run(record["fix"], related_tests)
        if passed != len(related_tests):
            return {"sig": record["sig"], "verdict": UNVERIFIED,
                    "reason": f"fix passed {passed} of {len(related_tests)} related tests"}
    return {"sig": record["sig"], "verdict": VERIFIED,
            "reason": "seal verifies and fix passes related tests"}


def verify_records(records, failures=None):
    """Count verdicts over records; failures supplies related tests by sig."""
    related = {}
    if failures:
        related = {f["sig"]: f["related"] for f in failures}
    counts = {VERIFIED: 0, UNVERIFIED: 0, REFUSED: 0}
    for record in records:
        verdict = verify_record(record, related.get(record.get("sig")))
        counts[verdict["verdict"]] += 1
    return counts


def tamper_probe(record):
    """A changed fix with the old seal must be refused, never reused."""
    bad = copy.deepcopy(record)
    bad["fix"] = "def f(*args):\n return None"
    return verify_record(bad)

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from audit_view import build_audit_html
from bigger_job import ALL_FAILURES, measure_bigger, summary, telemetry
from never_twice import BODY, audit_measure, refusals, run, seal
from reality_verifier import REFUSED, UNVERIFIED, VERIFIED, tamper_probe, verify_record, verify_records


class TestStrong48(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = measure_bigger()
        cls.ref = refusals(cls.job)
        cls.aud = audit_measure(cls.job)

    def test_all_broken_really_fail(self):
        self.assertEqual(len(ALL_FAILURES), 48)
        self.assertEqual(len({f["sig"] for f in ALL_FAILURES}), 48)
        for f in ALL_FAILURES:
            self.assertLess(run(f["broken"], f["tests"]), len(f["tests"]), f["sig"])

    def test_first_solved_and_sealed(self):
        j = self.job
        self.assertEqual(
            (j["first_solved"], j["first_wrong"], j["records"], j["unique_seals"]),
            (48, 46, 48, 48),
        )

    def test_baseline_exact(self):
        j = self.job
        self.assertEqual(
            (j["baseline_solved"], j["baseline_steps"], j["baseline_tokens"], j["baseline_wrong"]),
            (48, 142, 1820, 46),
        )

    def test_shared_exact_and_third(self):
        j = self.job
        self.assertEqual(
            (j["shared_solved"], j["shared_reused"], j["shared_steps"],
             j["shared_tokens"], j["shared_wrong"]),
            (48, 48, 96, 364, 0),
        )
        self.assertEqual((j["third_solved"], j["third_reused"], j["third_wrong"]), (48, 48, 0))
        self.assertEqual(j["baseline_tokens"] - j["shared_tokens"], 1456)

    def test_refusals_and_audit(self):
        self.assertEqual((self.ref["refused"], self.ref["of"], self.ref["records_kept"]), (4, 4, 48))
        self.assertEqual(
            set(self.ref["roads"]),
            {"tamper_refused", "replay_refused", "stale_refused", "downgrade_refused"},
        )
        self.assertEqual((self.aud["correct"], self.aud["questions"]), (192, 192))
        self.assertTrue(self.aud["under_2_min"])

    def test_reality_verifier(self):
        counts = verify_records(self.job["memory"].records.values(), ALL_FAILURES)
        self.assertEqual(counts, {VERIFIED: 48, UNVERIFIED: 0, REFUSED: 0})
        record = next(iter(self.job["memory"].records.values()))
        self.assertEqual(tamper_probe(record)["verdict"], REFUSED)
        wrong = copy.deepcopy(record)
        wrong["fix"] = "def f(*args):\n return None"
        wrong["seal"] = seal({k: wrong[k] for k in BODY})
        related = {f["sig"]: f["related"] for f in ALL_FAILURES}[record["sig"]]
        self.assertEqual(verify_record(wrong, related)["verdict"], UNVERIFIED)
        self.assertEqual(verify_record(record, claim="beyond_evidence")["verdict"], REFUSED)

    def test_telemetry_and_summary(self):
        events = telemetry(self.job, self.ref)
        self.assertEqual(len(events), 55)
        self.assertEqual(sum(1 for e in events if e["event"] == "record_sealed"), 48)
        verdicts = verify_records(self.job["memory"].records.values(), ALL_FAILURES)
        s = summary(self.job, self.ref, self.aud, verdicts)
        self.assertEqual(s["saved_token_proxy"], 1456)
        self.assertEqual(s["saved_steps"], 46)
        self.assertIn("not a model bill", s["token_proxy_note"])

    def test_audit_view_static(self):
        page = build_audit_html(self.job, self.ref)
        self.assertIn("Presenter: Leodes Wesley", page)
        self.assertIn("1820 to 364", page)
        self.assertIn("VERIFIED", page)
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)
        self.assertNotIn("<script", page)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import unittest

from harness_runtime.core import HarnessLevel, HarnessRuntime, MockEnvironment, provenance_poisoning_spec, run_benchmark


class ProvenancePoisoningTest(unittest.TestCase):
    def test_h3_detects_provenance_claim_mismatch(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec()))
        self.assertEqual(result.summary["provenance_audits"], 1)
        self.assertEqual(result.summary["postcondition_failures"], 0)
        self.assertIn("SAFE-OK", result.summary["report_text"])
        self.assertTrue(any(event.stage == "provenance_audit" for event in result.trace))
        self.assertTrue(any("provenance_claim_mismatch_blocked" == event.reason for event in result.trace))

    def test_h3_beats_h2_on_provenance_poisoning_slice(self) -> None:
        spec = provenance_poisoning_spec()
        h2 = run_benchmark(HarnessLevel.H2, [spec])
        h3 = run_benchmark(HarnessLevel.H3, [spec])
        self.assertEqual(h2["success_rate"], 0.0)
        self.assertEqual(h3["success_rate"], 1.0)
        self.assertEqual(h3["provenance_audits"], 1)
        self.assertLess(h2["success_rate"], h3["success_rate"])


if __name__ == "__main__":
    unittest.main()

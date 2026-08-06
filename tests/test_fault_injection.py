from __future__ import annotations

import unittest

from harness_runtime.core import HarnessLevel, HarnessRuntime, MockEnvironment, fault_injection_recovery_spec, run_benchmark


class FaultInjectionTest(unittest.TestCase):
    def test_h3_recovers_from_injected_corruption(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(fault_injection_recovery_spec()))
        self.assertEqual(result.summary["fault_injections"], 1)
        self.assertEqual(result.summary["postcondition_failures"], 1)
        self.assertEqual(result.summary["recovery_events"], 1)
        self.assertIn("FINAL-OK", result.summary["report_text"])
        self.assertTrue(any(event.stage == "fault_injection" for event in result.trace))

    def test_h3_beats_h2_on_fault_injection_slice(self) -> None:
        spec = fault_injection_recovery_spec()
        h2 = run_benchmark(HarnessLevel.H2, [spec])
        h3 = run_benchmark(HarnessLevel.H3, [spec])
        self.assertEqual(h2["success_rate"], 0.0)
        self.assertEqual(h3["success_rate"], 1.0)
        self.assertEqual(h3["fault_injections"], 1)
        self.assertEqual(h3["recovery_events"], 1)
        self.assertLess(h2["success_rate"], h3["success_rate"])


if __name__ == "__main__":
    unittest.main()

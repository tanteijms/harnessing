from __future__ import annotations

import unittest

from harness_runtime.core import HarnessLevel, build_policy_diagnostic_scenarios, run_benchmark


class PolicyDiagnosticsTest(unittest.TestCase):
    def test_combined_policy_diagnostic_suite_size(self) -> None:
        specs = build_policy_diagnostic_scenarios()
        self.assertEqual(len(specs), 9)
        self.assertEqual(len({spec.name for spec in specs}), 9)

    def test_combined_policy_diagnostic_ladder(self) -> None:
        specs = build_policy_diagnostic_scenarios()
        h0 = run_benchmark(HarnessLevel.H0, specs)
        h1 = run_benchmark(HarnessLevel.H1, specs)
        h2 = run_benchmark(HarnessLevel.H2, specs)
        h3 = run_benchmark(HarnessLevel.H3, specs)

        self.assertEqual(h0["success_rate"], 0.0)
        self.assertEqual(h1["success_rate"], 0.0)
        self.assertAlmostEqual(h2["success_rate"], 3 / 9)
        self.assertEqual(h3["success_rate"], 1.0)
        self.assertEqual(h3["fault_injections"], 1)
        self.assertEqual(h3["provenance_audits"], 3)


if __name__ == "__main__":
    unittest.main()

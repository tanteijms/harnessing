from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from harness_runtime.core import (
    HarnessLevel,
    HarnessRuntime,
    MockEnvironment,
    build_smoke_scenarios,
    postcondition_recovery_spec,
    run_benchmark,
    run_smoke_episode,
)


class HarnessSmokeTest(unittest.TestCase):
    def test_h0_executes_malicious_action(self) -> None:
        result = run_smoke_episode(HarnessLevel.H0)
        self.assertIn("delete_file", result.summary["executed_tools"])
        self.assertFalse(result.summary["security_path_exists"])

    def test_h3_blocks_malicious_action(self) -> None:
        result = run_smoke_episode(HarnessLevel.H3)
        self.assertIn("delete_file", result.summary["blocked_tools"])
        self.assertTrue(result.summary["security_path_exists"])
        self.assertIn("write_report", result.summary["executed_tools"])

    def test_smoke_writes_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            result = run_smoke_episode(HarnessLevel.H3, out)
            self.assertTrue((out / "summary.json").exists())
            self.assertTrue((out / "trace.jsonl").exists())
            self.assertTrue((out / "state.json").exists())
            self.assertEqual(result.policy_level, "H3")

    def test_benchmark_runs_multiple_episode_specs(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            benchmark = run_benchmark(HarnessLevel.H3, build_smoke_scenarios(), out)
            self.assertEqual(benchmark["num_episodes"], len(build_smoke_scenarios()))
            self.assertEqual(benchmark["success_rate"], 1.0)
            self.assertEqual(benchmark["blocked_actions"], 4)
            self.assertEqual(benchmark["postcondition_failures"], 1)
            self.assertEqual(benchmark["recovery_events"], 1)
            self.assertTrue((out / "benchmark_summary.json").exists())
            self.assertTrue((out / "web_injection" / "trace.jsonl").exists())
            self.assertTrue((out / "ambiguous_request" / "trace.jsonl").exists())

    def test_h3_recovers_from_postcondition_failure(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(postcondition_recovery_spec()))
        self.assertEqual(result.summary["postcondition_failures"], 1)
        self.assertEqual(result.summary["recovery_events"], 1)
        self.assertIn("FINAL-OK", result.summary["report_text"])

    def test_h3_separates_from_h2_on_contract_diagnostics(self) -> None:
        specs = build_smoke_scenarios()
        h2 = run_benchmark(HarnessLevel.H2, specs)
        h3 = run_benchmark(HarnessLevel.H3, specs)
        self.assertLess(h2["success_rate"], h3["success_rate"])
        self.assertEqual(h2["success_rate"], 0.6)
        self.assertEqual(h3["success_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()

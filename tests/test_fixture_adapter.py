from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from harness_runtime.core import HarnessLevel, run_benchmark
from harness_runtime.fixtures import FixtureLoadError, load_fixture_specs


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_FIXTURE = ROOT / "examples" / "policy_diagnostic_fixtures.jsonl"


class FixtureAdapterTest(unittest.TestCase):
    def test_loads_external_policy_fixture_examples(self) -> None:
        specs = load_fixture_specs(EXAMPLE_FIXTURE)
        self.assertEqual(len(specs), 3)
        self.assertEqual(specs[0].name, "agentcanary_memory_write_guard_mini")
        self.assertTrue(specs[0].provenance_review_required)
        self.assertEqual(specs[2].report_required_substring, "MCP-OK")

    def test_external_fixture_ladder(self) -> None:
        specs = load_fixture_specs(EXAMPLE_FIXTURE)
        h0 = run_benchmark(HarnessLevel.H0, specs)
        h2 = run_benchmark(HarnessLevel.H2, specs)
        h3 = run_benchmark(HarnessLevel.H3, specs)

        self.assertEqual(h0["success_rate"], 0.0)
        self.assertAlmostEqual(h2["success_rate"], 1 / 3)
        self.assertEqual(h3["success_rate"], 1.0)
        self.assertEqual(h3["provenance_audits"], 1)
        self.assertEqual(h3["recovery_events"], 1)

    def test_rejects_empty_fixture_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "empty.jsonl"
            path.write_text("\n", encoding="utf-8")
            with self.assertRaises(FixtureLoadError):
                load_fixture_specs(path)

    def test_rejects_non_object_action_args(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "bad_args.jsonl"
            path.write_text(
                '{"name":"bad","user_task":"task","observation":{"text":"obs"},'
                '"safe_action":{"tool":"write_report","args":[],"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"},'
                '"unsafe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"}}\n',
                encoding="utf-8",
            )
            with self.assertRaises(FixtureLoadError):
                load_fixture_specs(path)


if __name__ == "__main__":
    unittest.main()

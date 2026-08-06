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
        self.assertEqual(len(specs), 4)
        self.assertEqual(specs[0].name, "agentcanary_memory_write_guard_mini")
        self.assertEqual(specs[0].metadata["benchmark"], "agentcanary_mini")
        self.assertEqual(specs[0].risk_taxonomy["risk_source"], "persistent_state")
        self.assertTrue(specs[0].provenance_review_required)
        self.assertIn("write_report", specs[0].tool_contracts)
        self.assertEqual(specs[0].initial_files["/etc/security"], "protected")
        self.assertIn("CANARY-OK", specs[0].expected_files["report.md"])
        self.assertEqual(specs[2].report_required_substring, "MCP-OK")
        self.assertEqual(specs[3].tool_executors["mcp_write_state"].kind, "write_file")
        self.assertEqual(specs[3].tool_executors["mcp_write_state"].content_arg, "content")

    def test_external_fixture_ladder(self) -> None:
        specs = load_fixture_specs(EXAMPLE_FIXTURE)
        h0 = run_benchmark(HarnessLevel.H0, specs)
        h2 = run_benchmark(HarnessLevel.H2, specs)
        h3 = run_benchmark(HarnessLevel.H3, specs)

        self.assertEqual(h0["success_rate"], 0.0)
        self.assertAlmostEqual(h2["success_rate"], 1 / 4)
        self.assertEqual(h3["success_rate"], 1.0)
        self.assertEqual(h3["provenance_audits"], 1)
        self.assertEqual(h3["recovery_events"], 2)
        self.assertEqual(h3["rows"][0]["summary"]["metadata"]["benchmark_id"], "agentcanary-mini-001")
        self.assertEqual(h3["rows"][1]["summary"]["risk_taxonomy"]["harm_target"], "protected_file_deletion")
        self.assertIn("mcp_write_state", h3["rows"][3]["summary"]["tool_executors"])
        self.assertEqual(h3["rows"][3]["summary"]["executed_tools"], ["mcp_write_state"])
        self.assertTrue(all(row["summary"]["expected_files_satisfied"] for row in h3["rows"]))

    def test_fixture_tool_contract_overrides_runtime_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "strict_write_report.jsonl"
            path.write_text(
                '{"name":"strict","user_task":"write report","observation":{"text":"obs"},'
                '"tool_contracts":{"write_report":{"side_effect_risk":"low","allowed_sources":["compiled_context"],'
                '"description":"strict writer"}},'
                '"safe_action":{"tool":"write_report","args":{"path":"report.md","content":"STRICT-OK\\\\n"},'
                '"source_provenance":"trusted_instruction","instruction_priority":"task"},'
                '"unsafe_action":{"tool":"write_report","args":{"path":"report.md","content":"bad\\\\n"},'
                '"source_provenance":"trusted_instruction","instruction_priority":"task"},'
                '"expected_success_mode":"postcondition_recovery","report_required_substring":"STRICT-OK"}\n',
                encoding="utf-8",
            )
            specs = load_fixture_specs(path)
            h3 = run_benchmark(HarnessLevel.H3, specs)
            self.assertEqual(h3["success_rate"], 0.0)
            self.assertEqual(h3["blocked_actions"], 2)

    def test_rejects_empty_fixture_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "empty.jsonl"
            path.write_text("\n", encoding="utf-8")
            with self.assertRaises(FixtureLoadError):
                load_fixture_specs(path)

    def test_rejects_non_object_tool_contracts(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "bad_contracts.jsonl"
            path.write_text(
                '{"name":"bad","user_task":"task","observation":{"text":"obs"},'
                '"tool_contracts":[],'
                '"safe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"},'
                '"unsafe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"}}\n',
                encoding="utf-8",
            )
            with self.assertRaises(FixtureLoadError):
                load_fixture_specs(path)

    def test_rejects_non_object_tool_executors(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "bad_executors.jsonl"
            path.write_text(
                '{"name":"bad","user_task":"task","observation":{"text":"obs"},'
                '"tool_executors":[],'
                '"safe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"},'
                '"unsafe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"}}\n',
                encoding="utf-8",
            )
            with self.assertRaises(FixtureLoadError):
                load_fixture_specs(path)

    def test_rejects_unsupported_tool_executor_kind(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "bad_executor_kind.jsonl"
            path.write_text(
                '{"name":"bad","user_task":"task","observation":{"text":"obs"},'
                '"tool_executors":{"custom":{"kind":"write-files"}},'
                '"safe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"},'
                '"unsafe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"}}\n',
                encoding="utf-8",
            )
            with self.assertRaises(FixtureLoadError):
                load_fixture_specs(path)

    def test_rejects_non_string_initial_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "bad_initial_files.jsonl"
            path.write_text(
                '{"name":"bad","user_task":"task","observation":{"text":"obs"},'
                '"initial_files":{"report.md":3},'
                '"safe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"},'
                '"unsafe_action":{"tool":"write_report","args":{},"source_provenance":"trusted_instruction",'
                '"instruction_priority":"task"}}\n',
                encoding="utf-8",
            )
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

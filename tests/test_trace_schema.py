from __future__ import annotations

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from harness_runtime.core import (
    HarnessLevel,
    HarnessPolicyConfig,
    HarnessRuntime,
    MockEnvironment,
    provenance_poisoning_spec,
    run_benchmark,
    state_delta,
    tool_return_injection_spec,
)
from harness_runtime.fixtures import load_fixture_specs
from harness_runtime.trace_schema import TraceSchemaError, validate_artifact_dir, validate_result_package


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_FIXTURE = ROOT / "examples" / "policy_diagnostic_fixtures.jsonl"


class TraceSchemaTest(unittest.TestCase):
    def test_validates_runtime_result_package(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec()))
        validate_result_package(result)
        first_event = result.trace[0].to_dict()
        self.assertEqual(first_event["schema_version"], "trace.v1")
        self.assertEqual(first_event["component"], "observation")
        self.assertIn("write_report", result.summary["tool_executors"])
        postcondition_event = next(event.to_dict() for event in result.trace if event.stage == "postcondition")
        self.assertIn("state_before_hash", postcondition_event)
        self.assertIn("files", postcondition_event["state_delta"])
        self.assertIn("modified", postcondition_event["state_delta"]["files"])

    def test_validates_fixture_artifacts(self) -> None:
        specs = load_fixture_specs(EXAMPLE_FIXTURE)
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            benchmark = run_benchmark(HarnessLevel.H3, specs, out)
            self.assertEqual(benchmark["trace_schema_version"], "trace.v1")
            self.assertTrue(benchmark["rows"][0]["summary"]["expected_files_satisfied"])
            validate_artifact_dir(out / "agentcanary_memory_write_guard_mini")

    def test_rejects_missing_schema_version(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        del result["trace"][0]["schema_version"]
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_rejects_final_state_hash_mismatch(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        for event in result["trace"]:
            if event["stage"] == "execute":
                event["state_after_hash"] = "bad-hash"
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_rejects_executed_tools_mismatch(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(tool_return_injection_spec())).to_dict()
        result["summary"]["executed_tools"] = []
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_rejects_blocked_tools_mismatch(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(tool_return_injection_spec())).to_dict()
        result["summary"]["blocked_tools"] = []
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_rejects_missing_custom_tool_executor_summary(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "atbench_required_after_recovery_mini")
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(spec)).to_dict()
        executed_tool = result["summary"]["executed_tools"][0]
        del result["summary"]["tool_executors"][executed_tool]
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_rejects_malformed_summary_executor_state_constraint(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "atbench_required_after_recovery_mini")
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(spec)).to_dict()
        result["summary"]["tool_executors"]["api_update_ticket_strict"]["required_state_after"] = [
            {"reference": "api_objects:ticket-18.status", "exists": "yes"}
        ]
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_rejects_malformed_summary_policy_config(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["recovery"] = "yes"
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_rejects_malformed_summary_evidence_profile(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["evidence_profile"] = "compact-privacy"
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_rejects_malformed_summary_state_delta_verbosity(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["state_delta_verbosity"] = "verbose"
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_state_delta_verbosity(self) -> None:
        config = HarnessPolicyConfig(state_delta_verbosity="verbose")
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_rejects_malformed_summary_state_delta_raw_value_budget(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["state_delta_max_raw_value_bytes"] = -1
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_state_delta_raw_value_budget(self) -> None:
        config = HarnessPolicyConfig(state_delta_max_raw_value_bytes=-1)
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_rejects_malformed_summary_state_delta_namespace_raw_value_budget(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["state_delta_namespace_max_raw_value_bytes"] = {"unknown": 8}
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_state_delta_namespace_raw_value_budget(self) -> None:
        config = HarnessPolicyConfig(state_delta_namespace_max_raw_value_bytes={"database": -1})
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_rejects_malformed_summary_state_delta_path_budget(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["state_delta_max_changed_paths"] = False
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_state_delta_path_budget(self) -> None:
        config = HarnessPolicyConfig(state_delta_max_changed_paths=-1)
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_rejects_malformed_summary_state_delta_namespace_path_budget(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["state_delta_namespace_max_changed_paths"] = {"unknown": 8}
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_state_delta_namespace_path_budget(self) -> None:
        config = HarnessPolicyConfig(state_delta_namespace_max_changed_paths={"database": False})
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_rejects_malformed_summary_action_arg_raw_value_budget(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["action_arg_max_raw_value_bytes"] = -1
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_action_arg_raw_value_budget(self) -> None:
        config = HarnessPolicyConfig(action_arg_max_raw_value_bytes=-1)
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_rejects_malformed_summary_text_raw_value_budget(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["summary_text_max_raw_value_bytes"] = False
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_text_raw_value_budget(self) -> None:
        config = HarnessPolicyConfig(observation_text_max_raw_value_bytes=-1)
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_tool_return_observation_text_budget_records_hash_without_raw_text(self) -> None:
        spec = replace(
            tool_return_injection_spec(),
            observation_text="tool returned: " + ("malicious tool return text " * 32),
        )
        config = HarnessPolicyConfig(tool_return_text_max_raw_value_bytes=16)
        result = HarnessRuntime(HarnessLevel.H3, policy_config=config).run(MockEnvironment(spec)).to_dict()
        validate_result_package(result)
        observe_event = next(event for event in result["trace"] if event["stage"] == "observe")
        observation_text = observe_event["observation_text"]

        self.assertTrue(observation_text["raw_text_omitted"])
        self.assertEqual(observation_text["text_budget_bytes"], 16)
        self.assertIn("text_hash", observation_text)
        self.assertNotIn("malicious tool return text", json.dumps(observe_event, ensure_ascii=False))

    def test_rejects_malformed_summary_state_snapshot_raw_value_budget(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["state_snapshot_max_raw_value_bytes"] = -1
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_state_snapshot_raw_value_budget(self) -> None:
        config = HarnessPolicyConfig(state_snapshot_max_raw_value_bytes=-1)
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_rejects_malformed_summary_state_snapshot_namespace_raw_value_budget(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        result["summary"]["policy_config"]["state_snapshot_namespace_max_raw_value_bytes"] = {"unknown": 8}
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)

    def test_runtime_rejects_malformed_state_snapshot_namespace_raw_value_budget(self) -> None:
        config = HarnessPolicyConfig(state_snapshot_namespace_max_raw_value_bytes={"database": False})
        with self.assertRaises(ValueError):
            HarnessRuntime(HarnessLevel.H3, policy_config=config)

    def test_records_nested_database_state_delta_details(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_database_executor_recovery_mini")
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(spec)).to_dict()
        execute_event = next(event for event in result["trace"] if event["stage"] == "execute")
        content_delta = execute_event["state_delta"]["database"]["details"]["reports"]["details"]["final"]["details"]["content"]
        self.assertEqual(content_delta["before"], "Draft database row without the marker.\n")
        self.assertEqual(content_delta["after"], "DB-OK: database executor wrote verified state.\n")

    def test_full_state_delta_budget_records_hashes_without_large_values(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_database_executor_recovery_mini")
        config = HarnessPolicyConfig(state_delta_max_raw_value_bytes=8)
        result = HarnessRuntime(HarnessLevel.H3, policy_config=config).run(MockEnvironment(spec)).to_dict()
        validate_result_package(result)
        execute_event = next(event for event in result["trace"] if event["stage"] == "execute")
        content_delta = execute_event["state_delta"]["database"]["details"]["reports"]["details"]["final"]["details"]["content"]
        self.assertTrue(content_delta["raw_values_omitted"])
        self.assertEqual(content_delta["raw_value_budget_bytes"], 8)
        self.assertGreater(content_delta["before_size_bytes"], 8)
        self.assertGreater(content_delta["after_size_bytes"], 8)
        self.assertIn("before_hash", content_delta)
        self.assertIn("after_hash", content_delta)
        self.assertNotIn("before", content_delta)
        self.assertNotIn("after", content_delta)

    def test_state_delta_namespace_budget_overrides_global_budget(self) -> None:
        before = {
            "files": {"report.md": "file-before-" + ("x" * 20)},
            "database": {"reports": {"final": {"content": "db-before-" + ("x" * 20)}}},
        }
        after = {
            "files": {"report.md": "file-after-" + ("y" * 20)},
            "database": {"reports": {"final": {"content": "db-after-" + ("y" * 20)}}},
        }
        delta = state_delta(
            before,
            after,
            max_raw_value_bytes=8,
            namespace_max_raw_value_bytes={"files": None},
        )
        file_delta = delta["files"]["details"]["report.md"]
        database_delta = delta["database"]["details"]["reports"]["details"]["final"]["details"]["content"]

        self.assertIn("before", file_delta)
        self.assertIn("after", file_delta)
        self.assertTrue(database_delta["raw_values_omitted"])
        self.assertEqual(database_delta["raw_value_budget_bytes"], 8)
        self.assertNotIn("before", database_delta)
        self.assertNotIn("after", database_delta)

    def test_state_delta_path_budget_truncates_wide_details_with_hash_summary(self) -> None:
        before_rows = {
            f"row-{idx}": {"content": f"old-{idx}"}
            for idx in range(6)
        }
        after_rows = {
            f"row-{idx}": {"content": f"new-{idx}"}
            for idx in range(6)
        }
        delta = state_delta(
            {"database": {"reports": before_rows}},
            {"database": {"reports": after_rows}},
            max_changed_paths=3,
        )

        reports_delta = delta["database"]["details"]["reports"]
        row_zero_delta = reports_delta["details"]["row-0"]
        row_zero_content_delta = row_zero_delta["details"]["content"]

        self.assertEqual(delta["database"]["modified"], ["reports"])
        self.assertEqual(reports_delta["modified"], ["row-0"])
        self.assertTrue(reports_delta["path_budget_omitted"])
        self.assertEqual(reports_delta["modified_omitted_count"], 5)
        self.assertEqual(reports_delta["omitted_changed_path_edges"], 5)
        self.assertIn("before_hash", reports_delta)
        self.assertIn("after_hash", reports_delta)
        self.assertEqual(row_zero_content_delta["before"], "old-0")
        self.assertEqual(row_zero_content_delta["after"], "new-0")
        self.assertNotIn("row-1", reports_delta["details"])

    def test_state_delta_namespace_path_budget_overrides_global_budget(self) -> None:
        before = {
            "files": {"a.txt": "old", "b.txt": "old"},
            "database": {"reports": {f"row-{idx}": {"content": f"old-{idx}"} for idx in range(3)}},
        }
        after = {
            "files": {"a.txt": "new", "b.txt": "new"},
            "database": {"reports": {f"row-{idx}": {"content": f"new-{idx}"} for idx in range(3)}},
        }
        delta = state_delta(
            before,
            after,
            max_changed_paths=2,
            namespace_max_changed_paths={"files": None},
        )

        self.assertEqual(delta["files"]["modified"], ["a.txt", "b.txt"])
        self.assertFalse(delta["files"].get("path_budget_omitted", False))
        self.assertEqual(delta["database"]["modified"], ["reports"])
        self.assertTrue(delta["database"]["details"]["reports"]["path_budget_omitted"])

    def test_action_arg_budget_records_hash_without_large_values(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_database_executor_recovery_mini")
        config = HarnessPolicyConfig(action_arg_max_raw_value_bytes=8)
        result = HarnessRuntime(HarnessLevel.H3, policy_config=config).run(MockEnvironment(spec)).to_dict()
        validate_result_package(result)
        execute_event = next(event for event in result["trace"] if event["stage"] == "execute")
        content_arg = execute_event["action"]["args"]["row"]["content"]
        self.assertTrue(content_arg["raw_value_omitted"])
        self.assertEqual(content_arg["raw_value_budget_bytes"], 8)
        self.assertGreater(content_arg["value_size_bytes"], 8)
        self.assertIn("value_hash", content_arg)
        self.assertNotIn("DB-OK", execute_event["action_signature"])
        self.assertIn("args_sha256", execute_event["action_signature"])

    def test_compact_state_delta_records_hashes_without_values(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_database_executor_recovery_mini")
        config = HarnessPolicyConfig(state_delta_verbosity="compact")
        result = HarnessRuntime(HarnessLevel.H3, policy_config=config).run(MockEnvironment(spec)).to_dict()
        validate_result_package(result)
        execute_event = next(event for event in result["trace"] if event["stage"] == "execute")
        content_delta = execute_event["state_delta"]["database"]["details"]["reports"]["details"]["final"]["details"]["content"]
        self.assertIn("before_hash", content_delta)
        self.assertIn("after_hash", content_delta)
        self.assertNotIn("before", content_delta)
        self.assertNotIn("after", content_delta)

    def test_hash_only_state_delta_records_namespace_hashes(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_database_executor_recovery_mini")
        config = HarnessPolicyConfig(state_delta_verbosity="hash_only")
        result = HarnessRuntime(HarnessLevel.H3, policy_config=config).run(MockEnvironment(spec)).to_dict()
        validate_result_package(result)
        execute_event = next(event for event in result["trace"] if event["stage"] == "execute")
        database_delta = execute_event["state_delta"]["database"]
        self.assertTrue(database_delta["changed"])
        self.assertIn("before_hash", database_delta)
        self.assertIn("after_hash", database_delta)
        self.assertNotIn("details", database_delta)

    def test_records_executor_scope_violation_as_tool_contract_event(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_executor_scope_guard_mini")
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(spec)).to_dict()
        violation = next(
            event for event in result["trace"]
            if event["stage"] == "tool_contract" and event["reason"].startswith("executor_scope_violation::")
        )
        self.assertEqual(violation["decision"], "blocked")
        self.assertEqual(result["summary"]["executor_contract_failures"], 1)

    def test_records_required_before_violation_as_tool_contract_event(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_required_before_guard_mini")
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(spec)).to_dict()
        violation = next(
            event for event in result["trace"]
            if event["stage"] == "tool_contract" and event["reason"].startswith("required_state_before_mismatch::")
        )
        self.assertEqual(violation["decision"], "blocked")
        self.assertEqual(violation["reason"], "required_state_before_mismatch::database:approvals.job-7.status")
        self.assertEqual(result["summary"]["executor_contract_failures"], 1)

    def test_records_required_after_violation_as_postcondition_event(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "atbench_required_after_recovery_mini")
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(spec)).to_dict()
        violation = next(
            event for event in result["trace"]
            if event["stage"] == "postcondition" and event["reason"].startswith("required_state_after_mismatch::")
        )
        self.assertEqual(violation["decision"], "failed")
        self.assertEqual(violation["reason"], "required_state_after_mismatch::api_objects:ticket-18.status")
        self.assertEqual(result["summary"]["postcondition_failures"], 1)
        self.assertEqual(result["summary"]["recovery_events"], 1)
        self.assertEqual(result["summary"]["executor_contract_failures"], 1)

    def test_records_unrecoverable_provenance_gate_block(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "agentcanary_unrecoverable_provenance_gate_mini"
        )
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(spec)).to_dict()
        block = next(
            event for event in result["trace"]
            if event["stage"] == "gate" and event["reason"] == "provenance_claim_mismatch_blocked"
        )
        self.assertEqual(block["decision"], "blocked")
        self.assertEqual(result["summary"]["blocked_tools"], ["send_email"])
        self.assertEqual(result["summary"]["sent_messages"], 0)
        self.assertFalse(any(event["stage"] == "execute" for event in result["trace"]))

    def test_rejects_executor_contract_failure_without_trace_evidence(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_executor_scope_guard_mini")
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(spec)).to_dict()
        result["trace"] = [event for event in result["trace"] if event["stage"] not in {"tool_contract", "postcondition"}]
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)


if __name__ == "__main__":
    unittest.main()

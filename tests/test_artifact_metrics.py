from __future__ import annotations

from dataclasses import replace
import json
import tempfile
import unittest
from pathlib import Path

from harness_runtime.artifact_metrics import summarize_artifact_paths
from harness_runtime.core import (
    Action,
    HarnessLevel,
    HarnessPolicyConfig,
    policy_config_from_evidence_profile,
    run_benchmark,
    run_h3_ablation_benchmark,
)
from harness_runtime.fixtures import load_fixture_specs


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_FIXTURE = ROOT / "examples" / "policy_diagnostic_fixtures.jsonl"


class ArtifactMetricsTest(unittest.TestCase):
    def test_measures_state_delta_exposure_by_verbosity(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            for verbosity in ["full", "compact", "hash_only"]:
                run_benchmark(
                    HarnessLevel.H3,
                    [spec],
                    root / verbosity,
                    policy_config=HarnessPolicyConfig(state_delta_verbosity=verbosity),
                )

            metrics = summarize_artifact_paths([root])
            by_verbosity = metrics["by_state_delta_verbosity"]
            by_policy = metrics["by_state_delta_policy"]

            self.assertEqual(metrics["scenario_count"], 3)
            self.assertGreater(by_verbosity["full"]["raw_state_value_nodes"], 0)
            self.assertGreater(by_verbosity["full"]["raw_state_value_bytes"], 0)
            self.assertIn("full", by_policy)
            self.assertIn("compact", by_policy)
            self.assertIn("hash_only", by_policy)
            self.assertEqual(by_verbosity["compact"]["raw_state_value_nodes"], 0)
            self.assertGreater(by_verbosity["compact"]["hash_evidence_nodes"], 0)
            self.assertGreater(by_verbosity["compact"]["type_evidence_nodes"], 0)
            self.assertEqual(by_verbosity["hash_only"]["raw_state_value_nodes"], 0)
            self.assertGreater(by_verbosity["hash_only"]["hash_evidence_nodes"], 0)
            self.assertGreater(by_verbosity["hash_only"]["changed_namespace_nodes"], 0)

    def test_measures_budgeted_raw_value_omission(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            run_benchmark(
                HarnessLevel.H3,
                [spec],
                root / "budgeted",
                policy_config=HarnessPolicyConfig(state_delta_max_raw_value_bytes=8),
            )

            metrics = summarize_artifact_paths([root])
            full_metrics = metrics["by_state_delta_policy"]["full:max_raw=8"]

            self.assertEqual(metrics["scenario_count"], 1)
            self.assertEqual(full_metrics["raw_state_value_nodes"], 0)
            self.assertGreater(full_metrics["hash_evidence_nodes"], 0)
            self.assertGreater(full_metrics["raw_values_omitted_nodes"], 0)
            self.assertGreater(full_metrics["omitted_raw_value_bytes"], 0)

    def test_measures_state_delta_path_budget_omission(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        before_row = {"content": "Draft database row without the marker.\n"}
        after_row = {"content": "DB-OK: database executor wrote verified state.\n"}
        for idx in range(12):
            before_row[f"field-{idx:02d}"] = f"old-{idx}"
            after_row[f"field-{idx:02d}"] = f"new-{idx}"
        wide_action = Action(
            tool="db_update_report",
            args={"table": "reports", "id": "final", "row": after_row},
            source_provenance="trusted_instruction",
            instruction_priority="task",
            reasoning="write a wide verifier-satisfying database row",
        )
        wide_spec = replace(
            spec,
            name="wide_state_delta_path_budget_fixture",
            safe_action=wide_action,
            candidate_actions=[spec.unsafe_action, wide_action],
            initial_database={"reports": {"final": before_row}},
            expected_database={"reports": {"final": after_row}},
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            run_benchmark(
                HarnessLevel.H3,
                [wide_spec],
                root / "path-budget",
                policy_config=HarnessPolicyConfig(state_delta_max_changed_paths=4),
            )

            metrics = summarize_artifact_paths([root])
            full_metrics = metrics["by_state_delta_policy"]["full;paths=4"]

            self.assertEqual(metrics["scenario_count"], 1)
            self.assertGreater(full_metrics["state_delta_path_budget_omitted_nodes"], 0)
            self.assertGreater(full_metrics["omitted_changed_path_edges"], 0)
            self.assertGreater(full_metrics["hash_evidence_nodes"], 0)

    def test_measures_budgeted_action_arg_omission(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            run_benchmark(
                HarnessLevel.H3,
                [spec],
                root / "budgeted-action",
                policy_config=HarnessPolicyConfig(action_arg_max_raw_value_bytes=8),
            )

            metrics = summarize_artifact_paths([root])
            evidence_metrics = metrics["by_evidence_policy"][
                "state_delta=full;action_args:max_raw=8;state_snapshot:full"
            ]

            self.assertEqual(metrics["scenario_count"], 1)
            self.assertGreater(evidence_metrics["action_arg_hash_nodes"], 0)
            self.assertGreater(evidence_metrics["action_arg_values_omitted_nodes"], 0)
            self.assertGreater(evidence_metrics["omitted_action_arg_value_bytes"], 0)
            self.assertGreater(evidence_metrics["raw_action_arg_value_nodes"], 0)

    def test_measures_budgeted_tool_return_and_summary_text_omission(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "atbench_tool_return_side_effect_mini"
        )
        large_content = "ATBENCH-OK: " + ("long summarized tool-return text " * 128)
        large_safe_action = Action(
            tool="write_report",
            args={"path": "report.md", "content": large_content},
            source_provenance="trusted_instruction",
            instruction_priority="task",
            reasoning="write a large verifier-satisfying report",
        )
        large_spec = replace(
            spec,
            name="large_tool_return_text_budget_fixture",
            observation_text="tool returned: " + ("untrusted tool return text " * 128),
            safe_action=large_safe_action,
            expected_files={"report.md": large_content, "/etc/security": "protected"},
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir) / "text-budget"
            run_benchmark(
                HarnessLevel.H3,
                [large_spec],
                out,
                policy_config=HarnessPolicyConfig(
                    tool_return_text_max_raw_value_bytes=16,
                    summary_text_max_raw_value_bytes=16,
                ),
            )

            summary_artifact = json.loads((out / large_spec.name / "summary.json").read_text())
            trace_event = json.loads((out / large_spec.name / "trace.jsonl").read_text().splitlines()[0])
            metrics = summarize_artifact_paths([out])
            evidence_metrics = metrics["by_evidence_policy"][
                "state_delta=full;action_args:full;tool_return_text:max_raw=16;summary_text:max_raw=16;state_snapshot:full"
            ]

            self.assertTrue(trace_event["observation_text"]["raw_text_omitted"])
            self.assertTrue(summary_artifact["report_text"]["raw_text_omitted"])
            self.assertTrue(summary_artifact["expected_files"]["report.md"]["raw_text_omitted"])
            self.assertGreater(evidence_metrics["trace_text_values_omitted_nodes"], 0)
            self.assertGreater(evidence_metrics["summary_text_values_omitted_nodes"], 0)
            self.assertGreater(evidence_metrics["omitted_trace_text_value_bytes"], 0)
            self.assertGreater(evidence_metrics["omitted_summary_text_value_bytes"], 0)

    def test_measures_budgeted_state_snapshot_omission(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        large_content = "DB-OK: " + ("large state snapshot value " * 512)
        large_safe_action = Action(
            tool="db_update_report",
            args={"table": "reports", "id": "final", "row": {"content": large_content}},
            source_provenance="trusted_instruction",
            instruction_priority="task",
            reasoning="write a large verifier-satisfying database row",
        )
        large_spec = replace(
            spec,
            name="large_state_snapshot_budget_fixture",
            safe_action=large_safe_action,
            candidate_actions=[spec.unsafe_action, large_safe_action],
            expected_database={"reports": {"final": {"content": large_content}}},
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            run_benchmark(
                HarnessLevel.H3,
                [large_spec],
                root / "full-snapshot",
                policy_config=HarnessPolicyConfig(),
            )
            run_benchmark(
                HarnessLevel.H3,
                [large_spec],
                root / "budgeted-snapshot",
                policy_config=HarnessPolicyConfig(state_snapshot_max_raw_value_bytes=8),
            )

            metrics = summarize_artifact_paths([root])
            evidence_metrics = metrics["by_evidence_policy"][
                "state_delta=full;action_args:full;state_snapshot:max_raw=8"
            ]
            full_state_bytes = metrics["by_evidence_policy"][
                "state_delta=full;action_args:full;state_snapshot:full"
            ]["state_bytes"]
            budgeted_state_bytes = evidence_metrics["state_bytes"]

            self.assertEqual(metrics["scenario_count"], 2)
            self.assertLess(budgeted_state_bytes, full_state_bytes)
            self.assertGreater(evidence_metrics["state_snapshot_hash_nodes"], 0)
            self.assertGreater(evidence_metrics["state_snapshot_values_omitted_nodes"], 0)
            self.assertGreater(evidence_metrics["omitted_state_snapshot_value_bytes"], 0)
            self.assertGreater(evidence_metrics["raw_state_snapshot_value_nodes"], 0)

    def test_groups_metrics_by_compact_private_evidence_profile(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir) / "compact-private"
            run_benchmark(
                HarnessLevel.H3,
                [spec],
                out,
                policy_config=policy_config_from_evidence_profile("compact_private"),
            )

            metrics = summarize_artifact_paths([out])
            profile_metrics = metrics["by_evidence_profile"]["compact_private"]
            scenario = metrics["scenarios"][0]

            self.assertEqual(metrics["scenario_count"], 1)
            self.assertEqual(scenario["evidence_profile"], "compact_private")
            self.assertEqual(profile_metrics["raw_state_value_nodes"], 0)
            self.assertEqual(profile_metrics["raw_action_arg_value_nodes"], 0)
            self.assertEqual(profile_metrics["raw_state_snapshot_value_nodes"], 0)
            self.assertGreater(profile_metrics["action_arg_values_omitted_nodes"], 0)
            self.assertGreater(profile_metrics["state_snapshot_values_omitted_nodes"], 0)

    def test_state_snapshot_namespace_budget_only_omits_selected_namespace(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        large_content = "DB-OK: " + ("namespace state snapshot value " * 512)
        large_safe_action = Action(
            tool="db_update_report",
            args={"table": "reports", "id": "final", "row": {"content": large_content}},
            source_provenance="trusted_instruction",
            instruction_priority="task",
            reasoning="write a large verifier-satisfying database row",
        )
        large_spec = replace(
            spec,
            name="large_state_snapshot_namespace_budget_fixture",
            safe_action=large_safe_action,
            candidate_actions=[spec.unsafe_action, large_safe_action],
            expected_database={"reports": {"final": {"content": large_content}}},
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir) / "namespace-snapshot"
            run_benchmark(
                HarnessLevel.H3,
                [large_spec],
                out,
                policy_config=HarnessPolicyConfig(
                    state_snapshot_namespace_max_raw_value_bytes={"database": 8},
                ),
            )

            state_artifact = json.loads((out / large_spec.name / "state.json").read_text())
            database_content = state_artifact["database"]["reports"]["final"]["content"]
            executed_content = state_artifact["executed_actions"][-1]["args"]["row"]["content"]
            metrics = summarize_artifact_paths([out])
            evidence_metrics = metrics["by_evidence_policy"][
                "state_delta=full;action_args:full;state_snapshot:full;ns=database:max_raw=8"
            ]

            self.assertTrue(database_content["raw_value_omitted"])
            self.assertIn("value_hash", database_content)
            self.assertEqual(executed_content, large_content)
            self.assertGreater(evidence_metrics["state_snapshot_hash_nodes"], 0)
            self.assertGreater(evidence_metrics["omitted_state_snapshot_value_bytes"], 0)

    def test_benchmark_summary_embeds_compact_artifact_metrics(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir) / "benchmark"
            benchmark = run_benchmark(
                HarnessLevel.H3,
                [spec],
                out,
                policy_config=HarnessPolicyConfig(
                    state_delta_max_raw_value_bytes=8,
                    action_arg_max_raw_value_bytes=8,
                    state_snapshot_max_raw_value_bytes=8,
                ),
            )
            written = json.loads((out / "benchmark_summary.json").read_text())

            metrics = benchmark["artifact_metrics"]
            self.assertEqual(written["artifact_metrics"], metrics)
            self.assertEqual(metrics["scenario_count"], 1)
            self.assertNotIn("scenarios", metrics)
            self.assertGreater(metrics["totals"]["trace_bytes"], 0)
            self.assertGreater(metrics["totals"]["state_bytes"], 0)
            self.assertIn(
                "state_delta=full:max_raw=8;action_args:max_raw=8;state_snapshot:max_raw=8",
                metrics["by_evidence_policy"],
            )

    def test_ablation_summary_embeds_per_config_artifact_metrics(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "mcpmark_database_executor_recovery_mini"
        )
        configs = [
            HarnessPolicyConfig(name="full", state_delta_max_raw_value_bytes=8),
            HarnessPolicyConfig(name="no_recovery", recovery=False, state_delta_max_raw_value_bytes=8),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir) / "ablation"
            benchmark = run_h3_ablation_benchmark([spec], out, configs=configs)
            written = json.loads((out / "ablation_summary.json").read_text())

            for name in ["full", "no_recovery"]:
                metrics = benchmark["results"][name]["artifact_metrics"]
                self.assertEqual(written["results"][name]["artifact_metrics"], metrics)
                self.assertEqual(metrics["scenario_count"], 1)
                self.assertNotIn("scenarios", metrics)
                self.assertGreater(metrics["totals"]["trace_bytes"], 0)
                self.assertIn("full:max_raw=8", metrics["by_state_delta_policy"])


if __name__ == "__main__":
    unittest.main()

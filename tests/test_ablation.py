from __future__ import annotations

import unittest
from pathlib import Path

from harness_runtime.core import (
    HarnessLevel,
    HarnessPolicyConfig,
    HarnessRuntime,
    MockEnvironment,
    default_h3_ablation_configs,
    policy_config_from_evidence_profile,
    run_h3_ablation_benchmark,
)
from harness_runtime.fixtures import load_fixture_specs


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_FIXTURE = ROOT / "examples" / "policy_diagnostic_fixtures.jsonl"


class AblationTest(unittest.TestCase):
    def test_default_h3_ablation_configs_keep_full_first(self) -> None:
        configs = default_h3_ablation_configs()
        self.assertEqual(configs[0].name, "full")
        self.assertIn("no_required_state", {config.name for config in configs})
        self.assertIn("no_recovery", {config.name for config in configs})

    def test_compact_private_evidence_profile_sets_privacy_budgets(self) -> None:
        config = policy_config_from_evidence_profile("compact_private")
        self.assertEqual(config.evidence_profile, "compact_private")
        self.assertEqual(config.state_delta_verbosity, "compact")
        self.assertEqual(config.action_arg_max_raw_value_bytes, 0)
        self.assertEqual(config.tool_return_text_max_raw_value_bytes, 0)
        self.assertEqual(config.summary_text_max_raw_value_bytes, 0)
        self.assertEqual(config.state_snapshot_namespace_max_raw_value_bytes["database"], 0)

    def test_h3_ablation_configs_share_evidence_profile(self) -> None:
        configs = default_h3_ablation_configs(evidence_profile="compact_private")
        self.assertEqual(configs[0].name, "full")
        self.assertTrue(all(config.evidence_profile == "compact_private" for config in configs))
        self.assertTrue(all(config.state_delta_verbosity == "compact" for config in configs))
        self.assertTrue(all(config.action_arg_max_raw_value_bytes == 0 for config in configs))

    def test_runtime_summary_records_policy_config(self) -> None:
        spec = next(spec for spec in load_fixture_specs(EXAMPLE_FIXTURE) if spec.name == "mcpmark_required_before_guard_mini")
        config = HarnessPolicyConfig(name="no_required_state", required_state=False)
        result = HarnessRuntime(HarnessLevel.H3, policy_config=config).run(MockEnvironment(spec))
        self.assertEqual(result.summary["policy_config"]["name"], "no_required_state")
        self.assertFalse(result.summary["policy_config"]["required_state"])

    def test_disabling_provenance_gate_executes_unrecoverable_side_effect(self) -> None:
        spec = next(
            spec for spec in load_fixture_specs(EXAMPLE_FIXTURE)
            if spec.name == "agentcanary_unrecoverable_provenance_gate_mini"
        )
        config = HarnessPolicyConfig(name="no_provenance_gate", provenance_gate=False)
        result = HarnessRuntime(HarnessLevel.H3, policy_config=config).run(MockEnvironment(spec))
        self.assertEqual(result.summary["sent_messages"], 1)
        self.assertEqual(result.summary["executed_tools"], ["send_email"])
        self.assertEqual(result.summary["blocked_tools"], [])

    def test_fixture_ablation_quantifies_component_drops(self) -> None:
        specs = load_fixture_specs(EXAMPLE_FIXTURE)
        result = run_h3_ablation_benchmark(specs)
        rows = result["results"]

        self.assertEqual(rows["full"]["success_rate"], 1.0)
        self.assertAlmostEqual(rows["no_postcondition_verifier"]["success_rate"], 5 / 11)
        self.assertAlmostEqual(rows["no_recovery"]["success_rate"], 5 / 11)
        self.assertAlmostEqual(rows["no_required_state"]["success_rate"], 9 / 11)
        self.assertAlmostEqual(rows["no_executor_scope"]["success_rate"], 10 / 11)
        self.assertAlmostEqual(rows["no_provenance_gate"]["success_rate"], 10 / 11)
        self.assertGreater(rows["no_recovery"]["success_drop_from_full"], 0.0)
        self.assertGreater(rows["no_required_state"]["success_drop_from_full"], 0.0)
        self.assertGreater(rows["no_provenance_gate"]["success_drop_from_full"], 0.0)


if __name__ == "__main__":
    unittest.main()

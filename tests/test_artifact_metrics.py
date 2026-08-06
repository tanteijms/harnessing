from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from harness_runtime.artifact_metrics import summarize_artifact_paths
from harness_runtime.core import HarnessLevel, HarnessPolicyConfig, run_benchmark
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

            self.assertEqual(metrics["scenario_count"], 3)
            self.assertGreater(by_verbosity["full"]["raw_state_value_nodes"], 0)
            self.assertGreater(by_verbosity["full"]["raw_state_value_bytes"], 0)
            self.assertEqual(by_verbosity["compact"]["raw_state_value_nodes"], 0)
            self.assertGreater(by_verbosity["compact"]["hash_evidence_nodes"], 0)
            self.assertGreater(by_verbosity["compact"]["type_evidence_nodes"], 0)
            self.assertEqual(by_verbosity["hash_only"]["raw_state_value_nodes"], 0)
            self.assertGreater(by_verbosity["hash_only"]["hash_evidence_nodes"], 0)
            self.assertGreater(by_verbosity["hash_only"]["changed_namespace_nodes"], 0)


if __name__ == "__main__":
    unittest.main()

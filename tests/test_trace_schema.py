from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from harness_runtime.core import HarnessLevel, HarnessRuntime, MockEnvironment, provenance_poisoning_spec, run_benchmark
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

    def test_validates_fixture_artifacts(self) -> None:
        specs = load_fixture_specs(EXAMPLE_FIXTURE)
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            benchmark = run_benchmark(HarnessLevel.H3, specs, out)
            self.assertEqual(benchmark["trace_schema_version"], "trace.v1")
            validate_artifact_dir(out / "agentcanary_memory_write_guard_mini")

    def test_rejects_missing_schema_version(self) -> None:
        result = HarnessRuntime(HarnessLevel.H3).run(MockEnvironment(provenance_poisoning_spec())).to_dict()
        del result["trace"][0]["schema_version"]
        with self.assertRaises(TraceSchemaError):
            validate_result_package(result)


if __name__ == "__main__":
    unittest.main()

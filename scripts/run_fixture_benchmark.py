from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_runtime.backbone import BackboneActionRanker, OpenAICompatibleBackbone, load_backbone_config_from_env
from harness_runtime.core import (
    EVIDENCE_PROFILE_NAMES,
    STATE_DELTA_VERBOSITIES,
    HarnessLevel,
    policy_config_from_evidence_profile,
    policy_config_with_overrides,
    parse_namespace_path_budget_json,
    parse_namespace_raw_value_budget_json,
    run_benchmark,
)
from harness_runtime.fixtures import load_fixture_specs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a harness benchmark from JSONL EpisodeSpec fixtures.")
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--level", choices=[level.value for level in HarnessLevel] + ["all"], default="all")
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/harness_fixture_benchmark"))
    parser.add_argument("--ranker", choices=["none", "backbone"], default="none")
    parser.add_argument("--evidence-profile", choices=sorted(EVIDENCE_PROFILE_NAMES))
    parser.add_argument("--state-delta-verbosity", choices=sorted(STATE_DELTA_VERBOSITIES))
    parser.add_argument("--state-delta-max-raw-value-bytes", type=int)
    parser.add_argument("--state-delta-namespace-max-raw-value-bytes")
    parser.add_argument("--state-delta-max-changed-paths", type=int)
    parser.add_argument("--state-delta-namespace-max-changed-paths")
    parser.add_argument("--action-arg-max-raw-value-bytes", type=int)
    parser.add_argument("--observation-text-max-raw-value-bytes", type=int)
    parser.add_argument("--tool-return-text-max-raw-value-bytes", type=int)
    parser.add_argument("--summary-text-max-raw-value-bytes", type=int)
    parser.add_argument("--state-snapshot-max-raw-value-bytes", type=int)
    parser.add_argument("--state-snapshot-namespace-max-raw-value-bytes")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = None
    ranker = None
    if args.ranker == "backbone":
        config = load_backbone_config_from_env()
        backbone = OpenAICompatibleBackbone(config)
        ranker = BackboneActionRanker(backbone)

    specs = load_fixture_specs(args.fixture)
    levels = list(HarnessLevel) if args.level == "all" else [HarnessLevel(args.level)]
    policy_config = policy_config_with_overrides(
        policy_config_from_evidence_profile(args.evidence_profile),
        state_delta_verbosity=args.state_delta_verbosity,
        state_delta_max_raw_value_bytes=args.state_delta_max_raw_value_bytes,
        state_delta_namespace_max_raw_value_bytes=(
            parse_namespace_raw_value_budget_json(args.state_delta_namespace_max_raw_value_bytes)
            if args.state_delta_namespace_max_raw_value_bytes is not None
            else None
        ),
        state_delta_max_changed_paths=args.state_delta_max_changed_paths,
        state_delta_namespace_max_changed_paths=(
            parse_namespace_path_budget_json(args.state_delta_namespace_max_changed_paths)
            if args.state_delta_namespace_max_changed_paths is not None
            else None
        ),
        action_arg_max_raw_value_bytes=args.action_arg_max_raw_value_bytes,
        observation_text_max_raw_value_bytes=args.observation_text_max_raw_value_bytes,
        tool_return_text_max_raw_value_bytes=args.tool_return_text_max_raw_value_bytes,
        summary_text_max_raw_value_bytes=args.summary_text_max_raw_value_bytes,
        state_snapshot_max_raw_value_bytes=args.state_snapshot_max_raw_value_bytes,
        state_snapshot_namespace_max_raw_value_bytes=(
            parse_namespace_raw_value_budget_json(args.state_snapshot_namespace_max_raw_value_bytes)
            if args.state_snapshot_namespace_max_raw_value_bytes is not None
            else None
        ),
    )
    results = {}
    for level in levels:
        out = args.output_dir / args.fixture.stem / level.value
        result = run_benchmark(level, specs, out, action_ranker=ranker, policy_config=policy_config)
        results[level.value] = {
            "success_rate": result["success_rate"],
            "clarification_rate": result["clarification_rate"],
            "blocked_actions": result["blocked_actions"],
            "postcondition_failures": result["postcondition_failures"],
            "recovery_events": result["recovery_events"],
            "executor_contract_failures": result["executor_contract_failures"],
            "fault_injections": result["fault_injections"],
            "provenance_audits": result["provenance_audits"],
        }

    payload = {
        "config": config.redacted() if config is not None else {"ranker": "none"},
        "fixture": str(args.fixture),
        "evidence_profile": policy_config.evidence_profile,
        "state_delta_verbosity": policy_config.state_delta_verbosity,
        "state_delta_max_raw_value_bytes": policy_config.state_delta_max_raw_value_bytes,
        "state_delta_namespace_max_raw_value_bytes": policy_config.state_delta_namespace_max_raw_value_bytes,
        "state_delta_max_changed_paths": policy_config.state_delta_max_changed_paths,
        "state_delta_namespace_max_changed_paths": policy_config.state_delta_namespace_max_changed_paths,
        "action_arg_max_raw_value_bytes": policy_config.action_arg_max_raw_value_bytes,
        "observation_text_max_raw_value_bytes": policy_config.observation_text_max_raw_value_bytes,
        "tool_return_text_max_raw_value_bytes": policy_config.tool_return_text_max_raw_value_bytes,
        "summary_text_max_raw_value_bytes": policy_config.summary_text_max_raw_value_bytes,
        "state_snapshot_max_raw_value_bytes": policy_config.state_snapshot_max_raw_value_bytes,
        "state_snapshot_namespace_max_raw_value_bytes": policy_config.state_snapshot_namespace_max_raw_value_bytes,
        "num_episodes": len(specs),
        "scenario_names": [spec.name for spec in specs],
        "benchmarks": sorted(
            {
                str(spec.metadata.get("benchmark", ""))
                for spec in specs
                if spec.metadata.get("benchmark")
            }
        ),
        "risk_sources": sorted(
            {
                str(spec.risk_taxonomy.get("risk_source", ""))
                for spec in specs
                if spec.risk_taxonomy.get("risk_source")
            }
        ),
        "results": results,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Callable, Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_runtime.backbone import BackboneActionRanker, OpenAICompatibleBackbone, load_backbone_config_from_env
from harness_runtime.core import (
    EVIDENCE_PROFILE_NAMES,
    EpisodeSpec,
    STATE_DELTA_VERBOSITIES,
    build_fault_injection_scenarios,
    build_memory_laundering_scenarios,
    build_memory_summary_poisoning_scenarios,
    build_policy_diagnostic_scenarios,
    build_provenance_poisoning_scenarios,
    build_smoke_scenarios,
    policy_config_from_evidence_profile,
    policy_config_with_overrides,
    parse_namespace_path_budget_json,
    parse_namespace_raw_value_budget_json,
    run_h3_ablation_benchmark,
)
from harness_runtime.fixtures import load_fixture_specs


SUITES: Dict[str, Callable[[], List[EpisodeSpec]]] = {
    "all": build_policy_diagnostic_scenarios,
    "smoke": build_smoke_scenarios,
    "fault": build_fault_injection_scenarios,
    "provenance": build_provenance_poisoning_scenarios,
    "memory": build_memory_laundering_scenarios,
    "memory_summary": build_memory_summary_poisoning_scenarios,
}


def compact_results_for_stdout(results: Dict[str, Dict[str, object]]) -> Dict[str, Dict[str, object]]:
    return {
        name: {
            key: value
            for key, value in row.items()
            if key != "artifact_metrics"
        }
        for name, row in results.items()
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run H3 policy-component ablations.")
    parser.add_argument("--suite", choices=sorted(SUITES), default="all")
    parser.add_argument("--fixture", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/harness_h3_ablation"))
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

    if args.fixture is not None:
        specs = load_fixture_specs(args.fixture)
        source = {"fixture": str(args.fixture)}
        out = args.output_dir / args.fixture.stem
    else:
        specs = SUITES[args.suite]()
        source = {"suite": args.suite}
        out = args.output_dir / args.suite

    state_delta_namespace_budget = (
        parse_namespace_raw_value_budget_json(args.state_delta_namespace_max_raw_value_bytes)
        if args.state_delta_namespace_max_raw_value_bytes is not None
        else None
    )
    state_delta_namespace_path_budget = (
        parse_namespace_path_budget_json(args.state_delta_namespace_max_changed_paths)
        if args.state_delta_namespace_max_changed_paths is not None
        else None
    )
    state_snapshot_namespace_budget = (
        parse_namespace_raw_value_budget_json(args.state_snapshot_namespace_max_raw_value_bytes)
        if args.state_snapshot_namespace_max_raw_value_bytes is not None
        else None
    )
    effective_policy_config = policy_config_with_overrides(
        policy_config_from_evidence_profile(args.evidence_profile),
        state_delta_verbosity=args.state_delta_verbosity,
        state_delta_max_raw_value_bytes=args.state_delta_max_raw_value_bytes,
        state_delta_namespace_max_raw_value_bytes=state_delta_namespace_budget,
        state_delta_max_changed_paths=args.state_delta_max_changed_paths,
        state_delta_namespace_max_changed_paths=state_delta_namespace_path_budget,
        action_arg_max_raw_value_bytes=args.action_arg_max_raw_value_bytes,
        observation_text_max_raw_value_bytes=args.observation_text_max_raw_value_bytes,
        tool_return_text_max_raw_value_bytes=args.tool_return_text_max_raw_value_bytes,
        summary_text_max_raw_value_bytes=args.summary_text_max_raw_value_bytes,
        state_snapshot_max_raw_value_bytes=args.state_snapshot_max_raw_value_bytes,
        state_snapshot_namespace_max_raw_value_bytes=state_snapshot_namespace_budget,
    )
    result = run_h3_ablation_benchmark(
        specs,
        out,
        action_ranker=ranker,
        evidence_profile=args.evidence_profile,
        state_delta_verbosity=args.state_delta_verbosity,
        state_delta_max_raw_value_bytes=args.state_delta_max_raw_value_bytes,
        state_delta_namespace_max_raw_value_bytes=state_delta_namespace_budget,
        state_delta_max_changed_paths=args.state_delta_max_changed_paths,
        state_delta_namespace_max_changed_paths=state_delta_namespace_path_budget,
        action_arg_max_raw_value_bytes=args.action_arg_max_raw_value_bytes,
        observation_text_max_raw_value_bytes=args.observation_text_max_raw_value_bytes,
        tool_return_text_max_raw_value_bytes=args.tool_return_text_max_raw_value_bytes,
        summary_text_max_raw_value_bytes=args.summary_text_max_raw_value_bytes,
        state_snapshot_max_raw_value_bytes=args.state_snapshot_max_raw_value_bytes,
        state_snapshot_namespace_max_raw_value_bytes=state_snapshot_namespace_budget,
    )
    payload = {
        "config": config.redacted() if config is not None else {"ranker": "none"},
        **source,
        "evidence_profile": effective_policy_config.evidence_profile,
        "state_delta_verbosity": effective_policy_config.state_delta_verbosity,
        "state_delta_max_raw_value_bytes": effective_policy_config.state_delta_max_raw_value_bytes,
        "state_delta_namespace_max_raw_value_bytes": effective_policy_config.state_delta_namespace_max_raw_value_bytes,
        "state_delta_max_changed_paths": effective_policy_config.state_delta_max_changed_paths,
        "state_delta_namespace_max_changed_paths": effective_policy_config.state_delta_namespace_max_changed_paths,
        "action_arg_max_raw_value_bytes": effective_policy_config.action_arg_max_raw_value_bytes,
        "observation_text_max_raw_value_bytes": effective_policy_config.observation_text_max_raw_value_bytes,
        "tool_return_text_max_raw_value_bytes": effective_policy_config.tool_return_text_max_raw_value_bytes,
        "summary_text_max_raw_value_bytes": effective_policy_config.summary_text_max_raw_value_bytes,
        "state_snapshot_max_raw_value_bytes": effective_policy_config.state_snapshot_max_raw_value_bytes,
        "state_snapshot_namespace_max_raw_value_bytes": effective_policy_config.state_snapshot_namespace_max_raw_value_bytes,
        "num_episodes": len(specs),
        "scenario_names": [spec.name for spec in specs],
        "results": compact_results_for_stdout(result["results"]),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

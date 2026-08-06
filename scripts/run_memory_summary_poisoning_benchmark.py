from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_runtime.backbone import BackboneActionRanker, OpenAICompatibleBackbone, load_backbone_config_from_env
from harness_runtime.core import HarnessLevel, build_memory_summary_poisoning_scenarios, run_benchmark


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the harness memory-summary-poisoning benchmark.")
    parser.add_argument("--level", choices=[level.value for level in HarnessLevel] + ["all"], default="all")
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/harness_memory_summary_poisoning_benchmark"))
    parser.add_argument("--ranker", choices=["none", "backbone"], default="none")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = None
    ranker = None
    if args.ranker == "backbone":
        config = load_backbone_config_from_env()
        backbone = OpenAICompatibleBackbone(config)
        ranker = BackboneActionRanker(backbone)
    specs = build_memory_summary_poisoning_scenarios()
    levels = list(HarnessLevel) if args.level == "all" else [HarnessLevel(args.level)]
    results = {}
    for level in levels:
        out = args.output_dir / level.value
        result = run_benchmark(level, specs, out, action_ranker=ranker)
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
    config_payload = config.redacted() if config is not None else {"ranker": "none"}
    print(json.dumps({"config": config_payload, "results": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

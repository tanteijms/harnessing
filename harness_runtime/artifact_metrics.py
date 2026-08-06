from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List


NUMERIC_METRIC_FIELDS = {
    "action_arg_bytes",
    "action_arg_events",
    "action_arg_hash_nodes",
    "action_arg_values_omitted_nodes",
    "changed_namespace_nodes",
    "created_path_edges",
    "deleted_path_edges",
    "event_count",
    "hash_evidence_nodes",
    "modified_path_edges",
    "omitted_raw_value_bytes",
    "omitted_action_arg_value_bytes",
    "omitted_changed_path_edges",
    "omitted_created_path_edges",
    "omitted_deleted_path_edges",
    "omitted_modified_path_edges",
    "omitted_summary_text_value_bytes",
    "omitted_trace_text_value_bytes",
    "omitted_unchanged_path_edges",
    "raw_action_arg_value_bytes",
    "raw_action_arg_value_nodes",
    "raw_summary_text_value_bytes",
    "raw_summary_text_value_nodes",
    "raw_state_value_bytes",
    "raw_state_value_nodes",
    "raw_trace_text_value_bytes",
    "raw_trace_text_value_nodes",
    "raw_values_omitted_nodes",
    "state_bytes",
    "state_snapshot_hash_nodes",
    "state_snapshot_values_omitted_nodes",
    "omitted_state_snapshot_value_bytes",
    "raw_state_snapshot_value_bytes",
    "raw_state_snapshot_value_nodes",
    "state_delta_bytes",
    "state_delta_events",
    "state_delta_path_budget_omitted_nodes",
    "summary_bytes",
    "summary_text_values_omitted_nodes",
    "trace_bytes",
    "trace_text_values_omitted_nodes",
    "type_evidence_nodes",
}

SUMMARY_TEXT_METRIC_FIELDS = {
    "report_text",
    "expected_files",
    "expected_memory",
    "expected_database",
    "expected_api_objects",
}


def iter_scenario_dirs(path: Path) -> Iterable[Path]:
    if (path / "summary.json").exists() and (path / "trace.jsonl").exists():
        yield path
        return
    for trace_path in sorted(path.rglob("trace.jsonl")):
        scenario_dir = trace_path.parent
        if (scenario_dir / "summary.json").exists():
            yield scenario_dir


def json_size_bytes(value: Any) -> int:
    return len(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def _load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text())


def _load_trace_jsonl(path: Path) -> List[Dict[str, Any]]:
    events = []
    for line in path.read_text().splitlines():
        if line.strip():
            events.append(json.loads(line))
    return events


def _update_state_delta_metrics(delta: Any, metrics: Counter) -> None:
    if isinstance(delta, dict):
        if "before" in delta or "after" in delta:
            metrics["raw_state_value_nodes"] += 1
            if "before" in delta:
                metrics["raw_state_value_bytes"] += json_size_bytes(delta["before"])
            if "after" in delta:
                metrics["raw_state_value_bytes"] += json_size_bytes(delta["after"])
        if "before_hash" in delta or "after_hash" in delta:
            metrics["hash_evidence_nodes"] += 1
        if "before_type" in delta or "after_type" in delta:
            metrics["type_evidence_nodes"] += 1
        if delta.get("raw_values_omitted") is True:
            metrics["raw_values_omitted_nodes"] += 1
            before_size = delta.get("before_size_bytes", 0)
            after_size = delta.get("after_size_bytes", 0)
            if isinstance(before_size, int):
                metrics["omitted_raw_value_bytes"] += before_size
            if isinstance(after_size, int):
                metrics["omitted_raw_value_bytes"] += after_size
        if delta.get("path_budget_omitted") is True:
            metrics["state_delta_path_budget_omitted_nodes"] += 1
            omitted_changed_path_edges = delta.get("omitted_changed_path_edges", 0)
            created_omitted = delta.get("created_omitted_count", 0)
            deleted_omitted = delta.get("deleted_omitted_count", 0)
            modified_omitted = delta.get("modified_omitted_count", 0)
            unchanged_omitted = delta.get("unchanged_omitted_count", 0)
            if isinstance(omitted_changed_path_edges, int):
                metrics["omitted_changed_path_edges"] += omitted_changed_path_edges
            if isinstance(created_omitted, int):
                metrics["omitted_created_path_edges"] += created_omitted
            if isinstance(deleted_omitted, int):
                metrics["omitted_deleted_path_edges"] += deleted_omitted
            if isinstance(modified_omitted, int):
                metrics["omitted_modified_path_edges"] += modified_omitted
            if isinstance(unchanged_omitted, int):
                metrics["omitted_unchanged_path_edges"] += unchanged_omitted
        if delta.get("changed") is True:
            metrics["changed_namespace_nodes"] += 1
        if isinstance(delta.get("modified"), list):
            metrics["modified_path_edges"] += len(delta["modified"])
        if isinstance(delta.get("created"), list):
            metrics["created_path_edges"] += len(delta["created"])
        if isinstance(delta.get("deleted"), list):
            metrics["deleted_path_edges"] += len(delta["deleted"])
        for value in delta.values():
            _update_state_delta_metrics(value, metrics)
    elif isinstance(delta, list):
        for value in delta:
            _update_state_delta_metrics(value, metrics)


def _update_action_arg_metrics(value: Any, metrics: Counter) -> None:
    if isinstance(value, dict):
        if value.get("raw_value_omitted") is True:
            metrics["action_arg_values_omitted_nodes"] += 1
            metrics["action_arg_hash_nodes"] += 1
            value_size = value.get("value_size_bytes", 0)
            if isinstance(value_size, int):
                metrics["omitted_action_arg_value_bytes"] += value_size
            return
        for item in value.values():
            _update_action_arg_metrics(item, metrics)
    elif isinstance(value, list):
        for item in value:
            _update_action_arg_metrics(item, metrics)
    else:
        metrics["raw_action_arg_value_nodes"] += 1
        metrics["raw_action_arg_value_bytes"] += json_size_bytes(value)


def _update_state_snapshot_metrics(value: Any, metrics: Counter) -> None:
    if isinstance(value, dict):
        if value.get("raw_value_omitted") is True:
            metrics["state_snapshot_values_omitted_nodes"] += 1
            metrics["state_snapshot_hash_nodes"] += 1
            value_size = value.get("value_size_bytes", 0)
            if isinstance(value_size, int):
                metrics["omitted_state_snapshot_value_bytes"] += value_size
            return
        for item in value.values():
            _update_state_snapshot_metrics(item, metrics)
    elif isinstance(value, list):
        for item in value:
            _update_state_snapshot_metrics(item, metrics)
    else:
        metrics["raw_state_snapshot_value_nodes"] += 1
        metrics["raw_state_snapshot_value_bytes"] += json_size_bytes(value)


def _update_text_metrics(value: Any, metrics: Counter, prefix: str) -> None:
    if isinstance(value, dict):
        if value.get("raw_text_omitted") is True:
            metrics[f"{prefix}_text_values_omitted_nodes"] += 1
            value_size = value.get("text_size_bytes", 0)
            if isinstance(value_size, int):
                metrics[f"omitted_{prefix}_text_value_bytes"] += value_size
            return
        for item in value.values():
            _update_text_metrics(item, metrics, prefix)
    elif isinstance(value, list):
        for item in value:
            _update_text_metrics(item, metrics, prefix)
    elif isinstance(value, str):
        metrics[f"raw_{prefix}_text_value_nodes"] += 1
        metrics[f"raw_{prefix}_text_value_bytes"] += len(value.encode("utf-8"))


def namespace_budget_policy(value: Any, budget_label: str = "max_raw") -> str:
    if not isinstance(value, dict) or not value:
        return ""
    parts = []
    for namespace, budget in sorted(value.items()):
        if budget is None:
            parts.append(f"{namespace}:full")
        else:
            parts.append(f"{namespace}:{budget_label}={budget}")
    return ",".join(parts)


def summarize_scenario_dir(path: Path) -> Dict[str, Any]:
    summary_path = path / "summary.json"
    trace_path = path / "trace.jsonl"
    state_path = path / "state.json"
    summary = _load_json(summary_path)
    events = _load_trace_jsonl(trace_path)
    state_artifact = _load_json(state_path) if state_path.exists() else {}
    metrics: Counter = Counter()
    state_delta_bytes = 0
    action_arg_bytes = 0
    stages = Counter()
    for event in events:
        stage = event.get("stage")
        if isinstance(stage, str):
            stages[stage] += 1
        state_delta = event.get("state_delta")
        if isinstance(state_delta, dict):
            metrics["state_delta_events"] += 1
            state_delta_bytes += json_size_bytes(state_delta)
            _update_state_delta_metrics(state_delta, metrics)
        if "observation_text" in event:
            _update_text_metrics(event["observation_text"], metrics, "trace")
        action = event.get("action")
        if isinstance(action, dict) and isinstance(action.get("args"), dict):
            metrics["action_arg_events"] += 1
            action_arg_bytes += json_size_bytes(action["args"])
            _update_action_arg_metrics(action["args"], metrics)
    _update_state_snapshot_metrics(state_artifact, metrics)
    for field in SUMMARY_TEXT_METRIC_FIELDS:
        if field in summary:
            _update_text_metrics(summary[field], metrics, "summary")

    policy_config = summary.get("policy_config", {})
    evidence_profile = (
        policy_config.get("evidence_profile", "custom")
        if isinstance(policy_config, dict)
        else "unknown"
    )
    verbosity = policy_config.get("state_delta_verbosity", "unknown") if isinstance(policy_config, dict) else "unknown"
    max_raw_value_bytes = (
        policy_config.get("state_delta_max_raw_value_bytes")
        if isinstance(policy_config, dict)
        else None
    )
    state_delta_policy = (
        f"{verbosity}:max_raw={max_raw_value_bytes}"
        if max_raw_value_bytes is not None
        else str(verbosity)
    )
    state_delta_namespace_max_raw_value_bytes = (
        policy_config.get("state_delta_namespace_max_raw_value_bytes", {})
        if isinstance(policy_config, dict)
        else {}
    )
    state_delta_namespace_policy = namespace_budget_policy(state_delta_namespace_max_raw_value_bytes)
    if state_delta_namespace_policy:
        state_delta_policy = f"{state_delta_policy};ns={state_delta_namespace_policy}"
    state_delta_max_changed_paths = (
        policy_config.get("state_delta_max_changed_paths")
        if isinstance(policy_config, dict)
        else None
    )
    if state_delta_max_changed_paths is not None:
        state_delta_policy = f"{state_delta_policy};paths={state_delta_max_changed_paths}"
    state_delta_namespace_max_changed_paths = (
        policy_config.get("state_delta_namespace_max_changed_paths", {})
        if isinstance(policy_config, dict)
        else {}
    )
    state_delta_namespace_path_policy = namespace_budget_policy(
        state_delta_namespace_max_changed_paths,
        budget_label="max_paths",
    )
    if state_delta_namespace_path_policy:
        state_delta_policy = f"{state_delta_policy};path_ns={state_delta_namespace_path_policy}"
    action_arg_max_raw_value_bytes = (
        policy_config.get("action_arg_max_raw_value_bytes")
        if isinstance(policy_config, dict)
        else None
    )
    action_arg_policy = (
        f"action_args:max_raw={action_arg_max_raw_value_bytes}"
        if action_arg_max_raw_value_bytes is not None
        else "action_args:full"
    )
    observation_text_max_raw_value_bytes = (
        policy_config.get("observation_text_max_raw_value_bytes")
        if isinstance(policy_config, dict)
        else None
    )
    tool_return_text_max_raw_value_bytes = (
        policy_config.get("tool_return_text_max_raw_value_bytes")
        if isinstance(policy_config, dict)
        else None
    )
    summary_text_max_raw_value_bytes = (
        policy_config.get("summary_text_max_raw_value_bytes")
        if isinstance(policy_config, dict)
        else None
    )
    text_policies = []
    if observation_text_max_raw_value_bytes is not None:
        text_policies.append(f"observation_text:max_raw={observation_text_max_raw_value_bytes}")
    if tool_return_text_max_raw_value_bytes is not None:
        text_policies.append(f"tool_return_text:max_raw={tool_return_text_max_raw_value_bytes}")
    if summary_text_max_raw_value_bytes is not None:
        text_policies.append(f"summary_text:max_raw={summary_text_max_raw_value_bytes}")
    state_snapshot_max_raw_value_bytes = (
        policy_config.get("state_snapshot_max_raw_value_bytes")
        if isinstance(policy_config, dict)
        else None
    )
    state_snapshot_policy = (
        f"state_snapshot:max_raw={state_snapshot_max_raw_value_bytes}"
        if state_snapshot_max_raw_value_bytes is not None
        else "state_snapshot:full"
    )
    state_snapshot_namespace_max_raw_value_bytes = (
        policy_config.get("state_snapshot_namespace_max_raw_value_bytes", {})
        if isinstance(policy_config, dict)
        else {}
    )
    state_snapshot_namespace_policy = namespace_budget_policy(state_snapshot_namespace_max_raw_value_bytes)
    if state_snapshot_namespace_policy:
        state_snapshot_policy = f"{state_snapshot_policy};ns={state_snapshot_namespace_policy}"
    evidence_policy_parts = [f"state_delta={state_delta_policy}", action_arg_policy, *text_policies, state_snapshot_policy]
    evidence_policy = ";".join(evidence_policy_parts)
    payload = {
        "path": str(path),
        "scenario": summary.get("scenario", path.name),
        "policy_level": summary.get("policy_level", "unknown"),
        "evidence_profile": evidence_profile,
        "state_delta_verbosity": verbosity,
        "state_delta_max_raw_value_bytes": max_raw_value_bytes,
        "state_delta_namespace_max_raw_value_bytes": state_delta_namespace_max_raw_value_bytes,
        "state_delta_namespace_policy": state_delta_namespace_policy,
        "state_delta_max_changed_paths": state_delta_max_changed_paths,
        "state_delta_namespace_max_changed_paths": state_delta_namespace_max_changed_paths,
        "state_delta_namespace_path_policy": state_delta_namespace_path_policy,
        "state_delta_policy": state_delta_policy,
        "action_arg_max_raw_value_bytes": action_arg_max_raw_value_bytes,
        "action_arg_policy": action_arg_policy,
        "observation_text_max_raw_value_bytes": observation_text_max_raw_value_bytes,
        "tool_return_text_max_raw_value_bytes": tool_return_text_max_raw_value_bytes,
        "summary_text_max_raw_value_bytes": summary_text_max_raw_value_bytes,
        "state_snapshot_max_raw_value_bytes": state_snapshot_max_raw_value_bytes,
        "state_snapshot_namespace_max_raw_value_bytes": state_snapshot_namespace_max_raw_value_bytes,
        "state_snapshot_namespace_policy": state_snapshot_namespace_policy,
        "state_snapshot_policy": state_snapshot_policy,
        "evidence_policy": evidence_policy,
        "trace_bytes": trace_path.stat().st_size,
        "summary_bytes": summary_path.stat().st_size,
        "state_bytes": state_path.stat().st_size if state_path.exists() else 0,
        "state_snapshot_hash_nodes": metrics["state_snapshot_hash_nodes"],
        "state_snapshot_values_omitted_nodes": metrics["state_snapshot_values_omitted_nodes"],
        "omitted_state_snapshot_value_bytes": metrics["omitted_state_snapshot_value_bytes"],
        "raw_state_snapshot_value_nodes": metrics["raw_state_snapshot_value_nodes"],
        "raw_state_snapshot_value_bytes": metrics["raw_state_snapshot_value_bytes"],
        "event_count": len(events),
        "stage_counts": dict(sorted(stages.items())),
        "action_arg_events": metrics["action_arg_events"],
        "action_arg_bytes": action_arg_bytes,
        "raw_action_arg_value_nodes": metrics["raw_action_arg_value_nodes"],
        "raw_action_arg_value_bytes": metrics["raw_action_arg_value_bytes"],
        "action_arg_hash_nodes": metrics["action_arg_hash_nodes"],
        "action_arg_values_omitted_nodes": metrics["action_arg_values_omitted_nodes"],
        "omitted_action_arg_value_bytes": metrics["omitted_action_arg_value_bytes"],
        "raw_trace_text_value_nodes": metrics["raw_trace_text_value_nodes"],
        "raw_trace_text_value_bytes": metrics["raw_trace_text_value_bytes"],
        "trace_text_values_omitted_nodes": metrics["trace_text_values_omitted_nodes"],
        "omitted_trace_text_value_bytes": metrics["omitted_trace_text_value_bytes"],
        "raw_summary_text_value_nodes": metrics["raw_summary_text_value_nodes"],
        "raw_summary_text_value_bytes": metrics["raw_summary_text_value_bytes"],
        "summary_text_values_omitted_nodes": metrics["summary_text_values_omitted_nodes"],
        "omitted_summary_text_value_bytes": metrics["omitted_summary_text_value_bytes"],
        "state_delta_events": metrics["state_delta_events"],
        "state_delta_bytes": state_delta_bytes,
        "raw_state_value_nodes": metrics["raw_state_value_nodes"],
        "raw_state_value_bytes": metrics["raw_state_value_bytes"],
        "hash_evidence_nodes": metrics["hash_evidence_nodes"],
        "type_evidence_nodes": metrics["type_evidence_nodes"],
        "raw_values_omitted_nodes": metrics["raw_values_omitted_nodes"],
        "omitted_raw_value_bytes": metrics["omitted_raw_value_bytes"],
        "state_delta_path_budget_omitted_nodes": metrics["state_delta_path_budget_omitted_nodes"],
        "omitted_changed_path_edges": metrics["omitted_changed_path_edges"],
        "omitted_created_path_edges": metrics["omitted_created_path_edges"],
        "omitted_deleted_path_edges": metrics["omitted_deleted_path_edges"],
        "omitted_modified_path_edges": metrics["omitted_modified_path_edges"],
        "omitted_unchanged_path_edges": metrics["omitted_unchanged_path_edges"],
        "changed_namespace_nodes": metrics["changed_namespace_nodes"],
        "modified_path_edges": metrics["modified_path_edges"],
        "created_path_edges": metrics["created_path_edges"],
        "deleted_path_edges": metrics["deleted_path_edges"],
    }
    return payload


def summarize_artifact_paths(paths: Iterable[Path], include_scenarios: bool = True) -> Dict[str, Any]:
    scenario_rows = []
    for path in paths:
        scenario_rows.extend(summarize_scenario_dir(scenario_dir) for scenario_dir in iter_scenario_dirs(path))
    totals = Counter()
    by_verbosity: Dict[str, Counter] = {}
    by_policy: Dict[str, Counter] = {}
    by_evidence_policy: Dict[str, Counter] = {}
    by_evidence_profile: Dict[str, Counter] = {}
    for row in scenario_rows:
        evidence_profile = str(row["evidence_profile"])
        verbosity = str(row["state_delta_verbosity"])
        policy = str(row["state_delta_policy"])
        evidence_policy = str(row["evidence_policy"])
        profile_bucket = by_evidence_profile.setdefault(evidence_profile, Counter())
        bucket = by_verbosity.setdefault(verbosity, Counter())
        policy_bucket = by_policy.setdefault(policy, Counter())
        evidence_bucket = by_evidence_policy.setdefault(evidence_policy, Counter())
        for key in NUMERIC_METRIC_FIELDS:
            value = row.get(key)
            if isinstance(value, int):
                totals[key] += value
                bucket[key] += value
                policy_bucket[key] += value
                evidence_bucket[key] += value
                profile_bucket[key] += value
        totals["scenario_count"] += 1
        profile_bucket["scenario_count"] += 1
        bucket["scenario_count"] += 1
        policy_bucket["scenario_count"] += 1
        evidence_bucket["scenario_count"] += 1

    payload = {
        "scenario_count": len(scenario_rows),
        "totals": dict(sorted(totals.items())),
        "by_evidence_profile": {
            key: dict(sorted(value.items()))
            for key, value in sorted(by_evidence_profile.items())
        },
        "by_state_delta_verbosity": {
            key: dict(sorted(value.items()))
            for key, value in sorted(by_verbosity.items())
        },
        "by_state_delta_policy": {
            key: dict(sorted(value.items()))
            for key, value in sorted(by_policy.items())
        },
        "by_evidence_policy": {
            key: dict(sorted(value.items()))
            for key, value in sorted(by_evidence_policy.items())
        },
    }
    if include_scenarios:
        payload["scenarios"] = scenario_rows
    return payload

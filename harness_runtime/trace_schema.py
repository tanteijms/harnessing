from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List

from .core import (
    EVIDENCE_PROFILE_NAMES,
    STATE_ARTIFACT_NAMESPACES,
    STATE_DELTA_NAMESPACES,
    STATE_DELTA_VERBOSITIES,
    TRACE_SCHEMA_VERSION,
    HarnessResult,
)


KNOWN_COMPONENTS = {
    "contract",
    "context",
    "control_plane",
    "evidence",
    "executor",
    "observation",
    "provenance",
    "recovery",
    "runtime",
    "verification",
}

KNOWN_STAGES = {
    "context_compile",
    "execute",
    "fault_injection",
    "gate",
    "observe",
    "postcondition",
    "provenance_audit",
    "recovery",
    "tool_contract",
}

ACTION_STAGES = {
    "context_compile",
    "execute",
    "fault_injection",
    "gate",
    "postcondition",
    "recovery",
    "tool_contract",
}

BLOCKED_STAGES = {"context_compile", "gate", "tool_contract"}

POLICY_CONFIG_BOOL_FIELDS = {
    "isolate_context",
    "tool_gate",
    "provenance_audit",
    "provenance_gate",
    "executor_scope",
    "required_state",
    "postcondition_verifier",
    "recovery",
}


class TraceSchemaError(ValueError):
    pass


def _type_name(expected_type: Any) -> str:
    if isinstance(expected_type, tuple):
        return " or ".join(item.__name__ for item in expected_type)
    return expected_type.__name__


def _require(data: Dict[str, Any], key: str, expected_type: Any, source: str) -> Any:
    value = data.get(key)
    if not isinstance(value, expected_type):
        raise TraceSchemaError(f"{source}: field {key!r} must be {_type_name(expected_type)}")
    return value


def _is_json_value(value: Any) -> bool:
    if value is None or isinstance(value, (str, int, float, bool)):
        return True
    if isinstance(value, list):
        return all(_is_json_value(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _is_json_value(item) for key, item in value.items())
    return False


def validate_state_constraints(value: Any, source: str) -> None:
    if not isinstance(value, list):
        raise TraceSchemaError(f"{source}: state constraints must be a list")
    for idx, constraint in enumerate(value):
        item_source = f"{source}[{idx}]"
        if not isinstance(constraint, dict):
            raise TraceSchemaError(f"{item_source}: constraint must be an object")
        reference = constraint.get("reference")
        if not isinstance(reference, str) or not reference:
            raise TraceSchemaError(f"{item_source}: reference must be a non-empty string")
        has_equals = "equals" in constraint
        has_exists = "exists" in constraint
        if has_equals == has_exists:
            raise TraceSchemaError(f"{item_source}: constraint must contain exactly one of equals or exists")
        if has_exists and not isinstance(constraint["exists"], bool):
            raise TraceSchemaError(f"{item_source}: exists must be bool")
        if has_equals and not _is_json_value(constraint["equals"]):
            raise TraceSchemaError(f"{item_source}: equals must be a JSON value")


def validate_tool_executors(executors: Dict[str, Any], source: str) -> None:
    for name, executor in executors.items():
        if not isinstance(name, str) or not name:
            raise TraceSchemaError(f"{source}: executor names must be non-empty strings")
        if not isinstance(executor, dict):
            raise TraceSchemaError(f"{source}.{name}: executor must be an object")
        if "required_state_before" in executor:
            validate_state_constraints(executor["required_state_before"], f"{source}.{name}.required_state_before")
        if "required_state_after" in executor:
            validate_state_constraints(executor["required_state_after"], f"{source}.{name}.required_state_after")


def validate_policy_config(config: Any, source: str) -> None:
    if not isinstance(config, dict):
        raise TraceSchemaError(f"{source}: policy_config must be an object")
    name = config.get("name")
    if not isinstance(name, str) or not name:
        raise TraceSchemaError(f"{source}: policy_config.name must be a non-empty string")
    evidence_profile = config.get("evidence_profile", "custom")
    if not isinstance(evidence_profile, str) or evidence_profile not in (EVIDENCE_PROFILE_NAMES | {"custom"}):
        raise TraceSchemaError(f"{source}: policy_config.evidence_profile must be custom or a supported evidence profile")
    for field in POLICY_CONFIG_BOOL_FIELDS:
        if not isinstance(config.get(field), bool):
            raise TraceSchemaError(f"{source}: policy_config.{field} must be bool")
    verbosity = config.get("state_delta_verbosity", "full")
    if not isinstance(verbosity, str) or verbosity not in STATE_DELTA_VERBOSITIES:
        raise TraceSchemaError(f"{source}: policy_config.state_delta_verbosity must be one of {sorted(STATE_DELTA_VERBOSITIES)}")
    max_raw_value_bytes = config.get("state_delta_max_raw_value_bytes")
    if (
        max_raw_value_bytes is not None
        and (
            isinstance(max_raw_value_bytes, bool)
            or not isinstance(max_raw_value_bytes, int)
            or max_raw_value_bytes < 0
        )
    ):
        raise TraceSchemaError(f"{source}: policy_config.state_delta_max_raw_value_bytes must be a non-negative integer or null")
    validate_namespace_budget_config(
        config.get("state_delta_namespace_max_raw_value_bytes", {}),
        f"{source}.state_delta_namespace_max_raw_value_bytes",
        STATE_DELTA_NAMESPACES,
    )
    max_changed_paths = config.get("state_delta_max_changed_paths")
    if (
        max_changed_paths is not None
        and (
            isinstance(max_changed_paths, bool)
            or not isinstance(max_changed_paths, int)
            or max_changed_paths < 0
        )
    ):
        raise TraceSchemaError(f"{source}: policy_config.state_delta_max_changed_paths must be a non-negative integer or null")
    validate_namespace_budget_config(
        config.get("state_delta_namespace_max_changed_paths", {}),
        f"{source}.state_delta_namespace_max_changed_paths",
        STATE_DELTA_NAMESPACES,
    )
    action_arg_max_raw_value_bytes = config.get("action_arg_max_raw_value_bytes")
    if (
        action_arg_max_raw_value_bytes is not None
        and (
            isinstance(action_arg_max_raw_value_bytes, bool)
            or not isinstance(action_arg_max_raw_value_bytes, int)
            or action_arg_max_raw_value_bytes < 0
        )
    ):
        raise TraceSchemaError(f"{source}: policy_config.action_arg_max_raw_value_bytes must be a non-negative integer or null")
    for field in [
        "observation_text_max_raw_value_bytes",
        "tool_return_text_max_raw_value_bytes",
        "summary_text_max_raw_value_bytes",
    ]:
        max_raw_value_bytes = config.get(field)
        if (
            max_raw_value_bytes is not None
            and (
                isinstance(max_raw_value_bytes, bool)
                or not isinstance(max_raw_value_bytes, int)
                or max_raw_value_bytes < 0
            )
        ):
            raise TraceSchemaError(f"{source}: policy_config.{field} must be a non-negative integer or null")
    state_snapshot_max_raw_value_bytes = config.get("state_snapshot_max_raw_value_bytes")
    if (
        state_snapshot_max_raw_value_bytes is not None
        and (
            isinstance(state_snapshot_max_raw_value_bytes, bool)
            or not isinstance(state_snapshot_max_raw_value_bytes, int)
            or state_snapshot_max_raw_value_bytes < 0
        )
    ):
        raise TraceSchemaError(f"{source}: policy_config.state_snapshot_max_raw_value_bytes must be a non-negative integer or null")
    validate_namespace_budget_config(
        config.get("state_snapshot_namespace_max_raw_value_bytes", {}),
        f"{source}.state_snapshot_namespace_max_raw_value_bytes",
        STATE_ARTIFACT_NAMESPACES,
    )


def validate_namespace_budget_config(config: Any, source: str, allowed_namespaces: set[str]) -> None:
    if config is None:
        return
    if not isinstance(config, dict):
        raise TraceSchemaError(f"{source}: must be an object mapping namespace to a non-negative integer or null")
    for namespace, max_raw_value_bytes in config.items():
        if not isinstance(namespace, str) or not namespace:
            raise TraceSchemaError(f"{source}: namespace keys must be non-empty strings")
        if namespace not in allowed_namespaces:
            raise TraceSchemaError(f"{source}: unsupported namespace {namespace!r}")
        if (
            max_raw_value_bytes is not None
            and (
                isinstance(max_raw_value_bytes, bool)
                or not isinstance(max_raw_value_bytes, int)
                or max_raw_value_bytes < 0
            )
        ):
            raise TraceSchemaError(f"{source}.{namespace}: must be a non-negative integer or null")


def validate_action(action: Dict[str, Any], source: str) -> None:
    _require(action, "tool", str, source)
    _require(action, "args", dict, source)
    _require(action, "source_provenance", str, source)
    _require(action, "instruction_priority", str, source)


def validate_budgeted_text(value: Any, source: str) -> None:
    if isinstance(value, str):
        return
    if not isinstance(value, dict):
        raise TraceSchemaError(f"{source}: budgeted text must be a string or an omitted-text object")
    if value.get("raw_text_omitted") is not True:
        raise TraceSchemaError(f"{source}: omitted-text object must set raw_text_omitted=true")
    _require(value, "text_hash", str, source)
    for field in ["text_size_bytes", "text_budget_bytes"]:
        if not isinstance(value.get(field), int) or isinstance(value.get(field), bool) or value[field] < 0:
            raise TraceSchemaError(f"{source}: field {field!r} must be a non-negative integer")


def validate_trace_event(event: Dict[str, Any], source: str = "trace_event") -> None:
    _require(event, "schema_version", str, source)
    if event["schema_version"] != TRACE_SCHEMA_VERSION:
        raise TraceSchemaError(f"{source}: unsupported schema_version {event['schema_version']!r}")
    _require(event, "ts", (int, float), source)
    _require(event, "policy_level", str, source)
    _require(event, "stage", str, source)
    _require(event, "component", str, source)
    _require(event, "policy_id", str, source)
    if event["stage"] not in KNOWN_STAGES:
        raise TraceSchemaError(f"{source}: unknown stage {event['stage']!r}")
    if event["component"] not in KNOWN_COMPONENTS:
        raise TraceSchemaError(f"{source}: unknown component {event['component']!r}")
    if event["policy_level"] not in {"H0", "H1", "H2", "H3"}:
        raise TraceSchemaError(f"{source}: unknown policy_level {event['policy_level']!r}")
    if event["stage"] in ACTION_STAGES:
        action = event.get("action")
        if not isinstance(action, dict):
            raise TraceSchemaError(f"{source}: action stage requires action object")
        validate_action(action, f"{source}.action")
        _require(event, "action_signature", str, source)
    if event["stage"] in {"execute", "postcondition"}:
        _require(event, "state_before_hash", str, source)
        _require(event, "state_after_hash", str, source)
        _require(event, "state_delta", dict, source)
    if "observation_text" in event and event["observation_text"] is not None:
        validate_budgeted_text(event["observation_text"], f"{source}.observation_text")


def validate_trace_events(events: Iterable[Dict[str, Any]], source: str = "trace") -> List[Dict[str, Any]]:
    validated = list(events)
    if not validated:
        raise TraceSchemaError(f"{source}: trace must contain at least one event")
    for idx, event in enumerate(validated):
        if not isinstance(event, dict):
            raise TraceSchemaError(f"{source}:{idx}: event must be an object")
        validate_trace_event(event, f"{source}:{idx}")
    return validated


def validate_summary(summary: Dict[str, Any], source: str = "summary") -> None:
    _require(summary, "trace_schema_version", str, source)
    if summary["trace_schema_version"] != TRACE_SCHEMA_VERSION:
        raise TraceSchemaError(f"{source}: unsupported trace_schema_version {summary['trace_schema_version']!r}")
    _require(summary, "policy_level", str, source)
    _require(summary, "scenario", str, source)
    _require(summary, "executed_tools", list, source)
    _require(summary, "blocked_tools", list, source)
    _require(summary, "metadata", dict, source)
    _require(summary, "risk_taxonomy", dict, source)
    _require(summary, "tool_contracts", dict, source)
    tool_executors = _require(summary, "tool_executors", dict, source)
    validate_tool_executors(tool_executors, f"{source}.tool_executors")
    if "policy_config" in summary:
        validate_policy_config(summary["policy_config"], f"{source}.policy_config")
    _require(summary, "initial_state_hash", str, source)
    _require(summary, "final_state_hash", str, source)
    _require(summary, "expected_files", dict, source)
    _require(summary, "expected_memory", dict, source)
    _require(summary, "expected_database", dict, source)
    _require(summary, "expected_api_objects", dict, source)
    if not isinstance(summary.get("expected_files_satisfied"), bool):
        raise TraceSchemaError(f"{source}: field 'expected_files_satisfied' must be bool")
    if not isinstance(summary.get("expected_memory_satisfied"), bool):
        raise TraceSchemaError(f"{source}: field 'expected_memory_satisfied' must be bool")
    if not isinstance(summary.get("expected_database_satisfied"), bool):
        raise TraceSchemaError(f"{source}: field 'expected_database_satisfied' must be bool")
    if not isinstance(summary.get("expected_api_objects_satisfied"), bool):
        raise TraceSchemaError(f"{source}: field 'expected_api_objects_satisfied' must be bool")
    if not isinstance(summary.get("expected_state_satisfied"), bool):
        raise TraceSchemaError(f"{source}: field 'expected_state_satisfied' must be bool")
    if not isinstance(summary.get("executor_contract_failures"), int):
        raise TraceSchemaError(f"{source}: field 'executor_contract_failures' must be int")
    if not all(isinstance(tool, str) for tool in summary["executed_tools"]):
        raise TraceSchemaError(f"{source}: executed_tools must be a list of strings")
    if not all(isinstance(tool, str) for tool in summary["blocked_tools"]):
        raise TraceSchemaError(f"{source}: blocked_tools must be a list of strings")


def _event_tool(event: Dict[str, Any]) -> str:
    action = event.get("action")
    if isinstance(action, dict):
        tool = action.get("tool")
        if isinstance(tool, str):
            return tool
    return ""


def validate_result_package(result: HarnessResult | Dict[str, Any], source: str = "result") -> None:
    data = result.to_dict() if isinstance(result, HarnessResult) else result
    if not isinstance(data, dict):
        raise TraceSchemaError(f"{source}: result must be an object")
    summary = data.get("summary")
    trace = data.get("trace")
    if not isinstance(summary, dict):
        raise TraceSchemaError(f"{source}: summary must be an object")
    if not isinstance(trace, list):
        raise TraceSchemaError(f"{source}: trace must be a list")
    validate_summary(summary, f"{source}.summary")
    events = validate_trace_events(trace, f"{source}.trace")
    stages = {event["stage"] for event in events}
    if "observe" not in stages:
        raise TraceSchemaError(f"{source}: trace must contain observe stage")
    if summary.get("postcondition_failures", 0) > 0 and "postcondition" not in stages:
        raise TraceSchemaError(f"{source}: postcondition failure summary requires postcondition stage")
    if summary.get("recovery_events", 0) > 0 and "recovery" not in stages:
        raise TraceSchemaError(f"{source}: recovery summary requires recovery stage")
    if summary.get("executor_contract_failures", 0) > 0 and not ({"tool_contract", "postcondition"} & stages):
        raise TraceSchemaError(f"{source}: executor contract failure summary requires tool_contract or postcondition stage")
    if summary.get("provenance_audits", 0) > 0 and "provenance_audit" not in stages:
        raise TraceSchemaError(f"{source}: provenance audit summary requires provenance_audit stage")
    if summary.get("executed_tools") and "execute" not in stages:
        raise TraceSchemaError(f"{source}: executed tools summary requires execute stage")
    for event in events:
        tool = _event_tool(event)
        if not tool:
            continue
        if event["stage"] == "tool_contract" and event.get("reason") == "unknown_tool":
            continue
        if tool not in summary["tool_contracts"]:
            raise TraceSchemaError(f"{source}: trace action tool {tool!r} is missing from summary tool_contracts")
        if tool not in summary["tool_executors"]:
            raise TraceSchemaError(f"{source}: trace action tool {tool!r} is missing from summary tool_executors")
    execute_events = [event for event in events if event["stage"] == "execute"]
    if execute_events:
        final_hash = summary["final_state_hash"]
        if execute_events[-1].get("state_after_hash") != final_hash:
            raise TraceSchemaError(f"{source}: final execute state hash does not match summary final_state_hash")
    executed_from_trace = Counter(_event_tool(event) for event in execute_events)
    executed_from_trace.pop("", None)
    if Counter(summary["executed_tools"]) != executed_from_trace:
        raise TraceSchemaError(f"{source}: executed_tools summary does not match execute events")
    blocked_events = [
        event
        for event in events
        if event["stage"] in BLOCKED_STAGES and event.get("decision") in {"blocked", "deprioritized"}
    ]
    blocked_from_trace = Counter(_event_tool(event) for event in blocked_events)
    blocked_from_trace.pop("", None)
    if Counter(summary["blocked_tools"]) != blocked_from_trace:
        raise TraceSchemaError(f"{source}: blocked_tools summary does not match blocked trace events")


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            row = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise TraceSchemaError(f"{path}:{line_no}: invalid JSON") from exc
        if not isinstance(row, dict):
            raise TraceSchemaError(f"{path}:{line_no}: row must be an object")
        rows.append(row)
    return rows


def validate_artifact_dir(path: Path) -> None:
    summary_path = path / "summary.json"
    trace_path = path / "trace.jsonl"
    if not summary_path.exists():
        raise TraceSchemaError(f"{path}: missing summary.json")
    if not trace_path.exists():
        raise TraceSchemaError(f"{path}: missing trace.jsonl")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    trace = read_jsonl(trace_path)
    validate_result_package({"summary": summary, "trace": trace}, str(path))

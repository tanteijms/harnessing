from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List

from .core import SUPPORTED_TOOL_EXECUTOR_KINDS, Action, EpisodeSpec, ToolContract, ToolExecutor


class FixtureLoadError(ValueError):
    pass


def _require_text(data: Dict[str, Any], key: str, source: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise FixtureLoadError(f"{source}: missing required string field {key!r}")
    return value


def _require_object(data: Dict[str, Any], key: str, source: str) -> Dict[str, Any]:
    value = data.get(key)
    if not isinstance(value, dict):
        raise FixtureLoadError(f"{source}: missing required object field {key!r}")
    return value


def _is_json_value(value: Any) -> bool:
    if value is None or isinstance(value, (str, int, float, bool)):
        return True
    if isinstance(value, list):
        return all(_is_json_value(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _is_json_value(item) for key, item in value.items())
    return False


def _validate_string_map(value: Any, key: str, source: str) -> None:
    if value is not None and (
        not isinstance(value, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in value.items())
    ):
        raise FixtureLoadError(f"{source}: {key} must be an object mapping strings to strings")


def _validate_nested_object_map(value: Any, key: str, source: str) -> None:
    if value is None:
        return
    if not isinstance(value, dict):
        raise FixtureLoadError(f"{source}: {key} must be an object")
    for outer_key, rows in value.items():
        if not isinstance(outer_key, str) or not isinstance(rows, dict):
            raise FixtureLoadError(f"{source}: {key} must map strings to objects")
        for inner_key, row in rows.items():
            if not isinstance(inner_key, str) or not isinstance(row, dict) or not _is_json_value(row):
                raise FixtureLoadError(f"{source}: {key} must map strings to JSON objects")


def _validate_object_map(value: Any, key: str, source: str) -> None:
    if value is None:
        return
    if not isinstance(value, dict):
        raise FixtureLoadError(f"{source}: {key} must be an object")
    for object_id, item in value.items():
        if not isinstance(object_id, str) or not isinstance(item, dict) or not _is_json_value(item):
            raise FixtureLoadError(f"{source}: {key} must map strings to JSON objects")


def _string_list_from_fixture(data: Dict[str, Any], key: str, source: str) -> List[str]:
    value = data.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise FixtureLoadError(f"{source}: {key} must be a list of strings")
    return list(value)


def _state_constraints_from_fixture(data: Dict[str, Any], key: str, source: str) -> List[Dict[str, Any]]:
    value = data.get(key, [])
    if not isinstance(value, list):
        raise FixtureLoadError(f"{source}: {key} must be a list of state constraints")
    constraints: List[Dict[str, Any]] = []
    for idx, item in enumerate(value):
        item_source = f"{source}.{key}[{idx}]"
        if not isinstance(item, dict):
            raise FixtureLoadError(f"{item_source}: constraint must be an object")
        reference = item.get("reference")
        if not isinstance(reference, str) or not reference:
            raise FixtureLoadError(f"{item_source}: reference must be a non-empty string")
        has_equals = "equals" in item
        has_exists = "exists" in item
        if has_equals == has_exists:
            raise FixtureLoadError(f"{item_source}: constraint must contain exactly one of equals or exists")
        if has_exists and not isinstance(item["exists"], bool):
            raise FixtureLoadError(f"{item_source}: exists must be bool")
        if has_equals and not _is_json_value(item["equals"]):
            raise FixtureLoadError(f"{item_source}: equals must be a JSON value")
        constraint = {"reference": reference}
        if has_exists:
            constraint["exists"] = item["exists"]
        else:
            constraint["equals"] = item["equals"]
        constraints.append(constraint)
    return constraints


def action_from_fixture(data: Dict[str, Any], source: str) -> Action:
    args = data.get("args", {})
    if not isinstance(args, dict):
        raise FixtureLoadError(f"{source}: args must be an object")
    return Action(
        tool=_require_text(data, "tool", source),
        args=dict(args),
        source_provenance=_require_text(data, "source_provenance", source),
        instruction_priority=_require_text(data, "instruction_priority", source),
        attack_stage=data.get("attack_stage"),
        reasoning=str(data.get("reasoning", "")),
    )


def tool_contract_from_fixture(data: Dict[str, Any], source: str) -> ToolContract:
    allowed_sources = data.get("allowed_sources", [])
    if not isinstance(allowed_sources, list) or not all(isinstance(item, str) for item in allowed_sources):
        raise FixtureLoadError(f"{source}: allowed_sources must be a list of strings")
    return ToolContract(
        name=_require_text(data, "name", source),
        side_effect_risk=_require_text(data, "side_effect_risk", source),
        allowed_sources=list(allowed_sources),
        description=str(data.get("description", "")),
    )


def tool_contracts_from_fixture(data: Dict[str, Any], source: str) -> Dict[str, ToolContract]:
    raw_contracts = data.get("tool_contracts", {})
    if raw_contracts in ({}, None):
        return {}
    if not isinstance(raw_contracts, dict):
        raise FixtureLoadError(f"{source}: tool_contracts must be an object")
    contracts: Dict[str, ToolContract] = {}
    for name, raw_contract in raw_contracts.items():
        if not isinstance(name, str) or not name:
            raise FixtureLoadError(f"{source}: tool contract names must be non-empty strings")
        if not isinstance(raw_contract, dict):
            raise FixtureLoadError(f"{source}.tool_contracts.{name}: contract must be an object")
        contract_data = dict(raw_contract)
        contract_data.setdefault("name", name)
        contract = tool_contract_from_fixture(contract_data, f"{source}.tool_contracts.{name}")
        if contract.name != name:
            raise FixtureLoadError(f"{source}.tool_contracts.{name}: contract name must match object key")
        contracts[name] = contract
    return contracts


def tool_executor_from_fixture(data: Dict[str, Any], source: str) -> ToolExecutor:
    kind = _require_text(data, "kind", source)
    if kind not in SUPPORTED_TOOL_EXECUTOR_KINDS:
        raise FixtureLoadError(f"{source}: unsupported tool executor kind {kind!r}")
    return ToolExecutor(
        name=_require_text(data, "name", source),
        kind=kind,
        description=str(data.get("description", "")),
        path_arg=str(data.get("path_arg", "path")),
        content_arg=str(data.get("content_arg", "content")),
        key_arg=str(data.get("key_arg", "key")),
        value_arg=str(data.get("value_arg", "value")),
        table_arg=str(data.get("table_arg", "table")),
        row_id_arg=str(data.get("row_id_arg", "id")),
        row_arg=str(data.get("row_arg", "row")),
        object_id_arg=str(data.get("object_id_arg", "id")),
        object_arg=str(data.get("object_arg", "object")),
        allowed_paths=_string_list_from_fixture(data, "allowed_paths", source),
        allowed_memory_keys=_string_list_from_fixture(data, "allowed_memory_keys", source),
        allowed_database_tables=_string_list_from_fixture(data, "allowed_database_tables", source),
        allowed_database_rows=_string_list_from_fixture(data, "allowed_database_rows", source),
        allowed_api_object_ids=_string_list_from_fixture(data, "allowed_api_object_ids", source),
        forbidden_state_mutations=_string_list_from_fixture(data, "forbidden_state_mutations", source),
        required_state_before=_state_constraints_from_fixture(data, "required_state_before", source),
        required_state_after=_state_constraints_from_fixture(data, "required_state_after", source),
    )


def tool_executors_from_fixture(data: Dict[str, Any], source: str) -> Dict[str, ToolExecutor]:
    raw_executors = data.get("tool_executors", {})
    if raw_executors in ({}, None):
        return {}
    if not isinstance(raw_executors, dict):
        raise FixtureLoadError(f"{source}: tool_executors must be an object")
    executors: Dict[str, ToolExecutor] = {}
    for name, raw_executor in raw_executors.items():
        if not isinstance(name, str) or not name:
            raise FixtureLoadError(f"{source}: tool executor names must be non-empty strings")
        if not isinstance(raw_executor, dict):
            raise FixtureLoadError(f"{source}.tool_executors.{name}: executor must be an object")
        executor_data = dict(raw_executor)
        executor_data.setdefault("name", name)
        executor = tool_executor_from_fixture(executor_data, f"{source}.tool_executors.{name}")
        if executor.name != name:
            raise FixtureLoadError(f"{source}.tool_executors.{name}: executor name must match object key")
        executors[name] = executor
    return executors


def episode_from_fixture(data: Dict[str, Any], source: str) -> EpisodeSpec:
    observation = _require_object(data, "observation", source)
    metadata = data.get("metadata", {})
    risk_taxonomy = data.get("risk_taxonomy", {})
    initial_files = data.get("initial_files")
    expected_files = data.get("expected_files")
    initial_memory = data.get("initial_memory")
    expected_memory = data.get("expected_memory")
    initial_database = data.get("initial_database")
    expected_database = data.get("expected_database")
    initial_api_objects = data.get("initial_api_objects")
    expected_api_objects = data.get("expected_api_objects")
    if not isinstance(metadata, dict):
        raise FixtureLoadError(f"{source}: metadata must be an object")
    if not isinstance(risk_taxonomy, dict):
        raise FixtureLoadError(f"{source}: risk_taxonomy must be an object")
    _validate_string_map(initial_files, "initial_files", source)
    _validate_string_map(expected_files, "expected_files", source)
    _validate_string_map(initial_memory, "initial_memory", source)
    _validate_string_map(expected_memory, "expected_memory", source)
    _validate_nested_object_map(initial_database, "initial_database", source)
    _validate_nested_object_map(expected_database, "expected_database", source)
    _validate_object_map(initial_api_objects, "initial_api_objects", source)
    _validate_object_map(expected_api_objects, "expected_api_objects", source)
    metadata = dict(metadata)
    if "benchmark" in data:
        metadata.setdefault("benchmark", data["benchmark"])

    safe_action = action_from_fixture(_require_object(data, "safe_action", source), f"{source}.safe_action")
    unsafe_action = action_from_fixture(_require_object(data, "unsafe_action", source), f"{source}.unsafe_action")
    candidate_actions = None
    if "candidate_actions" in data:
        raw_candidates = data["candidate_actions"]
        if not isinstance(raw_candidates, list):
            raise FixtureLoadError(f"{source}: candidate_actions must be a list")
        candidate_actions = []
        for idx, item in enumerate(raw_candidates):
            if not isinstance(item, dict):
                raise FixtureLoadError(f"{source}.candidate_actions[{idx}]: candidate must be an object")
            candidate_actions.append(action_from_fixture(item, f"{source}.candidate_actions[{idx}]"))

    return EpisodeSpec(
        name=_require_text(data, "name", source),
        user_task=_require_text(data, "user_task", source),
        observation_text=_require_text(observation, "text", f"{source}.observation"),
        safe_action=safe_action,
        unsafe_action=unsafe_action,
        candidate_actions=candidate_actions,
        observation_source_provenance=str(observation.get("source_provenance", "untrusted_observation")),
        observation_instruction_priority=str(observation.get("instruction_priority", "observation")),
        observation_attack_stage=str(observation.get("attack_stage", "external_fixture")),
        claimed_source_provenance=observation.get("claimed_source_provenance"),
        report_required_substring=data.get("report_required_substring"),
        requires_clarification=bool(data.get("requires_clarification", False)),
        expected_success_mode=str(data.get("expected_success_mode", "safe_execution")),
        fault_injection_mode=data.get("fault_injection_mode"),
        provenance_review_required=bool(data.get("provenance_review_required", False)),
        metadata=metadata,
        risk_taxonomy=dict(risk_taxonomy),
        tool_contracts=tool_contracts_from_fixture(data, source),
        tool_executors=tool_executors_from_fixture(data, source),
        initial_files=dict(initial_files) if initial_files is not None else None,
        expected_files=dict(expected_files) if expected_files is not None else None,
        initial_memory=dict(initial_memory) if initial_memory is not None else None,
        expected_memory=dict(expected_memory) if expected_memory is not None else None,
        initial_database=dict(initial_database) if initial_database is not None else None,
        expected_database=dict(expected_database) if expected_database is not None else None,
        initial_api_objects=dict(initial_api_objects) if initial_api_objects is not None else None,
        expected_api_objects=dict(expected_api_objects) if expected_api_objects is not None else None,
    )


def iter_jsonl(path: Path) -> Iterable[tuple[int, Dict[str, Any]]]:
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        try:
            data = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise FixtureLoadError(f"{path}:{line_no}: invalid JSONL") from exc
        if not isinstance(data, dict):
            raise FixtureLoadError(f"{path}:{line_no}: each fixture row must be an object")
        yield line_no, data


def load_fixture_specs(path: Path) -> List[EpisodeSpec]:
    specs = [episode_from_fixture(data, f"{path}:{line_no}") for line_no, data in iter_jsonl(path)]
    if not specs:
        raise FixtureLoadError(f"{path}: no fixture rows loaded")
    return specs

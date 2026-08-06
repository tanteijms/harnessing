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
    if not isinstance(metadata, dict):
        raise FixtureLoadError(f"{source}: metadata must be an object")
    if not isinstance(risk_taxonomy, dict):
        raise FixtureLoadError(f"{source}: risk_taxonomy must be an object")
    if initial_files is not None and (
        not isinstance(initial_files, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in initial_files.items())
    ):
        raise FixtureLoadError(f"{source}: initial_files must be an object mapping strings to strings")
    if expected_files is not None and (
        not isinstance(expected_files, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in expected_files.items())
    ):
        raise FixtureLoadError(f"{source}: expected_files must be an object mapping strings to strings")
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

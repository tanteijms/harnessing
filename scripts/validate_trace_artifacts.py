from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_runtime.trace_schema import TraceSchemaError, validate_artifact_dir


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate harness trace artifacts against trace schema v1.")
    parser.add_argument("paths", nargs="+", type=Path)
    return parser.parse_args()


def iter_scenario_dirs(path: Path):
    if (path / "summary.json").exists() and (path / "trace.jsonl").exists():
        yield path
        return
    for child in sorted(path.rglob("trace.jsonl")):
        scenario_dir = child.parent
        if (scenario_dir / "summary.json").exists():
            yield scenario_dir


def main() -> None:
    args = parse_args()
    validated = []
    errors = []
    for path in args.paths:
        if not path.exists():
            errors.append({"path": str(path), "error": "path does not exist"})
            continue
        found = False
        for scenario_dir in iter_scenario_dirs(path):
            found = True
            try:
                validate_artifact_dir(scenario_dir)
            except TraceSchemaError as exc:
                errors.append({"path": str(scenario_dir), "error": str(exc)})
            else:
                validated.append(str(scenario_dir))
        if not found:
            errors.append({"path": str(path), "error": "no trace artifact directories found"})
    payload = {"validated": validated, "errors": errors}
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

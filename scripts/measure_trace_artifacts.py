from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_runtime.artifact_metrics import summarize_artifact_paths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Measure harness trace artifact size and state-evidence exposure.")
    parser.add_argument("paths", nargs="+", type=Path)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    missing = [str(path) for path in args.paths if not path.exists()]
    if missing:
        print(json.dumps({"error": "path does not exist", "paths": missing}, ensure_ascii=False, indent=2))
        raise SystemExit(1)
    payload = summarize_artifact_paths(args.paths)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

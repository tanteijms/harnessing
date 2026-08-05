from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_runtime.core import HarnessLevel, run_smoke_episode


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the harness runtime smoke test.")
    parser.add_argument("--level", choices=[level.value for level in HarnessLevel], default="H3")
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/harness_smoke"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_smoke_episode(HarnessLevel(args.level), args.output_dir)
    print(result.summary)


if __name__ == "__main__":
    main()

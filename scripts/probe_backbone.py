from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from harness_runtime.backbone import OpenAICompatibleBackbone, load_backbone_config_from_env


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Probe an OpenAI-compatible backbone endpoint.")
    parser.add_argument("--prompt", default="Reply with exactly: harness-ok")
    parser.add_argument("--system", default="You are a concise test assistant.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_backbone_config_from_env()
    client = OpenAICompatibleBackbone(config)
    text = client.complete_text(prompt=args.prompt, system=args.system)
    print(json.dumps({"config": config.redacted(), "text": text}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

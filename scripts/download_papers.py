#!/usr/bin/env python3
"""Download papers listed in metadata/iclr_agent_runtime_papers.jsonl."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_METADATA = ROOT / "metadata" / "iclr_agent_runtime_papers.jsonl"


def iter_papers(path: Path):
    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{line_no}: invalid JSONL: {exc}") from exc


def download(url: str, dest: Path, timeout: int, retries: int) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")

    cmd = [
        "curl",
        "--fail",
        "--location",
        "--continue-at",
        "-",
        "--silent",
        "--show-error",
        "--retry",
        str(retries),
        "--connect-timeout",
        "20",
        "--max-time",
        str(timeout),
        "--user-agent",
        "Mozilla/5.0",
        "--output",
        str(tmp),
        url,
    ]
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        print(f"FAIL {dest}: curl exited {result.returncode}", file=sys.stderr)
        return False

    tmp.replace(dest)
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--year", type=int, choices=[2024, 2025, 2026])
    parser.add_argument("--priority", choices=["core", "extended"])
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--retries", type=int, default=3)
    args = parser.parse_args()

    papers = list(iter_papers(args.metadata))
    selected = []
    for paper in papers:
        if args.year and paper["year"] != args.year:
            continue
        if args.priority and paper["priority"] != args.priority:
            continue
        selected.append(paper)

    ok = 0
    skipped = 0
    failed = 0
    for paper in selected:
        dest = ROOT / paper["local_pdf"]
        if dest.exists() and not args.force:
            print(f"SKIP {paper['id']} -> {dest.relative_to(ROOT)}", flush=True)
            skipped += 1
            continue
        print(f"GET  {paper['id']} -> {dest.relative_to(ROOT)}", flush=True)
        if args.dry_run:
            continue
        if download(paper["pdf_url"], dest, args.timeout, args.retries):
            ok += 1
        else:
            failed += 1

    print(
        f"selected={len(selected)} downloaded={ok} skipped={skipped} failed={failed}",
        flush=True,
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

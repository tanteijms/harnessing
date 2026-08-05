#!/usr/bin/env python3
"""Download PDFs from metadata/arxiv_download_matches.jsonl."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MATCHES = ROOT / "metadata" / "arxiv_download_matches.jsonl"
DEFAULT_METADATA = ROOT / "metadata" / "iclr_agent_runtime_papers.jsonl"


def read_jsonl(path: Path):
    rows = []
    if not path.exists():
        return rows
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def head_size(url: str, timeout: int) -> int | None:
    result = subprocess.run(
        ["curl", "-I", "-L", "-s", "--max-time", str(timeout), url],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    if result.returncode != 0:
        return None
    length = None
    for line in result.stdout.splitlines():
        if line.lower().startswith("content-length:"):
            value = line.split(":", 1)[1].strip()
            if value.isdigit():
                length = int(value)
    return length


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
        return False
    tmp.replace(dest)
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--matches", type=Path, default=DEFAULT_MATCHES)
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--year", type=int, choices=[2024, 2025, 2026])
    parser.add_argument("--priority", choices=["core", "extended"])
    parser.add_argument("--id", action="append", dest="ids")
    parser.add_argument("--max-mb", type=float)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("--retries", type=int, default=3)
    args = parser.parse_args()

    metadata = {row["id"]: row for row in read_jsonl(args.metadata)}
    seen = set()
    rows = []
    for row in read_jsonl(args.matches):
        if row["id"] in seen:
            continue
        seen.add(row["id"])
        paper = metadata.get(row["id"], {})
        if args.ids and row["id"] not in args.ids:
            continue
        if args.year and paper.get("year") != args.year:
            continue
        if args.priority and paper.get("priority") != args.priority:
            continue
        rows.append(row)

    downloaded = 0
    skipped = 0
    failed = 0
    for row in rows:
        dest = ROOT / row["local_pdf"]
        if dest.exists() and not args.force:
            print(f"SKIP {row['id']} -> {dest.relative_to(ROOT)}", flush=True)
            skipped += 1
            continue

        size = head_size(row["arxiv_pdf_url"], timeout=30)
        size_mb = None if size is None else size / 1024 / 1024
        if args.max_mb is not None and size_mb is not None and size_mb > args.max_mb:
            print(f"SKIP {row['id']} size={size_mb:.1f}MB > {args.max_mb}MB", flush=True)
            skipped += 1
            continue

        size_text = "unknown" if size_mb is None else f"{size_mb:.1f}MB"
        print(f"GET  {row['id']} size={size_text} -> {dest.relative_to(ROOT)}", flush=True)
        if args.dry_run:
            continue
        if download(row["arxiv_pdf_url"], dest, args.timeout, args.retries):
            downloaded += 1
        else:
            print(f"FAIL {row['id']}", flush=True)
            failed += 1

    print(
        f"selected={len(rows)} downloaded={downloaded} skipped={skipped} failed={failed}",
        flush=True,
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

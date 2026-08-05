#!/usr/bin/env python3
"""Extract text files for PDFs listed in metadata/iclr_agent_runtime_papers.jsonl."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_METADATA = ROOT / "metadata" / "iclr_agent_runtime_papers.jsonl"
DEFAULT_OUTPUT_DIR = ROOT / "notes" / "pdf_text"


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


def text_path_for(paper: dict, output_dir: Path) -> Path:
    return output_dir / (Path(paper["local_pdf"]).stem + ".txt")


def extract(pdf_path: Path, text_path: Path, layout: bool, nopgbrk: bool) -> bool:
    text_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = text_path.with_suffix(text_path.suffix + ".part")
    if tmp.exists():
        tmp.unlink()

    cmd = ["pdftotext"]
    if layout:
        cmd.append("-layout")
    if nopgbrk:
        cmd.append("-nopgbrk")
    cmd.extend([str(pdf_path), str(tmp)])

    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        if tmp.exists():
            tmp.unlink()
        message = result.stderr.strip() or result.stdout.strip()
        print(f"FAIL {pdf_path.relative_to(ROOT)}: {message}", file=sys.stderr, flush=True)
        return False

    tmp.replace(text_path)
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--year", type=int, choices=[2024, 2025, 2026])
    parser.add_argument("--priority", choices=["core", "extended"])
    parser.add_argument("--id", action="append", dest="ids")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-layout", action="store_true")
    parser.add_argument("--keep-page-breaks", action="store_true")
    args = parser.parse_args()

    selected = []
    for paper in iter_papers(args.metadata):
        if args.year and paper["year"] != args.year:
            continue
        if args.priority and paper["priority"] != args.priority:
            continue
        if args.ids and paper["id"] not in args.ids:
            continue
        selected.append(paper)

    extracted = 0
    skipped = 0
    missing = 0
    failed = 0
    for paper in selected:
        pdf_path = ROOT / paper["local_pdf"]
        text_path = text_path_for(paper, args.output_dir)
        if not pdf_path.exists():
            print(f"MISSING {paper['id']} -> {pdf_path.relative_to(ROOT)}", flush=True)
            missing += 1
            continue
        if text_path.exists() and text_path.stat().st_size > 0 and not args.force:
            print(f"SKIP {paper['id']} -> {text_path.relative_to(ROOT)}", flush=True)
            skipped += 1
            continue

        print(f"TEXT {paper['id']} -> {text_path.relative_to(ROOT)}", flush=True)
        if args.dry_run:
            continue
        ok = extract(
            pdf_path,
            text_path,
            layout=not args.no_layout,
            nopgbrk=not args.keep_page_breaks,
        )
        if ok:
            extracted += 1
        else:
            failed += 1

    print(
        f"selected={len(selected)} extracted={extracted} skipped={skipped} "
        f"missing={missing} failed={failed}",
        flush=True,
    )
    return 1 if missing or failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

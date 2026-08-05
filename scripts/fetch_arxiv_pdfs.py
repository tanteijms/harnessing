#!/usr/bin/env python3
"""Find arXiv matches for cataloged papers and download matched PDFs."""

from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_METADATA = ROOT / "metadata" / "iclr_agent_runtime_papers.jsonl"
DEFAULT_MATCHES = ROOT / "metadata" / "arxiv_download_matches.jsonl"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def normalize(value: str) -> str:
    value = value.lower()
    value = value.replace("star", "")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def iter_papers(path: Path):
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def arxiv_search(title: str, max_results: int, timeout: int):
    query = f'ti:"{title}"'
    url = (
        "https://export.arxiv.org/api/query?"
        + urllib.parse.urlencode(
            {
                "search_query": query,
                "start": 0,
                "max_results": max_results,
                "sortBy": "relevance",
                "sortOrder": "descending",
            }
        )
    )
    req = urllib.request.Request(url, headers={"User-Agent": "harnessing-research/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    root = ET.fromstring(raw)
    entries = []
    for entry in root.findall("atom:entry", ATOM_NS):
        arxiv_id = entry.findtext("atom:id", default="", namespaces=ATOM_NS).rsplit("/", 1)[-1]
        result_title = entry.findtext("atom:title", default="", namespaces=ATOM_NS)
        result_title = re.sub(r"\s+", " ", result_title).strip()
        pdf_url = ""
        for link in entry.findall("atom:link", ATOM_NS):
            if link.attrib.get("title") == "pdf":
                pdf_url = link.attrib["href"]
                break
        if not pdf_url and arxiv_id:
            pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"
        entries.append({"arxiv_id": arxiv_id, "title": result_title, "pdf_url": pdf_url})
    return entries


def best_match(paper, candidates):
    wanted = normalize(paper["title"])
    best = None
    for candidate in candidates:
        got = normalize(candidate["title"])
        score = difflib.SequenceMatcher(None, wanted, got).ratio()
        if best is None or score > best["score"]:
            best = {**candidate, "score": score}
    return best


def download(url: str, dest: Path, timeout: int, retries: int) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    if tmp.exists():
        tmp.unlink()
    cmd = [
        "curl",
        "--fail",
        "--location",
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
        if tmp.exists():
            tmp.unlink()
        print(f"FAIL {dest}: curl exited {result.returncode}", file=sys.stderr, flush=True)
        return False
    tmp.replace(dest)
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--matches", type=Path, default=DEFAULT_MATCHES)
    parser.add_argument("--year", type=int, choices=[2024, 2025, 2026])
    parser.add_argument("--priority", choices=["core", "extended"])
    parser.add_argument("--threshold", type=float, default=0.84)
    parser.add_argument("--sleep", type=float, default=1.0)
    parser.add_argument("--max-results", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--no-download", action="store_true")
    args = parser.parse_args()

    papers = []
    for paper in iter_papers(args.metadata):
        if args.year and paper["year"] != args.year:
            continue
        if args.priority and paper["priority"] != args.priority:
            continue
        papers.append(paper)

    args.matches.parent.mkdir(parents=True, exist_ok=True)
    matched = 0
    downloaded = 0
    skipped = 0
    failed = 0

    with args.matches.open("a", encoding="utf-8") as match_log:
        for index, paper in enumerate(papers, start=1):
            dest = ROOT / paper["local_pdf"]
            if dest.exists() and not args.force:
                print(f"SKIP {paper['id']} -> {dest.relative_to(ROOT)}", flush=True)
                skipped += 1
                continue

            print(f"SEARCH {index}/{len(papers)} {paper['id']}", flush=True)
            try:
                candidates = arxiv_search(paper["title"], args.max_results, args.timeout)
            except Exception as exc:  # noqa: BLE001 - keep the batch moving.
                print(f"NOQUERY {paper['id']}: {exc}", file=sys.stderr, flush=True)
                failed += 1
                time.sleep(args.sleep)
                continue

            match = best_match(paper, candidates)
            if not match or match["score"] < args.threshold:
                score = 0.0 if not match else match["score"]
                print(f"NOMATCH {paper['id']} score={score:.3f}", flush=True)
                time.sleep(args.sleep)
                continue

            matched += 1
            record = {
                "id": paper["id"],
                "title": paper["title"],
                "local_pdf": paper["local_pdf"],
                "arxiv_id": match["arxiv_id"],
                "arxiv_title": match["title"],
                "arxiv_pdf_url": match["pdf_url"],
                "score": round(match["score"], 4),
            }
            match_log.write(json.dumps(record, ensure_ascii=True) + "\n")
            match_log.flush()
            print(
                f"MATCH {paper['id']} arxiv={match['arxiv_id']} score={match['score']:.3f}",
                flush=True,
            )
            if not args.no_download:
                if download(match["pdf_url"], dest, args.timeout, args.retries):
                    downloaded += 1
                else:
                    failed += 1
            time.sleep(args.sleep)

    print(
        f"selected={len(papers)} matched={matched} downloaded={downloaded} skipped={skipped} failed={failed}",
        flush=True,
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

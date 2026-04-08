#!/usr/bin/env python3
"""Compute key statistics for the MOSAIC dataset."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def resolve_layout(root: Path) -> tuple[Path, Path, Path, Path]:
    if (root / "mosaic.jsonl").exists():
        return (
            root / "mosaic.jsonl",
            root / "all.csv",
            root / "graph_p_results",
            root / "output_dir",
        )
    if (root / "data" / "mosaic.jsonl").exists():
        return (
            root / "data" / "mosaic.jsonl",
            root / "data" / "all.csv",
            root / "data" / "graph_p_results",
            root / "data" / "pdfs",
        )
    raise FileNotFoundError("Could not resolve dataset layout.")


def human_size(num_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(num_bytes)
    unit = units[0]
    for unit in units:
        if value < 1024.0 or unit == units[-1]:
            break
        value /= 1024.0
    return f"{value:.2f} {unit}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Print MOSAIC dataset statistics.")
    parser.add_argument("--root", default=".", help="Dataset root path.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    mosaic_jsonl, all_csv, graph_dir, pdf_dir = resolve_layout(root)

    course_count = 0
    video_count = 0
    nonempty_kg = 0
    unique_ref_docs = set()

    with mosaic_jsonl.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            course_count += 1
            item = json.loads(line)
            if item.get("kg"):
                nonempty_kg += 1
            for section in item.get("contents", []):
                for video in section.get("courses", []):
                    video_count += 1
                    ref = video.get("ref") or {}
                    docs = ref.get("doc", []) if isinstance(ref, dict) else []
                    unique_ref_docs.update(docs)

    with all_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        csv_rows = sum(1 for _ in csv.DictReader(handle))

    graph_count = sum(1 for path in graph_dir.glob("*.json") if path.is_file())
    pdf_count = sum(1 for path in pdf_dir.rglob("*") if path.is_file() and path.suffix.lower() == ".pdf")

    tracked_paths = [mosaic_jsonl, all_csv]
    tracked_paths.extend(path for path in graph_dir.rglob("*") if path.is_file())
    tracked_paths.extend(path for path in pdf_dir.rglob("*") if path.is_file())
    total_size = sum(path.stat().st_size for path in tracked_paths)

    payload = {
        "courses": course_count,
        "videos": video_count,
        "courses_with_nonempty_kg": nonempty_kg,
        "graph_json_files": graph_count,
        "pdf_files": pdf_count,
        "all_csv_rows": csv_rows,
        "unique_ref_doc_urls": len(unique_ref_docs),
        "total_size_bytes": total_size,
        "total_size_human": human_size(total_size),
    }

    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

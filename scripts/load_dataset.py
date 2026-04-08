#!/usr/bin/env python3
"""Load MOSAIC data and resolve graph/PDF auxiliary resources."""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional


@dataclass
class DatasetPaths:
    root: Path
    mosaic_jsonl: Path
    all_csv: Path
    graph_dir: Path
    pdf_root: Path


def resolve_paths(root: Path) -> DatasetPaths:
    if (root / "mosaic.jsonl").exists():
        return DatasetPaths(
            root=root,
            mosaic_jsonl=root / "mosaic.jsonl",
            all_csv=root / "all.csv",
            graph_dir=root / "graph_p_results",
            pdf_root=root / "output_dir",
        )

    if (root / "data" / "mosaic.jsonl").exists():
        return DatasetPaths(
            root=root,
            mosaic_jsonl=root / "data" / "mosaic.jsonl",
            all_csv=root / "data" / "all.csv",
            graph_dir=root / "data" / "graph_p_results",
            pdf_root=root / "data" / "pdfs",
        )

    raise FileNotFoundError(
        "Could not locate mosaic.jsonl. Expected either a local raw layout "
        "or the Hugging Face repository layout."
    )


def load_slide_mapping(csv_path: Path) -> Dict[str, str]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return {row["doc_url"]: row["filename"] for row in reader}


def build_pdf_index(pdf_root: Path) -> Dict[str, Path]:
    index: Dict[str, Path] = {}
    for path in pdf_root.rglob("*"):
        if path.is_file() and path.suffix.lower() == ".pdf":
            index[path.name] = path
    return index


def load_graph(graph_dir: Path, kg: Optional[str]) -> Optional[dict]:
    if not kg:
        return None
    graph_path = graph_dir / f"{kg}.json"
    if not graph_path.exists():
        return None
    with graph_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def iter_courses(mosaic_path: Path) -> Iterator[dict]:
    with mosaic_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                yield json.loads(line)


def attach_auxiliary_resources(course: dict, slide_map: Dict[str, str], pdf_index: Dict[str, Path], graph_dir: Path) -> dict:
    resolved = dict(course)
    resolved["graph"] = load_graph(graph_dir, course.get("kg"))

    enriched_sections: List[dict] = []
    for section in course.get("contents", []):
        enriched_videos: List[dict] = []
        for video in section.get("courses", []):
            ref = video.get("ref") or {}
            doc_urls = ref.get("doc", []) if isinstance(ref, dict) else []
            resolved_docs = []
            for doc_url in doc_urls:
                filename = slide_map.get(doc_url)
                resolved_docs.append(
                    {
                        "doc_url": doc_url,
                        "filename": filename,
                        "pdf_path": str(pdf_index.get(filename)) if filename in pdf_index else None,
                    }
                )

            enriched_video = dict(video)
            enriched_video["resolved_docs"] = resolved_docs
            enriched_videos.append(enriched_video)

        enriched_section = dict(section)
        enriched_section["courses"] = enriched_videos
        enriched_sections.append(enriched_section)

    resolved["contents"] = enriched_sections
    return resolved


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Load MOSAIC and resolve graph/PDF references."
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Dataset root. Supports both the local raw layout and the HF layout.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=1,
        help="Number of course records to print after loading.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    paths = resolve_paths(Path(args.root).resolve())
    slide_map = load_slide_mapping(paths.all_csv)
    pdf_index = build_pdf_index(paths.pdf_root)

    printed = 0
    for course in iter_courses(paths.mosaic_jsonl):
        resolved = attach_auxiliary_resources(
            course=course,
            slide_map=slide_map,
            pdf_index=pdf_index,
            graph_dir=paths.graph_dir,
        )
        first_video = (
            resolved["contents"][0]["courses"][0]
            if resolved.get("contents") and resolved["contents"][0].get("courses")
            else None
        )
        first_video_summary = None
        if first_video is not None:
            first_video_summary = {
                "video_title": first_video.get("video_title"),
                "video_url": first_video.get("video_url"),
                "ref": first_video.get("ref"),
                "resolved_docs": first_video.get("resolved_docs"),
                "subtitle_segments": len(first_video.get("subtitle", [])),
                "caption_segments": len(first_video.get("caption", [])),
            }
        print(
            json.dumps(
                {
                    "course_title": resolved.get("course_title"),
                    "kg": resolved.get("kg"),
                    "graph_loaded": resolved.get("graph") is not None,
                    "sections": len(resolved.get("contents", [])),
                    "first_video": first_video_summary,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        printed += 1
        if printed >= args.limit:
            break


if __name__ == "__main__":
    main()

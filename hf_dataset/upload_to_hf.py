#!/usr/bin/env python3
"""Upload the public MOSAIC release to Hugging Face Datasets.

This script uploads only the documented public-release components:

- hf_dataset/README.md -> README.md
- LICENSE -> LICENSE
- DATA_RIGHTS.md -> DATA_RIGHTS.md
- mosaic.jsonl -> data/mosaic.jsonl
- all.csv -> data/all.csv
- graph_p_results/* -> data/graph_p_results/*

Original slide decks, rendered slide pages, slide OCR text, videos, and audio
are intentionally outside this upload path.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from huggingface_hub import HfApi


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Upload the public MOSAIC release to Hugging Face Datasets."
    )
    parser.add_argument(
        "--repo-id",
        required=True,
        help="Dataset repository id, for example: AmyIvan/mosaic-emnlp2026",
    )
    parser.add_argument(
        "--source-root",
        default=".",
        help="Source root containing mosaic.jsonl, all.csv, graph_p_results/, and release documentation.",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="Optional Hugging Face token.",
    )
    parser.add_argument(
        "--revision",
        default="main",
        help="Target revision or branch.",
    )
    parser.add_argument(
        "--private",
        action="store_true",
        help="Create the target dataset repository as private.",
    )
    return parser.parse_args()


def validate_source_root(source_root: Path) -> None:
    required = [
        source_root / "hf_dataset" / "README.md",
        source_root / "LICENSE",
        source_root / "DATA_RIGHTS.md",
        source_root / "mosaic.jsonl",
        source_root / "all.csv",
        source_root / "graph_p_results",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing required public-release paths: " + ", ".join(missing))


def ensure_repo(api: HfApi, repo_id: str, token: str | None, private: bool) -> None:
    api.create_repo(
        repo_id=repo_id,
        repo_type="dataset",
        token=token,
        private=private,
        exist_ok=True,
    )


def upload_file(
    api: HfApi,
    source_path: Path,
    target_path: str,
    repo_id: str,
    revision: str,
    token: str | None,
) -> None:
    api.upload_file(
        path_or_fileobj=str(source_path),
        path_in_repo=target_path,
        repo_id=repo_id,
        repo_type="dataset",
        revision=revision,
        token=token,
        commit_message=f"Upload {target_path}",
    )


def upload_public_release(
    api: HfApi,
    repo_id: str,
    revision: str,
    token: str | None,
    source_root: Path,
) -> None:
    static_files = [
        (source_root / "hf_dataset" / "README.md", "README.md"),
        (source_root / "LICENSE", "LICENSE"),
        (source_root / "DATA_RIGHTS.md", "DATA_RIGHTS.md"),
        (source_root / "mosaic.jsonl", "data/mosaic.jsonl"),
        (source_root / "all.csv", "data/all.csv"),
    ]
    for source_path, target_path in static_files:
        upload_file(api, source_path, target_path, repo_id, revision, token)

    api.upload_folder(
        folder_path=str(source_root / "graph_p_results"),
        path_in_repo="data/graph_p_results",
        repo_id=repo_id,
        repo_type="dataset",
        revision=revision,
        token=token,
        commit_message="Upload graph_p_results",
    )


def main() -> None:
    args = parse_args()
    source_root = Path(args.source_root).resolve()
    validate_source_root(source_root)

    api = HfApi(token=args.token)
    ensure_repo(api, args.repo_id, args.token, args.private)
    upload_public_release(api, args.repo_id, args.revision, args.token, source_root)
    print("Public release upload complete; source slide and media artifacts were not uploaded.")


if __name__ == "__main__":
    main()

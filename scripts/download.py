#!/usr/bin/env python3
"""Download the full MOSAIC dataset snapshot from Hugging Face."""

from __future__ import annotations

import argparse
from pathlib import Path

from huggingface_hub import snapshot_download


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download the complete MOSAIC dataset from Hugging Face."
    )
    parser.add_argument(
        "--repo-id",
        required=True,
        help="Dataset repository id, for example: YOUR_HF_NAMESPACE/mosaic-acl2025",
    )
    parser.add_argument(
        "--local-dir",
        default="downloads/mosaic",
        help="Target directory for the downloaded snapshot.",
    )
    parser.add_argument(
        "--revision",
        default="main",
        help="Repository revision, tag, or branch.",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="Optional Hugging Face token.",
    )
    parser.add_argument(
        "--allow-pattern",
        action="append",
        default=None,
        help="Optional allow pattern. Can be passed multiple times.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    local_dir = Path(args.local_dir)
    local_dir.mkdir(parents=True, exist_ok=True)

    snapshot_path = snapshot_download(
        repo_id=args.repo_id,
        repo_type="dataset",
        revision=args.revision,
        token=args.token,
        local_dir=str(local_dir),
        allow_patterns=args.allow_pattern,
    )

    print(f"Downloaded dataset snapshot to: {snapshot_path}")


if __name__ == "__main__":
    main()

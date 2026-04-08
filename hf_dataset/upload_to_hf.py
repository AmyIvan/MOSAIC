#!/usr/bin/env python3
"""Upload the MOSAIC dataset to a Hugging Face dataset repository.

This script uploads:

- hf_dataset/README.md -> README.md
- mosaic.jsonl -> data/mosaic.jsonl
- all.csv -> data/all.csv
- graph_p_results/* -> data/graph_p_results/*
- output_dir/*.pdf -> data/pdfs/shard_xx/*

The PDF upload is batched by shard to avoid very large folder uploads and to
allow simple resume behavior by skipping files that already exist in the repo.
"""

from __future__ import annotations

import argparse
import math
import os
import tempfile
from pathlib import Path

from huggingface_hub import HfApi


PDFS_PER_SHARD = 500


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Upload MOSAIC to Hugging Face Datasets.")
    parser.add_argument(
        "--repo-id",
        required=True,
        help="Dataset repository id, for example: YOUR_HF_NAMESPACE/mosaic-acl2025",
    )
    parser.add_argument(
        "--source-root",
        default=".",
        help="Local source dataset root containing mosaic.jsonl, all.csv, graph_p_results/, and output_dir/.",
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
        help="Create the dataset repository as private.",
    )
    parser.add_argument(
        "--skip-pdfs",
        action="store_true",
        help="Upload metadata files only and skip the PDF payload.",
    )
    parser.add_argument(
        "--max-pdf-files",
        type=int,
        default=None,
        help="Optional cap for PDF uploads, useful for dry runs.",
    )
    return parser.parse_args()


def ensure_repo(api: HfApi, repo_id: str, token: str | None, private: bool) -> None:
    api.create_repo(
        repo_id=repo_id,
        repo_type="dataset",
        token=token,
        private=private,
        exist_ok=True,
    )


def upload_static_files(api: HfApi, repo_id: str, revision: str, token: str | None, source_root: Path) -> None:
    api.upload_file(
        path_or_fileobj=str(source_root / "hf_dataset" / "README.md"),
        path_in_repo="README.md",
        repo_id=repo_id,
        repo_type="dataset",
        revision=revision,
        token=token,
        commit_message="Upload dataset card",
    )

    api.upload_file(
        path_or_fileobj=str(source_root / "mosaic.jsonl"),
        path_in_repo="data/mosaic.jsonl",
        repo_id=repo_id,
        repo_type="dataset",
        revision=revision,
        token=token,
        commit_message="Upload mosaic.jsonl",
    )

    api.upload_file(
        path_or_fileobj=str(source_root / "all.csv"),
        path_in_repo="data/all.csv",
        repo_id=repo_id,
        repo_type="dataset",
        revision=revision,
        token=token,
        commit_message="Upload all.csv",
    )

    api.upload_folder(
        folder_path=str(source_root / "graph_p_results"),
        path_in_repo="data/graph_p_results",
        repo_id=repo_id,
        repo_type="dataset",
        revision=revision,
        token=token,
        commit_message="Upload graph_p_results",
    )


def iter_pdf_files(pdf_root: Path) -> list[Path]:
    return sorted(
        path for path in pdf_root.rglob("*") if path.is_file() and path.suffix.lower() == ".pdf"
    )


def remote_pdf_path(index: int, filename: str) -> str:
    shard_name = f"shard_{index // PDFS_PER_SHARD:02d}"
    return f"data/pdfs/{shard_name}/{filename}"


def upload_pdf_batches(api: HfApi, repo_id: str, revision: str, token: str | None, pdf_files: list[Path]) -> None:
    existing = set(api.list_repo_files(repo_id=repo_id, repo_type="dataset", revision=revision, token=token))

    total_batches = math.ceil(len(pdf_files) / PDFS_PER_SHARD) if pdf_files else 0
    for batch_idx in range(total_batches):
        start = batch_idx * PDFS_PER_SHARD
        end = min(len(pdf_files), start + PDFS_PER_SHARD)
        batch = pdf_files[start:end]
        shard_name = f"shard_{batch_idx:02d}"

        with tempfile.TemporaryDirectory(prefix=f"mosaic_{shard_name}_") as tmp_dir:
            tmp_root = Path(tmp_dir)
            shard_dir = tmp_root / "data" / "pdfs" / shard_name
            shard_dir.mkdir(parents=True, exist_ok=True)

            included = 0
            for file_idx, pdf_path in enumerate(batch, start=start):
                path_in_repo = remote_pdf_path(file_idx, pdf_path.name)
                if path_in_repo in existing:
                    continue

                link_path = shard_dir / pdf_path.name
                os.symlink(pdf_path.resolve(), link_path)
                included += 1

            if included == 0:
                print(f"Skipping {shard_name}: all files already present.")
                continue

            print(f"Uploading {shard_name} with {included} new files...")
            api.upload_folder(
                folder_path=str(tmp_root),
                path_in_repo="",
                repo_id=repo_id,
                repo_type="dataset",
                revision=revision,
                token=token,
                commit_message=f"Upload PDF batch {shard_name}",
            )


def main() -> None:
    args = parse_args()
    source_root = Path(args.source_root).resolve()
    api = HfApi(token=args.token)

    ensure_repo(api, args.repo_id, args.token, args.private)
    upload_static_files(api, args.repo_id, args.revision, args.token, source_root)

    if args.skip_pdfs:
        print("Skipping PDF upload as requested.")
        return

    pdf_root = source_root / "output_dir"
    pdf_files = iter_pdf_files(pdf_root)
    if args.max_pdf_files is not None:
        pdf_files = pdf_files[: args.max_pdf_files]

    print(f"Preparing to upload {len(pdf_files)} PDF files.")
    upload_pdf_batches(api, args.repo_id, args.revision, args.token, pdf_files)
    print("Upload complete.")


if __name__ == "__main__":
    main()

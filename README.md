# MOSAIC Dataset for EMNLP 2026 Findings

**Paper title:** *MOSAIC: A Large-Scale Multimodal Open-Course Segmentation and Alignment Corpus in Chinese*  
**Authors:** Yuming Ai, Shuai Fan, Hua Xu, Fang Kong  
**Paper link:** ACL Anthology: Coming soon

This repository contains the GitHub-side release materials for the **MOSAIC** dataset accompanying an **EMNLP 2026 Findings** paper. The GitHub repository is intended for documentation, utility scripts, and release templates. The full dataset artifacts are hosted on **Hugging Face Datasets** as `AmyIvan/mosaic-acl2026`.

## Abstract

Real-world lectures follow a predefined topic inventory (e.g., a syllabus), but instructors often reorder, paraphrase, or skip items, creating mismatches between the outline and the spoken content. Lectures also contain non-topical utterances (openings, transitions and wrap-ups) that should not be assigned to any topic, yet existing corpora rarely model both challenges.
  We present \textbf{MOSAIC} (\textbf{M}ultimodal \textbf{O}pen-course \textbf{S}egmentation and \textbf{A}lignment corpus \textbf{I}n \textbf{C}hinese), a large-scale Chinese MOOC corpus for \emph{topic-guided segmentation and alignment} under predefined inventories, with explicit \emph{non-topical} labels and matched slide resources. MOSAIC includes \textbf{MOSAIC-G} (human-annotated gold benchmark with utterance-level topic alignment and matched slide decks) and \textbf{MOSAIC-S} (automatically labeled silver data), collectively covering 179 courses and 14{,}942 videos.
  To scale annotation, we propose \textbf{DORA} (\textbf{D}ual-stage \textbf{O}utline \textbf{R}efinement and \textbf{A}lignment), a two-stage pipeline that refines noisy inventories and then performs joint segmentation and topic assignment.
  Experiments show that silver supervision substantially improves the performance of local models and that incorporating slides consistently benefits knowledge-point extraction, a lecture-comprehension proxy.


## Overview

MOSAIC is a course-centric multimodal dataset built from online course content. The primary data file is `mosaic.jsonl`, which stores course-level metadata together with nested video-level annotations. Two auxiliary resources complement the main file:

- `graph_p_results/`: course-level knowledge graph JSON files keyed by the `kg` field in `mosaic.jsonl`
- `output_dir/`: reference slide PDFs associated with video-level `ref.doc` URLs

The `all.csv` file maps `ref.doc` URLs to the corresponding PDF filenames in `output_dir/`.

## Dataset Description

### Intended Use

This dataset is designed for research on:

- multimodal educational data understanding
- video-to-document grounding
- course knowledge graph construction and retrieval
- subtitle and caption quality analysis
- document-aware summarization and downstream LLM applications

### Components

- `mosaic.jsonl`: main structured dataset
- `graph_p_results/*.json`: auxiliary knowledge graphs
- `all.csv`: slide URL to PDF filename mapping
- `output_dir/*.pdf`: reference slide PDFs

### Scale

| Item | Count |
| --- | ---: |
| Courses in `mosaic.jsonl` | 179 |
| Videos nested in `mosaic.jsonl` | 14,942 |
| Knowledge graph JSON files | 167 |
| PDF slide files | 10,566 |
| `all.csv` mapping rows | 10,566 |
| Raw dataset size | ~12.17 GB (11.34 GiB) |

### Notes

- There is currently **no predefined train/dev/test split** in the released files.
- `mosaic.jsonl` is the main entry point for loading the dataset.
- `graph_p_results` is course-level auxiliary data. All non-empty `kg` values in `mosaic.jsonl` map to an existing graph JSON file.
- `all.csv` is a URL-to-filename mapping table for slide references. The main file stores slide references as URLs in `ref.doc`, not as local PDF filenames.

## Data Structure

### GitHub Repository Structure

```text
.
├── README.md
├── LICENSE
├── .gitignore
├── scripts/
│   ├── download.py
│   ├── load_dataset.py
│   └── stats.py
└── hf_dataset/
    ├── README.md
    └── upload_to_hf.py
```

### Hugging Face Dataset Repository Structure

```text
.
├── README.md
└── data/
    ├── mosaic.jsonl
    ├── all.csv
    ├── graph_p_results/
    │   ├── BIT-1001604004.json
    │   ├── BIT-1001605004.json
    │   └── ...
    └── pdfs/
        ├── shard_00/
        │   ├── <pdf files>
        │   └── ...
        ├── shard_01/
        └── ...
```

## Data Format

### 1. `mosaic.jsonl`

Each line is one JSON object representing one course.

#### Top-level schema

| Field | Type | Description |
| --- | --- | --- |
| `url` | `string` | Course homepage URL. |
| `course_title` | `string` | Course title as displayed on the source platform. |
| `contents` | `list[section]` | Ordered list of course sections. |
| `kg` | `string` or empty string | Course-level knowledge graph identifier. When non-empty, it maps to `graph_p_results/<kg>.json`. |
| `caption_anno` | `string` | Caption annotation category at course level. Observed values include `silver` and `gold`. |
| `overview` | `string` | Course overview or description. |
| `objectives` | `string` or `null` | Learning objectives. |
| `prerequisites` | `string` or `null` | Prerequisites or recommended background. |
| `references` | `string` or `null` | Course references or reading list. |

#### `contents` section schema

Each element of `contents` is a section object:

| Field | Type | Description |
| --- | --- | --- |
| `title` | `string` | Section title. |
| `courses` | `list[video]` | Ordered list of video items within the section. |

#### Video-level schema

Each element of `courses` is a video object:

| Field | Type | Description |
| --- | --- | --- |
| `video_url` | `string` | Video content URL. |
| `srt_url` | `string` | Subtitle source URL. |
| `summary` | `string` | Text summary for the video. |
| `subtitle` | `list[timed_text]` | Fine-grained subtitle segments. |
| `caption` | `list[timed_text]` | Coarser caption segments. |
| `video_title` | `string` | Video title. |
| `ref` | `object` | Reference metadata linking the video to auxiliary resources. |

#### `timed_text` schema

Used by both `subtitle` and `caption`.

| Field | Type | Description |
| --- | --- | --- |
| `index` | `integer` | Segment index. |
| `start_time` | `string` | Start timestamp in `HH:MM:SS.mmm` format. |
| `end_time` | `string` | End timestamp in `HH:MM:SS.mmm` format. |
| `sentence` | `string` | Segment text. |

#### `ref` schema

| Field | Type | Description |
| --- | --- | --- |
| `cate` | `string` | Reference category. Observed values include `silver`, `gold`, `copper`, and `no ref to match`. |
| `doc` | `list[string]` | Zero or more reference document URLs. These URLs are mapped to local PDF filenames via `all.csv`. |

#### Example lookup flow

For a given video item:

1. Read `ref.doc`
2. Look up each URL in `all.csv` using the `doc_url` column
3. Resolve the mapped filename inside `output_dir/` locally, or inside `data/pdfs/shard_xx/` in the Hugging Face dataset repository

### 2. `graph_p_results/*.json`

Each file is a course-level knowledge graph JSON document.

#### Top-level schema

| Field | Type | Description |
| --- | --- | --- |
| `code` | `integer` | Status code. |
| `message` | `string` or `null` | Message returned by the upstream pipeline. |
| `sampled` | `boolean` or `null` | Optional sampling flag from the upstream pipeline. |
| `traceId` | `string` or `null` | Optional trace identifier. |
| `result` | `object` | Main knowledge graph payload. |

#### `result` schema

| Field | Type | Description |
| --- | --- | --- |
| `mocKgNodeDtoList` | `list[node]` | Flattened knowledge graph node list. |

#### Node schema

Observed node objects include the following fields:

| Field | Type | Description |
| --- | --- | --- |
| `id` | `integer` | Node identifier. |
| `parentId` | `integer` | Parent node identifier. Root nodes usually use `-1`. |
| `knowledgeGraphId` | `integer` | Knowledge graph identifier from the upstream system. |
| `nodeName` | `string` | Node title or concept name. |
| `description` | `string` or `null` | Node description. |
| `position` | `integer` | Display or ordering position. |
| `level` | `integer` | Node depth level. |
| `childCount` | `integer` | Number of children. |
| `children` | `list[node]` or `null` | Nested children for some nodes. |
| `knowledgeCount` | `integer` or `null` | Optional upstream count field. |
| `questionCount` | `integer` or `null` | Optional upstream count field. |
| `labelNameList` | `list[string]` or `null` | Optional label list. |
| `createTime` | `string` or `null` | Creation timestamp. |
| `updateTime` | `string` or `null` | Update timestamp. |
| `mocKgNodeMemberStatisticsDto` | `object` or `null` | Optional upstream statistics field. |
| `mocKgNodeAvgStatisticsDto` | `object` or `null` | Optional upstream statistics field. |

### 3. `all.csv`

The CSV file maps reference document URLs to PDF filenames.

| Column | Type | Description |
| --- | --- | --- |
| `doc_url` | `string` | Reference slide URL found in `mosaic.jsonl -> contents[*].courses[*].ref.doc`. |
| `filename` | `string` | PDF filename stored in `output_dir/`. |

## Statistics

| Metric | Value |
| --- | ---: |
| Courses | 179 |
| Videos | 14,942 |
| Graph JSON files | 167 |
| PDF files | 10,566 |
| Slide mapping rows | 10,566 |
| Unique `ref.doc` URLs used by the main file | 7,976 |
| Raw source size | ~12.17 GB (11.34 GiB) |
| `mosaic.jsonl` size | ~353 MB |
| `graph_p_results/` size | ~104 MB |
| `all.csv` size | ~1.94 MB |
| `output_dir/` size | ~11.69 GB |

## Download and Usage

### Option 1: Download the full dataset with `huggingface_hub`

```python
from huggingface_hub import snapshot_download

local_path = snapshot_download(
    repo_id="AmyIvan/mosaic-acl2026",
    repo_type="dataset",
    local_dir="mosaic_data",
)

print(local_path)
```

### Option 2: Load `mosaic.jsonl` directly with `datasets`

```python
from datasets import load_dataset

dataset = load_dataset(
    "json",
    data_files={
        "train": "hf://datasets/AmyIvan/mosaic-acl2026/data/mosaic.jsonl"
    },
)

print(dataset["train"][0].keys())
```

### Utility scripts

```bash
python scripts/download.py --repo-id AmyIvan/mosaic-acl2026 --local-dir ./downloads/mosaic
python scripts/load_dataset.py --root .
python scripts/stats.py --root .
```

## Citation

```bibtex
@inproceedings{ai-etal-2026-mosaic,
  title = {MOSAIC: A Large-Scale Multimodal Open-Course Segmentation and Alignment Corpus in Chinese},
  author = {Ai, Yuming and Fan, Shuai and Xu, Hua and Kong, Fang},
  booktitle = {Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics},
  year = {2026}
}
```

## License

This repository is released under **CC BY-NC-SA 4.0**. See `LICENSE` for the full license notice.

The GitHub repository is intended for code, documentation, and release tooling. The full data payload should be published through Hugging Face Datasets following the structure described above.

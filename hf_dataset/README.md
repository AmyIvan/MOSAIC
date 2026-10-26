---
pretty_name: MOSAIC
license: other
license_name: mosaic-component-specific-terms
license_link: https://github.com/AmyIvan/MOSAIC/blob/main/DATA_RIGHTS.md
language:
  - zh
  - en
task_categories:
  - summarization
  - text-generation
  - feature-extraction
size_categories:
  - 10K<n<100K
tags:
  - education
  - multimodal
  - subtitles
  - knowledge-graph
  - slides
---

# MOSAIC

**Paper:** [MOSAIC: A Large-Scale Multimodal Open-Course Segmentation and Alignment Corpus in Chinese](https://aclanthology.org/2026.findings-emnlp.246/) ([PDF](https://aclanthology.org/2026.findings-emnlp.246.pdf)).

## Dataset Summary

MOSAIC is a course-centric multimodal dataset accompanying a Findings of EMNLP 2026 paper. The dataset centers on `mosaic.jsonl`, a JSONL file that stores course-level metadata together with nested video-level summaries, subtitles, captions, and auxiliary references.

The public release also includes:

- `data/graph_p_results/`: course-level knowledge graph JSON files keyed by `kg`
- `data/all.csv`: source-resource metadata for video-level slide references

MOSAIC records video-level links to matched slide resources. It does **not** redistribute original videos, full slide decks, rendered slide pages, or slide OCR text, and it does not provide manually annotated utterance-to-slide-page alignment.

## Supported Tasks

- topic-guided lecture segmentation and topic alignment
- explicit non-topical utterance modeling
- subtitle and caption analysis
- course knowledge graph grounding
- video-level slide-resource linking
- document-aware summarization and educational NLP

## Languages

The dataset is primarily in Chinese, with a smaller amount of English content in titles, references, and course materials.

## Dataset Structure

```text
.
├── README.md
├── LICENSE
├── DATA_RIGHTS.md
└── data/
    ├── mosaic.jsonl
    ├── all.csv
    └── graph_p_results/
        ├── BIT-1001604004.json
        └── ...
```

## Data Instances

### Main file: `data/mosaic.jsonl`

Each line is one course record with the following top-level fields:

- `url`
- `course_title`
- `contents`
- `kg`
- `caption_anno`
- `overview`
- `objectives`
- `prerequisites`
- `references`

Each video entry inside `contents[*].courses[*]` contains:

- `video_url`
- `srt_url`
- `summary`
- `subtitle`
- `caption`
- `video_title`
- `ref`

The `ref` object includes:

- `cate`: reference category
- `doc`: zero or more video-level reference document URLs

The `ref.doc` values are video-level resource links, not utterance-to-page labels.

### Knowledge graphs: `data/graph_p_results/*.json`

Each knowledge graph file contains a top-level object with:

- `code`
- `message`
- `sampled`
- `traceId`
- `result`

The main graph payload is stored in:

- `result.mocKgNodeDtoList`

### Slide-resource mapping: `data/all.csv`

Columns:

- `doc_url`: document URL referenced in `mosaic.jsonl`
- `filename`: internal source filename retained for metadata consistency

The corresponding source files are not included in the public release. Access to linked resources remains subject to the source platform's terms and applicable permissions.

## Dataset Creation

MOSAIC is constructed from publicly accessible courses on iCourse163, a major Chinese MOOC platform. The source data follows a four-level hierarchy of course, chapter, video, and topic. Each course provides course-level metadata; chapters group related videos and supporting materials; videos include timestamped ASR transcripts, instructor-provided knowledge-point outlines, and summaries; and topics correspond to the predefined knowledge points used for alignment.

MOSAIC comprises two subsets. MOSAIC-G is a human-annotated gold benchmark built from six diverse courses with utterance-level topic labels, explicit non-topical labels, and video-level links to matched slide resources. MOSAIC-S is a large silver subset for the remaining courses produced with DORA, a two-stage pipeline that first refines noisy topic inventories and then performs joint segmentation and topic assignment. Its video-to-slide-resource links are produced automatically using title matching, rule-based filtering, and LLM verification. No manual utterance-to-slide-page annotations are included in either subset.

## Statistics

| Metric | Value |
| --- | ---: |
| Courses | 179 |
| Videos | 14,942 |
| Knowledge graph JSON files | 167 |
| Videos with matched slide resources | 10,385 |
| Unique matched slide-resource URLs used | 7,976 |

## Release Scope and Licensing

The public release focuses on MOSAIC annotations, metadata, resource links, knowledge-graph resources, documentation, and code. Original course videos, full slide decks, rendered slide-page images, and slide OCR text are not redistributed.

The CC BY-NC-SA 4.0 notice applies only to original MOSAIC materials for which the authors hold the necessary rights. It does not license third-party educational source content. Source-derived fields and linked resources remain subject to their respective terms and applicable permissions. See `DATA_RIGHTS.md` for the complete component-specific scope.

## Citation Information

If you use MOSAIC in your research, please cite our paper using the official [ACL Anthology BibTeX](https://aclanthology.org/2026.findings-emnlp.246.bib):

```bibtex
@inproceedings{ai-etal-2026-mosaic,
    title = "{MOSAIC}: A Large-Scale Multimodal Open-Course Segmentation and Alignment Corpus in {C}hinese",
    author = "Ai, Yuming  and
      Fan, Shuai  and
      Xu, Hua  and
      Kong, Fang",
    editor = "Lee, Hung-Yi  and
      Dev, Sunipa  and
      Li, Jessy  and
      Elliott, Desmond",
    booktitle = "Findings of the {A}ssociation for {C}omputational {L}inguistics: {EMNLP} 2026",
    month = oct,
    year = "2026",
    address = "Budapest, Hungary",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/2026.findings-emnlp.246/",
    pages = "5176--5195",
    ISBN = "979-8-89176-462-0"
}
```

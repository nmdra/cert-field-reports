# CKAD Field Report

Self-contained field report on the **Certified Kubernetes Application Developer (CKAD)** exam, built from public Reddit posts in the trailing 12 months (20 December 2025 to 20 December 2026; archive lag ends 17 December 2026).

- Final PDF: `CKAD-field-report.pdf` (also `report/build/report/report.pdf` after a build)
- Numeric source of truth: `data/summary.json`
- Sample: **7 core reports**, 8 context posts, 0 outcome-only posts, 91 core comments, 108 context comments, 6 core published score(s).
- Caveat: Core sample is very small (7 reports, 6 scores). The 65% score is an explicit override for a post that failed by 1% against the 66% pass mark. See the report's "Limits" section before quoting any count.

## Data sources

The shared crawl covers ten communities via the Arctic Shift archive API: r/KubernetesCerts, r/CKAExam, r/cks, r/cloudnative, r/devops, r/devopsjobs, r/kubernetes, r/learnKubernetes, r/linuxadmin and r/sre. The r/CKAExam archive ends on 24 May 2026 because of a subreddit restriction. No usable r/ckad archive exists. Crossposts are deduplicated by normalised title + author, keeping the highest-engagement copy.

Raw crawl files (`data/raw_*.json`, ~40 MB per report and identical across the three reports) are excluded from git; regenerate them with `scripts/crawl_posts.py` or supply your own copies.

## Reproduce

Run from this project directory:

```sh
# 1. Build the filtered sample (raw_*.json are the shared crawl files)
python3 scripts/build_sample.py --exam CKAD --min-score 5 --min-comments 5

# 2. Fetch comments for selected posts (already cached in data/comments.json)
python3 scripts/fetch_comments.py --help

# 3. Compute analysis and append verified quotes to summary.json
python3 scripts/extended_analysis.py --config data/config.json --tables data/tables.json \
  --raw data/raw_posts.json --posts data/strong_posts.json --context data/context_posts.json \
  --comments data/comments.json --stats data/selection_stats.json --out data
python3 scripts/curate_evidence.py --summary data/summary.json --posts data/strong_posts.json \
  --comments data/comments.json --spec data/evidence_spec.json

# 4. Render TeX content from summary.json, then build the PDF
python3 scripts/render_report.py
cd report && tectonic -X build --keep-logs -p
cp build/report/report.pdf ../CKAD-field-report.pdf
```

## Files

- `data/summary.json` — every number used in the report, plus verified quotes, practice pairs and timeline examples.
- `data/strong_posts.json` — core sample.
- `data/context_posts.json` — multi-certification / other-exam-primary posts, excluded from core denominators.
- `data/outcome_only.json` — short outcome-only posts (KCNA only).
- `data/exclusions.json` — manual exclusions with reasons.
- `data/evidence_spec.json` — curated quote keys and structured examples; checked verbatim by `scripts/curate_evidence.py`.
- `data/comments.json` — comments for core/context/outcome-only threads only.
- `report/src/content/*.tex.tmpl` — TeX templates; `*.tex` are rendered from `summary.json` by `scripts/render_report.py`.
- `report/src/design/`, `report/src/figures/` — exam palette, cover, layout and chart colours.
- `report/src/assets/` — official badge PNGs on transparent backgrounds.

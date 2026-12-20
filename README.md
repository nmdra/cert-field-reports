# Kubernetes Certification Field Reports

**What test-takers actually reported about KCNA, CKA and CKAD — built from 26,563 public Reddit posts, not vendor marketing.**

[![KCNA](https://img.shields.io/badge/KCNA-Field%20Report-0E7490?style=flat-square)](kubernetes-kcna-field-report/KCNA-field-report.pdf)
[![CKA](https://img.shields.io/badge/CKA-Field%20Report-1E3A8A?style=flat-square)](kubernetes-cka-field-report/CKA-field-report.pdf)
[![CKAD](https://img.shields.io/badge/CKAD-Field%20Report-7C3AED?style=flat-square)](kubernetes-ckad-field-report/CKAD-field-report.pdf)
[![Window](https://img.shields.io/badge/window-20%20Dec%202025%20–%2017%20Dec%202026-0369A1?style=flat-square)](#method)
[![License](https://img.shields.io/badge/license-MIT-0E7490?style=flat-square)](LICENSE)

<p align="center">
  <a href="kubernetes-kcna-field-report/KCNA-field-report.pdf"><img src="docs/covers/kcna.png" width="31%" alt="KCNA Field Report cover"></a>
  &nbsp;
  <a href="kubernetes-cka-field-report/CKA-field-report.pdf"><img src="docs/covers/cka.png" width="31%" alt="CKA Field Report cover"></a>
  &nbsp;
  <a href="kubernetes-ckad-field-report/CKAD-field-report.pdf"><img src="docs/covers/ckad.png" width="31%" alt="CKAD Field Report cover"></a>
</p>

Three self-contained field reports on the Kubernetes certifications: what the exam felt like, what was on it, which study resources people named, how long they studied, why people failed, and a 30-day plan with decision triggers and an exam-day checklist. Every number comes from a single `data/summary.json` per report; every quote is checked verbatim against the stored post or comment text.

> **Read the sample sizes first.** The public record is uneven: **52 core reports for CKA**, **7 for CKAD** and only **2 for KCNA**. KCNA and CKAD are annotated small-sample records, not surveys. None of these reports claims a pass rate. See [Limits](#limits-and-caveats).

## The reports

| Exam | PDF | Pages | Core reports | Context posts | Outcome-only | Scores in sample | Core comments |
|---|---|---:|---:|---:|---:|---|---:|
| **KCNA** — Kubernetes and Cloud Native Associate | [KCNA-field-report.pdf](kubernetes-kcna-field-report/KCNA-field-report.pdf) | 28 | **2** | 8 | 1 | 1 scale score (850) | 6 |
| **CKA** — Certified Kubernetes Administrator | [CKA-field-report.pdf](kubernetes-cka-field-report/CKA-field-report.pdf) | 29 | **52** | 9 | 0 | 30 percentages (median 86, range 30–99) | 940 |
| **CKAD** — Certified Kubernetes Application Developer | [CKAD-field-report.pdf](kubernetes-ckad-field-report/CKAD-field-report.pdf) | 27 | **7** | 8 | 0 | 6 percentages (median 86, range 65–91) | 91 |

Each PDF follows the same structure:

1. **Cover, contents and executive summary**
2. **How to read the report** — sample funnel, core vs context, what is counted
3. **Part 1 — What test-takers report** — difficulty, official exam frame, domain weights, question/topic mix, exam day, results, invalidation, cost
4. **Part 2 — Study resources and failure modes** — resource counts, practice habits, study windows, practice-vs-real pairs, why people fail
5. **Part 3 — Your month** — a 30-day plan, requirement-to-first-move decision triggers, exam-day checklist
6. **Appendix** — score distribution, top posts, context-post tables, method and limits, edition record

## At a glance

| Exam | Official format | Pass mark | Fee | Validity | Strongest signals in the sample |
|---|---|---:|---:|---:|---|
| **KCNA** | 60 multiple-choice questions, 90 minutes | 75% | $250 | 2 years | One core pass called it harder than expected; the other core report is an internet-data-usage estimate (~600–700 MB for the exam). Context posts carry most study advice. |
| **CKA** | Online proctored, performance-based, 120 minutes | 66% | $445 | 2 years | Speed, troubleshooting and documentation lookup dominate; 30 published scores with a median of 86%; 5 below the pass mark. |
| **CKAD** | Online proctored, performance-based, 120 minutes | 66% | $445 | 2 years | Jobs/CronJobs named in all 7 core reports; YAML accuracy and verification are recurring themes; 6 published scores. |

Official facts were checked on **20 December 2026** against Linux Foundation and CNCF sources and are recorded in `data/config.json` / `data/summary.json`. They are not derived from Reddit.

## Method

A script collected posts from ten communities through the [Arctic Shift](https://arctic-shift.photon-reddit.com/) archive API for **20 December 2025 to 20 December 2026** (archive lag ends **17 December 2026**):

`r/KubernetesCerts` · `r/CKAExam` · `r/cks` · `r/cloudnative` · `r/devops` · `r/devopsjobs` · `r/kubernetes` · `r/learnKubernetes` · `r/linuxadmin` · `r/sre`

Crossposts are deduplicated by normalised title + author, keeping the highest-engagement copy; comment counts are never merged. Each post is assigned to one primary exam. Multi-certification or other-exam-primary posts become **context posts** and are excluded from per-exam score and outcome denominators.

| Funnel stage | CKA | CKAD | KCNA |
|---|---:|---:|---:|
| Raw posts crawled (10 communities) | 26,563 | 26,563 | 26,563 |
| Mentions in title or body | 657 | 197 | 53 |
| After crosspost deduplication | 589 | 167 | 48 |
| After removing other-exam-primary titles | 380 | 63 | 48 |
| After moving multi-cert posts to context | 374 | 59 | 36 |
| After manual exclusions (vendor, career, admin, question threads, recalled tasks) | 307 | 45 | 12 |
| Body of 300+ characters | 143 | 17 | 2 |
| After engagement floor (CKA score ≥ 10 or comments ≥ 8; CKAD score ≥ 5 or comments ≥ 5; KCNA all substantial bodies) | **52** | **7** | **2** |
| Context posts kept separately | 9 | 8 | 8 |
| Outcome-only posts kept separately | 0 | 0 | 1 |
| Core comments after AutoModerator removal | 940 | 91 | 6 |
| Context comments | 169 | 108 | 149 |

Excluded throughout: vendor/self-promotion, job/career posts, other-exam-primary posts, removed or deleted bodies, exam dumps and recalled task walkthroughs, and non-report question threads where identified. Removed/deleted comments and AutoModerator boilerplate are dropped.

Topic, resource and logistics counts are case-insensitive presence counts: repeated advice inside one post counts once per post, and one post can name several items. Scores are at most one value per core post, skipping practice, mock, hypothetical and other-certification contexts. KCNA's one core scale score (850) is kept separate from context percentages (93%, 90%) and is never averaged or converted.

Quoted sentences are verified against stored post/comment text by `scripts/curate_evidence.py`. No exam dumps, live exam questions or recalled task walkthroughs are used.

## Repository layout

```text
.
├── kubernetes-cka-field-report/     # CKA report, data, scripts and TeX source
├── kubernetes-ckad-field-report/    # CKAD report, data, scripts and TeX source
├── kubernetes-kcna-field-report/    # KCNA report, data, scripts and TeX source
├── docs/covers/                     # Cover previews used in this README
└── .github/workflows/validate.yml   # CI: verify quotes and rendered TeX are in sync
```

Each project directory contains:

```text
<exam>-field-report/
├── <EXAM>-field-report.pdf          # Final built report
├── README.md                        # Project-specific sample notes and commands
├── data/
│   ├── summary.json                 # Sole numeric source of truth for the report
│   ├── config.json                  # Official facts, domain weights, pass mark, overrides
│   ├── strong_posts.json            # Core sample
│   ├── context_posts.json           # Multi-cert / other-exam-primary posts (excluded from core)
│   ├── outcome_only.json            # Short outcome-only posts (KCNA)
│   ├── comments.json                # Comments for selected threads only
│   ├── evidence_spec.json           # Curated quote keys, practice pairs and timeline examples
│   ├── exclusions.json              # Manual exclusions with reasons
│   └── selection_stats.json         # Reproducible funnel counts
├── scripts/
│   ├── crawl_posts.py               # Arctic Shift post crawl
│   ├── build_sample.py              # Dedup, filter and freeze one exam's sample
│   ├── fetch_comments.py            # Fetch selected comment threads
│   ├── extended_analysis.py         # Topics, resources, scores, logistics, timelines
│   ├── curate_evidence.py           # Verify every quote verbatim and attach it
│   └── render_report.py             # Render TeX templates from summary.json
└── report/
    ├── Tectonic.toml
    └── src/
        ├── content/                 # *.tex.tmpl templates → rendered *.tex
        ├── design/                  # Exam palette, cover, headers, layout, typography
        ├── figures/                 # Chart styles
        ├── assets/                  # Official badge PNGs (transparent background)
        └── profiles/                # Layout profiles
```

Raw crawl files (`data/raw_*.json`, ~40 MB per report and identical across all three) and build artifacts are excluded from git. They can be regenerated with `scripts/crawl_posts.py`.

## Reproduce

Requirements: Python 3.11+ (standard library only) and [Tectonic](https://tectonic-typesetting.github.io/) for the PDF build.

```sh
# 0. From a project directory, re-crawl the ten communities (needs network)
for sub in KubernetesCerts CKAExam cks cloudnative devops devopsjobs kubernetes learnKubernetes linuxadmin sre; do
  python3 scripts/crawl_posts.py --subreddit "$sub" --after 2025-12-20 --out "data/raw_${sub}.json"
done

# 1. Build the filtered sample
#    CKA:  --exam CKA  --min-score 10 --min-comments 8
#    CKAD: --exam CKAD --min-score 5  --min-comments 5
#    KCNA: --exam KCNA
python3 scripts/build_sample.py --exam CKA --min-score 10 --min-comments 8

# 2. Fetch comments for selected threads (already cached in data/comments.json)
python3 scripts/fetch_comments.py --posts data/strong_posts.json --out data/comments.json

# 3. Recompute analysis and verify curated quotes
python3 scripts/extended_analysis.py --config data/config.json --tables data/tables.json \
  --raw data/raw_posts.json --posts data/strong_posts.json --context data/context_posts.json \
  --comments data/comments.json --stats data/selection_stats.json --out data
python3 scripts/curate_evidence.py --summary data/summary.json --posts data/strong_posts.json \
  --comments data/comments.json --spec data/evidence_spec.json

# 4. Render TeX from summary.json and build the PDF
python3 scripts/render_report.py
cd report && tectonic -X build --keep-logs -p
cp build/report/report.pdf ../CKA-field-report.pdf
```

Each project has its own `README.md` with the same steps and its sample specifics.

## Limits and caveats

- **Very small core samples for KCNA (2) and CKAD (7).** Counts of 1 or 2 are single anecdotes; topic and resource rankings are not stable. Do not generalise medians, means or pass shares.
- **No pass-rate claims.** Posters are self-selected; people who pass post more often than people who fail, and scores are self-reported and unverified.
- **Archive gaps.** The `r/CKAExam` archive stops on **24 May 2026** because of a subreddit restriction. No usable `r/ckad` archive could be obtained; CKAD evidence is concentrated in `r/KubernetesCerts` and cross-cert threads. `r/ckad`, `r/cncf`, `r/CKA`, `r/KCNA` and `r/KubernetesCertifications` were rejected or effectively empty.
- **Mixed KCNA score formats.** One core report states 850 on a reported scale; context and outcome-only posts mention percentages. They are kept separate and never converted or averaged.
- **Recall and word-matching bias.** Authors describe what they noticed on their form. Topic counts are not official domain weights and should not be read as a question blueprint.
- **Deleted or removed content.** Removed/deleted bodies are excluded; archive threads can be incomplete.
- **No invalidation evidence.** No selected thread reports score invalidation, data forensics, an appeal or a stopped exam. That is a gap in the sample, not evidence that no such cases exist.
- **Official facts change.** The exam version, domain weights and policies were checked on 20 December 2026 (Kubernetes v1.37; v1.38 released 16 December 2026). Confirm the current Linux Foundation/CNCF guide before booking.

## License and disclaimer

Code and report text are released under the [MIT License](LICENSE). Reddit posts and comments remain the property of their authors; only short quotations with attribution to subreddit, date and score are included. Kubernetes, KCNA, CKA, CKAD and the certification badges are trademarks of The Linux Foundation / CNCF; they are used here for identification only. This is independent study material, not an official Linux Foundation or CNCF publication.

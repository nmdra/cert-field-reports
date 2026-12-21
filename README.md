# Cloud Certification Field Reports

**What test-takers actually reported about AWS CLF-C02, SOA-C03 and SAA-C03, KCNA, CKA, CKAD and HashiCorp Terraform Associate (004) — built from public Reddit posts, not vendor marketing.**

[![CLF-C02](https://img.shields.io/badge/CLF--C02-Field%20Report-0F766E?style=flat-square)](aws-cloud-practitioner-field-report/CLF-C02-field-report.pdf)
[![SOA-C03](https://img.shields.io/badge/SOA--C03-Field%20Report-1D4ED8?style=flat-square)](aws-cloudops-engineer-field-report/SOA-C03-field-report.pdf)
[![SAA-C03](https://img.shields.io/badge/SAA--C03-Field%20Report-7C2D12?style=flat-square)](aws-solutions-architect-associate-field-report/SAA-C03-field-report.pdf)
[![KCNA](https://img.shields.io/badge/KCNA-Field%20Report-0E7490?style=flat-square)](kubernetes-kcna-field-report/KCNA-field-report.pdf)
[![CKA](https://img.shields.io/badge/CKA-Field%20Report-1E3A8A?style=flat-square)](kubernetes-cka-field-report/CKA-field-report.pdf)
[![CKAD](https://img.shields.io/badge/CKAD-Field%20Report-7C3AED?style=flat-square)](kubernetes-ckad-field-report/CKAD-field-report.pdf)
[![Terraform](https://img.shields.io/badge/Terraform%20Associate%20004-Field%20Report-652B93?style=flat-square)](terraform-associate-004-field-report/terraform-associate-004-field-report.pdf)
[![Windows](https://img.shields.io/badge/windows-Jun%202025%20–%20Dec%202026-0369A1?style=flat-square)](#method)
[![License](https://img.shields.io/badge/license-MIT-0E7490?style=flat-square)](LICENSE)

<p align="center">
  <a href="aws-cloud-practitioner-field-report/CLF-C02-field-report.pdf"><img src="docs/covers/clf.png" width="13%" alt="CLF-C02 Field Report cover"></a>
  <a href="aws-cloudops-engineer-field-report/SOA-C03-field-report.pdf"><img src="docs/covers/soa.png" width="13%" alt="SOA-C03 Field Report cover"></a>
  <a href="aws-solutions-architect-associate-field-report/SAA-C03-field-report.pdf"><img src="docs/covers/saa.png" width="13%" alt="SAA-C03 Field Report cover"></a>
  <a href="kubernetes-kcna-field-report/KCNA-field-report.pdf"><img src="docs/covers/kcna.png" width="13%" alt="KCNA Field Report cover"></a>
  <a href="kubernetes-cka-field-report/CKA-field-report.pdf"><img src="docs/covers/cka.png" width="13%" alt="CKA Field Report cover"></a>
  <a href="kubernetes-ckad-field-report/CKAD-field-report.pdf"><img src="docs/covers/ckad.png" width="13%" alt="CKAD Field Report cover"></a>
  <a href="terraform-associate-004-field-report/terraform-associate-004-field-report.pdf"><img src="docs/covers/terraform.png" width="13%" alt="Terraform Associate 004 Field Report cover"></a>
</p>

Seven self-contained field reports: three AWS certifications, three Kubernetes certifications and HashiCorp Terraform Associate (004). Each covers what the exam felt like, what was on it, which study resources people named, how long they studied, why people failed, and a 30-day plan with decision triggers and an exam-day checklist. Every number comes from a single `data/summary.json` per report; quotes are checked against the stored post and comment text.

> **Read the sample sizes first.** The public record is uneven: **680 reports for SAA-C03**, **203 for CLF-C02**, **72 for SOA-C03**, **52 core reports for CKA**, **33 posts for Terraform Associate (004)**, **7 for CKAD** and only **2 for KCNA**. SOA-C03 mixes 26 legacy SOA-C02/SysOps reports with 46 SOA-C03 reports and has only 5 scaled scores; Terraform has no numeric scores; KCNA and CKAD are annotated small-sample records, not surveys. None of these reports claims a pass rate. See [Limits](#limits-and-caveats).

## The reports

| Exam | PDF | Pages | Core sample | Comments read | Scores in sample | Notes |
|---|---|---:|---:|---|---|---|
| **CLF-C02** — AWS Certified Cloud Practitioner | [CLF-C02-field-report.pdf](aws-cloud-practitioner-field-report/CLF-C02-field-report.pdf) | 22 | **203** reports | 2,620 (203 threads) | 37 scaled scores (median 805, range 650–1000; 36 ≥ 700) | 140 pass titles, 5 fail, 58 neutral |
| **SOA-C03** — AWS Certified CloudOps Engineer – Associate | [SOA-C03-field-report.pdf](aws-cloudops-engineer-field-report/SOA-C03-field-report.pdf) | 23 | **72** reports | 612 (70 threads) | 5 scaled scores (median 844, range 655–877; 4 ≥ 720) | 26 legacy SOA-C02/SysOps + 46 SOA-C03 reports; 23 pass, 3 fail, 46 neutral |
| **SAA-C03** — AWS Certified Solutions Architect – Associate | [SAA-C03-field-report.pdf](aws-solutions-architect-associate-field-report/SAA-C03-field-report.pdf) | 18 | **680** reports | 6,468 (180 threads) | 143 scaled scores (median 807, range 679–996; 132 ≥ 720, 11 below) | 471 pass, 17 fail, 192 neutral; 9 invalidation/data-forensics threads |
| **KCNA** — Kubernetes and Cloud Native Associate | [KCNA-field-report.pdf](kubernetes-kcna-field-report/KCNA-field-report.pdf) | 28 | **2** reports (+8 context, 1 outcome-only) | 6 core (+149 context) | 1 scale score (850) | Very small sample; mixed score formats kept separate |
| **CKA** — Certified Kubernetes Administrator | [CKA-field-report.pdf](kubernetes-cka-field-report/CKA-field-report.pdf) | 29 | **52** reports (+9 context) | 940 core (+169 context) | 30 percentages (median 86, range 30–99) | 33 pass, 8 fail, 11 other; 5 below the pass mark |
| **CKAD** — Certified Kubernetes Application Developer | [CKAD-field-report.pdf](kubernetes-ckad-field-report/CKAD-field-report.pdf) | 27 | **7** reports (+8 context) | 91 core (+108 context) | 6 percentages (median 86, range 65–91) | Small sample; 3 pass, 1 fail, 3 other |
| **Terraform Associate (004)** — HashiCorp Certified | [terraform-associate-004-field-report.pdf](terraform-associate-004-field-report/terraform-associate-004-field-report.pdf) | 17 | **33** posts | 312 (32 threads) | No numeric score (section-based) | 9 pass titles, 1 fail title; all 33 mention 004, 7 also mention 003 |

All seven follow the same editorial shape: cover, contents, executive summary, how-to-read, Part 1 (exam experience, facts, question mix, exam day), Part 2 (resources, study windows, practice vs real, why people fail), a 30-day plan with decision triggers and an exam-day checklist, and an appendix (score/result evidence, top posts, method and limits, edition notes).

## At a glance

| Exam | Format and delivery | Pass mark | Fee | Strongest signals in the sample |
|---|---|---:|---:|---|
| **CLF-C02** | 65 questions (50 scored, 15 unscored), 90 minutes, no labs; Pearson VUE centre or OnVUE online proctored | 700/1000 | $100 | 203 reports; practice exams named in 168, Maarek 126, Tutorials Dojo 99; 81 mention ≤2 weeks of study; 36 of 37 scores ≥700. No actual invalidation reported; one result-delay/anxiety thread. |
| **SOA-C03** | 65 questions (50 scored, 15 unscored), 130 minutes, no labs; multiple choice and multiple response | 720/1000 | $150 | 72 reports; 26 legacy SOA-C02/SysOps and 46 SOA-C03; practice exams 51, Tutorials Dojo 44, Maarek 41; 19 mention ≤2 weeks; only 5 scores; no invalidation in sample. |
| **SAA-C03** | 65 scored questions, 130 minutes, scenario-heavy; Pearson VUE centre or OnVUE online proctored | 720/1000 | Not tabulated (vouchers/discounts common in posts) | 680 reports; practice exams 478, Tutorials Dojo 447, Maarek 414; 143 scores with 132 ≥720; 180 mention ≤2 weeks; 9 invalidation/data-forensics threads. |
| **KCNA** | 60 multiple-choice questions, 90 minutes | 75% | $250 | One core pass called it harder than expected; the other core report is an internet-data-usage estimate (~600–700 MB for the exam). Context posts carry most study advice. |
| **CKA** | Online proctored, performance-based, 120 minutes | 66% | $445 | Speed, troubleshooting and documentation lookup dominate; 30 published scores with a median of 86%; 5 below the pass mark. |
| **CKAD** | Online proctored, performance-based, 120 minutes | 66% | $445 | Jobs/CronJobs named in all 7 core reports; YAML accuracy and verification are recurring themes; 6 published scores. |
| **Terraform Associate (004)** | 57 questions, 60 minutes, online proctored via Certiverse; multiple choice, multiple response and fill-in-the-blank | No numeric score; each section is marked meets expectations or needs improvement | ≈$70.50 cited in one post | State/locking and variables/outputs dominate; 004 adds lifecycle rules, check blocks, ephemeral secrets and moved/import blocks; study time clusters at 3–6 weeks. |

Official facts for the Kubernetes reports were checked on **20 December 2026** against Linux Foundation and CNCF sources and are recorded in `data/config.json` / `data/summary.json`. AWS facts are recorded in each report's `data/summary.json` and exam table, drawn from the AWS exam guide and AWS exam-update notices. Terraform facts come from the selected `r/terraform` posts and the report's exam table. Confirm the current official guide before booking; none of the facts are derived from marketing material.

## Method

### AWS reports (shared crawl)

A script collected posts from **`r/AWSCertifications`** through the [Arctic Shift](https://arctic-shift.photon-reddit.com/) archive API for **1 June 2025 to 17 December 2026**. The raw crawl is shared by all three AWS reports (8,954 posts; ~7.5 MB per project, identical across the three). Selected post dates run from June 2025 to December 2026: CLF 1 June–2 December, SOA 3 June–30 November, SAA 1 June–13 December.

| Funnel stage | CLF-C02 | SOA-C03 | SAA-C03 |
|---|---:|---:|---:|
| Raw posts crawled (`r/AWSCertifications`) | 8,954 | 8,954 | 8,954 |
| Title matches | 1,042 | 189 | 2,275 |
| After excluding other-certificate-first / pure SAP or Professional titles | 989 | 160 | 2,164 |
| After manual exclusions (vendor, dump, career, duplicate, off-topic, etc.) | 948 (41 removed) | 141 (19 removed) | — (none) |
| Body of 300+ characters | 483 | 72 | 1,325 |
| After engagement floor (CLF 10+ points or 8+ comments; SOA no floor; SAA 15+ points or 12+ comments) | **203** | **72** | **680** |
| Comment threads read | 203 | 70 | 180 |
| Comments after AutoModerator removal | 2,620 | 612 | 6,468 |
| Posts with a numeric score | 37 | 5 | 143 |

Scores use at most one scaled score per post; practice, mock, hypothetical and other-certification contexts are skipped, percentages are not converted, and conflicting or prior-attempt-only scores are excluded. Counts are case-insensitive keyword presence counts over titles, bodies and comments: repeated advice inside one post counts once per post, and a mention in a comment counts for the thread. Quoted sentences are verified against stored post/comment text by `scripts/curate_evidence.py`.

### Kubernetes reports (shared crawl)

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

### Terraform Associate (004) report (separate crawl)

A script collected **1,435 posts from `r/terraform`** through Arctic Shift for **1 November 2025 to 17 December 2026**. Of 76 candidate threads, 43 were excluded (removed bodies, pre-004 or 003-only, vendor/self-promotion, career questions, off-topic and non-report question threads), leaving **33 posts** dated 8 December 2025 to 8 December 2026. Comments were fetched with pagination: **312 comments across 32 threads**. All 33 posts mention 004 and 7 also mention 003. Nine titles report a pass and one reports a fail; there is no numeric exam score.

Topic, resource and logistics counts are case-insensitive presence counts: repeated advice inside one post counts once per post, and one post can name several items. Scores are at most one value per core post, skipping practice, mock, hypothetical and other-certification contexts. KCNA's one core scale score (850) is kept separate from context percentages (93%, 90%) and is never averaged or converted.

Quoted sentences are verified against stored post/comment text by `scripts/curate_evidence.py` (AWS and Kubernetes reports) and generated as evidence snippets by `scripts/analyze.py` from the selected Terraform posts and comments. No exam dumps, live exam questions or recalled task walkthroughs are used.

## Repository layout

```text
.
├── aws-cloud-practitioner-field-report/       # CLF-C02 report, data, scripts and TeX source
├── aws-cloudops-engineer-field-report/        # SOA-C03 report, data, scripts and TeX source
├── aws-solutions-architect-associate-field-report/  # SAA-C03 report, data, scripts and TeX source
├── kubernetes-cka-field-report/               # CKA report, data, scripts and TeX source
├── kubernetes-ckad-field-report/              # CKAD report, data, scripts and TeX source
├── kubernetes-kcna-field-report/              # KCNA report, data, scripts and TeX source
├── terraform-associate-004-field-report/      # Terraform Associate (004) report, data, scripts and TeX source
├── docs/covers/                               # Cover previews used in this README
└── .github/workflows/validate.yml             # CI: verify quotes, data and rendered TeX
```

The three Kubernetes project directories contain:

```text
kubernetes-<exam>-field-report/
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

The three AWS projects use a static-TeX pipeline with the same data/report split:

```text
aws-<exam>-field-report/
├── <CODE>-field-report.pdf          # Final built report
├── README.md
├── data/
│   ├── summary.json                 # Sole numeric source of truth for the report
│   ├── strong_posts.json            # Core sample
│   ├── comments.json                # Comments for selected threads (includes some unselected threads)
│   ├── exclusions.json              # Manual exclusions with reasons (CLF, SOA)
│   ├── selection_stats.json         # Reproducible funnel counts (CLF, SOA)
│   ├── quotes.json                  # Evidence snippets generated by the pipeline
│   └── tables.json                  # Resource, topic and logistics patterns (CLF, SOA)
├── scripts/                         # crawl_posts.py, filter_posts.py, fetch_comments.py,
│                                    # extended_analysis.py, curate_evidence.py
└── report/src/                      # Static TeX content and exam design assets
```

The Terraform project uses the same data/report split with an earlier, static-TeX pipeline:

```text
terraform-associate-004-field-report/
├── terraform-associate-004-field-report.pdf
├── README.md
├── data/                            # summary.json, selected_posts.json, threads.json, comments.json, quotes.json, …
├── scripts/                         # crawl_posts.py, filter_posts.py, fetch_comments.py, analyze.py
└── report/src/                      # Static TeX content and purple design assets
```

Raw crawl files (`data/raw_*.json` and `data/raw_posts.json`), comment backups, logs, build artifacts and Python caches are excluded from git via `.gitignore`. The Kubernetes crawls are ~40 MB per report and identical across all three; the AWS crawl is ~7.5 MB per report and identical across all three; the Terraform crawl is ~1.4 MB. All can be regenerated with `scripts/crawl_posts.py`.

## Reproduce

Requirements: Python 3.11+ (standard library only) and [Tectonic](https://tectonic-typesetting.github.io/) for the PDF build.

### AWS reports

Run from each AWS project directory (`aws-cloud-practitioner-field-report`, `aws-cloudops-engineer-field-report` or `aws-solutions-architect-associate-field-report`). The sample-filter command differs by exam; the exact command for each project is in its `README.md`.

```sh
# 0. Re-crawl r/AWSCertifications (needs network) -> data/raw_posts.json
python3 scripts/crawl_posts.py --subreddit AWSCertifications --after 2025-06-01 --out data/raw_posts.json

# 1. Rebuild the sample with filter_posts.py (see the project README for the exam-specific pattern)
#    CLF: --pattern '\bCLF\b|CLF-C0[12]|cloud\s*practiti|\bCCP\b' \
#         --exclude-title '^(?:(?!CLF|CCP|Cloud\s*Practiti).)*\b(?:SAA|Solutions?\s+Architect|SOA|SysOps|CloudOps|DVA|SAP-C0[23]|SAP|AIF-C0|AIP-C0|MLA|Professional|Developer\s+Associate|Security\s+Specialty)\b' \
#         --exclude-ids data/exclusions.json --min-body 300 --min-score 10 --min-comments 8
#    SOA: --pattern '\bSOA\b|SOA-C0[123]|SOA-CO[23]|sys\s*ops|sysops|cloud\s*ops|cloudops|cloud\s*operations' \
#         --exclude-title '^(?:(?!SOA|SysOps|Cloud\s*Ops|CloudOps|Cloud\s*Operations).)*\b(?:SAA|CLF|CCP|Cloud\s*Practiti|DVA|SAP-C0[23]|SAP|AIF-C0|AIP-C0|MLA|Professional)\b' \
#         --exclude-ids data/exclusions.json --min-body 300 --min-score 0 --min-comments 0
#    SAA: --pattern '\bSAA\b|SAA-C03|solutions? architect' \
#         --exclude '^(?!.*(?:\bSAA\b|SAA-C03|Associate)).*(?:\bSAP\b|SAP-C0[23]|SAP-CO2|Professional)' \
#         --min-body 300 --min-score 15 --min-comments 12
#    ...then add --stats-out data/selection_stats.json --out data/strong_posts.json (CLF/SOA) or --out data/strong_posts.json (SAA)

# 2. Fetch comments (already cached in data/comments.json)
python3 scripts/fetch_comments.py --posts data/strong_posts.json --out data/comments.json

# 3. Recompute summary.json and verify curated quotes
python3 scripts/extended_analysis.py --raw data/raw_posts.json --posts data/strong_posts.json \
  --comments data/comments.json --out data
python3 scripts/curate_evidence.py --summary data/summary.json --posts data/strong_posts.json \
  --raw data/raw_posts.json --comments data/comments.json

# 4. Build the PDF (report TeX is static, not template-rendered)
cd report && tectonic -X build --keep-logs -p
cp build/report/report.pdf ../CLF-C02-field-report.pdf   # or SOA-C03 / SAA-C03
```

### Kubernetes reports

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

### Terraform Associate (004) report

```sh
# 0. Re-crawl r/terraform (needs network) -> data/raw_posts.json
python3 scripts/crawl_posts.py --subreddit terraform --after 2025-11-01 --before 2026-12-17 --out data/raw_posts.json

# 1. Apply manual exclusions to the frozen 76 candidate threads -> data/selected_posts.json
python3 scripts/filter_posts.py --in data/threads.json --pattern '.' \
  --exclude-ids data/exclusions.json --min-body 0 --min-score 0 --min-comments 0 \
  --stats-out data/selection_stats.json --out data/selected_posts.json

# 2. Fetch comments (already cached in data/comments.json)
python3 scripts/fetch_comments.py --posts data/selected_posts.json --out data/comments.json

# 3. Recompute summary.json and quotes.json
python3 scripts/analyze.py --posts data/selected_posts.json --comments data/comments.json \
  --out data --tables data/tables.json --subreddit terraform

# 4. Build the PDF
cd report && tectonic -X build --keep-logs -p
cp build/report/report.pdf ../terraform-associate-004-field-report.pdf
```

Each project has its own `README.md` with the same steps and its sample specifics.

## Limits and caveats

- **Very small core samples for KCNA (2) and CKAD (7).** Counts of 1 or 2 are single anecdotes; topic and resource rankings are not stable. Do not generalise medians, means or pass shares.
- **SOA-C03 mixes two exam generations and has only 5 scores.** 26 selected reports predate 1 October 2025 and discuss the retired SOA-C02/SysOps exam; 46 discuss SOA-C03. The five scaled scores are five anecdotes, not a distribution.
- **SAA-C03 has 9 invalidation/data-forensics threads.** They describe individual cases and appeals, not a rate. The 143 scores are self-selected (132 of 143 are at or above 720), and comments were read for the 180 highest-engagement reports only.
- **CLF-C02 has no actual invalidation in the sample.** One thread describes anxiety about a statistical-anomaly flag and a delayed result, not an invalidation. 36 of 37 reported scores are at or above 700, which describes the writers, not the exam.
- **Small, self-selected Terraform sample (33 posts, 312 comments).** Nine titles report a pass and one reports a fail. All 33 posts mention 004 and 7 also mention 003, so older material is mixed in. Results are section-based with no numeric score, so pass reports cannot be ranked by performance.
- **No pass-rate claims.** Posters are self-selected; people who pass post more often than people who fail, and scores are self-reported and unverified.
- **Archive gaps.** The `r/CKAExam` archive stops on **24 May 2026** because of a subreddit restriction. No usable `r/ckad` archive could be obtained; CKAD evidence is concentrated in `r/KubernetesCerts` and cross-cert threads. `r/ckad`, `r/cncf`, `r/CKA`, `r/KCNA` and `r/KubernetesCertifications` were rejected or effectively empty. AWS and Terraform crawls end on **17 December 2026** (archive lag).
- **Mixed KCNA score formats.** One core report states 850 on a reported scale; context and outcome-only posts mention percentages. They are kept separate and never converted or averaged.
- **Recall and word-matching bias.** Authors describe what they noticed on their form. Topic counts are not official domain weights and should not be read as a question blueprint. A resource or topic mention in a comment counts for the thread in the AWS reports.
- **Deleted or removed content.** Removed/deleted bodies are excluded; archive threads can be incomplete. AutoModerator boilerplate and removed/deleted comments are dropped.
- **Invalidation evidence is uneven.** SAA-C03 has 9 selected invalidation/data-forensics threads; CLF-C02 has one result-delay/anxiety thread but no actual invalidation; SOA-C03 and the Kubernetes samples have none. Absence in a sample is a gap, not evidence that no such cases exist.
- **Official facts change.** The Kubernetes exam version, domain weights and policies were checked on 20 December 2026 (Kubernetes v1.37; v1.38 released 16 December 2026). AWS facts come from the AWS exam guide and exam-update notices recorded in each report; the SAA-C03 report does not tabulate a fee. HashiCorp updates Terraform exams without always changing the version number. Confirm the current official guide before booking.

## License and disclaimer

Code and report text are released under the [MIT License](LICENSE). Reddit posts and comments remain the property of their authors; only short quotations with attribution to subreddit, date and score are included. Amazon Web Services, AWS, CLF-C02, SOA-C03, SAA-C03, Kubernetes, KCNA, CKA, CKAD, HashiCorp, Terraform and the certification badges are trademarks of their respective owners; they are used here for identification only. This is independent study material, not an official Amazon Web Services, Linux Foundation, CNCF or HashiCorp publication.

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

Seven self-contained field reports covering what each exam felt like, which study resources people named, how long they studied, why people failed, and a 30-day study plan. Every number comes from a single `data/summary.json` per report; quotes are checked against stored post and comment text.

> **Read the sample sizes first.** The public record is uneven: **680 reports for SAA-C03**, **203 for CLF-C02**, **72 for SOA-C03**, **52 core reports for CKA**, **33 posts for Terraform Associate (004)**, **7 for CKAD** and only **2 for KCNA**. SOA-C03 mixes 26 legacy SOA-C02/SysOps reports with 46 SOA-C03 reports and has only 5 scaled scores; Terraform has no numeric scores. None of these reports claims a pass rate.

## The reports

| Exam | PDF | Pages | Sample | Scores in sample | Key caveat |
|---|---|---:|---|---|---|
| **CLF-C02** — AWS Certified Cloud Practitioner | [CLF-C02-field-report.pdf](aws-cloud-practitioner-field-report/CLF-C02-field-report.pdf) | 22 | **203** reports, 2,620 comments | 37 scaled scores (median 805, 36 ≥ 700) | 140 pass titles, 5 fail, 58 neutral; no actual invalidation in sample |
| **SOA-C03** — AWS Certified CloudOps Engineer – Associate | [SOA-C03-field-report.pdf](aws-cloudops-engineer-field-report/SOA-C03-field-report.pdf) | 23 | **72** reports, 612 comments | 5 scaled scores (median 844, 4 ≥ 720) | 26 legacy SOA-C02/SysOps + 46 SOA-C03 reports |
| **SAA-C03** — AWS Certified Solutions Architect – Associate | [SAA-C03-field-report.pdf](aws-solutions-architect-associate-field-report/SAA-C03-field-report.pdf) | 18 | **680** reports, 6,468 comments | 143 scaled scores (median 807, 132 ≥ 720) | 9 invalidation/data-forensics threads; 471 pass, 17 fail, 192 neutral |
| **KCNA** — Kubernetes and Cloud Native Associate | [KCNA-field-report.pdf](kubernetes-kcna-field-report/KCNA-field-report.pdf) | 28 | **2** reports (+8 context, 1 outcome-only) | 1 scale score (850) | Very small sample; mixed score formats kept separate |
| **CKA** — Certified Kubernetes Administrator | [CKA-field-report.pdf](kubernetes-cka-field-report/CKA-field-report.pdf) | 29 | **52** reports (+9 context), 940 core comments | 30 percentages (median 86, range 30–99) | 5 below pass; 33 pass, 8 fail, 11 other |
| **CKAD** — Certified Kubernetes Application Developer | [CKAD-field-report.pdf](kubernetes-ckad-field-report/CKAD-field-report.pdf) | 27 | **7** reports (+8 context), 91 core comments | 6 percentages (median 86, range 65–91) | Small sample; 3 pass, 1 fail, 3 other |
| **Terraform Associate (004)** — HashiCorp Certified | [terraform-associate-004-field-report.pdf](terraform-associate-004-field-report/terraform-associate-004-field-report.pdf) | 17 | **33** posts, 312 comments | No numeric score (section-based) | 9 pass titles, 1 fail title; all 33 mention 004, 7 also 003 |

All reports follow the same editorial shape: cover, contents, executive summary, how-to-read, exam experience and question mix, resources and study windows, a 30-day plan with decision triggers and exam-day checklist, and an appendix with top posts, method, limits and edition notes.

## Method

- **AWS:** 8,954 posts from `r/AWSCertifications` (1 June 2025–17 December 2026). CLF: 1,042 title matches → 203 reports; SOA: 189 → 72 reports; SAA: 2,275 → 680 reports. Comments read: 2,620 / 612 / 6,468 after AutoModerator removal. Scores are at most one per post; practice, mock, hypothetical and other-certification scores are skipped.
- **Kubernetes:** 26,563 posts from ten communities (20 December 2025–20 December 2026). Crossposts are deduplicated by normalised title + author; multi-cert posts become context posts and are excluded from per-exam denominators. CKA 52 core, CKAD 7, KCNA 2.
- **Terraform Associate (004):** 1,435 posts from `r/terraform` (1 November 2025–17 December 2026); 76 candidates screened, 43 excluded, 33 selected, 312 comments across 32 threads. All 33 mention 004 and 7 also mention 003.
- Topic and resource counts are case-insensitive keyword presence counts; a single post can name many items. No exam dumps, live exam questions or recalled task walkthroughs are used.

Official Kubernetes facts were checked on 20 December 2026. AWS facts come from the AWS exam guide and exam-update notices recorded in each report. Terraform facts come from the selected posts. Confirm the current official guide before booking.

## Limits

- **Very small samples for KCNA (2) and CKAD (7).** Counts of 1 or 2 are anecdotes; do not generalise medians, means or pass shares.
- **SOA-C03 mixes two exam generations and has only 5 scores.** Treat the scores as five anecdotes, not a distribution.
- **SAA-C03 has 9 invalidation/data-forensics threads.** They describe individual cases, not a rate; comments were read for the 180 highest-engagement reports only.
- **CLF-C02 has no actual invalidation in the sample.** One thread describes result-delay/anxiety about a statistical-anomaly flag, not an invalidation.
- **Terraform sample is small and mixes versions.** Results are section-based with no numeric score.
- **No pass-rate claims.** Posters are self-selected; people who pass post more often, and scores are self-reported and unverified.
- **Archive gaps.** The `r/CKAExam` archive stops on 24 May 2026; no usable `r/ckad` archive was obtained. AWS and Terraform crawls end on 17 December 2026.
- **Recall and word-matching bias.** Topic counts are not official domain weights or a question blueprint.
- **Invalidation evidence is uneven.** SAA has 9 selected threads; CLF has one delay/anxiety thread but no actual invalidation; SOA and the Kubernetes samples have none. Absence in a sample is a gap, not proof no cases exist.
- **Official facts change.** Confirm the current official guide before booking; the SAA-C03 report does not tabulate a fee.

## License and disclaimer

Code and report text are released under the [MIT License](LICENSE). Reddit posts and comments remain the property of their authors; only short quotations with attribution to subreddit, date and score are included. Amazon Web Services, AWS, CLF-C02, SOA-C03, SAA-C03, Kubernetes, KCNA, CKA, CKAD, HashiCorp, Terraform and the certification badges are trademarks of their respective owners; they are used here for identification only. This is independent study material, not an official Amazon Web Services, Linux Foundation, CNCF or HashiCorp publication.

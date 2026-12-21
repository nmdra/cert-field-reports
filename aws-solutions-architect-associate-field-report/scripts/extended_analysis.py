#!/usr/bin/env python3
"""Extend analyze.py with the report-specific counts.

Writes data/summary.json (superset of the pipeline summary) and keeps every
number cited in the PDF reproducible from that file.

Usage: python3 scripts/extended_analysis.py --raw data/raw_posts.json \
  --posts data/strong_posts.json --comments data/comments.json --out data
"""

import argparse
import datetime
import json
import pathlib
import re
import statistics
import sys
from collections import Counter

from analyze import RES, TOPICS, LOGISTICS, texts, count_docs, median

TITLE_PAT = re.compile(r"\bSAA\b|SAA-C03|solutions? architect", re.I)
EXCLUDE_PAT = re.compile(
    r"^(?!.*(?:\bSAA\b|SAA-C03|Associate)).*(?:\bSAP\b|SAP-C0[23]|SAP-CO2|Professional)",
    re.I,
)

# ---- score extraction ------------------------------------------------------
NUM = r"([5-9]\d{2}|1000)"
SCORE_PATTERNS = [
    re.compile(r"(?:final\s+|real\s+|exam\s+|actual\s+)?score(?:\s*(?:is|was|of|:|-))?\s*\(?\s*" + NUM + r"\b", re.I),
    re.compile(r"\bscored\s+(?:a\s+|an\s+)?\(?" + NUM + r"\b(?!\s*(?:%|percent|\+|questions?|\s*/\s*100\b))", re.I),
    re.compile(r"\b(?:passed|pass|cleared|failed|failing)(?:\s+[\w-]+){0,5}\s+(?:with|at)\s+(?:an?\s+|the\s+)?(?:score\s+of\s+|score\s+)?\(?" + NUM + r"\b", re.I),
    re.compile(r"\b(?:got|received|achieved)\s+(?:a\s+|an\s+)?(?:score\s+of\s+)?\(?" + NUM + r"\b(?!\s*(?:%|percent|\+|questions?))", re.I),
    re.compile(r"\bwith\s+(?:an?\s+)?(?:score\s+of\s+)?\(" + NUM + r"\s*(?:/\s*1,?000|score|points)\b", re.I),
    re.compile(r"\b" + NUM + r"\s*(?:/\s*1,?000|out\s+of\s+1000)\b", re.I),
]
SEQ_RE = re.compile(r"\b((?:[5-9]\d{2}\s*(?:→|->)\s*)+[5-9]\d{2})\b")
LIST_RE = re.compile(r"\(([5-9]\d{2}(?:\s*[,;]\s*[5-9]\d{2})+)\)")
OTHER_CERT = re.compile(
    r"\b(DVA|CLF|AIP|MLA|CCP|SCS|SAP|DEA|AIF|SOA|ANS|MLS|DOP|Cloud\s+Practi(?:tioner|oner)|"
    r"Security\s+Specialty|Professional|Data\s+Engineer|Machine\s+Learning|"
    r"AI\s+Practitioner|Developer\s+Associate)\b",
    re.I,
)
SAA_CERT = re.compile(r"\b(SAA|SAA-C03|Solutions?\s+Architect|Associate)\b", re.I)
PRACTICE = re.compile(
    r"\b(mock|mocks|practice|TD\b|Tutorials?\s*Dojo|"
    r"Skill\s*Builder|readiness|quiz|exam\s*topic)\b",
    re.I,
)
REAL = re.compile(
    r"\b(real\s+exam|actual\s+exam|official\s+result|final\s+score|exam\s+score)\b",
    re.I,
)
PASS_MARK = re.compile(
    r"pass\s*mark|passing\s*(?:score|mark)|minimum\s*score|required\s+score",
    re.I,
)


def score_hits(text, title=False):
    """Return (sentence, [scores]) hits with sentence-to-sentence context."""
    out = []
    prev = ""
    for sent in re.split(r"(?<=[.!?\n])\s+", text):
        other_here = bool(OTHER_CERT.search(sent))
        explicit_saa = bool(re.search(r"\bSAA\b|SAA-C03", sent, re.I))
        other_prev = bool(OTHER_CERT.search(prev)) and not re.search(
            r"\bSAA\b|SAA-C03|Solutions?\s+Architect", sent, re.I
        )
        if PASS_MARK.search(sent):
            prev = sent
            continue
        if (other_here or other_prev) and not explicit_saa:
            prev = sent
            continue
        if not title and PRACTICE.search(sent) and not REAL.search(sent):
            prev = sent
            continue
        if re.search(
            r"thought i (?:got|would|scored)|probably|guessed|\bif i\b|\bjk\b|just kidding|\bwould\b|could have",
            sent, re.I,
        ):
            prev = sent
            continue
        if re.search(
            r"\b(?:redditor|someone|coworker|colleague|friend|posted by)\b|\b(?:201\d|202[0-4])\b",
            sent, re.I,
        ):
            prev = sent
            continue
        vals = []
        for pat in SCORE_PATTERNS:
            for m in pat.finditer(sent):
                for gi in range(1, len(m.groups()) + 1):
                    g = m.group(gi)
                    if g is None:
                        continue
                    v = int(g)
                    a, b = m.span(gi)
                    around = sent[max(0, a - 2): min(len(sent), b + 2)]
                    if sent[b: b + 1] == "+":
                        continue
                    if (
                        re.search(r"\d\s*[-–—]\s*\d", around)
                        and "→" not in around
                        and "->" not in around
                    ):
                        continue
                    if 500 <= v <= 1000:
                        vals.append(v)
        for m in SEQ_RE.finditer(sent):
            for x in re.findall(r"[5-9]\d{2}", m.group(1)):
                vals.append(int(x))
        for m in LIST_RE.finditer(sent):
            if re.search(r"\b(passed|failed|scored|score)\b", sent, re.I):
                for x in re.findall(r"[5-9]\d{2}", m.group(1)):
                    vals.append(int(x))
        if vals:
            out.append((sent, vals))
        prev = sent
    return out


def score_candidates(text, title=False):
    return [v for _, vals in score_hits(text, title=title) for v in vals]


def extract_scores(strong):
    scores = {}
    skipped_conflict = []
    skipped_prior = []
    for p in strong:
        title = p.get("title") or ""
        if re.search(r"\bSAP\b|SAP-C0[23]", title, re.I):
            continue
        pairs = score_hits(title, title=True)
        if not pairs:
            body = p.get("selftext") or ""
            for para in re.split(r"\n\s*\n", body):
                pairs += score_hits(para)
        if not pairs:
            continue
        tvals = [v for _, vals in score_hits(title, title=True) for v in vals]
        # Also catch scores written in a title shorthand such as "Passed (737)".
        tvals += [int(x) for x in re.findall(r"(?<!\d)([5-9]\d{2})(?!\d)", title)]
        bvals = [v for sent, vals in pairs if sent not in title for v in vals]
        # Drop ambiguous posts where the title and body give different scores.
        if tvals and bvals and max(tvals) != max(bvals):
            skipped_conflict.append(p["id"])
            continue
        # Prefer candidates whose sentence names SAA explicitly when a post
        # discusses more than one certification.
        direct = [v for sent, vals in pairs
                  if re.search(r"\bSAA\b|SAA-C03", sent, re.I) for v in vals]
        allv = [v for _, vals in pairs for v in vals]
        pool = direct if direct else allv
        best = max(pool)
        # If the title claims a final pass but the only numeric score is below
        # 720, the number belongs to an earlier failed attempt. Drop it rather
        # than count a prior fail as this post's result.
        final_pass = (
            re.search(r"\b(?:passed|cleared)\b", title, re.I)
            and not QUESTION_T.search(title)
            and "?" not in title
        )
        if final_pass and best < 720:
            skipped_prior.append(p["id"])
            continue
        scores[p["id"]] = best
    if skipped_conflict:
        print("conflicting title/body score, skipped:", skipped_conflict)
    if skipped_prior:
        print("prior-attempt score under a pass title, skipped:", skipped_prior)
    return scores, skipped_conflict, skipped_prior


# ---- outcome counts (explicit in title) -----------------------------------
PASS_T = re.compile(r"\bpass(ed|es|ing)?\b|\bcleared\b", re.I)
FAIL_T = re.compile(
    r"\bfail(ed|ing)?\b|\bfailure\b|didn.t\s+pass|did\s+not\s+pass", re.I
)
MOCKS_T = re.compile(
    r"(?:failing|failed)\s+(?:mocks?|practice|practice\s+exams?)\b", re.I
)
QUESTION_T = re.compile(
    r"\bshould i\b|\bhow (?:to|do i|can i)\b|\bcan i\b|\bwill i\b|\bworth\b|"
    r"\bneed to clear\b|\bam i ready\b|\bwhat if\b",
    re.I,
)


def title_outcome(p):
    t = p.get("title") or ""
    hp = bool(PASS_T.search(t)) and not QUESTION_T.search(t)
    hf = bool(FAIL_T.search(t)) and not MOCKS_T.search(t)
    if hp:
        return "pass"
    if hf:
        return "fail"
    return "other"


INVALID = re.compile(
    r"invalidat|statistical\s+anomal|data\s+forensic|forensic\s+analysis", re.I
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw_posts.json")
    ap.add_argument("--posts", default="data/strong_posts.json")
    ap.add_argument("--comments", default="data/comments.json")
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    raw = json.loads(pathlib.Path(a.raw).read_text())
    strong = json.loads(pathlib.Path(a.posts).read_text())
    out = pathlib.Path(a.out)
    try:
        raw_comments = json.loads(pathlib.Path(a.comments).read_text())
    except (OSError, ValueError):
        raw_comments = {}
    comments = {p["id"]: raw_comments[p["id"]] for p in strong if p["id"] in raw_comments}

    title_hits = [p for p in raw if TITLE_PAT.search(p.get("title") or "")]
    title_excluded = [p for p in title_hits if EXCLUDE_PAT.search(p.get("title") or "")]
    title_kept = [p for p in title_hits if not EXCLUDE_PAT.search(p.get("title") or "")]
    body_ok = [
        p
        for p in title_kept
        if (p.get("selftext") or "") not in ("[removed]", "[deleted]")
        and len(p.get("selftext") or "") >= 300
    ]

    corpus = {p["id"]: texts(p, comments) for p in strong}
    docs = list(corpus.values())
    res_docs, res_mentions = count_docs(docs, RES)
    top_docs, top_mentions = count_docs(docs, TOPICS)
    log_docs, log_mentions = count_docs(docs, LOGISTICS)

    # duration buckets from the original analyze.py logic
    buckets = {
        "<=2 weeks": r"\b([1-9]|1[0-4])\s*days?\b|\b(one|two|1|2)\s*weeks?\b",
        "3-6 weeks": r"\b([3-6])\s*weeks?\b|\b([2-4][0-9])\s*days?\b",
        "2-3 months": r"\b(2|3|two|three)\s*months?\b|\b(6|7|8|9|10|11|12)\s*weeks?\b",
        "4+ months": r"\b([4-9]|1[0-2])\s*months?\b",
    }
    duration = {
        k: sum(1 for d in docs if re.search(v, d, re.I)) for k, v in buckets.items()
    }

    scores, score_conflicts, score_prior = extract_scores(strong)
    vals = list(scores.values())
    below = sorted(v for v in vals if v < 720)
    near_miss = sum(1 for v in vals if 697 <= v < 720)
    bins = {
        "<700": 0,
        "700-739": 0,
        "740-779": 0,
        "780-819": 0,
        "820-859": 0,
        "860-899": 0,
        "900-1000": 0,
    }
    for v in vals:
        if v < 700:
            bins["<700"] += 1
        elif v < 740:
            bins["700-739"] += 1
        elif v < 780:
            bins["740-779"] += 1
        elif v < 820:
            bins["780-819"] += 1
        elif v < 860:
            bins["820-859"] += 1
        elif v < 900:
            bins["860-899"] += 1
        else:
            bins["900-1000"] += 1

    def has_any(post, pat):
        txt = (post.get("title") or "") + " " + (post.get("selftext") or "")
        txt += " " + " ".join(c.get("body") or "" for c in comments.get(post["id"], []))
        return bool(re.search(pat, txt, re.I))

    extra = {
        "ran_out_of_time": sum(1 for p in strong if has_any(
            p, r"ran out of time|out of time|time ran out|timer ran out|nearly ran out|almost ran out")),
        "stopped_or_terminated_exam": sum(1 for p in strong if has_any(
            p, r"exam (?:was )?(?:stopped|terminated)|proctor (?:stopped|terminated)|terminated (?:my|the) exam")),
        "both_td_and_maarek": sum(1 for p in strong if has_any(
            p, r"tutorials?\s*dojo|\bTD\b") and has_any(p, r"maarek|udemy")),
    }

    pass_bins = {
        "under 720": sum(1 for v in vals if v < 720),
        "720-779": sum(1 for v in vals if 720 <= v <= 779),
        "780-819": sum(1 for v in vals if 780 <= v <= 819),
        "820-859": sum(1 for v in vals if 820 <= v <= 859),
        "860-899": sum(1 for v in vals if 860 <= v <= 899),
        "900-1000": sum(1 for v in vals if v >= 900),
    }

    outcomes = Counter(title_outcome(p) for p in strong)
    top_posts = sorted(strong, key=lambda p: -p.get("score", 0))[:10]
    top_posts_out = [
        {
            "id": p["id"],
            "score": p.get("score", 0),
            "comments": p.get("num_comments", 0),
            "title": p.get("title", ""),
            "url": "https://www.reddit.com/r/AWSCertifications/comments/"
            + p["id"]
            + "/",
            "created": datetime.datetime.fromtimestamp(
                p["created_utc"], datetime.UTC
            ).strftime("%Y-%m-%d"),
        }
        for p in top_posts
    ]

    # recent window: 1-17 December 2026
    d0 = datetime.datetime(2026, 12, 1, tzinfo=datetime.UTC).timestamp()
    recent_raw = [p for p in raw if p["created_utc"] >= d0]
    recent_strong = [p for p in strong if p["created_utc"] >= d0]

    # invalidation / data-forensics threads among selected reports
    inv = [
        p
        for p in strong
        if INVALID.search((p.get("title") or "") + "\n" + (p.get("selftext") or ""))
    ]
    inv_test_center = [
        p
        for p in inv
        if re.search(
            r"test\s*cent(er|re)|in[-\s]?person",
            (p.get("title") or "") + " " + (p.get("selftext") or ""),
            re.I,
        )
    ]
    inv_online = [
        p
        for p in inv
        if re.search(
            r"onvue|online|from\s+home|remote",
            (p.get("title") or "") + " " + (p.get("selftext") or ""),
            re.I,
        )
    ]
    inv_appeal = [
        p
        for p in inv
        if re.search(
            r"appeal", (p.get("title") or "") + " " + (p.get("selftext") or ""), re.I
        )
    ]
    inv_titles = [
        {
            "id": p["id"],
            "score": p.get("score", 0),
            "comments": p.get("num_comments", 0),
            "title": p.get("title", ""),
            "created": datetime.datetime.fromtimestamp(
                p["created_utc"], datetime.UTC
            ).strftime("%Y-%m-%d"),
            "url": "https://www.reddit.com/r/AWSCertifications/comments/"
            + p["id"]
            + "/",
        }
        for p in sorted(inv, key=lambda p: -p.get("created_utc", 0))
    ]

    def meta(p):
        return {
            "id": p["id"],
            "title": p.get("title", ""),
            "score": p.get("score", 0),
            "comments": p.get("num_comments", 0),
            "created": datetime.datetime.fromtimestamp(
                p["created_utc"], datetime.UTC
            ).strftime("%Y-%m-%d"),
            "url": "https://www.reddit.com/r/AWSCertifications/comments/"
            + p["id"]
            + "/",
        }

    raw_by_id = {p["id"]: p for p in raw}
    recent_posts = [
        meta(p) for p in sorted(recent_strong, key=lambda p: -p["created_utc"])
    ]
    recent_raw_notable = [
        meta(raw_by_id[i])
        for i in ["1yc1jvi", "1yi3dhv", "1yf0uad", "1yarxhi"]
        if i in raw_by_id
    ]
    inv_docs = [
        (p.get("title") or "") + " " + (p.get("selftext") or "") for p in inv
    ]
    appeal_14 = sum(1 for d in inv_docs if re.search(r"\b14\s*days?\b", d, re.I))
    stat_anom = sum(
        1 for d in inv_docs if re.search(r"statistical\s+anomal", d, re.I)
    )
    data_forensic = sum(
        1
        for d in inv_docs
        if re.search(r"data\s+forensic|forensic\s+analysis", d, re.I)
    )
    retake_pass = sum(
        1
        for p in inv
        if re.search(r"finally\s+PASSED|pass\s+again", p.get("title") or "", re.I)
    )
    followup = [meta(raw_by_id[i]) for i in ["1yc1jvi"] if i in raw_by_id]

    summary = {
        "report_date": "2026-12-18",
        "date_start": datetime.datetime.fromtimestamp(
            min(p["created_utc"] for p in raw), datetime.UTC
        ).strftime("%Y-%m-%d"),
        "date_end": datetime.datetime.fromtimestamp(
            max(p["created_utc"] for p in raw), datetime.UTC
        ).strftime("%Y-%m-%d"),
        "posts_crawled": len(raw),
        "posts_title_match": len(title_hits),
        "posts_title_excluded": len(title_excluded),
        "posts_title_kept": len(title_kept),
        "posts_body_300": len(body_ok),
        "posts": len(strong),
        "exam_facts": {
            "questions": 65,
            "minutes": 130,
            "pass_mark": 720,
            "esl_extra_minutes": 30,
            "max_score": 1000,
        },
        "threads_with_comments": len(comments),
        "comments": sum(len(v) for v in comments.values()),
        "resources_docs": res_docs,
        "resources_mentions": res_mentions,
        "topics_docs": top_docs,
        "topics_mentions": top_mentions,
        "logistics_docs": log_docs,
        "logistics_mentions": log_mentions,
        "duration_buckets": duration,
        "scores": {
            "count": len(vals),
            "median": statistics.median(vals) if vals else None,
            "mean": round(statistics.mean(vals), 1) if vals else None,
            "min": min(vals) if vals else None,
            "max": max(vals) if vals else None,
            "below_720": len(below),
            "below_720_values": below,
            "near_miss_697_719": near_miss,
            "at_or_above_720": len(vals) - len(below),
            "distribution": bins,
            "pass_bins": pass_bins,
            "excluded_conflicts": len(score_conflicts),
            "excluded_conflicts_ids": score_conflicts,
            "excluded_prior_attempts": len(score_prior),
            "excluded_prior_attempt_ids": score_prior,
            "percentiles": {
                "p10": sorted(vals)[max(0, int(0.10 * len(vals)) - 1)],
                "p90": sorted(vals)[min(len(vals) - 1, int(0.90 * len(vals)))],
            }
            if vals
            else {},
        },
        "score_by_post": scores,
        "outcomes_title": dict(outcomes),
        "top_posts": top_posts_out,
        "recent": {
            "raw_posts_dec1_17": len(recent_raw),
            "selected_posts_dec1_17": len(recent_strong),
            "selected_ids": [
                p["id"] for p in sorted(recent_strong, key=lambda p: -p.get("score", 0))
            ],
            "posts": recent_posts,
            "raw_notable": recent_raw_notable,
        },
        "logistics_extra": extra,
        "previous_edition": {
            "report_date": "2026-11-30",
            "posts_crawled": 8731,
            "posts_title_match": 2224,
            "posts_body_300": 1357,
            "posts": 678,
            "threads_with_comments": 71,
            "comments": 3354,
            "scores": 103,
        },
        "invalidation": {
            "threads": len(inv),
            "online_or_remote": len(inv_online),
            "test_centre_or_in_person": len(inv_test_center),
            "appeal_mentioned": len(inv_appeal),
            "appeal_14_day_posts": appeal_14,
            "statistical_anomaly_posts": stat_anom,
            "data_forensic_posts": data_forensic,
            "retake_pass_posts": retake_pass,
            "followup_posts": followup,
            "titles": inv_titles,
        },
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(
        json.dumps(
            {
                k: v
                for k, v in summary.items()
                if k
                not in (
                    "score_by_post",
                    "top_posts",
                    "resources_docs",
                    "resources_mentions",
                    "topics_docs",
                    "topics_mentions",
                    "logistics_docs",
                    "logistics_mentions",
                )
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main()

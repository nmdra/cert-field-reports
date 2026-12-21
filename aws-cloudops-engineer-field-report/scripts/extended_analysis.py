#!/usr/bin/env python3
"""Extend analyze.py with the report-specific counts for the SOA-C03 sample.

Writes data/summary.json: every number cited in the PDF is reproducible from
that file. Usage:

  python3 scripts/extended_analysis.py --raw data/raw_posts.json \
    --posts data/strong_posts.json --comments data/comments.json --out data
"""

import argparse
import datetime
import json
import pathlib
import re
import statistics
from collections import Counter

from analyze import count_docs, load_tables, median

# ---- exam configuration ----------------------------------------------------
TITLE_PAT = re.compile(
    r"\bSOA\b|SOA-C0[123]|SOA-CO[23]|sys\s*ops|sysops|cloud\s*ops|cloudops|cloud\s*operations",
    re.I,
)
EXCLUDE_TITLE_PAT = re.compile(
    r"^(?:(?!SOA|SysOps|Cloud\s*Ops|CloudOps|Cloud\s*Operations).)*\b(?:SAA|CLF|CCP|Cloud\s*Practiti|"
    r"DVA|SAP-C0[23]|SAP|AIF-C0|AIP-C0|MLA|Professional)\b",
    re.I,
)
TARGET_CERT = re.compile(
    r"\b(?:SOA(?:-C0?[123]|-CO[23])?|SysOps|Sys\s*Ops|CloudOps|Cloud\s*Ops|Cloud\s+Operations)\b",
    re.I,
)
OTHER_CERT = re.compile(
    r"\b(?:SAA(?:-C0[23])?|Solutions?\s+Architect|CLF(?:-C0[12])?|CCP|Cloud\s*Practi(?:tioner|oner)|"
    r"DVA(?:-C0[23])?|SAP(?:-C0[23])?|AIF(?:-C0[12])?|AIP(?:-C0[12])?|MLA(?:-C0[12])?|"
    r"DOP(?:-C0[23])?|DEA(?:-C0[12])?|ANS(?:-C0[12])?|MLS(?:-C0[12])?|SCS(?:-C0[23])?|"
    r"Professional|Developer\s+Associate|Security\s+Specialty|DevOps)\b",
    re.I,
)
PASS_MARK = 720
PASS_MARK_LABEL = "720"
EXAM_FACTS = {
    "questions": 65,
    "minutes": 130,
    "pass_mark": 720,
    "esl_extra_minutes": 30,
    "max_score": 1000,
}
MIN_SCORE, MIN_COMMENTS = 0, 0
EXAM_NAME = "AWS Certified CloudOps Engineer - Associate"
EXAM_CODE = "SOA-C03"

# Audited score resolution: only used where automated parsing cannot safely tie
# a clearly self-reported result to this exam.
SCORE_OVERRIDES = {"1l2275e": 790}  # "ended up pulling a 790" after SAA comparison
TITLE_OUTCOME_OVERRIDES = {"1vt31hn": "fail"}  # two SysOps failures; DOP pass is another exam

# ---- score extraction ------------------------------------------------------
NUM = r"([5-9]\d{2}|1000)"
SCORE_PATTERNS = [
    re.compile(
        r"(?:final\s+|real\s+|exam\s+|actual\s+)?score(?:\s*(?:is|was|of|:|-))?\s*\(?\s*"
        + NUM
        + r"\b",
        re.I,
    ),
    re.compile(
        r"\bscored\s+(?:a\s+|an\s+)?\(?"
        + NUM
        + r"\b(?!\s*(?:%|percent|\+|questions?|\s*/\s*100\b))",
        re.I,
    ),
    re.compile(
        r"\b(?:passed|pass|cleared|failed|failing)(?:\s+[\w-]+){0,6}\s+(?:with|w/|at)\s+"
        r"(?:an?\s+|the\s+)?(?:score\s+of\s+|score\s+|marks?\s+)?\(?" + NUM + r"\b",
        re.I,
    ),
    re.compile(
        r"\b(?:got|received|achieved)\s+(?:a\s+|an\s+)?(?:score\s+of\s+)?\(?"
        + NUM
        + r"\b(?!\s*(?:%|percent|\+|questions?))",
        re.I,
    ),
    re.compile(
        r"\bwith\s+(?:an?\s+)?(?:score\s+of\s+)?\("
        + NUM
        + r"\s*(?:/\s*1,?000|score|points)\b",
        re.I,
    ),
    re.compile(r"\b" + NUM + r"\s*(?:/\s*1,?000|out\s+of\s+1000)\b", re.I),
]
SEQ_RE = re.compile(r"\b((?:[5-9]\d{2}\s*(?:→|->)\s*)+[5-9]\d{2})\b")
LIST_RE = re.compile(r"\(([5-9]\d{2}(?:\s*[,;]\s*[5-9]\d{2})+)\)")
PRACTICE = re.compile(
    r"\b(mock|mocks|practice|TD\b|Tutorials?\s*Dojo|Skill\s*Builder|readiness|quiz|exam\s*topic)\b",
    re.I,
)
REAL = re.compile(
    r"\b(real\s+exam|actual\s+exam|official\s+result|final\s+score|exam\s+score|real\s+thing|real\s+test)\b"
    r"|\bmanaged\s+to\s+(?:get|score|achieve)\b",
    re.I,
)
HYPOTHETICAL = re.compile(
    r"thought i (?:got|would|scored)|probably|guessed|\bif i (?:got|get|scored|score|had|took|were to)\b|\bjk\b|just kidding"
    r"|\b(?:would|could|might|may|should|hope\s+to|expect(?:ed)?\s+to)\s+(?:score|get|pass\s+with)\b",
    re.I,
)
THIRD_PARTY = re.compile(
    r"\b(?:redditor|someone\s+else|coworker|colleague|friend)\s+(?:got|scored|passed|took|said)\b"
    r"|\bposted by\b|\b(?:in|since|during|from)\s+(?:201\d|202[0-4])\b",
    re.I,
)

# Remove pass-mark references so the threshold never masquerades as a score.
PASS_MARK_PHRASES = [
    re.compile(
        r"\b(?:passing|pass|cut[-\s]?off|minimum|required)\s+(?:score|mark)?\s*(?:is|was|of|:|-)?\s*\(?\d{3,4}(?:\s*/\s*1000)?\)?",
        re.I,
    ),
    re.compile(
        r"\b\d{3,4}\s*(?:/\s*1000\s*)?(?:is\s+the\s+|as\s+the\s+|passing\s+|pass\s+|cut[-\s]?off\s+|minimum\s+)+(?:passing\s+|pass\s+)?(?:score|mark)",
        re.I,
    ),
]


def scrub_pass_marks(text):
    out = text
    for rx in PASS_MARK_PHRASES:
        out = rx.sub(" PASSMARK ", out)
    return out


def score_hits(text, title=False):
    """Return [(sentence, [scores])] with cert- and practice-aware filtering."""
    out = []
    clean = re.sub(r"[*_`]", "", text or "")
    clean = scrub_pass_marks(clean)
    for sent in re.split(r"(?<=[.!?\n])\s+", clean):
        if sent.strip() == "PASSMARK":
            continue
        target_here = bool(TARGET_CERT.search(sent))
        other_here = bool(OTHER_CERT.search(sent)) and not target_here
        if other_here:
            continue
        if not title and PRACTICE.search(sent) and not REAL.search(sent):
            continue
        if HYPOTHETICAL.search(sent) or THIRD_PARTY.search(sent):
            continue
        vals = []
        for pat in SCORE_PATTERNS:
            for m in pat.finditer(sent):
                for gi in range(1, len(m.groups()) + 1):
                    g = m.group(gi)
                    if g is None:
                        continue
                    v = int(g)
                    if not (500 <= v <= 1000):
                        continue
                    a, b = m.span(gi)
                    around = sent[max(0, a - 2) : min(len(sent), b + 2)]
                    if re.match(r"\s*\+", sent[b:]):
                        continue
                    if re.match(
                        r"\s*(?:%|percent|questions?|/\s*100\b)", sent[b:], re.I
                    ):
                        continue
                    if (
                        re.search(r"\d\s*[-–—]\s*\d", around)
                        and "→" not in around
                        and "->" not in around
                    ):
                        continue
                    vals.append(v)
        for m in SEQ_RE.finditer(sent):
            vals += [int(x) for x in re.findall(r"[5-9]\d{2}", m.group(1))]
        for m in LIST_RE.finditer(sent):
            if re.search(r"\b(passed|failed|scored|score)\b", sent, re.I):
                vals += [int(x) for x in re.findall(r"[5-9]\d{2}", m.group(1))]
        if vals:
            out.append((sent, vals))
    return out


def target_title_scores(title):
    """Scores written next to the target exam code in a multi-cert title."""
    clean = re.sub(r"[*_`]", "", title or "")
    vals = []
    pat = re.compile(
        r"(?:\bSOA(?:-C0?[123]|-CO[23])?\b|\bSysOps\b|CloudOps|Cloud\s*Ops|Cloud\s+Operations)"
        r"[^\d\n]{0,16}\(?\s*([5-9]\d{2}|1000)\b",
        re.I,
    )
    for m in pat.finditer(clean):
        vals.append(int(m.group(1)))
    # Shorthand such as "Passed CLF-02 (761)".
    for m in re.finditer(r"\(\s*([5-9]\d{2}|1000)\s*\)", clean):
        vals.append(int(m.group(1)))
    return vals


def score_candidates(text, title=False):
    return [v for _, vals in score_hits(text, title=title) for v in vals]


def extract_scores(strong):
    scores = {}
    skipped_conflict = []
    skipped_prior = []
    for p in strong:
        title = p.get("title") or ""
        body = p.get("selftext") or ""
        t_pairs = score_hits(title, title=True)
        tvals = [v for _, vals in t_pairs for v in vals] + target_title_scores(title)
        b_pairs = []
        for para in re.split(r"\n\s*\n", body):
            b_pairs += score_hits(para)
        bvals = [v for _, vals in b_pairs for v in vals]
        if tvals and bvals and max(tvals) != max(bvals):
            skipped_conflict.append(p["id"])
            continue
        direct = [
            v
            for sent, vals in t_pairs + b_pairs
            if TARGET_CERT.search(sent)
            for v in vals
        ]
        direct += target_title_scores(title)
        allv = tvals + bvals
        pool = direct if direct else allv
        if not pool:
            continue
        best = max(pool)
        final_pass = (
            bool(re.search(r"\b(?:passed|cleared)\b", title, re.I))
            and not QUESTION_T.search(title)
            and "?" not in title
        )
        if final_pass and best < PASS_MARK:
            skipped_prior.append(p["id"])
            continue
        scores[p["id"]] = best
    for pid, val in SCORE_OVERRIDES.items():
        if any(p["id"] == pid for p in strong):
            scores[pid] = val
    if skipped_conflict:
        print("conflicting title/body score, skipped:", skipped_conflict)
    if skipped_prior:
        print("prior-attempt score under a pass title, skipped:", skipped_prior)
    return scores, skipped_conflict, skipped_prior


# ---- outcome counts (explicit in title) -----------------------------------
PASS_T = re.compile(r"\bpass(ed|es|ing)?\b|\bcleared\b", re.I)
FAIL_T = re.compile(
    r"\bfail(ed|ing)?\b|\bfailure\b|didn.t\s+pass|did\s+not\s+pass|\bunsuccessful\b",
    re.I,
)
MOCKS_T = re.compile(
    r"(?:failing|failed)\s+(?:mocks?|practice|practice\s+exams?)\b", re.I
)
QUESTION_T = re.compile(
    r"\bshould i\b|\bhow (?:to|do i|can i)\b|\bcan i\b|\bwill i\b|\bworth\b|"
    r"\bneed to clear\b|\bam i ready\b|\bwhat if\b",
    re.I,
)


def title_outcome(post):
    if post["id"] in TITLE_OUTCOME_OVERRIDES:
        return TITLE_OUTCOME_OVERRIDES[post["id"]]
    t = post.get("title") or ""
    hp = bool(PASS_T.search(t)) and not QUESTION_T.search(t)
    hf = bool(FAIL_T.search(t)) and not MOCKS_T.search(t)
    if hp and not hf:
        return "pass"
    if hf and not hp:
        return "fail"
    if hp and hf:
        return "fail" if re.search(r"\bfail", t, re.I) else "pass"
    return "other"


INVALID = re.compile(
    r"invalidat|statistical\s+anomal|data\s+forensic|forensic\s+analysis", re.I
)


def texts(post, comments):
    out = [post.get("title") or "", post.get("selftext") or ""]
    out += [c.get("body") or "" for c in comments.get(post["id"], [])]
    return "\n".join(out)


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.UTC).strftime("%Y-%m-%d")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw_posts.json")
    ap.add_argument("--posts", default="data/strong_posts.json")
    ap.add_argument("--comments", default="data/comments.json")
    ap.add_argument("--tables", default="data/tables.json")
    ap.add_argument("--exclusions", default="data/exclusions.json")
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    raw = json.loads(pathlib.Path(a.raw).read_text())
    strong = json.loads(pathlib.Path(a.posts).read_text())
    out = pathlib.Path(a.out)
    try:
        raw_comments = json.loads(pathlib.Path(a.comments).read_text())
    except (OSError, ValueError):
        raw_comments = {}
    comments = {
        p["id"]: [
            c for c in raw_comments[p["id"]]
            if (c.get("author") or "").lower() != "automoderator"
        ]
        for p in strong if p["id"] in raw_comments
    }
    tables = load_tables(a.tables)
    try:
        exclude_ids = json.loads(pathlib.Path(a.exclusions).read_text())
        if not isinstance(exclude_ids, dict):
            exclude_ids = {x: "excluded" for x in exclude_ids}
    except (OSError, ValueError):
        exclude_ids = {}

    # ---- selection funnel, reproducing filter_posts.py order
    title_hits = [p for p in raw if TITLE_PAT.search(p.get("title") or "")]
    title_excluded = [
        p for p in title_hits if EXCLUDE_TITLE_PAT.search(p.get("title") or "")
    ]
    after_title = [
        p for p in title_hits if not EXCLUDE_TITLE_PAT.search(p.get("title") or "")
    ]
    excluded_id_posts = [p for p in after_title if p["id"] in exclude_ids]
    after_ids = [p for p in after_title if p["id"] not in exclude_ids]
    body_ok = [
        p
        for p in after_ids
        if (p.get("selftext") or "").strip() not in ("", "[removed]", "[deleted]")
        and len(p.get("selftext") or "") >= 300
    ]
    low_eng = [
        p
        for p in body_ok
        if p.get("score", 0) < MIN_SCORE and p.get("num_comments", 0) < MIN_COMMENTS
    ]

    corpus = {p["id"]: texts(p, comments) for p in strong}
    docs = list(corpus.values())
    res_docs, res_mentions = count_docs(docs, tables["resources"])
    top_docs, top_mentions = count_docs(docs, tables["topics"])
    log_docs, log_mentions = count_docs(docs, tables["logistics"])

    # ---- study duration windows (thread-level; can overlap)
    buckets = {
        "<=2 weeks": r"\b([1-9]|1[0-4])\s*days?\b|\b(one|two|1|2)\s*weeks?\b",
        "3-6 weeks": r"\b([3-6])\s*weeks?\b|\b([2-4][0-9])\s*days?\b",
        "2-3 months": r"\b(2|3|two|three)\s*months?\b|\b(6|7|8|9|10|11|12)\s*weeks?\b",
        "4+ months": r"\b([4-9]|1[0-2])\s*months?\b",
    }
    duration = {
        k: sum(1 for d in docs if re.search(v, d, re.I)) for k, v in buckets.items()
    }

    # ---- scores
    scores, score_conflicts, score_prior = extract_scores(strong)
    vals = list(scores.values())
    below = sorted(v for v in vals if v < PASS_MARK)
    near_miss = sum(1 for v in vals if (PASS_MARK - 20) <= v < PASS_MARK)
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
    pass_bins = {
        "under 700": sum(1 for v in vals if v < 700),
        "700-779": sum(1 for v in vals if 700 <= v <= 779),
        "780-819": sum(1 for v in vals if 780 <= v <= 819),
        "820-859": sum(1 for v in vals if 820 <= v <= 859),
        "860-899": sum(1 for v in vals if 860 <= v <= 899),
        "900-1000": sum(1 for v in vals if v >= 900),
    }

    def has_any(post, pat):
        txt = (post.get("title") or "") + " " + (post.get("selftext") or "")
        txt += " " + " ".join(c.get("body") or "" for c in comments.get(post["id"], []))
        return bool(re.search(pat, txt, re.I))

    extra = {
        "ran_out_of_time": sum(
            1
            for p in strong
            if has_any(
                p,
                r"ran out of time|out of time|time ran out|timer ran out|nearly ran out|almost ran out",
            )
        ),
        "stopped_or_terminated_exam": sum(
            1
            for p in strong
            if has_any(
                p,
                r"exam (?:was )?(?:stopped|terminated)|proctor (?:stopped|terminated)|terminated (?:my|the) exam|proctor (?:paused|paused)",
            )
        ),
        "both_td_and_maarek": sum(
            1
            for p in strong
            if has_any(p, r"tutorials?\s*dojo|\bTD\b") and has_any(p, r"maarek|udemy")
        ),
        "test_centre_mentions": sum(
            1
            for p in strong
            if has_any(
                p, r"test\s*cent(?:er|re)|testing\s*cent(?:er|re)|in[-\s]?person"
            )
        ),
        "online_proctoring_mentions": sum(
            1
            for p in strong
            if has_any(p, r"onvue|online\s*(?:exam|proctor)|proctor|webcam|at\s+home")
        ),
    }

    outcomes = Counter(title_outcome(p) for p in strong)
    top_posts = sorted(
        strong, key=lambda p: (-(p.get("score") or 0), -(p.get("num_comments") or 0))
    )[:10]
    top_posts_out = [
        {
            "id": p["id"],
            "score": p.get("score", 0),
            "comments": p.get("num_comments", 0),
            "title": p.get("title", ""),
            "url": "https://www.reddit.com/r/AWSCertifications/comments/"
            + p["id"]
            + "/",
            "created": iso(p["created_utc"]),
        }
        for p in top_posts
    ]

    # ---- recent window: 1-17 December 2026
    d0 = datetime.datetime(2026, 12, 1, tzinfo=datetime.UTC).timestamp()
    recent_raw = [p for p in raw if p["created_utc"] >= d0]
    recent_strong = [p for p in strong if p["created_utc"] >= d0]

    # ---- invalidation / data forensics among selected reports
    inv = [
        p
        for p in strong
        if INVALID.search((p.get("title") or "") + "\n" + (p.get("selftext") or ""))
    ]
    inv_test_center = [
        p
        for p in inv
        if re.search(
            r"test\s*cent(?:er|re)|in[-\s]?person",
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

    def meta(p):
        return {
            "id": p["id"],
            "title": p.get("title", ""),
            "score": p.get("score", 0),
            "comments": p.get("num_comments", 0),
            "created": iso(p["created_utc"]),
            "url": "https://www.reddit.com/r/AWSCertifications/comments/"
            + p["id"]
            + "/",
        }

    inv_titles = [meta(p) for p in sorted(inv, key=lambda p: -p.get("created_utc", 0))]
    recent_posts = [
        meta(p) for p in sorted(recent_strong, key=lambda p: -p["created_utc"])
    ]

    # ---- version coverage
    cutoff = datetime.datetime(2025, 10, 1, tzinfo=datetime.UTC).timestamp()
    versions = {
        "threads_mentioning_c03": sum(
            1 for d in docs
            if re.search(r"SOA-C0?3|SOA-CO3|Cloud\s*Ops\s+Engineer|CloudOps\s+Engineer", d, re.I)
        ),
        "threads_mentioning_c02_or_sysops": sum(
            1 for d in docs if re.search(r"SOA-C0?2|SOA-CO2|SysOps", d, re.I)
        ),
        "threads_mentioning_both": sum(
            1 for d in docs
            if re.search(r"SOA-C0?3|SOA-CO3|CloudOps\s+Engineer", d, re.I)
            and re.search(r"SOA-C0?2|SOA-CO2|SysOps", d, re.I)
        ),
        "selected_pre_oct_2025": sum(1 for p in strong if p["created_utc"] < cutoff),
        "selected_post_oct_2025": sum(1 for p in strong if p["created_utc"] >= cutoff),
    }

    summary = {
        "exam": EXAM_NAME,
        "exam_code": EXAM_CODE,
        "report_date": "2026-12-20",
        "date_start": iso(min(p["created_utc"] for p in raw)),
        "date_end": iso(max(p["created_utc"] for p in raw)),
        "posts_crawled": len(raw),
        "posts_title_match": len(title_hits),
        "posts_title_excluded": len(title_excluded),
        "posts_title_kept": len(after_title),
        "posts_excluded_ids": len(excluded_id_posts),
        "posts_after_manual": len(after_ids),
        "posts_removed_or_short": len(after_ids) - len(body_ok),
        "posts_body_300": len(body_ok),
        "posts_low_engagement": len(low_eng),
        "posts": len(strong),
        "selection_rule": "all substantial bodies (300+ characters) after manual exclusions",
        "official_facts": {
            "questions": 65, "scored_questions": 50, "unscored_questions": 15,
            "minutes": 130, "pass_mark": 720, "max_score": 1000, "price_usd": 150,
            "esl_extra_minutes": 30, "labs": 0,
            "domains": {
                "Monitoring, Logging, Analysis, Remediation and Performance Optimization": 22,
                "Reliability and Business Continuity": 22,
                "Deployment, Provisioning and Automation": 22,
                "Security and Compliance": 16,
                "Networking and Content Delivery": 18,
            },
            "replaced_code": "SOA-C02", "replaced_name": "AWS Certified SysOps Administrator - Associate",
            "last_day_old_exam": "2025-09-29", "first_day_new_exam": "2025-09-30",
        },
        "exam_facts": EXAM_FACTS,
        "threads_with_comments": len(comments),
        "comments": sum(len(v) for v in comments.values()),
        "date_range_selected": [
            iso(min(p["created_utc"] for p in strong)),
            iso(max(p["created_utc"] for p in strong)),
        ],
        "median_post_score": median([p.get("score", 0) for p in strong]),
        "median_post_comments": median([p.get("num_comments", 0) for p in strong]),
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
            "below_pass": len(below),
            "below_pass_values": below,
            "near_miss_last_20": near_miss,
            "at_or_above_pass": len(vals) - len(below),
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
                p["id"]
                for p in sorted(recent_strong, key=lambda p: -(p.get("score") or 0))
            ],
            "posts": recent_posts,
        },
        "logistics_extra": extra,
        "versions": versions,
        "invalidation": {
            "threads": len(inv),
            "online_or_remote": len(inv_online),
            "test_centre_or_in_person": len(inv_test_center),
            "appeal_mentioned": len(inv_appeal),
            "titles": inv_titles,
        },
    }
    out.mkdir(parents=True, exist_ok=True)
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

#!/usr/bin/env python3
"""Build data/summary.json for a Kubernetes certification field report.

Every number cited in the PDF is produced here from the frozen sample,
comments, config and theme tables.

Usage:
  python3 scripts/extended_analysis.py --config data/config.json \
    --tables data/tables.json --raw data/raw_posts.json \
    --posts data/strong_posts.json --context data/context_posts.json \
    --comments data/comments.json --stats data/selection_stats.json --out data
"""

import argparse
import datetime
import json
import pathlib
import re
import statistics
from collections import Counter

from analyze import count_docs, median


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.UTC).strftime("%Y-%m-%d")


def texts(post, comments):
    out = [post.get("title") or "", post.get("selftext") or ""]
    out += [c.get("body") or "" for c in comments.get(post["id"], [])]
    return "\n".join(out)


def post_url(p):
    sub = p.get("subreddit") or "KubernetesCerts"
    return f"https://www.reddit.com/r/{sub}/comments/{p['id']}/"


def meta(p):
    return {
        "id": p["id"],
        "title": p.get("title", ""),
        "score": p.get("score", 0),
        "comments": p.get("num_comments", 0),
        "subreddit": p.get("subreddit", ""),
        "created": iso(p["created_utc"]),
        "url": post_url(p),
    }


PASS_T = re.compile(r"\bpass(?:ed|es|ing)?\b|\bcleared\b|\bpassed\b", re.I)
FAIL_T = re.compile(
    r"\bfail(?:ed|ing|ure)?\b|\bunsuccessful\b|didn.t\s+pass|did\s+not\s+pass", re.I
)
MOCKS_T = re.compile(
    r"(?:failing|failed)\s+(?:mocks?|practice|practice\s+exams?)\b", re.I
)
QUESTION_T = re.compile(
    r"\bshould i\b|\bhow (?:to|do i|can i)\b|\bcan i\b|\bwill i\b|\bworth\b|"
    r"\bneed to clear\b|\bam i ready\b|\bwhat if\b|\banyone\b|\btips\?",
    re.I,
)


def title_outcome(p, overrides):
    if p["id"] in overrides:
        return overrides[p["id"]]
    t = p.get("title") or ""
    hp = bool(PASS_T.search(t)) and not QUESTION_T.search(t)
    hf = bool(FAIL_T.search(t)) and not MOCKS_T.search(t)
    if hp and not hf:
        return "pass"
    if hf and not hp:
        return "fail"
    if hp and hf:
        return "fail" if re.search(r"\bfail", t, re.I) else "pass"
    return "other"


# ---- score extraction ------------------------------------------------------
OTHER_CERT = re.compile(r"\b(?:CKAD|CKS|KCNA|KCSA|CKNE|CKNA)\b", re.I)
TARGET_CERT = re.compile(
    r"\b(?:CKA|CKAD|KCNA)\b|Certified\s+Kubernetes|Kubernetes\s+and\s+Cloud\s+Native",
    re.I,
)
PRACTICE = re.compile(
    r"\b(?:killer\.?sh|killer\s*sh|mock|mocks|practice|prepium|lab|labs|simulator|simulation|"
    r"quiz|killercoda|udemy|kodekloud|dumbitguy|dumb\s*it\s*guy|itkiddie|exam\s+prep)\b",
    re.I,
)
REAL = re.compile(
    r"\b(?:real\s+exam|actual\s+exam|official\s+result|final\s+score|exam\s+score|real\s+thing|"
    r"real\s+test|the\s+exam|my\s+exam|exam\s+result|results?)\b|\b(?:passed|cleared|failed)\b",
    re.I,
)
HYPOTHETICAL = re.compile(
    r"\b(?:thought i|probably|guessed|if i|would\s+(?:have|probably|score|pass|fail|get|be)|could\s+have|might\s+have|may\s+have|should\s+have|hope\s+to|expect(?:ed)?\s+to)\b",
    re.I,
)
THIRD_PARTY = re.compile(
    r"\b(?:redditor|someone\s+else|coworker|colleague|friend|people)\s+(?:got|scored|passed|took|said)\b"
    r"|\bposted by\b|\b(?:in|since|during|from)\s+(?:201\d|202[0-4])\b",
    re.I,
)
PASSMARK_PHRASES = [
    re.compile(
        r"\b(?:passing|pass|cut[-\s]?off|minimum|required)\s+(?:score|mark|grade)?\s*(?:is|was|of|:|-)?\s*\(?\d{2,3}\s*%?\)?",
        re.I,
    ),
    re.compile(
        r"\b\d{2,3}\s*%\s*(?:is\s+the\s+|as\s+the\s+|passing\s+|pass\s+|cut[-\s]?off\s+|minimum\s+)+(?:passing\s+|pass\s+)?(?:score|mark|grade)",
        re.I,
    ),
    re.compile(r"\b(?:a\s+)?score\s+of\s+at\s+least\s+\d{2,3}\s*%?\s+(?:was|is)\s+required", re.I),
    re.compile(r"\b\d{2,3}\s*%\s+(?:was|is)\s+(?:required|needed)\s+to\s+pass", re.I),
    re.compile(r"\b\d{2,3}\s*%\s+to\s+pass\b", re.I),
]
DISCOUNT = re.compile(
    r"\b\d{1,3}\s*%\s*(?:off|discount|offer|sale|coupon|promo)\b|\b\d{1,3}\s*%\s+offer\b",
    re.I,
)


def scrub(text):
    out = text or ""
    out = re.sub(r"[*_`]", "", out)
    for rx in PASSMARK_PHRASES:
        out = rx.sub(" PASSMARK ", out)
    out = DISCOUNT.sub(" DISCOUNT ", out)
    return out


def pct_values(sentence):
    vals = []
    for m in re.finditer(
        r"(?<![\d.])(\d{2,3}(?:\.\d+)?)\s*(?:%|percent\b)", sentence, re.I
    ):
        v = float(m.group(1))
        if 0 < v <= 100:
            vals.append(v)
    return vals


def percent_title_score(title, exam):
    """Return a list of candidate exam scores stated in the title."""
    t = scrub(title)
    vals = []
    # Explicit percent signs anywhere in a title that is about this exam.
    if not OTHER_CERT.search(t) or TARGET_CERT.search(t):
        # "59% to 96%" / "48% → 56%" -> latest number
        seq = re.search(r"(\d{2,3})\s*%\s*(?:to|->|→|-)\s*(\d{2,3})\s*%", t, re.I)
        if seq:
            vals.append(float(seq.group(2)))
        else:
            vals += pct_values(t)
    # Bare two-digit score next to pass/fail wording, e.g. "Passed CKA with 92",
    # "passed my cka 94 result", "Passed CKA (85)".
    if not vals:
        m = re.search(
            r"\b(?:pass(?:ed)?|cleared|scored?|got|failed?)\b[^\d\n]{0,30}?(?:with|w/|at|@|score\s+of|of)?\s*\(?\s*(\d{2})\b(?!\s*(?:%|questions?|tasks?|points?|min(?:ute)?s?|hours?|days?|weeks?|months?))",
            t,
            re.I,
        )
        if m:
            v = int(m.group(1))
            if 1 <= v <= 100:
                vals.append(float(v))
    # "89% on first take" already handled by pct_values.
    return vals


def percent_body_score(post, exam, target_rx, pass_mark):
    """Return (value, sentence) for a body-stated exam percentage, if clear."""
    body = post.get("selftext") or ""
    hits = []
    for sent in re.split(r"(?<=[.!?\n])\s+", scrub(body)):
        if not sent.strip() or sent.strip() == "PASSMARK":
            continue
        target_here = bool(target_rx.search(sent)) or (
            post.get("subreddit") == "CKAExam" and exam == "CKA"
        )
        other_here = bool(OTHER_CERT.search(sent)) and not TARGET_CERT.search(sent)
        if other_here:
            continue
        if PRACTICE.search(sent) and not REAL.search(sent):
            continue
        if HYPOTHETICAL.search(sent) or THIRD_PARTY.search(sent):
            continue
        if re.search(r"\b(?:allocated|weighted|weight|blueprint|domain|of\s+the\s+questions|of\s+questions)\b", sent, re.I):
            continue
        vals = pct_values(sent)
        # bare score in explicit result sentence
        if not vals:
            for m in re.finditer(
                r"\b(?:scored?|got|received|achieved|passed\s+with|failed\s+with|final\s+score\s*(?:of|:)?)\s*(?:an?\s+)?\(?(\d{2})(?:\s*/\s*66)?\b(?!\s*(?:%|questions?|tasks?|points?|min(?:ute)?s?|hours?|days?|weeks?|months?))",
                sent,
                re.I,
            ):
                v = int(m.group(1))
                if 1 <= v <= 100:
                    vals.append(float(v))
        # "65/66" near-miss wording -> 65
        if vals:
            # only trust sentences that look like a result statement
            if re.search(
                r"\b(?:scor(?:e|ed|ing)|got|passed|failed|cleared|final|result|exam|attempt)\b",
                sent,
                re.I,
            ):
                hits.append((sent, vals))
    if not hits:
        return None, None
    # Prefer a sentence that names the target exam and an explicit result verb.
    result_cue = re.compile(r"\b(?:scored|score\s+of|passed\s+with|failed\s+with|cleared\s+with|got\s+\d|real\s+exam|final\s+score|attempt)\b", re.I)
    strong = [h for h in hits if result_cue.search(h[0])]
    named = [h for h in (strong or hits) if target_rx.search(h[0])]
    pool = named or strong or hits
    sent, vals = pool[-1]
    # if multiple values in one sentence, latest is last
    return vals[-1], sent


def extract_percent_scores(posts, exam, pass_mark, overrides, override_evidence=None):
    target_rx = re.compile(
        {
            "CKA": r"\bCKA\b|Certified\s+Kubernetes\s+Administrator",
            "CKAD": r"\bCKAD\b|Certified\s+Kubernetes\s+Application\s+Developer",
            "KCNA": r"\bKCNA\b|Kubernetes\s+and\s+Cloud\s+Native\s+Associate",
        }[exam],
        re.I,
    )
    scores = {}
    evidence = {}
    skipped = []
    for p in posts:
        title = p.get("title") or ""
        body = p.get("selftext") or ""
        tvals = percent_title_score(title, exam)
        # Avoid treating a discount or another exam's title score as this exam's.
        if OTHER_CERT.search(title) and not re.search(
            r"\b" + exam + r"\b", title, re.I
        ):
            tvals = []
        bval, bsent = percent_body_score(p, exam, target_rx, pass_mark)
        val = None
        if tvals:
            val = tvals[-1]
        elif bval is not None:
            val = bval
        if val is None:
            if p["id"] in overrides:
                scores[p["id"]] = float(overrides[p["id"]])
                ov_ev = (override_evidence or {}).get(p["id"], {})
                evidence[p["id"]] = {
                    "text": ov_ev.get("text", "manual audit override"),
                    "source": "override",
                }
            continue
        # If the title claims a pass but the only score is below the pass mark,
        # it is usually a prior failed attempt rather than the final result.
        final_pass = bool(
            re.search(r"\b(?:passed|cleared)\b", title, re.I)
        ) and not QUESTION_T.search(title)
        if final_pass and val < pass_mark and p["id"] not in overrides:
            skipped.append(p["id"])
            continue
        if p["id"] in overrides:
            val = float(overrides[p["id"]])
        scores[p["id"]] = val
        evidence[p["id"]] = {
            "text": (title if tvals else (bsent or "")).strip()[:300],
            "source": "title" if tvals else "body",
        }
    return scores, evidence, skipped


def extract_kcna_scores(posts, overrides):
    """KCNA mixes percentages and 0-1000-style values; keep formats separate."""
    pct, scale = {}, {}
    ev = {}
    for p in posts:
        title = scrub(p.get("title") or "")
        body = scrub(p.get("selftext") or "")
        text = title + "\n" + body
        # 3-digit scale values such as 850 or 930, next to score/pass wording.
        m = re.search(
            r"\b(?:score|scored|with|got|passed)\b[^\d\n]{0,20}?\b([5-9]\d{2}|1000)\b",
            text,
            re.I,
        )
        if m:
            scale[p["id"]] = int(m.group(1))
            ev[p["id"]] = {
                "kind": "scale",
                "value": int(m.group(1)),
                "text": m.group(0)[:200],
            }
            continue
        vals = pct_values(title)
        if not vals and re.search(r"\b(?:passed|cleared|scored?|got)\b", text, re.I):
            vals = pct_values(body)
        if vals:
            v = vals[-1]
            if p["id"] in overrides:
                v = float(overrides[p["id"]])
            pct[p["id"]] = v
            ev[p["id"]] = {"kind": "percent", "value": v, "text": (title or body)[:200]}
    for pid, val in overrides.items():
        if any(p["id"] == pid for p in posts):
            pct[pid] = float(val)
            ev[pid] = {
                "kind": "percent",
                "value": float(val),
                "text": "manual audit override",
            }
    return pct, scale, ev


def has_any(post, comments, pat):
    txt = (post.get("title") or "") + " " + (post.get("selftext") or "")
    txt += " " + " ".join(c.get("body") or "" for c in comments.get(post["id"], []))
    return bool(re.search(pat, txt, re.I))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="data/config.json")
    ap.add_argument("--tables", default="data/tables.json")
    ap.add_argument("--raw", default="data/raw_posts.json")
    ap.add_argument("--posts", default="data/strong_posts.json")
    ap.add_argument("--context", default="data/context_posts.json")
    ap.add_argument("--comments", default="data/comments.json")
    ap.add_argument("--stats", default="data/selection_stats.json")
    ap.add_argument("--out", default="data")
    a = ap.parse_args()

    cfg = json.loads(pathlib.Path(a.config).read_text())
    exam = cfg["exam_code"]
    pass_mark = cfg["pass_mark"]
    raw = json.loads(pathlib.Path(a.raw).read_text())
    strong = json.loads(pathlib.Path(a.posts).read_text())
    try:
        context = json.loads(pathlib.Path(a.context).read_text())
    except (OSError, ValueError):
        context = []
    stats = json.loads(pathlib.Path(a.stats).read_text())
    try:
        raw_comments = json.loads(pathlib.Path(a.comments).read_text())
    except (OSError, ValueError):
        raw_comments = {}
    comments = {
        p["id"]: [
            c
            for c in raw_comments.get(p["id"], [])
            if (c.get("author") or "").lower() != "automoderator"
        ]
        for p in strong
        if raw_comments.get(p["id"])
    }
    context_comments = {
        p["id"]: [
            c
            for c in raw_comments.get(p["id"], [])
            if (c.get("author") or "").lower() != "automoderator"
        ]
        for p in context
        if raw_comments.get(p["id"])
    }
    tables = json.loads(pathlib.Path(a.tables).read_text())

    corpus = {p["id"]: texts(p, comments) for p in strong}
    docs = list(corpus.values())
    res_docs, res_mentions = count_docs(docs, tables["resources"])
    top_docs, top_mentions = count_docs(docs, tables["topics"])
    log_docs, log_mentions = count_docs(docs, tables["logistics"])
    ctx_docs = [texts(p, context_comments) for p in context]
    if ctx_docs:
        ctx_res_docs, ctx_res_mentions = count_docs(ctx_docs, tables["resources"])
        ctx_top_docs, ctx_top_mentions = count_docs(ctx_docs, tables["topics"])
        ctx_log_docs, ctx_log_mentions = count_docs(ctx_docs, tables["logistics"])
    else:
        ctx_res_docs = ctx_res_mentions = {}
        ctx_top_docs = ctx_top_mentions = {}
        ctx_log_docs = ctx_log_mentions = {}

    # ---- study windows (thread-level regex buckets, can overlap)
    buckets = {
        "<=2 weeks": r"\b([1-9]|1[0-4])\s*days?\b|\b(one|two|1|2)\s*weeks?\b",
        "3-6 weeks": r"\b([3-6])\s*weeks?\b|\b([2-4][0-9])\s*days?\b",
        "2-3 months": r"\b(2|3|two|three)\s*months?\b|\b(6|7|8|9|10|11|12)\s*weeks?\b",
        "4+ months": r"\b([4-9]|1[0-2])\s*months?\b",
    }
    duration = {
        k: sum(1 for d in docs if re.search(v, d, re.I)) for k, v in buckets.items()
    }
    ctx_duration = {
        k: sum(1 for d in ctx_docs if re.search(v, d, re.I)) for k, v in buckets.items()
    }

    # ---- scores
    overrides = cfg.get("score_overrides", {})
    skipped_prior = []
    if cfg.get("score_mode") == "kcna":
        pct_scores, scale_scores, score_ev = extract_kcna_scores(strong, overrides)
        score_count = len(pct_scores) + len(scale_scores)
        score_values = list(pct_scores.values()) + list(scale_scores.values())
    else:
        pct_scores, score_ev, skipped_prior = extract_percent_scores(
            strong, exam, pass_mark, overrides, cfg.get("score_override_evidence", {})
        )
        scale_scores = {}
        score_count = len(pct_scores)
        score_values = list(pct_scores.values())
    vals = list(pct_scores.values())
    below = sorted(v for v in vals if v < pass_mark)
    bins_cfg = cfg["score_bins"]
    bins = {name: 0 for name, _, _ in bins_cfg}
    for v in vals:
        for name, lo, hi in bins_cfg:
            if lo <= v < hi:
                bins[name] += 1
                break
    below_values = sorted(
        pct_scores.values(), key=lambda v: v < pass_mark, reverse=False
    )
    below_values = sorted([v for v in pct_scores.values() if v < pass_mark])
    at_or_above = sorted([v for v in pct_scores.values() if v >= pass_mark])

    outcomes = Counter(
        title_outcome(p, cfg.get("outcome_overrides", {})) for p in strong
    )

    extra = {
        "ran_out_of_time": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"ran out of time|out of time|time ran out|timer ran out|nearly ran out|almost ran out|time pressure|time management|short on time",
            )
        ),
        "stopped_or_terminated_exam": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"exam (?:was )?(?:stopped|terminated|cancelled|canceled)|proctor (?:stopped|terminated)|terminated (?:my|the) exam|session (?:was )?terminated",
            )
        ),
        "online_proctoring_mentions": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"\bpsi\b|online\s*(?:exam|proctor)|proctor|webcam|remote\s+desktop|at\s+home|secure\s+browser",
            )
        ),
        "test_centre_mentions": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"test\s*cent(?:er|re)|testing\s*cent(?:er|re)|in[-\s]?person",
            )
        ),
        "retake_or_fail_mentions": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"\bfail(?:ed|ure)?\b|retake|second\s+attempt|attempt\s*#?\s*2|tried\s+again",
            )
        ),
        "result_delay_mentions": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"result(?:s)?\s*(?:in|after|took|came|arrived|email|within)|email\s+(?:with|about|from)|hours?\s+(?:later|after)|credly|waiting\s+for\s+(?:my\s+)?result",
            )
        ),
        "copy_paste_mentions": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"copy\s*(?:and|/|&)?\s*paste|clipboard|paste\s+(?:yaml|from|the)",
            )
        ),
        "docs_allowed_mentions": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"kubernetes\.io|official\s+docs|documentation|allowed\s+resources|docs\s+(?:are|is)\s+allowed|open\s+(?:a\s+)?tab",
            )
        ),
        "vim_or_editor_mentions": sum(
            1
            for p in strong
            if has_any(
                p, comments, r"\bvim\b|\bvi\b|nano|editor|kubectl\s+edit|dry[- ]run"
            )
        ),
        "killer_sh_mentions": sum(
            1 for p in strong if has_any(p, comments, r"killer\.?sh|killer\s*sh")
        ),
        "kodekloud_mentions": sum(
            1 for p in strong if has_any(p, comments, r"kodekloud|mumshad")
        ),
        "kubectl_imperative_mentions": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"kubectl\s+(?:run|create|expose|explain|edit|patch|set|scale|autoscale|create\s+deployment)|imperative|dry[- ]run",
            )
        ),
        "yaml_mentions": sum(
            1 for p in strong if has_any(p, comments, r"\byaml\b|\byml\b|manifest")
        ),
        "context_switch_mentions": sum(
            1
            for p in strong
            if has_any(
                p,
                comments,
                r"context|namespace|kubectl\s+config\s+use-context|--context",
            )
        ),
    }

    top_posts = sorted(
        strong, key=lambda p: (-(p.get("score") or 0), -(p.get("num_comments") or 0))
    )[:10]
    top_posts_out = [meta(p) for p in top_posts]

    d0 = datetime.datetime(2026, 12, 1, tzinfo=datetime.UTC).timestamp()
    recent_raw = [p for p in raw if p["created_utc"] >= d0]
    recent_strong = [p for p in strong if p["created_utc"] >= d0]

    versions = {
        "threads_mentioning_v137": sum(
            1 for d in docs if re.search(r"1\.37|v1\.37|1\.37", d)
        ),
        "threads_mentioning_v138": sum(
            1 for d in docs if re.search(r"1\.38|v1\.38", d)
        ),
        "threads_mentioning_v135": sum(
            1 for d in docs if re.search(r"1\.35|v1\.35", d)
        ),
        "threads_mentioning_v136": sum(
            1 for d in docs if re.search(r"1\.36|v1\.36", d)
        ),
        "threads_mentioning_version_bump": sum(
            1
            for d in docs
            if re.search(
                r"version\s+bump|curriculum\s+change|new\s+version|exam\s+version",
                d,
                re.I,
            )
        ),
    }

    inv = [
        p
        for p in strong
        if re.search(
            r"invalidat|statistical\s+anomal|data\s+forensic|forensic\s+analysis",
            (p.get("title") or "") + "\n" + (p.get("selftext") or ""),
            re.I,
        )
    ]
    inv_online = [
        p
        for p in inv
        if re.search(
            r"onvue|psi|online|from\s+home|remote",
            (p.get("title") or "") + " " + (p.get("selftext") or ""),
            re.I,
        )
    ]
    inv_center = [
        p
        for p in inv
        if re.search(
            r"test\s*cent(?:er|re)|in[-\s]?person",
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

    # ---- context posts (multi-cert / cross-cert, excluded from core denominators)
    ctx_outcomes = Counter(title_outcome(p, {}) for p in context)
    ctx_scores = {}
    for p in context:
        t = scrub(p.get("title") or "")
        # only scores explicitly attached to this exam in a multi-cert title
        m = re.search(r"\b" + exam + r"\b[^\d%\n]{0,20}?\(?\s*(\d{2,3})\s*%?", t, re.I)
        if m:
            ctx_scores[p["id"]] = float(m.group(1))

    try:
        outcome_only = json.loads((pathlib.Path(a.out) / "outcome_only.json").read_text())
    except (OSError, ValueError):
        outcome_only = []
    outcome_only_out = [
        dict(meta(p), body=(p.get("selftext") or "").strip()) for p in outcome_only
    ]

    summary = {
        "exam": cfg["exam"],
        "exam_code": exam,
        "report_date": "2026-12-20",
        "date_start": iso(min(p["created_utc"] for p in raw)),
        "date_end": iso(max(p["created_utc"] for p in raw)),
        "crawl_window": "2025-12-20 to 2026-12-20 (archive lag through 2026-12-17)",
        "communities_crawled": sorted(stats.get("raw_by_subreddit", {}).keys()),
        "raw_by_subreddit": stats.get("raw_by_subreddit", {}),
        "posts_crawled": len(raw),
        "posts_exam_mentions": stats["exam_mentions_title_body"],
        "crosspost_duplicates_removed": stats["crosspost_duplicates_removed"],
        "posts_after_crosspost_dedup": stats["after_crosspost_dedup"],
        "posts_primary_title": stats["primary_title"],
        "posts_other_exam_first_titles": stats["other_exam_first_titles"],
        "posts_manual_exclusions": stats["manual_exclusions"],
        "manual_exclusion_reasons": stats["manual_exclusion_reasons"],
        "posts_after_manual": stats["after_manual_exclusions"],
        "posts_removed_or_short": stats["removed_or_short"],
        "posts_body_300": stats["body_300"],
        "posts_below_floor_excluded": stats["below_floor_excluded"],
        "posts_below_floor_included": stats["below_floor_included"],
        "engagement_floor": stats["engagement_floor"],
        "posts": len(strong),
        "context_posts": len(context),
        "outcome_only_posts": len(outcome_only),
        "selection_rule": cfg["selection_rule"],
        "selected_by_subreddit": stats["selected_by_subreddit"],
        "context_by_subreddit": stats["context_by_subreddit"],
        "official_facts": cfg["official_facts"],
        "exam_facts": cfg["exam_facts"],
        "date_range_selected": [
            iso(min(p["created_utc"] for p in strong)),
            iso(max(p["created_utc"] for p in strong)),
        ],
        "selected_dates": stats.get("selected_dates"),
        "threads_with_comments": len(comments),
        "comments": sum(len(v) for v in comments.values()),
        "context_threads_with_comments": len(context_comments),
        "context_comments": sum(len(v) for v in context_comments.values()),
        "median_post_score": median([p.get("score", 0) for p in strong]),
        "median_post_comments": median([p.get("num_comments", 0) for p in strong]),
        "resources_docs": res_docs,
        "resources_mentions": res_mentions,
        "topics_docs": top_docs,
        "topics_mentions": top_mentions,
        "logistics_docs": log_docs,
        "logistics_mentions": log_mentions,
        "context_resources_docs": ctx_res_docs,
        "context_topics_docs": ctx_top_docs,
        "context_logistics_docs": ctx_log_docs,
        "duration_buckets": duration,
        "context_duration_buckets": ctx_duration,
        "scores": {
            "mode": cfg.get("score_mode"),
            "count": score_count,
            "percent_count": len(pct_scores),
            "scale_count": len(scale_scores),
            "median": statistics.median(vals) if vals else None,
            "mean": round(statistics.mean(vals), 1) if vals else None,
            "min": min(vals) if vals else None,
            "max": max(vals) if vals else None,
            "below_pass": len(below),
            "below_pass_values": below,
            "at_or_above_pass": len(at_or_above),
            "at_or_above_values": at_or_above,
            "distribution": bins,
            "excluded_prior_attempts": len(skipped_prior)
            if cfg.get("score_mode") != "kcna"
            else 0,
            "excluded_prior_attempt_ids": skipped_prior
            if cfg.get("score_mode") != "kcna"
            else [],
            "percentiles": {
                "p10": sorted(vals)[max(0, int(0.10 * len(vals)) - 1)],
                "p90": sorted(vals)[min(len(vals) - 1, int(0.90 * len(vals)))],
            }
            if vals
            else {},
        },
        "score_by_post": {k: v for k, v in sorted(pct_scores.items())},
        "scale_by_post": {k: v for k, v in sorted(scale_scores.items())},
        "score_evidence": score_ev,
        "outcomes_title": dict(outcomes),
        "context_outcomes_title": dict(ctx_outcomes),
        "context_scores_by_post": ctx_scores,
        "context_list": [
            meta(p) for p in sorted(context, key=lambda p: -(p.get("score") or 0))
        ],
        "outcome_only": outcome_only_out,
        "top_posts": top_posts_out,
        "recent": {
            "raw_posts_dec1_17": len(recent_raw),
            "selected_posts_dec1_17": len(recent_strong),
            "selected_ids": [
                p["id"]
                for p in sorted(recent_strong, key=lambda p: -(p.get("score") or 0))
            ],
            "posts": [
                meta(p)
                for p in sorted(recent_strong, key=lambda p: -p.get("created_utc", 0))
            ],
        },
        "logistics_extra": extra,
        "versions": versions,
        "invalidation": {
            "threads": len(inv),
            "online_or_remote": len(inv_online),
            "test_centre_or_in_person": len(inv_center),
            "appeal_mentioned": len(inv_appeal),
            "titles": [
                meta(p) for p in sorted(inv, key=lambda p: -p.get("created_utc", 0))
            ],
        },
    }
    out = pathlib.Path(a.out)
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
                    "score_evidence",
                    "top_posts",
                    "resources_docs",
                    "resources_mentions",
                    "topics_docs",
                    "topics_mentions",
                    "logistics_docs",
                    "logistics_mentions",
                    "context_list",
                    "raw_by_subreddit",
                    "outcome_only",
                )
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main()

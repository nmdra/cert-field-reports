#!/usr/bin/env python3
"""Merge community crawls and freeze one exam's sample.

Reads data/raw_<subreddit>.json (or data/raw_posts.json), removes duplicate
crossposts by normalised title + author, applies manual exclusions and the
exam-specific engagement floor, and writes:

  data/raw_posts.json        all crawled rows (with subreddit)
  data/candidates.json       deduplicated exam mentions, for audit
  data/strong_posts.json     selected core sample
  data/context_posts.json    multi-cert / context threads kept outside core
  data/selection_stats.json  reproducible funnel and subreddit counts

Usage:
  python3 scripts/build_sample.py --exam CKA --min-score 10 --min-comments 8
"""

import argparse
import datetime
import json
import pathlib
import re
import sys
from collections import Counter

EXAM_PAT = {
    "KCNA": r"\bKCNA\b|Kubernetes and Cloud Native Associate",
    "CKA": r"\bCKA\b|Certified Kubernetes Administrator",
    "CKAD": r"\bCKAD\b|Certified Kubernetes Application Developer",
}
CODES = ["KCNA", "CKA", "CKAD", "CKS", "KCSA", "CKNE"]
CODE_PAT = {
    "KCNA": r"\bKCNA\b|Kubernetes and Cloud Native Associate",
    "CKA": r"\bCKA\b|Certified Kubernetes Administrator",
    "CKAD": r"\bCKAD\b|Certified Kubernetes Application Developer",
    "CKS": r"\bCKS\b|Certified Kubernetes Security Specialist",
    "KCSA": r"\bKCSA\b",
    "CKNE": r"\bCKNE\b",
}
CODE_RX = {c: re.compile(p, re.I) for c, p in CODE_PAT.items()}


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.UTC).strftime("%Y-%m-%d")


def norm_title(s):
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def engagement(p):
    return (p.get("score") or 0) + 2 * (p.get("num_comments") or 0)


def is_primary_title(title, exam, subreddit=""):
    title = title or ""
    m = CODE_RX[exam].search(title)
    # r/CKAExam is a dedicated CKA-only community: a post with no cert code in
    # its title is still CKA evidence unless the title names another exam.
    if exam == "CKA" and subreddit == "CKAExam" and not m:
        return not any(rx.search(title) for code, rx in CODE_RX.items() if code != exam)
    if not m:
        return False
    for code, rx in CODE_RX.items():
        if code == exam:
            continue
        other = rx.search(title)
        if other and other.start() < m.start():
            return False
    return True


def load_json(path, default):
    try:
        return json.loads(pathlib.Path(path).read_text())
    except (OSError, ValueError):
        return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exam", required=True, choices=["KCNA", "CKA", "CKAD"])
    ap.add_argument("--data", default="data")
    ap.add_argument("--min-score", type=int, default=0)
    ap.add_argument("--min-comments", type=int, default=0)
    ap.add_argument("--min-body", type=int, default=300)
    a = ap.parse_args()
    data = pathlib.Path(a.data)
    exam = a.exam

    raw_files = sorted(data.glob("raw_*.json"))
    if not raw_files:
        raw_files = [data / "raw_posts.json"]
    raw = []
    for f in raw_files:
        if f.name == "raw_posts.json" and len(raw_files) > 1:
            continue
        sub_from_file = f.stem.replace("raw_", "")
        for p in load_json(f, []):
            p = dict(p)
            p.setdefault("subreddit", sub_from_file)
            if not p.get("subreddit"):
                p["subreddit"] = sub_from_file
            raw.append(p)

    # exact-id dedup, then persist the complete crawl once.
    by_id = {}
    for p in raw:
        by_id.setdefault(p["id"], p)
    raw = list(by_id.values())
    raw.sort(key=lambda p: -p.get("created_utc", 0))
    (data / "raw_posts.json").write_text(json.dumps(raw, indent=1))

    rx = re.compile(EXAM_PAT[exam], re.I)
    mentions = [
        p
        for p in raw
        if rx.search((p.get("title") or "") + " " + (p.get("selftext") or ""))
    ]

    # crosspost dedup: keep the copy with the highest engagement.
    dedup = {}
    for p in mentions:
        key = (norm_title(p.get("title")), p.get("author"))
        if key not in dedup or engagement(p) > engagement(dedup[key]):
            dedup[key] = p
    cand = sorted(
        dedup.values(),
        key=lambda p: (-(p.get("score") or 0), -(p.get("num_comments") or 0)),
    )
    for p in cand:
        p["_primary_title"] = is_primary_title(p.get("title"), exam, p.get("subreddit"))
        p["_body_len"] = len((p.get("selftext") or "").strip())
    (data / "candidates.json").write_text(json.dumps(cand, indent=1))

    exclusions = load_json(data / "exclusions.json", {})
    if not isinstance(exclusions, dict):
        exclusions = {str(x): "excluded" for x in exclusions}
    context_ids = set(load_json(data / "context.json", []))
    include_ids = set(load_json(data / "include.json", []))

    if exam == "KCNA":
        # KCNA evidence is too thin for a title-code filter: use every
        # substantive KCNA mention, then classify by manual exclusions/context.
        primary_all = list(cand)
    else:
        primary_all = [p for p in cand if p["_primary_title"]]
    primary = [p for p in primary_all if p["id"] not in context_ids]
    manual = [p for p in primary if p["id"] in exclusions]
    after_manual = [p for p in primary if p["id"] not in exclusions]

    def body_ok(p):
        body = (p.get("selftext") or "").strip()
        return body not in ("", "[removed]", "[deleted]") and len(body) >= a.min_body

    short = [p for p in after_manual if not body_ok(p)]
    substantial = [p for p in after_manual if body_ok(p)]
    # KCNA short outcome-only posts: unambiguous pass/score posts below 300 chars.
    outcome_only = []
    if exam == "KCNA":
        outcome_rx = re.compile(
            r"\b(?:pass(?:ed)?|cleared)\b[^.\n]{0,30}\bKCNA\b|"
            r"\bKCNA\b[^.\n]{0,30}\b(?:pass(?:ed)?|cleared)\b|"
            r"\b(?:scored?|score\s+of)\s+\d{2,3}\b|"
            r"\bKCNA\b[^.\n]{0,20}\b\d{2,3}\s*%?", re.I)
        for p in short:
            body = (p.get("selftext") or "").strip()
            if body in ("", "[removed]", "[deleted]"):
                continue
            if outcome_rx.search((p.get("title") or "") + " " + body):
                outcome_only.append(p)
        for p in outcome_only:
            p.pop("_primary_title", None)
            p.pop("_body_len", None)
        (data / "outcome_only.json").write_text(json.dumps(outcome_only, indent=1))
    low = []
    selected = []
    included_below = []
    for p in substantial:
        meets = (p.get("score") or 0) >= a.min_score or (
            p.get("num_comments") or 0
        ) >= a.min_comments
        if meets:
            selected.append(p)
        elif p["id"] in include_ids:
            selected.append(p)
            included_below.append(p["id"])
        else:
            low.append(p)

    strong_ids = {p["id"] for p in selected}
    context = []
    for p in cand:
        if p["id"] in context_ids and p["id"] not in strong_ids and body_ok(p):
            context.append(p)

    for p in selected + context:
        p.pop("_primary_title", None)
        p.pop("_body_len", None)
    (data / "strong_posts.json").write_text(json.dumps(selected, indent=1))
    (data / "context_posts.json").write_text(json.dumps(context, indent=1))

    stats = {
        "exam": exam,
        "window_start": "2025-12-20",
        "window_end": "2026-12-20",
        "latest_post": iso(max(p["created_utc"] for p in raw)),
        "earliest_post": iso(min(p["created_utc"] for p in raw)),
        "raw_posts_crawled": len(raw),
        "exam_mentions_title_body": len(mentions),
        "unique_ids": len(by_id),
        "crosspost_duplicates_removed": len(mentions) - len(cand),
        "after_crosspost_dedup": len(cand),
        "primary_title": len(primary_all),
        "multi_cert_context_primary": len(primary_all) - len(primary),
        "other_exam_first_titles": len(cand) - len(primary_all),
        "manual_exclusions": len(manual),
        "manual_exclusion_reasons": dict(Counter(exclusions[p["id"]] for p in manual)),
        "after_manual_exclusions": len(after_manual),
        "removed_or_short": len(short),
        "body_300": len(substantial),
        "engagement_floor": f"score >= {a.min_score} or comments >= {a.min_comments}",
        "below_floor_excluded": len(low),
        "below_floor_included": len(included_below),
        "below_floor_included_ids": included_below,
        "selected": len(selected),
        "outcome_only": len(outcome_only),
        "context_posts": len(context),
        "selected_dates": [
            iso(min(p["created_utc"] for p in selected)),
            iso(max(p["created_utc"] for p in selected)),
        ],
        "mentions_by_subreddit": dict(Counter(p.get("subreddit") for p in mentions)),
        "selected_by_subreddit": dict(Counter(p.get("subreddit") for p in selected)),
        "context_by_subreddit": dict(Counter(p.get("subreddit") for p in context)),
        "raw_by_subreddit": dict(Counter(p.get("subreddit") for p in raw)),
        "comment_sum_metadata": sum((p.get("num_comments") or 0) for p in selected),
        "comment_sum_metadata_context": sum(
            (p.get("num_comments") or 0) for p in context
        ),
        "exclusion_ids": sorted(manual_ids := [p["id"] for p in manual]),
    }
    (data / "selection_stats.json").write_text(json.dumps(stats, indent=1))
    print(
        json.dumps(
            {
                k: v
                for k, v in stats.items()
                if k
                not in (
                    "exclusion_ids",
                    "manual_exclusion_reasons",
                    "raw_by_subreddit",
                    "mentions_by_subreddit",
                )
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main()

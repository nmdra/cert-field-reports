#!/usr/bin/env python3
"""Select exam-relevant posts from a raw subreddit crawl.

Usage:
  python3 filter_posts.py --in data/raw_posts.json \
      --pattern '\\bSAA\\b|SAA-C03|solutions? architect' \
      --min-body 300 --min-score 15 --min-comments 12 --out data/strong_posts.json

Rules:
  * --pattern is matched against the title.
  * --body-pattern is optional; matched against title + body and OR-ed with --pattern.
    Use it when posts talk about the exam version in the body without naming it in the title.
  * --exclude is matched against title + body.
  * Removed/deleted bodies are dropped unless --keep-removed is set.
  * Engagement is an OR: keep when score >= min-score OR comments >= min-comments.
  * --stats-out writes the selection funnel as JSON so report tables can reproduce it.
"""
import argparse, datetime, json, pathlib, re, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--pattern", required=True, help="regex matched against the title")
    ap.add_argument("--body-pattern", default="", help="optional regex matched against title + body")
    ap.add_argument("--exclude", default="", help="optional regex of title/body text to drop")
    ap.add_argument("--exclude-title", default="", help="optional regex of titles to drop")
    ap.add_argument("--exclude-ids", default="", help="optional JSON file: list of ids or {id: reason}")
    ap.add_argument("--min-body", type=int, default=300)
    ap.add_argument("--min-score", type=int, default=15)
    ap.add_argument("--min-comments", type=int, default=12)
    ap.add_argument("--keep-removed", action="store_true", help="keep posts whose body is removed/deleted")
    ap.add_argument("--stats-out", default="", help="optional JSON file for funnel counts")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    try:
        posts = json.loads(pathlib.Path(a.src).read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {a.src}: {e}")

    title_rx = re.compile(a.pattern, re.I)
    body_rx = re.compile(a.body_pattern, re.I) if a.body_pattern else None
    exclude_rx = re.compile(a.exclude, re.I) if a.exclude else None
    exclude_title_rx = re.compile(a.exclude_title, re.I) if a.exclude_title else None
    exclude_ids = {}
    if a.exclude_ids:
        raw = json.loads(pathlib.Path(a.exclude_ids).read_text())
        exclude_ids = {k: v for k, v in raw.items()} if isinstance(raw, dict) else {k: "excluded" for k in raw}

    keep = []
    stats = {
        "raw_posts": len(posts),
        "title_hits": 0,
        "body_hits_only": 0,
        "excluded": 0,
        "excluded_ids": 0,
        "removed_or_short": 0,
        "low_engagement": 0,
        "kept": 0,
    }
    for p in posts:
        title = p.get("title") or ""
        body = p.get("selftext") or ""
        text = title + "\n" + body
        title_hit = bool(title_rx.search(title))
        body_hit = bool(body_rx.search(text)) if body_rx else False
        if title_hit:
            stats["title_hits"] += 1
        elif body_hit:
            stats["body_hits_only"] += 1
        if not (title_hit or body_hit):
            continue
        if p["id"] in exclude_ids:
            stats["excluded_ids"] += 1
            continue
        if (exclude_rx and exclude_rx.search(text)) or (exclude_title_rx and exclude_title_rx.search(title)):
            stats["excluded"] += 1
            continue
        removed = body.strip() in ("[removed]", "[deleted]")
        if not a.keep_removed and (removed or not body.strip()):
            stats["removed_or_short"] += 1
            continue
        if not removed and len(body) < a.min_body:
            stats["removed_or_short"] += 1
            continue
        if p.get("score", 0) < a.min_score and p.get("num_comments", 0) < a.min_comments:
            stats["low_engagement"] += 1
            continue
        keep.append(p)

    keep.sort(key=lambda p: -p["created_utc"])
    stats["kept"] = len(keep)
    if keep:
        stats["date_start"] = datetime.datetime.fromtimestamp(
            min(p["created_utc"] for p in keep), datetime.timezone.utc).strftime("%Y-%m-%d")
        stats["date_end"] = datetime.datetime.fromtimestamp(
            max(p["created_utc"] for p in keep), datetime.timezone.utc).strftime("%Y-%m-%d")

    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(a.out).write_text(json.dumps(keep, indent=1))
    if a.stats_out:
        pathlib.Path(a.stats_out).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(a.stats_out).write_text(json.dumps(stats, indent=1))
    print(
        f"{stats['raw_posts']} posts -> {stats['title_hits']} title hits"
        f" (+{stats['body_hits_only']} body-only) -> {stats['excluded_ids']} excluded ids"
        f" + {stats['excluded']} text-excluded"
        f" -> {stats['removed_or_short']} removed/short -> {stats['low_engagement']} low engagement"
        f" -> {stats['kept']} kept",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()

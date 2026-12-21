#!/usr/bin/env python3
"""Select exam-relevant posts from a raw subreddit crawl.

Usage:
  python3 filter_posts.py --in data/raw_posts.json \
      --pattern '\\bSAA\\b|SAA-C03|solutions? architect' \
      --min-body 300 --min-score 15 --min-comments 12 --out data/strong_posts.json
"""
import argparse, json, pathlib, re, sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--pattern", required=True, help="regex matched against the title")
    ap.add_argument("--exclude", default="", help="optional regex of titles to drop")
    ap.add_argument("--min-body", type=int, default=300)
    ap.add_argument("--min-score", type=int, default=15)
    ap.add_argument("--min-comments", type=int, default=12)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    try:
        posts = json.loads(pathlib.Path(a.src).read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {a.src}: {e}")

    keep, title_hits = [], 0
    for p in posts:
        title = p.get("title") or ""
        body = p.get("selftext") or ""
        if not re.search(a.pattern, title, re.I):
            continue
        title_hits += 1
        if a.exclude and re.search(a.exclude, title, re.I):
            continue
        if body in ("[removed]", "[deleted]") or len(body) < a.min_body:
            continue
        if p.get("score", 0) < a.min_score and p.get("num_comments", 0) < a.min_comments:
            continue
        keep.append(p)

    keep.sort(key=lambda p: -p["created_utc"])
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(a.out).write_text(json.dumps(keep, indent=1))
    print(f"{len(posts)} posts -> {title_hits} title hits -> {len(keep)} kept", file=sys.stderr)


if __name__ == "__main__":
    main()

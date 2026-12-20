#!/usr/bin/env python3
"""Crawl all posts of a subreddit from the Arctic Shift API.

Usage:
  python3 crawl_posts.py --subreddit AWSCertifications --after 2025-06-01 --out data/raw_posts.json

Writes a checkpoint after every page, so a cancelled crawl keeps what it already paid for.
Rerun with --resume to continue an interrupted crawl from its oldest saved post.
"""
import argparse, datetime, json, pathlib, sys, time, urllib.parse, urllib.request

BASE = "https://arctic-shift.photon-reddit.com/api"
FIELDS = "id,title,selftext,author,score,num_comments,created_utc,link_flair_text"


def to_epoch(value):
    """Accept a YYYY-MM-DD date or an integer unix timestamp."""
    if value is None:
        return None
    if str(value).isdigit():
        return int(value)
    return int(datetime.datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc).timestamp())


def to_date(value):
    """Format for the API: keep dates readable, normalise epochs to ISO dates."""
    if value is None or str(value).isdigit():
        return value
    return str(value)


def get(params, tries=5, timeout=120):
    url = f"{BASE}/posts/search?{urllib.parse.urlencode(params)}"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "cert-report/2.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.load(r)
            if d.get("data"):
                return d["data"]
            if d.get("error"):
                print(f"  api error: {d['error']}", file=sys.stderr)
        except Exception as e:  # network, timeout, bad json
            print(f"  retry {i + 1}: {e}", file=sys.stderr)
        time.sleep(4 * (i + 1))
    return []


def write_posts(out_path, posts):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(out_path.suffix + ".tmp")
    tmp.write_text(json.dumps(list(posts.values()), indent=1))
    tmp.replace(out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subreddit", required=True)
    ap.add_argument("--after", required=True, help="date, e.g. 2025-06-01")
    ap.add_argument("--before", default=None, help="optional end date, e.g. 2025-12-31")
    ap.add_argument("--out", default="data/raw_posts.json")
    ap.add_argument("--max-pages", type=int, default=90)
    ap.add_argument("--sleep", type=float, default=1.2)
    ap.add_argument("--resume", action="store_true", help="keep existing --out rows and continue older")
    ap.add_argument("--fresh", action="store_true", help="ignore an existing --out file")
    a = ap.parse_args()

    out_path = pathlib.Path(a.out)
    posts, cursor, pages = {}, None, 0
    if a.resume and out_path.exists() and not a.fresh:
        try:
            existing = json.loads(out_path.read_text())
        except (OSError, ValueError):
            existing = []
        for post in existing:
            posts[post["id"]] = post
        if posts:
            cursor = min(p["created_utc"] for p in posts.values()) - 1
            print(f"resuming with {len(posts)} saved posts before {cursor}", file=sys.stderr)
    elif a.fresh or (out_path.exists() and not a.resume):
        # A plain run starts clean, matching the skill contract.
        pass

    while pages < a.max_pages:
        p = {"subreddit": a.subreddit, "after": to_date(a.after), "limit": "auto",
             "sort": "desc", "fields": FIELDS}
        if a.before:
            p["before"] = to_date(a.before)
        if cursor:
            p["before"] = cursor
        batch = get(p)
        if not batch:
            break
        pages += 1
        new = 0
        for post in batch:
            if post["id"] not in posts:
                new += 1
            posts[post["id"]] = post
        oldest = min(x["created_utc"] for x in batch)
        cursor = oldest - 1
        write_posts(out_path, posts)
        print(f"page {pages}: +{len(batch)} (+{new} new) total {len(posts)}", file=sys.stderr)
        time.sleep(a.sleep)

    write_posts(out_path, posts)
    print(f"wrote {len(posts)} posts to {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()

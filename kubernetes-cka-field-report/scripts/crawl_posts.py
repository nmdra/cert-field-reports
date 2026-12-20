#!/usr/bin/env python3
"""Crawl all posts of a subreddit from the Arctic Shift API.

Usage:
  python3 crawl_posts.py --subreddit AWSCertifications --after 2025-06-01 --out data/raw_posts.json
"""

import argparse, json, pathlib, sys, time, urllib.parse, urllib.request

BASE = "https://arctic-shift.photon-reddit.com/api"
FIELDS = "id,title,selftext,author,score,num_comments,created_utc,link_flair_text"


def get(params, tries=4, timeout=120):
    url = f"{BASE}/posts/search?{urllib.parse.urlencode(params)}"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "cert-report/1.0"})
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subreddit", required=True)
    ap.add_argument("--after", required=True, help="date, e.g. 2025-06-01")
    ap.add_argument("--out", default="data/raw_posts.json")
    ap.add_argument("--max-pages", type=int, default=90)
    ap.add_argument("--sleep", type=float, default=1.2)
    a = ap.parse_args()

    posts, cursor, pages = {}, None, 0
    while pages < a.max_pages:
        p = {
            "subreddit": a.subreddit,
            "after": a.after,
            "limit": "auto",
            "sort": "desc",
            "fields": FIELDS,
        }
        if cursor:
            p["before"] = cursor
        batch = get(p)
        if not batch:
            break
        pages += 1
        for post in batch:
            posts[post["id"]] = post
        oldest = min(x["created_utc"] for x in batch)
        cursor = oldest - 1
        print(f"page {pages}: +{len(batch)} total {len(posts)}", file=sys.stderr)
        time.sleep(a.sleep)

    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(list(posts.values()), indent=1))
    print(f"wrote {len(posts)} posts to {out}", file=sys.stderr)


if __name__ == "__main__":
    main()

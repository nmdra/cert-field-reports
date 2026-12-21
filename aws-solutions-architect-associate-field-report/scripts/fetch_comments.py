#!/usr/bin/env python3
"""Fetch comment threads for selected posts. Resumable: rerun to continue.

Usage:
  python3 fetch_comments.py --posts data/strong_posts.json --limit 180 --out data/comments.json
"""
import argparse, json, pathlib, sys, time, urllib.parse, urllib.request

BASE = "https://arctic-shift.photon-reddit.com/api"
FIELDS = "id,link_id,parent_id,author,body,score,created_utc"


def get(link_id, tries=4, timeout=120):
    params = {"link_id": link_id, "limit": 100, "fields": FIELDS}
    url = f"{BASE}/comments/search?{urllib.parse.urlencode(params)}"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "cert-report/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.load(r)
            if d.get("data") is not None:
                return d["data"]
            if d.get("error"):
                print(f"  api error: {d['error']}", file=sys.stderr)
        except Exception as e:
            print(f"  retry {i + 1}: {e}", file=sys.stderr)
        time.sleep(3 * (i + 1))
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--posts", required=True)
    ap.add_argument("--out", default="data/comments.json")
    ap.add_argument("--limit", type=int, default=180, help="fetch threads for the top N posts")
    ap.add_argument("--sleep", type=float, default=0.5)
    a = ap.parse_args()

    try:
        posts = json.loads(pathlib.Path(a.posts).read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {a.posts}: {e}")

    out_path = pathlib.Path(a.out)
    try:
        store = json.loads(out_path.read_text()) or {}
    except (OSError, ValueError):
        store = {}

    # Highest value threads first: score plus twice the comment count.
    posts.sort(key=lambda p: -(p.get("score", 0) + 2 * p.get("num_comments", 0)))
    target = posts[: a.limit]

    for i, p in enumerate(target):
        if p["id"] in store:
            continue
        cs = get(p["id"])
        cs = [c for c in cs if (c.get("body") or "") not in ("[removed]", "[deleted]")]
        if cs:
            store[p["id"]] = cs
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(store))
        if i % 10 == 0:
            print(f"{i}/{len(target)} posts, {sum(len(v) for v in store.values())} comments", file=sys.stderr)
        time.sleep(a.sleep)

    out_path.write_text(json.dumps(store))
    print(f"done: {len(store)} threads, {sum(len(v) for v in store.values())} comments", file=sys.stderr)


if __name__ == "__main__":
    main()

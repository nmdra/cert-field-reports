#!/usr/bin/env python3
"""Fetch comment threads for selected posts. Resumable: rerun to continue.

Usage:
  python3 fetch_comments.py --posts data/strong_posts.json --limit 180 --out data/comments.json

Each thread is paginated in pages of 100 using before=<oldest created_utc - 1>, so threads
with more than 100 comments are not silently truncated. Removed/deleted comments are dropped.
"""
import argparse, json, pathlib, sys, time, urllib.parse, urllib.request

BASE = "https://arctic-shift.photon-reddit.com/api"
FIELDS = "id,link_id,parent_id,author,body,score,created_utc"
PAGE = 100


def get_page(link_id, before=None, tries=5, timeout=120):
    params = {"link_id": link_id, "limit": PAGE, "fields": FIELDS}
    if before is not None:
        params["before"] = before
    url = f"{BASE}/comments/search?{urllib.parse.urlencode(params)}"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "cert-report/2.0"})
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


def get_thread(link_id, max_comments=500):
    """Return all readable comments for one thread, up to max_comments."""
    seen, out, before = set(), [], None
    while len(out) < max_comments:
        batch = get_page(link_id, before=before)
        if not batch:
            break
        new = 0
        for c in batch:
            cid = c.get("id")
            if cid in seen:
                continue
            seen.add(cid)
            if (c.get("body") or "") in ("[removed]", "[deleted]"):
                continue
            out.append(c)
            new += 1
        oldest = min(c["created_utc"] for c in batch)
        if len(batch) < PAGE or new == 0:
            break
        before = oldest - 1
        time.sleep(0.15)
    out.sort(key=lambda c: c.get("created_utc", 0))
    return out[:max_comments]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--posts", required=True)
    ap.add_argument("--out", default="data/comments.json")
    ap.add_argument("--limit", type=int, default=180, help="fetch threads for the top N posts (0 = all)")
    ap.add_argument("--max-per-thread", type=int, default=500, help="cap comments per thread")
    ap.add_argument("--skip-zero", action="store_true", help="skip posts whose num_comments is 0")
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
    posts = sorted(posts, key=lambda p: -(p.get("score", 0) + 2 * p.get("num_comments", 0)))
    target = posts[: a.limit] if a.limit else posts

    for i, p in enumerate(target):
        if p["id"] in store:
            continue
        if a.skip_zero and not p.get("num_comments", 0):
            continue
        cs = get_thread(p["id"], a.max_per_thread)
        if cs:
            store[p["id"]] = cs
        out_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = out_path.with_suffix(out_path.suffix + ".tmp")
        tmp.write_text(json.dumps(store))
        tmp.replace(out_path)
        if i % 10 == 0:
            print(f"{i}/{len(target)} posts, {sum(len(v) for v in store.values())} comments", file=sys.stderr)
        time.sleep(a.sleep)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(store))
    threads = sum(1 for v in store.values() if v)
    print(f"done: {threads} threads, {sum(len(v) for v in store.values())} comments", file=sys.stderr)


if __name__ == "__main__":
    main()

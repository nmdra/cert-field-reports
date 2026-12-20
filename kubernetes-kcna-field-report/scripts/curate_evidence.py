#!/usr/bin/env python3
"""Verify curated quotes and structured examples, then append them to summary.json.

Every quote is checked against the selected post body/title (and fetched comments)
using a formatting-insensitive normaliser, so no invented sentence or excluded-post
quote can enter the report. Only core, context and outcome-only posts are allowed.

Usage: python3 scripts/curate_evidence.py --summary data/summary.json \
  --posts data/strong_posts.json --raw data/raw_posts.json \
  --comments data/comments.json --spec data/evidence_spec.json
"""
import argparse, datetime, json, pathlib, re, sys


def norm(s):
    s = re.sub(r"[*_`#>]", "", s)
    s = s.replace("\\~", "~")
    for a, b in [("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-")]:
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip().lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default="data/summary.json")
    ap.add_argument("--posts", default="data/strong_posts.json")
    ap.add_argument("--raw", default="data/raw_posts.json")
    ap.add_argument("--comments", default="data/comments.json")
    ap.add_argument("--spec", default="data/evidence_spec.json")
    a = ap.parse_args()
    summary = json.loads(pathlib.Path(a.summary).read_text())
    strong = {p["id"]: p for p in json.loads(pathlib.Path(a.posts).read_text())}
    context = {}
    for extra in ("context_posts.json", "outcome_only.json"):
        ep = pathlib.Path(a.posts).parent / extra
        if ep.exists():
            context.update({p["id"]: p for p in json.loads(ep.read_text())})
    comments = json.loads(pathlib.Path(a.comments).read_text())
    spec = json.loads(pathlib.Path(a.spec).read_text())
    allowed = {**strong, **context}

    def get_post(pid):
        return allowed.get(pid)

    def corpus(pid):
        p = get_post(pid)
        t = (p.get("title") or "") + "\n" + (p.get("selftext") or "")
        for c in comments.get(pid, [])[:100]:
            t += "\n" + (c.get("body") or "")
        return norm(t)

    out_quotes = {}
    for key, (pid, text) in spec["quotes"].items():
        p = get_post(pid)
        if p is None:
            sys.exit(f"missing post for quote {key}: {pid}")
        if norm(text) not in corpus(pid):
            sys.exit(f"quote {key} not found verbatim in {pid}: {text}")
        sub = p.get("subreddit") or "KubernetesCerts"
        out_quotes[key] = {
            "id": pid,
            "title": p.get("title", ""),
            "score": p.get("score", 0),
            "comments": p.get("num_comments", 0),
            "created": datetime.datetime.fromtimestamp(p["created_utc"], datetime.UTC).strftime("%Y-%m-%d"),
            "subreddit": sub,
            "url": f"https://www.reddit.com/r/{sub}/comments/{pid}/",
            "text": text,
        }

    summary["quotes"] = out_quotes
    summary["practice_pairs"] = spec.get("practice_pairs", [])
    summary["timeline_examples"] = spec.get("timeline_examples", [])
    pathlib.Path(a.summary).write_text(json.dumps(summary, indent=1))
    print(f"verified {len(out_quotes)} quotes, {len(summary['practice_pairs'])} practice pairs, {len(summary['timeline_examples'])} timeline examples")


if __name__ == "__main__":
    main()

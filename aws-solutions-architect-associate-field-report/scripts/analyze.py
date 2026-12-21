#!/usr/bin/env python3
"""Count themes across selected posts and their comments.

Writes summary.json (all numbers the report cites) and quotes.json (sentences per theme).

Usage:
  python3 analyze.py --posts data/strong_posts.json --comments data/comments.json --out data

Edit RES, TOPICS and LOGISTICS for the exam domain. Keep patterns case-insensitive.
"""
import argparse, json, pathlib, re, statistics, sys
from collections import Counter, defaultdict

# ---------------------------------------------------------------- theme tables
RES = {
    "Tutorials Dojo / TD": r"tutorials?\s*dojo|\bTD\b|jon\s*bonso",
    "Stephane Maarek (Udemy)": r"maarek|udemy",
    "Adrian Cantrill": r"cantrill",
    "Neal Davis": r"neal\s*davis|digital\s*cloud\s*training",
    "AWS Skill Builder / official": r"skill\s*builder|aws\s*training|exam\s*readiness|aws\s*learning",
    "Practice exams (generic)": r"practice\s*(exam|test)|mock\s*(exam|test)|exam\s*dump",
    "AI assistant": r"chat\s*gpt|chatgpt|claude|gemini|copilot|notebook\s*lm|perplexity",
    "Anki / flashcards": r"\banki\b|flash\s*cards?|flashcards?",
    "Whitepapers / docs / FAQs": r"white\s*paper|whitepaper|\bfaqs?\b|aws\s*docs|documentation",
    "Hands-on labs / own projects": r"hands[-\s]?on|\blabs?\b|free\s*tier|own\s*project|terraform",
    "freeCodeCamp / YouTube": r"free\s*code\s*camp|freecodecamp|youtube",
    "Books / study guides": r"\bbook\b|study\s*guide|sybex",
    "Whizlabs / other platforms": r"whiz\s*labs|whizlabs|cloud\s*academy|pluralsight|acloud\s*guru|examtopics",
}

TOPICS = {
    "S3": r"\bs3\b|object\s*lock|lifecycle|glacier",
    "IAM / policies": r"\biam\b|trust\s*policy|permission\s*boundar",
    "VPC / networking": r"\bvpc\b|subnet|nat\s*gateway|internet\s*gateway|endpoint|peering",
    "EC2 / ASG / EBS": r"\bec2\b|auto\s*scaling|launch\s*template|\bebs\b|spot\s*instance|savings\s*plan",
    "Lambda / serverless": r"lambda|api\s*gateway|step\s*functions",
    "SQS / SNS / EventBridge": r"\bsqs\b|\bsns\b|event\s*bridge|kinesis|msk",
    "RDS / Aurora": r"\brds\b|aurora|read\s*replica|multi[-\s]?az",
    "Route 53 / CloudFront": r"route\s*53|cloud\s*front|global\s*accelerator",
    "Storage Gateway / EFS / FSx": r"storage\s*gateway|\befs\b|\bfsx\b",
    "ECS / EKS / Fargate": r"\becs\b|\beks\b|fargate|container",
    "Security services": r"guard\s*duty|guardduty|\bwaf\b|shield|macie|inspector|security\s*hub|cognito",
    "Monitoring / logging": r"cloud\s*watch|cloudwatch|cloud\s*trail|cloudtrail|\bconfig\b|x[-\s]?ray|trusted\s*advisor",
    "DR / backup": r"disaster\s*recovery|\bbackup\b|rpo|\brto\b|pilot\s*light|warm\s*standby",
    "Hybrid / DX / VPN / TGW": r"direct\s*connect|site[-\s]?to[-\s]?site|\bvpn\b|transit\s*gateway",
    "Analytics / Glue / Athena": r"athena|glue|lake\s*formation|redshift|emr",
    "Organizations / SCP": r"organization|\bscps?\b|control\s*tower|landing\s*zone",
    "KMS / encryption": r"\bkms\b|encrypt|customer\s*managed\s*key",
    "Migration / DMS / Snowball": r"\bdms\b|data\s*sync|datasync|snowball|migration\s*hub|\bmgn\b",
    "Cost / pricing": r"cost|price|pricing|cheapest|cost[-\s]?effective|budget",
    "ML / AI services": r"bedrock|sagemaker|comprehend|rekognition|textract|transcribe",
}

LOGISTICS = {
    "Time discipline": r"65\s*questions|130\s*min|time\s*(limit|management)|ran\s*out\s*of\s*time",
    "Long questions": r"long\s*question|wordy|verbose|paragraph",
    "Flag and review": r"\bflag(ged)?\b|mark\s*for\s*review|review\s*(at\s*the\s*)?end|come\s*back",
    "Online proctoring": r"onvue|online\s*(exam|proctor)|pearson|proctor|webcam",
    "Test centre": r"test\s*cent(er|re)|in[-\s]?person",
    "Result delay": r"results?\s*(in|after|took)\s*\d|\d+\s*hour|credly",
    "Retake / fail": r"\bfail(ed|ure)?\b|retake|second\s*attempt",
    "Score reported": r"\b(7[0-9]\d|8[0-9]\d|9[0-9]\d)\s*/\s*1000|\bscored?\s*\d{3}\b",
}


# ------------------------------------------------------------------- helpers
def texts(post, comments):
    out = [post.get("title") or "", post.get("selftext") or ""]
    out += [c.get("body") or "" for c in comments.get(post["id"], [])]
    return "\n".join(out)


def count_docs(docs, table):
    """Documents mentioning each theme, plus total mentions."""
    docs_hit = {k: sum(1 for d in docs if re.search(v, d, re.I)) for k, v in table.items()}
    mentions = {k: len(re.findall(v, "\n".join(docs), re.I)) for k, v in table.items()}
    return dict(sorted(docs_hit.items(), key=lambda kv: -kv[1])), \
           dict(sorted(mentions.items(), key=lambda kv: -kv[1]))


def median(xs):
    return round(statistics.median(xs), 1) if xs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--posts", required=True)
    ap.add_argument("--comments", default="")
    ap.add_argument("--out", default="data")
    a = ap.parse_args()

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        posts = json.loads(pathlib.Path(a.posts).read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {a.posts}: {e}")
    raw_comments = {}
    if a.comments:
        try:
            raw_comments = json.loads(pathlib.Path(a.comments).read_text())
        except (OSError, ValueError):
            raw_comments = {}
    comments = {p["id"]: raw_comments[p["id"]] for p in posts if p["id"] in raw_comments}

    corpus = {p["id"]: texts(p, comments) for p in posts}
    docs = list(corpus.values())
    low = "\n".join(docs).lower()

    res_docs, res_mentions = count_docs(docs, RES)
    top_docs, top_mentions = count_docs(docs, TOPICS)
    log_docs, log_mentions = count_docs(docs, LOGISTICS)

    scores = Counter()
    for m in re.finditer(r"\b(7[0-9]\d|8[0-9]\d|9[0-9]\d)\b(?=\s*(/\s*1000|out\s*of|points|\bscore))", low):
        scores[int(m.group(1))] += 1
    for m in re.finditer(r"scored?\s*(7[0-9]\d|8[0-9]\d|9[0-9]\d)", low):
        scores[int(m.group(1))] += 1

    weeks = [float(m.group(1)) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*weeks?", low)]
    months = [float(m.group(1)) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*months?", low)]
    days = [float(m.group(1)) for m in re.finditer(r"(\d+)\s*days?", low)]

    buckets = {
        "<=2 weeks": r"\b([1-9]|1[0-4])\s*days?\b|\b(one|two|1|2)\s*weeks?\b",
        "3-6 weeks": r"\b([3-6])\s*weeks?\b|\b([2-4][0-9])\s*days?\b",
        "2-3 months": r"\b(2|3|two|three)\s*months?\b|\b(6|7|8|9|10|11|12)\s*weeks?\b",
        "4+ months": r"\b([4-9]|1[0-2])\s*months?\b",
    }
    duration_buckets = {k: sum(1 for d in docs if re.search(v, d, re.I)) for k, v in buckets.items()}

    titles = " ".join((p.get("title") or "") for p in posts).lower()
    claims = {
        "posts_with_pass_in_title": len(re.findall(r"\bpass(ed)?\b", titles)),
        "posts_with_fail_in_title": len(re.findall(r"\bfail(ed)?\b", titles)),
        "posts_with_retake_in_title": len(re.findall(r"retake", titles)),
    }

    summary = {
        "posts": len(posts),
        "threads_with_comments": len(comments),
        "comments": sum(len(v) for v in comments.values()),
        "dates": [min(p["created_utc"] for p in posts), max(p["created_utc"] for p in posts)],
        "resources_docs": res_docs, "resources_mentions": res_mentions,
        "topics_docs": top_docs, "topics_mentions": top_mentions,
        "logistics_docs": log_docs, "logistics_mentions": log_mentions,
        "duration_buckets": duration_buckets,
        "study_weeks_median": median(weeks), "study_months_median": median(months),
        "study_days_median": median(days),
        "n_week_mentions": len(weeks), "n_month_mentions": len(months), "n_day_mentions": len(days),
        "scores": dict(sorted(scores.items())),
        "score_count": sum(scores.values()),
        "score_median": median(list(scores.elements())),
        "score_mean": round(statistics.mean(list(scores.elements())), 1) if scores else None,
        "title_claims": claims,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: v for k, v in summary.items()
                      if k not in ("resources_docs", "resources_mentions", "topics_docs",
                                   "topics_mentions", "logistics_docs", "logistics_mentions")}, indent=1))

    # Quotes per theme, best posts first, then best comments.
    picked = defaultdict(list)
    tables = [{**RES}, {**TOPICS}, {**LOGISTICS}]
    ordered = sorted(posts, key=lambda p: -(p.get("score", 0) + p.get("num_comments", 0)))
    for p in ordered:
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", p.get("selftext") or ""):
            if not 40 < len(sentence) < 320:
                continue
            for table in tables:
                for theme, pat in table.items():
                    if len(picked[theme]) < 6 and re.search(pat, sentence, re.I):
                        picked[theme].append(f"[{p['id']}|{p.get('score', 0)}p] {sentence.strip()}")
    for p in ordered[:400]:
        for c in sorted(comments.get(p["id"], []), key=lambda c: -c.get("score", 0))[:8]:
            for sentence in re.split(r"(?<=[.!?])\s+|\n+", c.get("body") or ""):
                if not 40 < len(sentence) < 320:
                    continue
                for table in tables:
                    for theme, pat in table.items():
                        if len(picked[theme]) < 10 and re.search(pat, sentence, re.I):
                            picked[theme].append(f"[c|{c.get('score', 0)}p] {sentence.strip()}")
    (out / "quotes.json").write_text(json.dumps(picked, indent=1))
    print("quotes.json written", file=sys.stderr)


if __name__ == "__main__":
    main()

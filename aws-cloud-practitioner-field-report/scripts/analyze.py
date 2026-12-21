#!/usr/bin/env python3
"""Count themes across selected posts and their comments.

Writes summary.json (every number the report cites) and quotes.json (real evidence snippets).
Everything is reproducible: same posts + comments + tables -> same counts.

Usage:
  python3 analyze.py --posts data/strong_posts.json --comments data/comments.json --out data

Edit RES, TOPICS and LOGISTICS for the exam domain, or pass --tables FILE with a JSON object
{"resources": {...}, "topics": {...}, "logistics": {...}}. Keep patterns case-insensitive.

Conventions:
  * *_docs     = number of posts (threads) whose post + comments mention the theme at least once.
  * *_mentions = raw regex hits across the corpus, useful as a tie-breaker, not as a headline.
  * title claims count posts, never regex hits.
  * duration and percentage buckets count posts, and evidence keeps the original sentence.
"""
import argparse, datetime, json, math, pathlib, re, statistics, sys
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
    "Hands-on labs / own projects": r"hands[-\s]?on|\blabs?\b|free\s*tier|own\s*project|\bterraform\b",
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

# Duration extraction: a sentence must contain an explicit study/prep cue and no
# experience/date-release noise. Each valid statement is kept with its original text.
NUMBER_WORDS = {
    "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "couple": 2,
    "few": 3,
}
DURATION_RX = re.compile(
    r"\b(\d+(?:\.\d+)?|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|couple|few)"
    r"(?:\s*[-–]\s*(\d+))?\s*(day|week|month|year)s?\b", re.I)
STUDY_CUE_RX = re.compile(
    r"stud(?:y|ied|ying|ies)|prepar(?:e|ed|ing|ation)|revis(?:e|ed|ing|ion)|speed[- ]?run|"
    r"took\s+(?:me|about|around)|spent\s+\w+\s+(?:studying|preparing|revising)|"
    r"passed\s+(?:in|with)|cleared\s+(?:in|with)", re.I)
DURATION_NOISE_RX = re.compile(
    r"experience|working\s+with|worked\s+with|been\s+using|for\s+the\s+(?:past|last)|"
    r"years?\s+ago|months?\s+ago|after\s+(?:it\s+was\s+)?(?:officially\s+)?release|"
    r"birthday|free\s+days|days?\s+old|industry|go\s+through\s+these|plan\s+to\s+take|"
    r"you\s+already|would\s+you|is\s+it\s+worth|free\s+trial", re.I)
DURATION_BUCKETS = [("<=2 weeks", 0, 14), ("3-6 weeks", 15, 42), ("2-3 months", 43, 90), ("4+ months", 91, 10**6)]

SCORE_RX = re.compile(r"\b(7[0-9]\d|8[0-9]\d|9[0-9]\d)\b(?=\s*(?:/\s*1000|out\s+of\s+1000))|\bscored?\s*(7[0-9]\d|8[0-9]\d|9[0-9]\d)\b", re.I)
PCT_RX = re.compile(r"(?<![\d.])(\d{1,3}(?:\.\d+)?)\s*%")
PCT_BUCKETS = [("<60%", 0, 60, False), ("60-69%", 60, 70, False), ("70-79%", 70, 80, False),
               ("80-89%", 80, 90, False), ("90-100%", 90, 101, True)]
# A percentage counts as a practice-score statement only in a score/practice sentence.
PRACTICE_CUE_RX = re.compile(
    r"\b(?:scor(?:e|ed|ing|es)|getting|got|hitting|hit|averag\w*|practice|mock|papers?|tests?|exams?)\b", re.I)
PRACTICE_NOISE_RX = re.compile(
    r"\b(?:sure|of\s+the\s+exam|of\s+the\s+way|of\s+the\s+resume|through|resume|voucher|discount|off|"
    r"free|cover(?:s|ed|age)?|probability|chance|discount|promo|passed\s+with\s+80%\s+on\s+my\s+first\s+try)\b", re.I)
MONEY_RX = re.compile(r"(?:US\$\s*|\$\s*|USD\s*)(\d+(?:\.\d{1,2})?)|(\d+(?:\.\d{1,2})?)\s*(?:USD|US dollars?|dollars?)\b", re.I)

CLAIM_RULES = {
    "posts_with_pass_in_title": r"\bpass(?:ed)?\b|\bcleared\b",
    "posts_with_fail_in_title": r"\bfail(?:ed|ure)?\b",
    "posts_with_retake_in_title": r"\bretake\b|second\s*attempt|attempt\s*#?\s*2\b",
}


# ------------------------------------------------------------------- helpers
def load_tables(path):
    tables = {"resources": RES, "topics": TOPICS, "logistics": LOGISTICS}
    if path:
        override = json.loads(pathlib.Path(path).read_text())
        for key in ("resources", "topics", "logistics"):
            if key in override:
                tables[key] = override[key]
    return tables


def thread_text(post, comments):
    out = [post.get("title") or "", post.get("selftext") or ""]
    out += [c.get("body") or "" for c in comments.get(post["id"], [])]
    return "\n".join(out)


def count_docs(docs, table):
    """Threads mentioning each theme, plus total regex mentions."""
    compiled = {k: re.compile(v, re.I) for k, v in table.items()}
    hits = {k: sum(1 for d in docs if rx.search(d)) for k, rx in compiled.items()}
    mentions = {k: sum(len(rx.findall(d)) for d in docs) for k, rx in compiled.items()}
    docs_sorted = dict(sorted(hits.items(), key=lambda kv: (-kv[1], kv[0])))
    mentions_sorted = dict(sorted(mentions.items(), key=lambda kv: (-kv[1], kv[0])))
    return docs_sorted, mentions_sorted


def median(xs):
    return round(statistics.median(xs), 1) if xs else None


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d")


def sentences(text):
    for s in re.split(r"(?<=[.!?])\s+|\n+", text or ""):
        s = " ".join(s.split())
        if 35 < len(s) < 360:
            yield s


def num_value(token):
    t = token.lower()
    if t in NUMBER_WORDS:
        return float(NUMBER_WORDS[t])
    try:
        return float(t)
    except ValueError:
        return None


def bucket_for(days):
    for name, lo, hi in DURATION_BUCKETS:
        if lo <= days <= hi:
            return name
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--posts", required=True)
    ap.add_argument("--comments", default="")
    ap.add_argument("--out", default="data")
    ap.add_argument("--tables", default="", help="optional JSON overriding resources/topics/logistics")
    ap.add_argument("--subreddit", default="", help="optional subreddit for post URLs")
    ap.add_argument("--snippets", type=int, default=6, help="evidence snippets kept per theme")
    a = ap.parse_args()

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        posts = json.loads(pathlib.Path(a.posts).read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {a.posts}: {e}")
    comments = {}
    if a.comments:
        try:
            comments = json.loads(pathlib.Path(a.comments).read_text())
        except (OSError, ValueError):
            comments = {}
    # Drop AutoModerator boilerplate; its FAQ/resource boilerplate would otherwise
    # count every thread as mentioning docs, FAQs and study guides.
    comments = {
        pid: [c for c in cs if (c.get("author") or "").lower() != "automoderator"]
        for pid, cs in comments.items()
    }
    tables = load_tables(a.tables)
    res_t, top_t, log_t = tables["resources"], tables["topics"], tables["logistics"]

    sel_comments = {p["id"]: comments[p["id"]] for p in posts if comments.get(p["id"])}
    corpus = {p["id"]: thread_text(p, comments) for p in posts}
    docs = list(corpus.values())
    low = "\n".join(docs).lower()
    now_ts = [p["created_utc"] for p in posts]

    res_docs, res_mentions = count_docs(docs, res_t)
    top_docs, top_mentions = count_docs(docs, top_t)
    log_docs, log_mentions = count_docs(docs, log_t)

    # ---- title claims (count posts, not regex hits)
    claims = {
        key: sum(1 for p in posts if re.search(rx, p.get("title") or "", re.I))
        for key, rx in CLAIM_RULES.items()
    }
    claims["posts_with_004_in_title"] = sum(
        1 for p in posts if re.search(r"\b004\b|TA[-\s]?004|HCTA0?[-\s]?004", p.get("title") or "", re.I))
    claims["posts_with_003_in_title"] = sum(
        1 for p in posts if re.search(r"\b003\b", p.get("title") or "", re.I))
    claims["posts_with_score_in_title"] = sum(
        1 for p in posts if re.search(r"\b(7[0-9]\d|8[0-9]\d|9[0-9]\d)\b", p.get("title") or ""))

    # ---- version coverage
    versions = {
        "threads_mentioning_004": sum(1 for d in docs if re.search(r"\b004\b|TA[-\s]?004|HCTA0?[-\s]?004", d, re.I)),
        "threads_mentioning_003": sum(1 for d in docs if re.search(r"\b003\b", d, re.I)),
        "threads_mentioning_both": sum(1 for d in docs if re.search(r"\b004\b", d, re.I) and re.search(r"\b003\b", d, re.I)),
    }

    # ---- scores (generic 3-digit /1000 style, usually absent in exams without numeric scores)
    scores = Counter()
    score_evidence = []
    for p in posts:
        found = []
        for m in SCORE_RX.finditer(corpus[p["id"]]):
            val = int(next(g for g in m.groups() if g))
            if 500 <= val <= 1000:
                found.append(val)
        for v in found:
            scores[v] += 1
        if found and len(score_evidence) < 30:
            for s in sentences(corpus[p["id"]]):
                if SCORE_RX.search(s):
                    score_evidence.append({"id": p["id"], "value": found[0], "text": s})
                    break

    # ---- practice / reported percentages. Keep every score-like statement with its sentence.
    pct_mentions = Counter()
    practice_reports = []
    for p in posts:
        for s in sentences(corpus[p["id"]]):
            if not PCT_RX.search(s):
                continue
            if not PRACTICE_CUE_RX.search(s) or PRACTICE_NOISE_RX.search(s):
                continue
            for m in PCT_RX.finditer(s):
                v = float(m.group(1))
                if not 0 < v <= 100:
                    continue
                pct_mentions[int(v) if v.is_integer() else v] += 1
                bucket = next((name for name, lo, hi, hi_inc in PCT_BUCKETS
                               if lo <= v < hi or (hi_inc and v == 100)), None)
                if bucket:
                    practice_reports.append({"id": p["id"], "title": p.get("title"), "value": v,
                                             "bucket": bucket, "text": s})
    pct_buckets = Counter(r["bucket"] for r in practice_reports)

    # ---- study duration from honest prep statements (sentence-level; one report per match)
    duration_reports = []
    seen_statements = set()
    duration_threads = set()
    for p in posts:
        for s in sentences(corpus[p["id"]]):
            if not DURATION_RX.search(s) or not STUDY_CUE_RX.search(s) or DURATION_NOISE_RX.search(s):
                continue
            for m in DURATION_RX.finditer(s):
                n1 = num_value(m.group(1))
                n2 = float(m.group(2)) if m.group(2) else None
                if n1 is None:
                    continue
                mult = {"day": 1, "week": 7, "month": 30.44, "year": 365}[m.group(3).lower()]
                val = ((n1 + n2) / 2 if n2 else n1) * mult
                b = bucket_for(val)
                if not b:
                    continue
                key = (p["id"], s)
                if key in seen_statements:
                    continue
                seen_statements.add(key)
                duration_threads.add(p["id"])
                duration_reports.append({"id": p["id"], "title": p.get("title"), "raw": m.group(0),
                                         "days": round(val, 1), "bucket": b, "text": s})
                break  # one duration per statement
    duration_buckets = {name: sum(1 for r in duration_reports if r["bucket"] == name)
                        for name, _, _ in DURATION_BUCKETS}

    # ---- money mentions
    money_evidence = []
    for p in posts:
        for m in MONEY_RX.finditer(corpus[p["id"]]):
            amount = float(m.group(1) or m.group(2))
            ctx = corpus[p["id"]][max(0, m.start() - 90):m.end() + 90]
            if len(money_evidence) < 30:
                money_evidence.append({"id": p["id"], "amount": amount, "currency": "USD", "text": " ".join(ctx.split())})

    # ---- top posts / threads
    def post_url(pid):
        if a.subreddit:
            return f"https://www.reddit.com/r/{a.subreddit}/comments/{pid}/"
        return f"https://www.reddit.com/comments/{pid}/"

    def post_row(p):
        return {
            "id": p["id"], "title": p.get("title"), "score": p.get("score", 0),
            "comments": p.get("num_comments", 0), "created": iso(p["created_utc"]),
            "url": post_url(p["id"]),
        }

    top_by_score = sorted(posts, key=lambda p: (-(p.get("score") or 0), -(p.get("num_comments") or 0)))[:15]
    top_by_discussion = sorted(posts, key=lambda p: (-((p.get("score") or 0) + 2 * (p.get("num_comments") or 0)),))[:15]

    summary = {
        "posts": len(posts),
        "posts_with_text": sum(1 for p in posts if (p.get("selftext") or "").strip() not in ("", "[removed]", "[deleted]")),
        "threads_with_comments": len(sel_comments),
        "comments": sum(len(v) for v in sel_comments.values()),
        "dates": [min(now_ts), max(now_ts)],
        "date_range": [iso(min(now_ts)), iso(max(now_ts))],
        "median_post_score": median([p.get("score", 0) for p in posts]),
        "median_post_comments": median([p.get("num_comments", 0) for p in posts]),
        "versions": versions,
        "resources_docs": res_docs, "resources_mentions": res_mentions,
        "topics_docs": top_docs, "topics_mentions": top_mentions,
        "logistics_docs": log_docs, "logistics_mentions": log_mentions,
        "duration_buckets": duration_buckets,
        "duration_threads": len(duration_threads),
        "duration_reports": duration_reports,
        "practice_percent_mentions": dict(sorted(pct_mentions.items())),
        "practice_percent_buckets": {name: pct_buckets.get(name, 0) for name, *_ in PCT_BUCKETS},
        "practice_reports": practice_reports,
        "practice_evidence": practice_reports,
        "money_evidence": money_evidence,
        "scores": dict(sorted(scores.items())),
        "score_count": sum(scores.values()),
        "score_median": median(list(scores.elements())) if scores else None,
        "score_mean": round(statistics.mean(list(scores.elements())), 1) if scores else None,
        "score_evidence": score_evidence,
        "title_claims": claims,
        "top_posts": [post_row(p) for p in top_by_score],
        "top_threads": [post_row(p) for p in top_by_discussion],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: v for k, v in summary.items()
                      if k not in ("resources_docs", "resources_mentions", "topics_docs",
                                   "topics_mentions", "logistics_docs", "logistics_mentions",
                                   "duration_reports", "practice_reports",
                                   "money_evidence", "score_evidence", "top_posts", "top_threads")}, indent=1))

    # ---- quotes per theme: real sentences with context, best threads first
    picked = defaultdict(list)
    tables_all = [res_t, top_t, log_t]
    ordered = sorted(posts, key=lambda p: -(p.get("score", 0) + p.get("num_comments", 0)))
    for p in ordered:
        for s in sentences(p.get("selftext") or ""):
            for table in tables_all:
                for theme, pat in table.items():
                    if len(picked[theme]) < a.snippets and re.search(pat, s, re.I):
                        picked[theme].append({
                            "text": s, "kind": "post", "id": p["id"], "post_id": p["id"],
                            "title": p.get("title"), "score": p.get("score", 0),
                            "post_score": p.get("score", 0), "created": iso(p["created_utc"]),
                            "url": post_url(p["id"]),
                        })
    for p in ordered[:500]:
        for c in sorted(comments.get(p["id"], []), key=lambda c: -c.get("score", 0))[:10]:
            for s in sentences(c.get("body") or ""):
                for table in tables_all:
                    for theme, pat in table.items():
                        if len(picked[theme]) < a.snippets * 2 and re.search(pat, s, re.I):
                            picked[theme].append({
                                "text": s, "kind": "comment", "id": c.get("id"), "post_id": p["id"],
                                "title": p.get("title"), "score": c.get("score", 0),
                                "post_score": p.get("score", 0), "created": iso(c.get("created_utc", p["created_utc"])),
                                "url": post_url(p["id"]),
                            })
    (out / "quotes.json").write_text(json.dumps(picked, indent=1))
    print(f"quotes.json written ({sum(len(v) for v in picked.values())} snippets)", file=sys.stderr)


if __name__ == "__main__":
    main()

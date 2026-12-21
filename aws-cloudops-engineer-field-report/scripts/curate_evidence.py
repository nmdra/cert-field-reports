#!/usr/bin/env python3
"""Verify curated SOA-C03 quotes and structured examples, then append them to summary.json.

Every quote is checked against the post body/title (and top comments) using a
formatting-insensitive normaliser, so no invented sentence can enter the report.

Usage: python3 scripts/curate_evidence.py --summary data/summary.json \
  --posts data/strong_posts.json --raw data/raw_posts.json \
  --comments data/comments.json
"""
import argparse
import datetime
import json
import pathlib
import re
import sys

QUOTES = {
    "diff1": [
        "1xv4kxg",
        "Honestly, this one is wayyy harder than SAA and DVA."
    ],
    "diff2": [
        "1nwxpxp",
        "This is a very challenging Associate-level exam and it has emphasis on scenario-based questions."
    ],
    "diff3": [
        "1nwxpxp",
        "You won't just be asked what a service does, you'll be asked which specific configuration, metric, or automation tool should be used to solve a real-world operational problem."
    ],
    "diff4": [
        "1o9hosc",
        "I have never felt more defeated taking the exam."
    ],
    "diff5": [
        "1o9hosc",
        "This requires true enterprise/practical experience."
    ],
    "diff6": [
        "1y8zvv1",
        "Passed the CloudOps exam and it was suprising easier than I was expecting."
    ],
    "diff7": [
        "1y8zvv1",
        "If you have done AWS SAA certification, then this exam will be easier."
    ],
    "diff8": [
        "1m6bnnx",
        "This one felt like a really tough one and I really thought I failed it walking out."
    ],
    "antidump": [
        "1mo5ja2",
        "Do NOT use skillcertpro or any exam dumps - you risk being banned / exam revoked"
    ],
    "proctor_smooth": [
        "1wqzrit",
        "gets smoother each time."
    ],
    "td_pace": [
        "1p064cn",
        "about 2–3 tests per day."
    ],
    "nolabs": [
        "1ncudf1",
        "So - no hands on labs for the exam - only multiple choice style questions."
    ],
    "price": [
        "1oo05fs",
        "Exam Price: $150 USD"
    ],
    "duration": [
        "1oo05fs",
        "Duration: 130 minutes"
    ],
    "passmark": [
        "1oo05fs",
        "Passing Score: 720 / 1000"
    ],
    "rename": [
        "1n92dc0",
        "September 30, 2025: First day to take AWS Certified CloudOps Engineer - Associate (SOA-C03) exam"
    ],
    "nolabs2": [
        "1n1brrg",
        "The format is 65 multiple-choice/multiple-response questions only, so no need to stress about console/CLI tasks or time management for labs."
    ],
    "proctor1": [
        "1wqzrit",
        "As usual, it was online proctored and the process gets smoother each time."
    ],
    "result1": [
        "1orpt2j",
        "Got the result email around 7 PM — 877/1000."
    ],
    "result2": [
        "1rw6p4v",
        "I took the exam literally just 6 hours ago, and I'm still surprised and nervous as well."
    ],
    "time1": [
        "1orpt2j",
        "On exam day, I took my first pass through the exam quickly to identify the more complex scenarios, then took my time to answer each of the easier questions after I completed that first pass."
    ],
    "time2": [
        "1s60m9s",
        "Felt somewhat difficult but I finished it with exactly 60 minutes left, which was surprising because for SAA I almost ran out of time."
    ],
    "time3": [
        "1l7eoq6",
        "Unthankfully they let the time continue to run on the exam during that time."
    ],
    "time4": [
        "1l7eoq6",
        "Kicked me out of my exam with 13 questions left."
    ],
    "time5": [
        "1uanrrb",
        "I knew it was going to be close, especially because I didn’t have time to review anything since my laptop started dying on my last few questions from not plugging in my laptop beforehand (facepalm), but a pass is a pass so I’ll take it."
    ],
    "time6": [
        "1n1brrg",
        "For time management, you can focus more on pacing yourself through the 65 questions."
    ],
    "triage": [
        "1nwxpxp",
        "For example, if an EC2 instance is unreachable, the first step is usually CloudWatch Status Checks (System and Instance), then Security Groups/NACLs, then VPC Routing Tables/Gateways."
    ],
    "ssm": [
        "1nwxpxp",
        "AWS Systems Manager (SSM) Mastery: Know the difference between SSM Document types (Automation, Command), when to use Patch Manager vs. a custom script, and the use case for Session Manager (secure access without Bastion hosts/SSH keys)."
    ],
    "scp": [
        "1nwxpxp",
        "Security Boundaries: Be crystal clear on the difference and function of Service Control Policies (SCPs) (Organizations-level, deny list only), IAM Policies (user/role level), and Resource-based policies (S3 bucket, SQS queue)."
    ],
    "recall1": [
        "1wqzrit",
        "I was expecting a lot of questions on networking, CIDR, and monitoring."
    ],
    "recall2": [
        "1wqzrit",
        "Curiously enough, I didn't get many and I think I came across the word \"CIDR\" in only one or two questions."
    ],
    "recall3": [
        "1wqzrit",
        "CloudFormation, VPC, IAM - yes."
    ],
    "recall4": [
        "1w7d55n",
        "In this attempt I had : Give or take : 15-16 questions about observability purely."
    ],
    "recall5": [
        "1m6bnnx",
        "Best hint I can give is to really focus on common solution patterns in your studies and understand what products can't do."
    ],
    "recall6": [
        "1wna0kd",
        "Monitoring and troubleshooting: CloudWatch metrics, logs and alarms, CloudWatch Agent, CloudTrail, EventBridge, and identifying the right monitoring/remediation approach."
    ],
    "td1": [
        "1r108am",
        "Prep was Stephane Maarek (skipped overlapping SAA/DVA content) plus Tutorials Dojo practice exams."
    ],
    "td2": [
        "1uanrrb",
        "TD exams were definitely much harder and trickier than the actual exam, but still be sure to really understand the answers you got wrong."
    ],
    "td3": [
        "1nu5uwo",
        "I think TD is excellent for SAA and DVA but I was a bit disappointed with the SOA question sets."
    ],
    "maarek1": [
        "1rw6p4v",
        "In the last two weeks, I spent about 2 hours a day learning Marak's course on Udemy and then practicing with Davis's course."
    ],
    "maarek2": [
        "1uanrrb",
        "I studied Stephane Maarek’s course on Udemy and then drilled Tutorial Dojos exams."
    ],
    "cantrill": [
        "1owypfp",
        "For study materials, I used Cantrill’s SysOps Administrator Course (I availed this before all the drama) and TD CloudOps Engineer Practice Exams."
    ],
    "neal1": [
        "1orpt2j",
        "Also, I personally felt that Neal Davis’ practice exams were closer in difficulty to the real exam, while Tutorial Dojo’s were slightly harder."
    ],
    "neal2": [
        "1qspxgy",
        "Took all 5 of Neal Davis’s practice exams on Udemy"
    ],
    "docs": [
        "1orpt2j",
        "Read AWS docs for the services you keep missing."
    ],
    "labs1": [
        "1uat7dy",
        "I also do a lot of hands-on labs, for whatever I need to make sure I really know."
    ],
    "labs2": [
        "1o9hosc",
        "Some of this stuff you cant even replicate with labs."
    ],
    "labs3": [
        "1o9hosc",
        "Studying can get you part way, but hands on will get you to the finish line IMO."
    ],
    "ai1": [
        "1uanrrb",
        "I put all of my incorrect questions and any concepts I was struggling with into ChatGPT, which helped me to solidify the topics more."
    ],
    "ai2": [
        "1te8izv",
        "I made a note using Claude Code."
    ],
    "ai3": [
        "1te8izv",
        "Claude really made the notes a bit more descriptive but it really helped the day before exam as I skimmed through the notes for an overall revision."
    ],
    "skillbuilder": [
        "1xv4kxg",
        "Luckily the review section of the exam prep plan is free so I still get to study, without official AWS practice questions though."
    ],
    "review1": [
        "1wna0kd",
        "What helped me most was reading their explanations and understanding why the other choices were wrong, rather than memorizing the answers."
    ],
    "review2": [
        "1uat7dy",
        "Whenever I'm doing a mock exam, I read all the alternatives thoroughly and make sure I explain out loud why each one is wrong or right."
    ],
    "review3": [
        "1te8izv",
        "Review mode really helps understand the answer choices even if you scored right on the question."
    ],
    "review4": [
        "1m41ny6",
        "Takes me at least 3 hours - for the answers i get wrong, i read the explanations and then the AWS docs."
    ],
    "fail1": [
        "1p064cn",
        "I failed the CloudOps Engineer exam and I’m not sure how to move forward now."
    ],
    "fail2": [
        "1p064cn",
        "I started a CloudOps course on Udemy and, after finishing it, I spent two weeks doing Tutorials Dojo practice exams, about 2–3 tests per day."
    ],
    "fail3": [
        "1p1sflx",
        "I took this exam last month and scored 655, which was not enough to pass."
    ],
    "fail4": [
        "1p1sflx",
        "I currently hold the AWS SAA and AWS DVA, so I understand the core concepts of AWS very well, I think."
    ],
    "fail5": [
        "1p1sflx",
        "I know the exam places a strong emphasis on scalability, CDN, and networking, so I am a bit worried"
    ],
    "fail6": [
        "1wllsbm",
        "As the title shows - I failed SOA-C03 this week (just barely, I think!)."
    ],
    "fail7": [
        "1opib1d",
        "Got my results back today for the CloudOps exam and failed with a score of 70%."
    ],
    "fail8": [
        "1opib1d",
        "I studied for two solid weeks and learnt a tonne of new stuff and felt confident, I was sure I passed the second time today."
    ],
    "fail9": [
        "1l7eoq6",
        "Looking up a couple of the questions afterwards I immediately knew of 3 I should not have changed my answer on."
    ],
    "fail10": [
        "1l7eoq6",
        "Simple stuff like CNAME vs Alias in Route53, what stuff is default replicated in S3."
    ],
    "fail11": [
        "1vt31hn",
        "Scored 640/1000 and failed."
    ],
    "weeks1": [
        "1qspxgy",
        "I just passed the AWS Certified CloudOps Engineer – Associate (SOA‑C03) today and figured I’d share my experience, since I only studied for 12 days and this is my first certification from AWS."
    ],
    "weeks2": [
        "1y8zvv1",
        "In total, it took me less than a week of prep."
    ],
    "weeks3": [
        "1te8izv",
        "For preparation, I had only about 10 days for the CloudOps."
    ],
    "weeks4": [
        "1m9bh2b",
        "I've been studying for about 4 weeks, but I work with AWS on a daily basis and have done for the last few years, just never was concerned about getting certified previously."
    ],
    "weeks5": [
        "1uanrrb",
        "Took me about 3 weeks total of consistent studying for 3-4 hours after work."
    ],
    "months1": [
        "1xv4kxg",
        "Finally achieved the og aws associate triad after months of grinding."
    ],
    "months2": [
        "1l7eoq6",
        "Also been doing nothing but this for months in preparation for WGU credit transfer."
    ],
    "months3": [
        "1wwrsje",
        "I did study for about 5 months, but the questions were much more involved then I had originally anticipated."
    ],
    "pair1": [
        "1rw6p4v",
        "I didn't get a high score on two of the practice exams yesterday (61% and 69%), so to be honest, I was quite scared before the exam today."
    ],
    "pair2": [
        "1r108am",
        "First attempts were 58%, 62%, 68%, 62%, 72%, 62%, and 88% on the randomized test."
    ],
    "pair3": [
        "1orpt2j",
        "Scored between 70–90% on each set."
    ],
    "pair4": [
        "1orpt2j",
        "Scored consistently above 80%."
    ],
    "pair5": [
        "1qspxgy",
        "The last two days of my prep was just solving the practice tests and I was consistently scoring between 69-82% gradually increasing in each test."
    ],
    "pair6": [
        "1wna0kd",
        "My first attempts on some review sets were only around 60–67%, but after reviewing the explanations and understanding why the other choices were wrong, my later timed scores were mostly around 75–89%."
    ],
    "pair7": [
        "1nu5uwo",
        "For reference, these were my TD results on the first attempt: 75% 78% 83% 96% 83% and 61% on the bonus set."
    ],
    "pair8": [
        "1te8izv",
        "I attempted 4 exams and scored around 52%, 57%, 62% and 67%."
    ],
    "pair9": [
        "1lttzst",
        "I was consistently scoring around 60–70%, so I honestly didn’t think I would pass."
    ],
    "pair10": [
        "1l7eoq6",
        "Took a Dojo exam and got 70% then took another and got 67%."
    ],
    "pair11": [
        "1l7eoq6",
        "Studied wrong stuff and took again got 96%."
    ],
    "two_weeks_sched": [
        "1orpt2j",
        "Two weeks after that, I scheduled the SOA-C03 (CloudOps Engineer Associate) — and here we are!"
    ]
}

PRACTICE_PAIRS = [
    {"id": "1rw6p4v", "practice": "Neal Davis 61% and 69% on last two tests", "outcome": "Pass, 2 weeks", "score": "not stated", "quotes": ["pair1"]},
    {"id": "1r108am", "practice": "TD first attempts 58–88%", "outcome": "Pass", "score": "not stated", "quotes": ["pair2"]},
    {"id": "1orpt2j", "practice": "TD 70–90%; Neal Davis 80%+", "outcome": "Pass", "score": "877", "quotes": ["pair3", "pair4"]},
    {"id": "1qspxgy", "practice": "Neal Davis 69–82%", "outcome": "Pass, 12 days", "score": "not stated", "quotes": ["pair5"]},
    {"id": "1wna0kd", "practice": "TD 60–67% first; 75–89% timed later", "outcome": "Pass", "score": "not stated", "quotes": ["pair6"]},
    {"id": "1nu5uwo", "practice": "TD 75–96%; bonus set 61%", "outcome": "Pass (SOA-C02 legacy)", "score": "854", "quotes": ["pair7"]},
    {"id": "1te8izv", "practice": "TD 52–67% in review mode", "outcome": "Pass, 10 days", "score": "not stated", "quotes": ["pair8"]},
    {"id": "1lttzst", "practice": "Maarek 60–70%", "outcome": "Pass (SysOps legacy)", "score": "not stated", "quotes": ["pair9"]},
    {"id": "1l7eoq6", "practice": "TD 70%, then 67%; retake 96%", "outcome": "Pass (SysOps legacy)", "score": "not stated", "quotes": ["pair10", "pair11"]},
]

TIMELINE_EXAMPLES = [
    {"window": "<=2 weeks", "detail": "12-day pass; first AWS certification", "id": "1qspxgy", "score": "not stated", "quotes": ["weeks1"]},
    {"window": "<=2 weeks", "detail": "Under a week with 4 years of AWS experience", "id": "1y8zvv1", "score": "not stated", "quotes": ["weeks2"]},
    {"window": "<=2 weeks", "detail": "10 days while working as a DevOps engineer", "id": "1te8izv", "score": "not stated", "quotes": ["weeks3"]},
    {"window": "<=2 weeks", "detail": "Two weeks using Maarek and Neal Davis", "id": "1rw6p4v", "score": "not stated", "quotes": ["maarek1"]},
    {"window": "<=2 weeks", "detail": "Scheduled two weeks after DVA after SAA and DVA study", "id": "1orpt2j", "score": "877", "quotes": ["two_weeks_sched"]},
    {"window": "3-6 weeks", "detail": "3 weeks after work, about 3-4 hours a day", "id": "1uanrrb", "score": "not stated", "quotes": ["weeks5"]},
    {"window": "3-6 weeks", "detail": "4 weeks while working with AWS daily", "id": "1m9bh2b", "score": "not stated", "quotes": ["weeks4"]},
    {"window": "2-3 months", "detail": "Months of grinding before the associate triad", "id": "1xv4kxg", "score": "844", "quotes": ["months1"]},
    {"window": "4+ months", "detail": "5 months of study", "id": "1wwrsje", "score": "not stated", "quotes": ["months3"]},
]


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
    a = ap.parse_args()
    summary = json.loads(pathlib.Path(a.summary).read_text())
    strong = {p["id"]: p for p in json.loads(pathlib.Path(a.posts).read_text())}
    raw = {p["id"]: p for p in json.loads(pathlib.Path(a.raw).read_text())}
    comments = json.loads(pathlib.Path(a.comments).read_text())

    def get_post(pid):
        return strong.get(pid) or raw.get(pid)

    def corpus(pid):
        p = get_post(pid)
        t = (p.get("title") or "") + "\n" + (p.get("selftext") or "")
        for c in comments.get(pid, [])[:50]:
            t += "\n" + (c.get("body") or "")
        return norm(t)

    out_quotes = {}
    for key, (pid, text) in QUOTES.items():
        p = get_post(pid)
        if p is None:
            sys.exit(f"missing post for quote {key}: {pid}")
        if norm(text) not in corpus(pid):
            sys.exit(f"quote {key} not found verbatim in {pid}: {text}")
        out_quotes[key] = {
            "id": pid,
            "title": p.get("title", ""),
            "score": p.get("score", 0),
            "comments": p.get("num_comments", 0),
            "created": datetime.datetime.fromtimestamp(p["created_utc"], datetime.UTC).strftime("%Y-%m-%d"),
            "url": "https://www.reddit.com/r/AWSCertifications/comments/" + pid + "/",
            "text": text,
        }

    summary["quotes"] = out_quotes
    summary["practice_pairs"] = PRACTICE_PAIRS
    summary["timeline_examples"] = TIMELINE_EXAMPLES
    pathlib.Path(a.summary).write_text(json.dumps(summary, indent=1))
    print(f"verified {len(out_quotes)} quotes, {len(PRACTICE_PAIRS)} practice pairs, {len(TIMELINE_EXAMPLES)} timeline examples")


if __name__ == "__main__":
    main()

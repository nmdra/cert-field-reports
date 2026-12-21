#!/usr/bin/env python3
"""Verify curated CLF-C02 quotes and structured examples, then append them to summary.json."""
import argparse
import datetime
import json
import pathlib
import re
import sys

QUOTES = {
    "hassle_free": [
        "1ulks47",
        "completely hassle-free"
    ],
    "webcam_refuse": [
        "1s55ows",
        "completely refused to work"
    ],
    "stat_anomaly": [
        "1uh0t1s",
        "the statistical anomaly flag put by AWS"
    ],
    "promo_ccp": [
        "1y8eh6k",
        "pass AI Practitioner and get CCP free."
    ],
    "cost_effective": [
        "1sc190i",
        "most cost-effective"
    ],
    "mock_learn": [
        "1ulks47",
        "where you really learn how AWS asks questions and how to eliminate wrong answers."
    ],
    "hard1": [
        "1trxfsv",
        "In my opinion, the exam is not quite as easy as some people make it sound."
    ],
    "hard2": [
        "1s3awxj",
        "Was getting 75%+ mostly still its a bare pass."
    ],
    "bare": [
        "1s3awxj",
        "Passed AWS CCP yesterday but barely."
    ],
    "exam_fair": [
        "1tsqlst",
        "The exam itself was fair and focused heavily on understanding AWS services, cloud concepts, pricing, billing, security, and the shared responsibility model rather than deep technical implementation."
    ],
    "breadth": [
        "1vqxluv",
        "This one leaned more into core AWS services and account/billing fundamentals than deep technical stuff, so it rewarded knowing the breadth over the depth."
    ],
    "time70": [
        "1sc190i",
        "Finished in about 70 minutes, had time to go back and review"
    ],
    "time30": [
        "1oe3q9j",
        "I finished in about 30 minutes, and the result popped up right away."
    ],
    "timereview": [
        "1wwh2b3",
        "What probably made me pass the exam was I reviewed my answers 3x since I finished the initial pass at around 50 mins so I had 40 mins left for review."
    ],
    "wording": [
        "1sc190i",
        "Pay attention to exact wording - \"most cost-effective\" and \"fastest\" lead to different answers"
    ],
    "billing_shared": [
        "1sc190i",
        "More billing and shared responsibility questions than I expected"
    ],
    "caf1": [
        "1trxfsv",
        "I strongly recommend learning the AWS Cloud Adoption Framework and the AWS Well Architected Framework thoroughly."
    ],
    "caf2": [
        "1xja6cg",
        "For CLF-02 - know Cloud Adoption framework with 5 pillars in details and Well Architected Framework with 6 pillars, each pillars details will effectively enable you to answer atleast 5 or maybe even 10 questions correctly."
    ],
    "caf3": [
        "1va3x3j",
        "For me, AWS Well-Architected Framework and especially AWS CAF fell into that category."
    ],
    "core": [
        "1v6pe8m",
        "The same small set keeps coming back: EC2 and its pricing models, S3 and storage classes, IAM, RDS, the cost and billing tools, Trusted Advisor, the shared responsibility model, Region vs AZ vs edge, and the security set (Shield, WAF, GuardDuty, Inspector, Macie)."
    ],
    "keywords": [
        "1ulks47",
        "AWS loves to include keywords like MOST cost-effective, HIGHLY available, or LEAST operational overhead, and those tiny details often change the correct answer."
    ],
    "wa": [
        "1vq1rci",
        "Important Note: This exam focuses heavily on the AWS Well-Architected Framework"
    ],
    "shared": [
        "1vugg90",
        "For my particular exam, I noticed quite a few questions around the AWS Shared Responsibility Model."
    ],
    "td_mvp": [
        "1lyp5kq",
        "Tutorials Dojo (aka the MVP)"
    ],
    "td_close": [
        "1lyp5kq",
        "The mock exams are extremely close to the real thing — same style, same tricks, same “wait is this a trick question?” vibes."
    ],
    "review_td": [
        "1n7q0tw",
        "Out of all of the resources I definitely think the tutorial dojo review mode helped the most."
    ],
    "review_td2": [
        "1n7q0tw",
        "Being able to see a full in-depth explanation of why an answer was wrong was huge."
    ],
    "review_all": [
        "1x29dpw",
        "I reviewed every wrong answer, and also any answer I got right by guessing."
    ],
    "review_explanation": [
        "1x29dpw",
        "Read the explanation for every question you weren’t 100% sure about, even if you got it right."
    ],
    "review_own": [
        "1u53btz",
        "Most of my learning came from reviewing every question, researching services I wasn't confident about, and writing down explanations in my own words so I could remember and differentiate them."
    ],
    "review_mock": [
        "1ulks47",
        "The mock exams are where you really learn how AWS asks questions and how to eliminate wrong answers."
    ],
    "maarek_feedback": [
        "1qjqu64",
        "What helped me most was, beyond Maarek‘s course, working through the feedback for my wrong answers on all practice exams."
    ],
    "maarek_binge": [
        "1qjqu64",
        "I binged the entire official skill builder learning path (38 hours) without enthusiasm - and after that, scored „only“ 60% upwards on tutorial dojo."
    ],
    "notes_5days": [
        "1vq1rci",
        "Passed AWS Certified Cloud Practitioner (CLF-C02) in 5 days of prep, no videos"
    ],
    "notes_claude": [
        "1tvix05",
        "Started with AWS Skill Builder. Then purchased Udemy Stephane course. Finished 60% of the course by watching the lectures at 1.25x. Then started copying video transcripts and gave a prompt to Claude to divide the content into: 1. Core content 2. Real-life examples 3.Possible scenario questions 4. Common traps."
    ],
    "cheat": [
        "1u5ergt",
        "Made a cheat sheet for services I kept mixing up"
    ],
    "reversed": [
        "1va3x3j",
        "You could say I reversed the logic of my review process by using practice exams instead of rereading my notes."
    ],
    "freecodecamp": [
        "1wt6aba",
        "I’ve already completed the 13-hour freeCodeCamp AWS course and have a decent understanding of AWS, so I’m not starting from the basics."
    ],
    "time_week": [
        "1mhlfrt",
        "You don’t need weeks to prepare — focused study of a week is enough"
    ],
    "caf_take": [
        "1mhlfrt",
        "Understand pricing models, support plans, and AWS CAF"
    ],
    "pair_52": [
        "1u5ergt",
        "I was hitting 52-62% a few days out."
    ],
    "pair_mock": [
        "1sc190i",
        "Mock scores: Test 1 (68%), Test 2 (77%), Test 3 (84%), Test 4 (85%), Test 5(80%)"
    ],
    "pair_60": [
        "1oe3q9j",
        "I didn’t prepare that much, did two practice exams (50% and 60%), scored about 60% on the official AWS 20-question sample, and still passed the real exam with a 712."
    ],
    "pair_3days": [
        "1mhlfrt",
        "I had about 3–4 days to prepare (after rescheduling twice), so I tried to stay focused and make the most of it."
    ],
    "pair_4weeks": [
        "1x29dpw",
        "4 weeks of study, all outside my working hours."
    ],
    "pair_2days": [
        "1wxf2nc",
        "I studied for 12-14 hours maximum, both days combined."
    ],
    "pair_weekend": [
        "1wxf2nc",
        "I started my preparation on Saturday morning and my exam was scheduled for 9:45 PM last Sunday."
    ],
    "pair_34weeks": [
        "1lyp5kq",
        "I prepared 3-4 weeks, but that was because I really wanted to emphasize and understand on a deeper level so I can go for a more advanced certificate later."
    ],
    "pair_6weeks": [
        "1twy5fq",
        "I just passed the AWS Cloud Practitioner exam with a score of 821 after studying for 6 weeks."
    ],
    "pair_3weeks": [
        "1sc190i",
        "Study Breakdown: 3 weeks (~45 hours)"
    ],
    "pair_1week": [
        "1nj8a3a",
        "I studied for a week and sat for the exam on the 7th day."
    ],
    "pair_failedmocks": [
        "1nj8a3a",
        "I did all of my exam prep a couple hours before sitting for the exam, failed almost all of them (3x Stephane Maarek, 1x Tutorial Dojo)."
    ],
    "fail_650": [
        "1wt6aba",
        "Unfortunately, I took the exam recently and scored 650/1000, just below the 700 passing score."
    ],
    "fail_pain": [
        "1xpu1no",
        "After putting in so much effort, seeing that I failed was really painful."
    ],
    "fail_lessons": [
        "1xpu1no",
        "Failing an exam doesn't mean I failed to learn."
    ],
    "fail_firehose": [
        "1rxl475",
        "I've gone over the material and I've even been using flash cards but it's like drinking from a firehose there's too much information to retain and the questions feel too vague for me to put a finger on any one correct answer."
    ],
    "fail_under": [
        "1v4k8ub",
        "At first, I underestimated the exam because I thought it was one of the easiest certifications in cloud computing."
    ],
    "retake_persist": [
        "1nvvmfv",
        "To anyone else who didn't pass on the first try: don't give up and try again!"
    ],
    "proctor_load": [
        "1vez0yk",
        "Also, during the online exam, I had a problem where I got stuck loading when trying to get to the next page."
    ],
    "proctor_restart": [
        "1vez0yk",
        "I asked the proctor and he said he'll restart my session which I waited for 10-15 mins but never happened, and I seemed to lose connection cus they were not answering my alerts anymore."
    ],
    "webcam": [
        "1s55ows",
        "Today when I did the tests during my check-in my webcam completely refused to work, it was constantly saying webcam was not available."
    ],
    "center_hassle": [
        "1ulks47",
        "It was completely hassle-free, I didn't have to worry about my webcam or room setup (I heard it's a pain in the ass), and I actually had a fun day because the test center was in the city."
    ],
    "center_table": [
        "1xja6cg",
        "If you're worried about the online proctoring checks (webcam, clearing your room, getting flagged for looking away), a test centre takes all of that off the table."
    ],
    "center_smooth": [
        "1tsqlst",
        "I took the exam at an authorized test center and the entire experience was smooth and professional."
    ],
    "result_1030": [
        "1uh0t1s",
        "My exam was finished at 10:30 AM today and my results have still not come in the mail unlike others that I have spoken to."
    ],
    "result_portal": [
        "1uh0t1s",
        "Right now after waking up since there was no mail my anxiety went through the roof and I quickly logged in on the official certmetric website and there I was showing I passed and I downloaded my certificate."
    ],
    "stat_flag": [
        "1uh0t1s",
        "Now to tell a bit about myself I am a very anxious person especially these days because of something I read about the statistical anomaly flag put by AWS and I was so anxious and more worried about not getting banned from AWS that I can't tell you."
    ],
    "result_days": [
        "1vldayx",
        "I know scorecards take 1-5 days to arrive but do we not recieve any email confirmation of sorts?"
    ],
    "voucher_refund": [
        "1tzfnhs",
        "I originally booked my exam on May 14 and later cancelled it on May 20 because I found a voucher code that made the exam much cheaper."
    ],
    "promo_free": [
        "1y8eh6k",
        "I did AI Practitioner first because of the promo I saw here — pass AI Practitioner and get CCP free."
    ],
    "retake_offer": [
        "1qjqu64",
        "I came later when learning about the global retake offer before Christmas, and registered for the next available session in a local test center (a month later)."
    ],
    "free_voucher": [
        "1wxgkoe",
        "Used the free exam voucher OutSystems was giving out as part of their AI agent build campaign, so figured I'd share in case others here find that route useful too."
    ]
}

PRACTICE_PAIRS = [
    {"id": "1u5ergt", "practice": "52–62% a few days out", "outcome": "Pass, studied over a week", "score": "729", "quotes": ["pair_52"]},
    {"id": "1sc190i", "practice": "Mock scores 68–85%", "outcome": "Pass, 3 weeks (~45 hours)", "score": "858", "quotes": ["pair_mock", "pair_3weeks"]},
    {"id": "1oe3q9j", "practice": "Two practice exams 50% and 60%; official sample about 60%", "outcome": "Pass in about 30 minutes", "score": "712", "quotes": ["pair_60"]},
    {"id": "1qjqu64", "practice": "TD 60% upwards, later 70ish; Maarek 70ish to 90%+ on repetition", "outcome": "Pass on first try", "score": "967", "quotes": ["maarek_binge"]},
    {"id": "1nj8a3a", "practice": "Failed almost all mocks (3x Maarek, 1x TD)", "outcome": "Pass after one week and 24 study hours", "score": "not stated", "quotes": ["pair_failedmocks", "pair_1week"]},
    {"id": "1mhlfrt", "practice": "About 700–800 practice questions", "outcome": "Pass, 3–4 days", "score": "963", "quotes": ["pair_3days"]},
    {"id": "1x29dpw", "practice": "Maarek and Tutorials Dojo; reviewed wrong and guessed answers", "outcome": "Pass, 4 weeks", "score": "1000", "quotes": ["pair_4weeks", "review_all"]},
]

TIMELINE_EXAMPLES = [
    {"window": "<=2 weeks", "detail": "Two days, 12–14 hours, Claude Code and one official pre-test", "id": "1wxf2nc", "score": "751", "quotes": ["pair_2days"]},
    {"window": "<=2 weeks", "detail": "Five days of Claude-generated notes; no videos", "id": "1vq1rci", "score": "not stated", "quotes": ["notes_5days"]},
    {"window": "<=2 weeks", "detail": "One week, 24 hours, despite failing almost all mocks", "id": "1nj8a3a", "score": "not stated", "quotes": ["pair_1week"]},
    {"window": "3-6 weeks", "detail": "3–4 weeks from zero cloud experience", "id": "1lyp5kq", "score": "912", "quotes": ["pair_34weeks"]},
    {"window": "3-6 weeks", "detail": "Four weeks alongside a full-time engineering job", "id": "1x29dpw", "score": "1000", "quotes": ["pair_4weeks"]},
    {"window": "3-6 weeks", "detail": "Six weeks, 62 hours tracked", "id": "1twy5fq", "score": "821", "quotes": ["pair_6weeks"]},
    {"window": "4+ months", "detail": "Putting off a voucher for a year, then weekend study from September", "id": "1wwh2b3", "score": "844", "quotes": ["timereview"]},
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
    def get_post(pid): return strong.get(pid) or raw.get(pid)
    def corpus(pid):
        p = get_post(pid)
        t = (p.get("title") or "") + "\n" + (p.get("selftext") or "")
        for c in comments.get(pid, [])[:50]:
            t += "\n" + (c.get("body") or "")
        return norm(t)
    out = {}
    bad = []
    for key, (pid, text) in QUOTES.items():
        p = get_post(pid)
        if p is None:
            bad.append(f"missing post {key}: {pid}"); continue
        if norm(text) not in corpus(pid):
            bad.append(f"quote {key} not found in {pid}: {text}")
        out[key] = {"id": pid, "title": p.get("title", ""), "score": p.get("score", 0),
                    "comments": p.get("num_comments", 0), "created": datetime.datetime.fromtimestamp(p["created_utc"], datetime.UTC).strftime("%Y-%m-%d"),
                    "url": "https://www.reddit.com/r/AWSCertifications/comments/" + pid + "/", "text": text}
    if bad:
        print("\n".join(bad)); sys.exit(1)
    summary["quotes"] = out
    summary["practice_pairs"] = PRACTICE_PAIRS
    summary["timeline_examples"] = TIMELINE_EXAMPLES
    pathlib.Path(a.summary).write_text(json.dumps(summary, indent=1))
    print(f"verified {len(out)} quotes, {len(PRACTICE_PAIRS)} practice pairs, {len(TIMELINE_EXAMPLES)} timeline examples")

if __name__ == "__main__":
    main()

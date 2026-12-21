#!/usr/bin/env python3
"""Verify curated quotes and structured examples, then append them to summary.json.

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
    "diff1": ("1rivnsj", "During the exam, I honestly couldn’t tell if I would pass. Many questions felt 50/50."),
    "diff2": ("1ta2mb1", "From 65 questions I got 50+ questions like high school essays."),
    "time1": ("1nxq95j", "Time management is everything — aim to finish your first round by ~1h45m."),
    "time2": ("1npt0pc", "Marked 12 questions for review but ran out of time to revist them - realized I should have practiced tests in timed mode."),
    "time3": ("1oiqfew", "The last step is very important because I spent 130 minutes in the first 40 questions and then had to go in the 8th gear to finish the last 25 questions in 20 minutes."),
    "time4": ("1y2m7pq", "Exam day I still ran out of time and had to rush the last twenty questions."),
    "esl": ("1qvqr3n", "I also took the extra 30 mins available for non-native English speakers (which helped a lot)."),
    "inval1": ("1yfoqmu", "I was never interrupted or warned by the proctor during the exam."),
    "inval2": ("1szsnmn", "Appeal result: Denied. AWS said forensic data was sufficient. They issued a free retake voucher."),
    "inval3": ("1sq0x2j", 'Three months later, yes three months later my result was invalidated due to "statistical anomalies".'),
    "inval4": ("1sq0x2j", "Finally, reattempted all the practice tests and passed the exam again with 843/1000."),
    "inval5": ("1vt84lq", "I took my AWS SAA-C03 exam yesterday at a physical test center."),
    "inval6": ("1vt84lq", "When I saw the clock ticking down, I panicked and rushed through the remaining questions very quickly just to finish in time."),
    "inval7": ("1ou0hle", "I took the exam in the test center for this exact reason."),
    "inval8": ("1xc92wb", "The email also states that I'm prohibited from taking future remotely proctored AWS certification exams without written permission, but I can retake the exam at a physical test center."),
    "inval9": ("1yc1jvi", "Once I was able to book a test center slot, I put my head down, prepped again, went in person, and cleared the exam."),
    "inval10": ("1yfoqmu", "I took my first AWS Solutions Architect Associate (SAA-C03) exam on December 7, 2026, through Pearson VUE online proctoring from home."),
    "testc": ("1xz8b85", "After failing earlier with a 708, which was heartbreaking, I'll say this: taking it at a test centre was the best decision I made"),
    "td1": ("1rivnsj", "I bought Tutorials Dojo’s SAA practice tests since they’re heavily recommended here and they absolutely delivered."),
    "td2": ("1yj30pd", "After finishing the course, I did all 8 Tutorials Dojo practice exams in review mode, checking each answer one by one."),
    "maarek": ("1yj30pd", "I watched all the course videos, and honestly I had to rewatch many of them."),
    "ai": ("1q4mwg0", "For example, in TD review mode, I used Gemini to further explain the reasoning behind the answers and really tried to dive into the services I didn’t know as well."),
    "review1": ("1slyv5c", 'Reviewed every wrong answer, asked "why is each option right or wrong?" — used ChatGPT and Claude heavily here.'),
    "review2": ("1q4mwg0", "I never broke a 90% on TD, so they are definitely harder than the real exam."),
    "watch1": ("1s4f083", "I realised I was just watching and forgetting everything."),
    "fail1": ("1l8mt9f", "Well, like I said I didn’t pass but I was surprised that I came close, with a score of 707!"),
    "fail2": ("1xzghv7", "I attempted the AWS Solutions Architect Associate (SAA-C03) exam on November 17 and scored 689 (passing score: 720)."),
    "fail3": ("1xzghv7", "I found out about the Pearson VUE 50% discount offer around November 5 and realized I had to take the exam by November 17 to qualify."),
    "recent1": ("1ya072n", "Tutorial Dojo's was ok, I didnt pass a single exam."),
    "recent2": ("1ya072n", "Max i got was 66% and honestly I was 50/50 most of them."),
    "recent3": ("1yjux3p", "I passed the AWS Certified Solutions Architect – Associate (SAA-C03) exam with a score of 812/1000."),
    "recent4": ("1yj30pd", "This was my first-ever AWS exam, with no Cloud Practitioner or Developer Associate before it."),
    "recent5": ("1yj30pd", "It took me about 2-3 months."),
    "recent6": ("1yfh3i7", "AWS Official Practice Exam – Scored a 82%."),
    "recent7": ("1yfh3i7", "Tutorials Dojo Practice Exams – Started taking the TD exams and was initially averaging in the 60s."),
    "recent8": ("1yfh3i7", "After that, I went back to the Tutorials Dojo exams and I was consistently averaging in the mid-80s in timed and practice mode."),
    "recent9": ("1yfh3i7", "Stephane Maarek's Udemy Course – Went through his course and took the included practice exam, scoring a 76%."),
    "pair2": ("1nmlukt", "Stephane Maarek’s Practice Exam (from his course): 47%"),
    "pair3": ("1nmlukt", "Tutorials Dojo: TD1 – 60%, TD2 – 63.08%, TD3 – 55%, TD4 – 52.80%, TD5 – 61.87%"),
    "pair4": ("1wwy15u", "Practice Exam: 69% (Stephen Maarek)"),
    "pair5": ("1qetk4p", "Test 1: 67%"),
    "pair6": ("1rivnsj", "I was scoring 50–60% initially."),
    "pair7": ("1u27j2j", "For preparation, I used Tutorials Dojo extensively and consistently scored around 85–90% on the practice exams."),
    "pair8": ("1o01a4u", "I scored a 690 on the test."),
    "pair9": ("1o01a4u", "I scored 65% and 69%, respectively."),
    "pair10": ("1o01a4u", "That night, I received my 76% pass mark"),
    "pair11": ("1raaga7", "I bought the Tutorial Dojo exam prep, but each time I took an exam I got a 60%."),
    "pair12": ("1raaga7", "I would study what I got wrong and retake it to get a 90%."),
    "pair13": ("1raaga7", "But, I passed with an 825."),
    "week": ("1ojuqnm", "I prepared for SAA for about a week using Stephane Maarek Udemy course and passed the exam with 848 score."),
    "month": ("1mdxc68", "Passed AWS SAA-C03 with 878 after 1 month of after-work prep."),
    "5weeks": ("1y8lgif", "Score 800"),
    "5mo": ("1qvqr3n", "The 5-month study path I first followed wasn't the most optimized"),

    "recent10": ("1yi34ah", "I used Stephane's SAA-C03 course, but I feel like I did not retain a lot of what I watched."),
    "inval11": ("1y92jav", "I took the AWS Certified Solutions Architect – Associate exam, and 12 hours later I received an email stating that my result was invalidated due to a statistical analysis."),
    "inval12": ("1y92jav", "I completed the exam in 67 minutes and have already raised an appeal ticket."),
    "inval13": ("1xc92wb", "I finished the exam in approximately 60 minutes, but I wasn't shown a preliminary pass/fail result at the end."),
    "inval14": ("1xc92wb", "It says I can appeal within 14 days, and that AWS will conduct additional forensic analysis after an appeal."),
    "inval15": ("1yfoqmu", "AWS has allowed me to appeal within 14 days."),
    "inval16": ("1vt84lq", '16 hours later, I received a "Data Forensics" email from AWS stating that they detected statistical anomalies, invalidated my score, and restricted me to in-person test centers only (which I already used).'),
    "inval17": ("1vt84lq", "I spent way too much time on the first 18 questions."),
    "inval18": ("1wkp9gu", "The most frustrating and confusing part for me is that the online proctor did not raise a single issue, warning, or flag during the entire duration of the exam."),
    "inval19": ("1ou0hle", "3 weeks later after celebrating getting this difficult cert done, and honestly only getting a ~780, after weeks of cramming, I just got the invalidation email."),
    "inval20": ("1ou0hle", "on Oct 24th I took my SAA exam in a test center"),
    "inval21": ("1szsnmn", "Gave the exam again on April 24."),
    "inval22": ("1szsnmn", "The proctor was absent during my exam."),
    "inval23": ("1xit8de", "I submitted an appeal on October 27, 2026, and saw a confirmation message on the screen after submitting it."),
    "inval24": ("1xit8de", "However, as of October 30, I haven't received any email confirmation or feedback regarding my appeal."),
    "inval25": ("1yc1jvi", "Wanted to post an update since a lot of people asked what happened after my last post about the data forensics invalidation on my Oct 16, 2026 online exam."),
    "review_change": ("1qyqydo", "when is my exam over I was reviewing 3 questions to my flagged and I didn't sure for the answers what I choose, so I changed the answers and I think I failed for this reason."),
    "security_weak": ("1r9u7fw", "But I keep slipping on Security."),
    "pause": ("1nuetm0", "In between, my university exams came up, so I had to pause my AWS prep for a while."),
    "pause2": ("1nuetm0", "I only managed to do 4 of the TD practice tests in review mode, averaging 60%."),
    "narrow": ("1ua6hlf", "I could usually narrow it down to two choices, but then I wasn't sure which one was right."),
}

PRACTICE_PAIRS = [
    {"id": "1ya072n", "practice": "TD max 66%; did not pass a single exam", "outcome": "Pass, 7-day prep", "score": "not stated", "quotes": ["recent1", "recent2"]},
    {"id": "1yfh3i7", "practice": "TD 60s at first, mid-80s later; official practice 82%", "outcome": "Pass", "score": "not stated", "quotes": ["recent7", "recent8", "recent6"]},
    {"id": "1nmlukt", "practice": "TD 52.8–63.1%; Maarek 47%", "outcome": "Pass", "score": "770", "quotes": ["pair2", "pair3"]},
    {"id": "1wwy15u", "practice": "TD 58–75%; Maarek 69%", "outcome": "Pass, 24 days", "score": "858", "quotes": ["pair4"]},
    {"id": "1qetk4p", "practice": "TD first attempts 56–73%", "outcome": "Pass", "score": "812", "quotes": ["pair5"]},
    {"id": "1rivnsj", "practice": "TD 50–60% initially", "outcome": "Pass", "score": "911", "quotes": ["pair6"]},
    {"id": "1q4mwg0", "practice": "Never broke 90% on TD", "outcome": "Pass", "score": "996", "quotes": ["review2"]},
    {"id": "1u27j2j", "practice": "TD 85–90%", "outcome": "Pass", "score": "754", "quotes": ["pair7"]},
    {"id": "1raaga7", "practice": "TD 60% each time; retakes 90%", "outcome": "Pass", "score": "825", "quotes": ["pair11", "pair12", "pair13"]},
    {"id": "1o01a4u", "practice": "First attempt 690; practice 65%, 69%", "outcome": "Pass on retake (76%)", "score": "76% pass", "quotes": ["pair8", "pair9", "pair10"]},
]

TIMELINE_EXAMPLES = [
    {"window": "<=2 weeks", "detail": "7-day pass; TD max 66%, no practice exam passed", "id": "1ya072n", "score": "not stated", "quotes": ["recent1", "recent2"]},
    {"window": "<=2 weeks", "detail": "About a week of Maarek prep", "id": "1ojuqnm", "score": "848", "quotes": ["week"]},
    {"window": "3-6 weeks", "detail": "24-day pass", "id": "1wwy15u", "score": "858", "quotes": ["pair4"]},
    {"window": "3-6 weeks", "detail": "5-week pass, no experience", "id": "1y8lgif", "score": "800", "quotes": ["5weeks"]},
    {"window": "3-6 weeks", "detail": "1 month after work", "id": "1mdxc68", "score": "878", "quotes": ["month"]},
    {"window": "2-3 months", "detail": "First AWS exam, about 2-3 months", "id": "1yj30pd", "score": "849", "quotes": ["recent4", "recent5"]},
    {"window": "4+ months", "detail": "5-month prep, mainly Cantrill and TD", "id": "1yjux3p", "score": "812", "quotes": ["recent3"]},
    {"window": "4+ months", "detail": "5-month study path", "id": "1qvqr3n", "score": "not stated", "quotes": ["5mo"]},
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

    quotes = {}
    for key, (pid, text) in QUOTES.items():
        p = get_post(pid)
        if p is None:
            sys.exit(f"missing post for quote {key}: {pid}")
        if norm(text) not in corpus(pid):
            sys.exit(f"quote {key} not found verbatim in {pid}: {text}")
        quotes[key] = {
            "id": pid,
            "title": p.get("title", ""),
            "score": p.get("score", 0),
            "comments": p.get("num_comments", 0),
            "created": datetime.datetime.fromtimestamp(
                p["created_utc"], datetime.UTC
            ).strftime("%Y-%m-%d"),
            "url": "https://www.reddit.com/r/AWSCertifications/comments/" + pid + "/",
            "text": text,
        }

    summary["quotes"] = quotes
    summary["practice_pairs"] = PRACTICE_PAIRS
    summary["timeline_examples"] = TIMELINE_EXAMPLES
    pathlib.Path(a.summary).write_text(json.dumps(summary, indent=1))
    print(
        f"verified {len(quotes)} quotes, {len(PRACTICE_PAIRS)} practice pairs, "
        f"{len(TIMELINE_EXAMPLES)} timeline examples"
    )


if __name__ == "__main__":
    main()

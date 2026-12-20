#!/usr/bin/env python3
"""Render TeX content templates from data/summary.json.

Templates live in report/src/content/*.tex.tmpl and use <<key>> placeholders.
Every numeric value comes from summary.json or official_facts in that file.
Quotes use <<q:key>> (text) and <<qa:key>> (attribution).
"""
import argparse, datetime, json, math, pathlib, re, sys

BASE = pathlib.Path(__file__).resolve().parent.parent


def load(path, default=None):
    try:
        return json.loads(pathlib.Path(path).read_text())
    except (OSError, ValueError):
        return default


def texnum(n):
    if isinstance(n, float) and n.is_integer():
        n = int(n)
    if isinstance(n, int):
        return f"{n:,}".replace(",", "{,}")
    return str(n)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def esc(s):
    s = s or ""
    s = s.replace("\r", " ").replace("\n", " ")
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", lambda m: "" if m.group(1).lower().startswith("http") else m.group(1), s)
    s = s.replace("**", "").replace("*", "").replace("`", "")
    s = s.replace("→", "->").replace("≥", ">=").replace("≤", "<=").replace("×", "x")
    s = s.replace("–", "--").replace("—", "---")
    # remove emoji / pictographs / variation selectors
    s = "".join(ch for ch in s if ord(ch) < 0x1F000 and ch not in "\ufe0f\u200d")
    s = s.replace("☠", "").replace("☸", "").replace("👉", "").replace("🎉", "")
    mp = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    s = "".join(mp.get(ch, ch) for ch in s)
    return re.sub(r"\s+", " ", s).strip()


def chart_topics(summary):
    items = sorted(((k, v) for k, v in summary["topics_docs"].items() if v > 0), key=lambda x: (-x[1], x[0]))
    if not items:
        return ""
    n = len(items)
    ymax = max(v for _, v in items)
    xmax = max(2, math.ceil(ymax * 1.18))
    h = max(4.4, 0.58 * n)
    labels = ", ".join("{" + esc(k) + "}" for k, _ in items)
    groups = [(items[:8], "ChartBlue", "ChartBlue!80!black"),
              (items[8:14], "ChartAqua!70", "ChartAqua"),
              (items[14:], "ChartPlum!45", "ChartPlum")]
    plots = []
    for grp, fill, draw in groups:
        if not grp:
            continue
        coords = []
        for k, v in grp:
            y = [i for i, (kk, _) in enumerate(items, 1) if kk == k][0]
            coords.append(f"({v},{y})")
        plots.append(f"\\addplot[fill={fill},draw={draw}] coordinates {{{' '.join(coords)}}};")
    return f"""\\begin{{tikzpicture}}
\\begin{{axis}}[
  xbar, bar width=4.8pt, bar shift=0pt, width=0.86\\linewidth, height={h:.1f}cm,
  enlarge y limits=0.02, xmin=0, xmax={xmax},
  xlabel={{reports naming the topic}}, xlabel style={{font=\\sffamily\\scriptsize,color=MutedInk}},
  tick label style={{font=\\sffamily\\tiny,color=Ink}},
  axis line style={{draw=Rule}}, ymajorgrids=false, xmajorgrids=true,
  grid style={{draw=Rule!60}},
  nodes near coords, nodes near coords style={{font=\\sffamily\\tiny,color=MutedInk}},
  ytick={{1,...,{n}}},
  yticklabels={{{labels}}}]
{chr(10).join(plots)}
\\end{{axis}}
\\end{{tikzpicture}}"""


def chart_resources(summary):
    items = sorted(((k, v) for k, v in summary["resources_docs"].items() if v > 0), key=lambda x: (-x[1], x[0]))[:10]
    if not items:
        return ""
    n = len(items)
    ymax = max(v for _, v in items)
    xmax = max(2, math.ceil(ymax * 1.18))
    labels = ", ".join("{" + esc(k) + "}" for k, _ in items)
    groups = [(items[:3], "ChartGreen", "ChartGreen!80!black"),
              (items[3:5], "ChartAmber!70", "ChartAmber"),
              (items[5:], "ChartBlue!35", "ChartBlue")]
    plots = []
    for grp, fill, draw in groups:
        if not grp:
            continue
        coords = []
        for k, v in grp:
            y = [i for i, (kk, _) in enumerate(items, 1) if kk == k][0]
            coords.append(f"({v},{y})")
        plots.append(f"\\addplot[fill={fill},draw={draw}] coordinates {{{' '.join(coords)}}};")
    h = max(4.2, min(7.2, 1.05 * n + 1.2))
    return f"""\\begin{{tikzpicture}}
\\begin{{axis}}[
  xbar, bar width=7pt, bar shift=0pt, width=0.78\\linewidth, height={h:.1f}cm,
  enlarge y limits=0.06, xmin=0, xmax={xmax},
  xlabel={{reports naming the resource}}, xlabel style={{font=\\sffamily\\scriptsize,color=MutedInk}},
  tick label style={{font=\\sffamily\\scriptsize,color=Ink}},
  axis line style={{draw=Rule}}, xmajorgrids=true, grid style={{draw=Rule!60}},
  nodes near coords, nodes near coords style={{font=\\sffamily\\scriptsize,color=MutedInk}},
  ytick={{1,...,{n}}},
  yticklabels={{{labels}}}]
{chr(10).join(plots)}
\\end{{axis}}
\\end{{tikzpicture}}"""


def chart_scores(summary):
    dist = summary["scores"].get("distribution") or {}
    if not dist:
        return ""
    items = list(dist.items())
    vals = [v for _, v in items]
    ymax = max(1, max(vals) + max(1, math.ceil(max(vals) * 0.12)))
    labels = ", ".join("{" + esc(k) + "}" for k, _ in items)
    colors = [("ChartRose!85", "ChartRose"), ("ChartAmber!85", "ChartAmber"),
              ("ChartGreen!75", "ChartGreen"), ("ChartAqua!80", "ChartAqua"),
              ("ChartBlue!80", "ChartBlue")]
    plots = []
    for i, (k, v) in enumerate(items):
        fill, draw = colors[min(i, len(colors)-1)]
        plots.append(f"\\addplot[fill={fill},draw={draw}] coordinates {{({i+1},{v})}};")
    return f"""\\begin{{tikzpicture}}
\\begin{{axis}}[
  ybar, bar width=18pt, bar shift=0pt, width=0.82\\linewidth, height=5.8cm,
  ymin=0, ymax={ymax}, xmin=0.4, xmax={len(items)+0.6},
  ylabel={{test-takers}}, ylabel style={{font=\\sffamily\\scriptsize,color=MutedInk}},
  tick label style={{font=\\sffamily\\scriptsize,color=Ink}},
  axis line style={{draw=Rule}}, ymajorgrids=true, grid style={{draw=Rule!60}},
  nodes near coords, nodes near coords style={{font=\\sffamily\\scriptsize,color=MutedInk}},
  xtick={{1,...,{len(items)}}},
  xticklabels={{{labels}}}]
{chr(10).join(plots)}
\\end{{axis}}
\\end{{tikzpicture}}"""


def rows_subreddit(summary):
    sel = summary.get("selected_by_subreddit", {})
    ctx = summary.get("context_by_subreddit", {})
    keys = sorted(set(sel) | set(ctx), key=lambda k: (-sel.get(k, 0), k))
    return "\n".join(f"r/{esc(k)} & {texnum(sel.get(k,0))} & {texnum(ctx.get(k,0))} \\\\" for k in keys)


def rows_timeline(summary):
    out = []
    for x in summary.get("timeline_examples", []):
        out.append(f"{esc(x.get('window',''))} & {esc(x.get('detail',''))} & {esc(str(x.get('score','')))} \\\\")
    return "\n".join(out)


def rows_pairs(summary):
    out = []
    for x in summary.get("practice_pairs", []):
        out.append(f"{esc(x.get('practice',''))} & {esc(x.get('outcome',''))} & {esc(str(x.get('score','')))} \\\\")
    return "\n".join(out)


def rows_top_posts(summary):
    out = []
    for p in summary.get("top_posts", []):
        title = esc(p.get("title", ""))
        url = p.get("url", "")
        out.append(f"{texnum(p.get('score',0))} & \\href{{{url}}}{{{title}}} & {texnum(p.get('comments',0))} \\\\")
    return "\n".join(out)


def rows_context(summary):
    out = []
    for p in summary.get("context_list", []):
        title = esc(p.get("title", ""))
        url = p.get("url", "")
        out.append(f"{texnum(p.get('score',0))} & \\href{{{url}}}{{{title}}} & r/{esc(p.get('subreddit',''))} & {esc(p.get('created',''))} & {texnum(p.get('comments',0))} \\\\")
    return "\n".join(out)


def rows_outcome_only(summary):
    out = []
    for p in summary.get("outcome_only", []):
        title = esc(p.get("title", ""))
        url = p.get("url", "")
        out.append(f"\\href{{{url}}}{{{title}}} & {esc(p.get('body',''))} \\\\")
    return "\n".join(out)


def rows_score_bins(summary):
    dist = summary["scores"].get("distribution") or {}
    return "\n".join(f"{esc(k)} & {texnum(v)} \\\\" for k, v in dist.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=str(BASE))
    ap.add_argument("--print-keys", action="store_true")
    a = ap.parse_args()
    root = pathlib.Path(a.project)
    summary = load(root / "data" / "summary.json")
    config = load(root / "data" / "config.json", {})
    strong = load(root / "data" / "strong_posts.json", [])
    context = load(root / "data" / "context_posts.json", [])
    outcome_only = load(root / "data" / "outcome_only.json", [])
    raw = load(root / "data" / "raw_posts.json", [])
    allposts = {p["id"]: p for p in raw}
    for p in strong + context + outcome_only:
        allposts.setdefault(p["id"], p)
    ctx_ids = {p["id"] for p in context}
    out_ids = {p["id"] for p in outcome_only}
    scores = summary["scores"]

    V = {}
    def put(k, v):
        V[k] = texnum(v) if isinstance(v, (int, float)) else str(v)

    put("raw", summary["posts_crawled"])
    put("mentions", summary["posts_exam_mentions"])
    put("dedup", summary["posts_after_crosspost_dedup"])
    put("crosspost_removed", summary["crosspost_duplicates_removed"])
    put("primary", summary["posts_primary_title"])
    put("other_title", summary["posts_other_exam_first_titles"])
    put("manual", summary["posts_manual_exclusions"])
    put("after_manual", summary["posts_after_manual"])
    put("short", summary["posts_removed_or_short"])
    put("body300", summary["posts_body_300"])
    put("below_floor", summary["posts_below_floor_excluded"])
    put("below_floor_included", summary["posts_below_floor_included"])
    put("posts", summary["posts"])
    put("context_posts", summary["context_posts"])
    put("outcome_only", summary["outcome_only_posts"])
    put("comments", summary["comments"])
    put("ctx_comments", summary["context_comments"])
    put("threads", summary["threads_with_comments"])
    put("ctx_threads", summary["context_threads_with_comments"])
    put("median_post_score", summary["median_post_score"])
    put("median_post_comments", summary["median_post_comments"])
    put("range_start", summary["date_range_selected"][0])
    put("range_end", summary["date_range_selected"][1])
    put("date_start", summary["date_start"])
    put("date_end", summary["date_end"])
    put("recent_raw", summary.get("recent", {}).get("raw_posts_dec1_17", 0))
    put("recent_selected", summary.get("recent", {}).get("selected_posts_dec1_17", 0))
    put("recent_ids", ", ".join(summary.get("recent", {}).get("selected_ids", [])))
    put("recent_posts", "; ".join(f"{p['title']} ({p['score']} points)" for p in summary.get("recent", {}).get("posts", [])))

    for k, v in summary.get("selected_by_subreddit", {}).items():
        put("sub_" + slug(k), v)
    for k, v in summary.get("context_by_subreddit", {}).items():
        put("ctx_sub_" + slug(k), v)

    put("score_count", scores["count"])
    put("score_percent_count", scores.get("percent_count", 0))
    put("score_scale_count", scores.get("scale_count", 0))
    put("score_median", scores.get("median") if scores.get("median") is not None else "--")
    put("score_mean", scores.get("mean") if scores.get("mean") is not None else "--")
    put("score_min", scores.get("min") if scores.get("min") is not None else "--")
    put("score_max", scores.get("max") if scores.get("max") is not None else "--")
    put("score_below", scores.get("below_pass", 0))
    put("score_above", scores.get("at_or_above_pass", 0))
    put("p10", scores.get("percentiles", {}).get("p10", "--"))
    put("p90", scores.get("percentiles", {}).get("p90", "--"))
    put("excluded_prior", scores.get("excluded_prior_attempts", 0))
    put("below_values", ", ".join(texnum(x) for x in scores.get("below_pass_values", [])))
    put("score_values", ", ".join(texnum(x) for x in sorted(scores.get("at_or_above_values", []) + scores.get("below_pass_values", []))))
    put("score_above_values", ", ".join(texnum(x) for x in scores.get("at_or_above_values", [])))
    ctx_scores = sorted(set(summary.get("context_scores_by_post", {}).values()))
    put("context_score_values", ", ".join(texnum(x) for x in ctx_scores))
    put("topics_count", sum(1 for v in summary.get("topics_docs", {}).values() if v > 0))
    put("resources_count", sum(1 for v in summary.get("resources_docs", {}).values() if v > 0))
    for k, v in (scores.get("distribution") or {}).items():
        put("dist_" + slug(k), v)

    for k, v in summary.get("outcomes_title", {}).items():
        put("outcome_" + slug(k), v)
    for k, v in summary.get("context_outcomes_title", {}).items():
        put("ctx_outcome_" + slug(k), v)
    for k, v in summary.get("duration_buckets", {}).items():
        put("duration_" + slug(k), v)
    for k, v in summary.get("context_duration_buckets", {}).items():
        put("ctx_duration_" + slug(k), v)
    for k, v in summary.get("topics_docs", {}).items():
        put("topics_" + slug(k), v)
    for k, v in summary.get("context_topics_docs", {}).items():
        put("ctx_topics_" + slug(k), v)
    for k, v in summary.get("resources_docs", {}).items():
        put("resources_" + slug(k), v)
    for k, v in summary.get("context_resources_docs", {}).items():
        put("ctx_resources_" + slug(k), v)
    for k, v in summary.get("logistics_docs", {}).items():
        put("logistics_" + slug(k), v)
    for k, v in summary.get("context_logistics_docs", {}).items():
        put("ctx_logistics_" + slug(k), v)
    for k, v in summary.get("logistics_extra", {}).items():
        put("extra_" + slug(k), v)
    for k, v in summary.get("invalidation", {}).items():
        if not isinstance(v, (list, dict)):
            put("inv_" + slug(k), v)
    for k, v in summary.get("versions", {}).items():
        put("version_" + slug(k), v)

    facts = summary.get("official_facts", {})
    for k in ["format", "tasks", "minutes", "pass_mark", "price_usd", "validity_years", "scheduling_months", "attempts", "simulator", "prerequisites", "kubernetes_version", "version_checked", "v138_release", "care", "kubestronaut"]:
        if k in facts:
            put("fact_" + k, facts[k])
    if "questions" in facts:
        put("fact_questions", facts["questions"])
    # domain weights table rows
    dom = facts.get("domains", {})
    V["domain_rows"] = "\n".join(f"{esc(k)} & {texnum(v)}\\% \\\\" for k, v in dom.items())

    # snippets
    V["topics_chart"] = chart_topics(summary)
    V["resources_chart"] = chart_resources(summary)
    V["scores_chart"] = chart_scores(summary)
    V["subreddit_rows"] = rows_subreddit(summary)
    V["timeline_rows"] = rows_timeline(summary)
    V["pairs_rows"] = rows_pairs(summary)
    V["top_posts_rows"] = rows_top_posts(summary)
    V["context_rows"] = rows_context(summary)
    V["outcome_only_rows"] = rows_outcome_only(summary)
    V["score_bins_rows"] = rows_score_bins(summary)

    # quotes
    Q = summary.get("quotes", {})
    for key, q in Q.items():
        V[f"q:{key}"] = esc(q.get("text", ""))
        pid = q.get("id")
        sub = q.get("subreddit") or (allposts.get(pid, {}).get("subreddit") if pid else "") or ""
        created = q.get("created", "")
        try:
            dt = datetime.date.fromisoformat(created)
            ds = f"{dt.day} {dt.strftime('%b %Y')}"
        except Exception:
            ds = created
        bits = [f"r/{sub}", ds] if sub else [ds]
        if pid in scores.get("score_by_post", {}):
            bits.append(f"{texnum(scores['score_by_post'][pid])}%")
        elif pid in scores.get("scale_by_post", {}):
            bits.append(f"{texnum(scores['scale_by_post'][pid])} reported")
        elif pid in summary.get("context_scores_by_post", {}):
            bits.append(f"{texnum(summary['context_scores_by_post'][pid])}% (context)")
        if pid in ctx_ids:
            bits.append("context")
        if pid in out_ids:
            bits.append("outcome only")
        V[f"qa:{key}"] = " \\textperiodcentered\\ ".join(bits)

    if a.print_keys:
        for k in sorted(V):
            if not k.startswith(("q:", "qa:")):
                print(f"{k} = {V[k]!r}"[:200])
        return

    tpl_dir = root / "report" / "src" / "content"
    count = 0
    for tpl in sorted(tpl_dir.glob("*.tex.tmpl")):
        text = tpl.read_text()
        def repl(m):
            key = m.group(1)
            if key not in V:
                sys.exit(f"missing placeholder <<{key}>> in {tpl.name}")
            return V[key]
        text = re.sub(r"<<([^<>]+)>>", repl, text)
        out = tpl.with_suffix("")  # remove .tmpl
        out.write_text(text)
        count += 1
    print(f"rendered {count} templates from summary.json")


if __name__ == "__main__":
    main()

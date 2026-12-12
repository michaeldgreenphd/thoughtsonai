"""Build the public site into _site/ from files already in this repository.

    python site/build.py              # writes _site/
    python site/build.py --out DIR

Reads Markdown and CSV files under docs/ only. It never reads interview data,
and the only interview text it can emit is the exact quotes listed in
docs/quotes.md (see scripts/privacy_check.py --dir). Charts are static SVG
written by this script. There is no JavaScript.

Design contract: docs/design/rulebook.md. Tokens live in site/assets/style.css.
"""

from __future__ import annotations

import argparse
import csv
import html
import re
import shutil
import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
MAP = DOCS / "sdoh_map"
TAB = MAP / "tables"
ASSETS = Path(__file__).resolve().parent / "assets"
REPO = "https://github.com/michaeldgreenphd/thoughtsonai"
BLOB = f"{REPO}/blob/main/"
DATASET = "https://institute.anthropic.com/your-thoughts-on-ai/"
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
SITE_NAME = "Barriers to care in “Your thoughts on AI”"
PROVISIONAL = "Provisional: self-labelled, awaiting blind human re-label"

PAGES = [("index.html", "Home"), ("findings.html", "Findings"), ("methods.html", "Methods"),
         ("quotes.html", "Quotes"), ("contribute.html", "Contribute")]

SHORT = {
    "employment": "Job loss", "financial_strain": "Poverty, cost of living", "cost_affordability": "Cost of care",
    "social_isolation": "Loneliness", "food_insecurity": "Hunger", "housing_instability": "Housing",
    "insurance_coverage": "Insurance", "caregiving": "Caregiving",
    "health_literacy_navigation": "Understanding and navigating", "low_literacy_education": "Low literacy or schooling",
    "incarceration": "Incarceration", "wait_availability": "Waits and shortages",
    "admin_bureaucracy": "Paperwork and referrals", "distance_transport": "Distance and transport",
    "utilities": "Utility bills", "interpersonal_safety": "Violence and safety at home",
    "quality_appropriateness": "Misdiagnosis and poor fit", "disability_access": "Disability access",
    "distrust_discrimination": "Distrust, discrimination", "provider_communication": "Not listened to, rushed",
    "stigma_shame": "Stigma and shame", "immigration_status": "Immigration status",
    "language_access": "Language barriers", "time_work_conflict": "Time off and clinic hours",
    "digital_access": "Digital access",
}
LANG = {"en": "English", "es": "Spanish", "pt": "Portuguese", "ja": "Japanese", "fr": "French", "de": "German",
        "ko": "Korean", "it": "Italian", "ru": "Russian", "zh": "Chinese", "id": "Indonesian", "ar": "Arabic",
        "tr": "Turkish"}
COUNTRY = {"US": "United States", "GB": "Britain", "CA": "Canada", "AU": "Australia", "IN": "India",
           "NG": "Nigeria", "MX": "Mexico", "AR": "Argentina", "CO": "Colombia", "ES": "Spain", "CL": "Chile",
           "PE": "Peru"}
KIND = {"access": "Barrier to care", "social_need": "Social need"}
KINDS = {"access": "Barriers to care", "social_need": "Social needs"}

esc = html.escape
_ids = iter(range(1, 10_000))


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(x: str) -> float | None:
    return float(x) if x not in ("", None) else None


def src(path: str) -> str:
    """Link to a file in the repository."""
    return f'<a href="{BLOB}{path}"><code>{esc(path)}</code></a>'


# The study's pipeline code is on a branch that is not yet public, and its run outputs (under out/) stay off
# GitHub. The Coder setup cites them by path, without a link, so they can be checked once the branch is published.
PIPELINE_BRANCH, PIPELINE_COMMIT = "barriers-pipeline-v1", "a774490"


def rec(path: str) -> str:
    """A file in the unpublished pipeline branch or its run outputs: named, not linked."""
    return f"<code>{esc(path)}</code>"


# Sonnet against Opus on the 2,498 interviews both coded on Dec 10 2026, copied from the "coders" section of the
# pipeline's out/pipeline/report_numbers.json (scripts/report.py). Change these only from a new report.
CODER_AGREEMENT = [
    ("barrier_experienced", "97.6%", "0.73 (0.67 to 0.79)", "0.97"),
    ("barrier_view", "96.5%", "0.80 (0.75 to 0.84)", "0.96"),
    ("primed", "78.4%", "0.49 (0.46 to 0.53)", "0.63"),
]


def nice_max(v: float) -> float:
    return next(s for s in (1, 2, 5, 10, 20, 40, 50, 100, 200) if s >= v)


# ---------------------------------------------------------------- tables


def table(caption: str, cols: list[tuple[str, str]], body: list[list[str]], width: str = "w-40") -> str:
    """cols: (header, 'text' or 'num'). The first column is the row header. Cells are HTML."""
    cls = {"num": ' class="num"', "text": ""}
    head = "".join(f'<th scope="col"{cls[k]}>{h}</th>' for h, k in cols)
    out = []
    for r in body:
        cells = [f'<th scope="row">{r[0]}</th>']
        cells += [f"<td{cls[cols[i][1]]}>{c}</td>" for i, c in enumerate(r[1:], 1)]
        out.append("<tr>" + "".join(cells) + "</tr>")
    return (
        f'<div class="table-wrap {width}"><div class="table-scroll" tabindex="0" role="region" '
        f'aria-label="{esc(re.sub("<[^>]+>", "", caption))}"><table><caption><span>{caption}</span></caption>'
        f"<thead><tr>{head}</tr></thead><tbody>{''.join(out)}</tbody></table></div>"
        '<p class="scroll-hint">This table is wider than the screen. Scroll inside it to see every column and '
        "row.</p></div>"
    )


def facts(items: list[tuple[str, str]]) -> str:
    return '<dl class="facts">' + "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in items) + "</dl>"


# ---------------------------------------------------------------- charts (static SVG)

ROW = 44  # px per chart row: a 16px label line, then the mark


def _svg(title: str, desc: str, height: int, inner: str) -> str:
    i = next(_ids)
    return (
        f'<svg class="chart" role="img" aria-labelledby="chart-title-{i} chart-desc-{i}" width="100%" '
        f'height="{height}" xmlns="http://www.w3.org/2000/svg"><title id="chart-title-{i}">{esc(title)}</title>'
        f'<desc id="chart-desc-{i}">{esc(desc)}</desc>{inner}</svg>'
    )


def _axis(n: int, vmax: float, fmt: str) -> tuple[str, int]:
    """Light reference lines at 0, half and full scale, with tick labels under the last row."""
    h = n * ROW
    g = "".join(f'<rect class="grid" x="{x}" y="0" width="1" height="{h}"/>' for x in ("50%", "99.9%"))
    ticks = (
        f'<text class="tick" x="0" y="{h + 18}">{fmt.format(0)}</text>'
        f'<text class="tick" x="50%" y="{h + 18}" text-anchor="middle">{fmt.format(vmax / 2)}</text>'
        f'<text class="tick" x="100%" y="{h + 18}" text-anchor="end">{fmt.format(vmax)}</text>'
    )
    return g + ticks, h + 26


def bars(title: str, data: list[tuple[str, float]], vmax: float, fmt: str = "{:.1f}", tick: str = "{:g}",
         ref: float | None = None, unit: str = "") -> str:
    """Horizontal bars from zero. data: (label, value). ref: a reference value drawn as a dark tick."""
    axis, height = _axis(len(data), vmax, tick)
    parts = [axis]
    for k, (label, v) in enumerate(data):
        y = k * ROW
        parts.append(f'<text x="0" y="{y + 16}">{esc(label)}</text>')
        parts.append(f'<text class="value" x="100%" y="{y + 16}" text-anchor="end">{fmt.format(v)}</text>')
        parts.append(f'<rect class="track" x="0" y="{y + 35}" width="100%" height="1"/>')
        parts.append(f'<rect class="bar" x="0" y="{y + 25}" width="{100 * v / vmax:.2f}%" height="10"/>')
        if ref is not None:
            parts.append(f'<rect class="ref" x="{100 * ref / vmax:.2f}%" y="{y + 22}" width="2" height="16"/>')
    desc = "; ".join(f"{label} {fmt.format(v)}" for label, v in data) + f". Scale 0 to {tick.format(vmax)}{unit}."
    return _svg(title, desc, height, "".join(parts))


def intervals(title: str, data: list[tuple[str, float, float, float]], vmax: float = 1.0) -> str:
    """A dot with an interval line. data: (label, value, low, high)."""
    axis, height = _axis(len(data), vmax, "{:g}")
    parts = [axis]
    for k, (label, v, lo, hi) in enumerate(data):
        y = k * ROW
        parts.append(f'<text x="0" y="{y + 16}">{esc(label)}</text>')
        parts.append(f'<text class="value" x="100%" y="{y + 16}" text-anchor="end">{v:.2f}</text>')
        parts.append(f'<rect class="track" x="0" y="{y + 31}" width="100%" height="1"/>')
        parts.append(f'<rect class="interval" x="{100 * lo / vmax:.2f}%" y="{y + 30}" '
                     f'width="{100 * (hi - lo) / vmax:.2f}%" height="3"/>')
        parts.append(f'<circle class="dot" cx="{100 * v / vmax:.2f}%" cy="{y + 31.5}" r="5"/>')
    desc = "; ".join(f"{label} {v:.2f} ({lo:.2f} to {hi:.2f})" for label, v, lo, hi in data)
    return _svg(title, desc + f". Scale 0 to {vmax:g}.", height, "".join(parts))


def panel(caption: str, chart: str, note: str) -> str:
    return (f'<figure class="panel"><figcaption>{caption}</figcaption>{chart}'
            f'<p class="axis-note">{note}</p></figure>')


# ---------------------------------------------------------------- page shell


def page(out: Path, file: str, title: str, body: str, build: str) -> None:
    nav = "".join(
        f'<li><a href="{f}"' + (' aria-current="page"' if f == file else "") + f">{name}</a></li>"
        for f, name in PAGES)
    doc_title = SITE_NAME if file == "index.html" else f"{title} · {SITE_NAME}"
    (out / file).write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(doc_title)}</title>
<meta name="description" content="Research in progress on what people say gets in the way of health care, and how they use AI around it, in Anthropic's public Your thoughts on AI interviews. Not peer reviewed.">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
<a class="site-name" href="index.html">{SITE_NAME}</a>
<nav class="site-nav" aria-label="Pages"><ul>{nav}</ul></nav>
</div></header>
<main id="main" class="wrap">
{body}
</main>
<footer class="site-footer"><div class="wrap">
<p>Work in progress. Not peer reviewed.</p>
<p>Interview data: Anthropic, <a href="{DATASET}">Your thoughts on AI</a>, released December 10, 2026 under <a href="{CC_BY}">CC BY 4.0</a>. This site holds no interview text except the quotes on the Quotes page.</p>
<p>Code and documentation: <a href="{BLOB}LICENSE">MIT License</a>. Typeface: Source Sans 3, <a href="fonts/OFL.txt">SIL Open Font License 1.1</a>. {build}</p>
</div></footer>
</body>
</html>
""", encoding="utf-8")


def md(path: Path, shift: int = 1) -> str:
    """Render a repository Markdown file, without its title, with headings moved down `shift` levels."""
    # Keep named bibliographic credits in the linked source, off the public page.
    source = path.read_text(encoding="utf-8")
    source = re.sub(r"<!-- repository-only -->.*?<!-- /repository-only -->", "", source, flags=re.S)
    lines, fence = [], False
    for line in source.splitlines():
        if line.startswith("```"):
            fence = not fence
        if not fence and line.startswith("#"):
            n = len(line) - len(line.lstrip("#"))
            if n == 1:
                continue
            line = "#" * min(n + shift, 6) + line[n:]
        lines.append(line)
    out = markdown.markdown("\n".join(lines), extensions=["tables", "fenced_code"])
    rel = path.relative_to(ROOT).as_posix()
    out = out.replace("<table>", f'<div class="table-wrap w-40"><div class="table-scroll" tabindex="0" '
                                 f'role="region" aria-label="Table from {rel}"><table>')
    return out.replace("</table>", '</table></div><p class="scroll-hint">This table is wider than the screen. '
                                   "Scroll inside it to see every column and row.</p></div>")


# ---------------------------------------------------------------- pages


def home() -> str:
    return f"""<h1>Barriers to care in the “Your thoughts on AI” interviews</h1>
<p>This study asks what people say gets in the way of health care, and how they use AI around it. It reads
Anthropic's public <a href="{DATASET}">Your thoughts on AI</a> dataset: 187,098 interviews whose participants
agreed to publication, out of 490,074 that Anthropic's interviewer ran with Claude users from September 29 to
October 7, 2026. Anthropic released the data on December 10, 2026 under <a href="{CC_BY}">CC BY 4.0</a>. The
study is work in progress and has not been peer reviewed.</p>
<h2>On this site</h2>
<ul>
<li><a href="findings.html">Findings</a>: what a keyword search of all 187,098 interviews has found so far, with
every table's measure, denominator and script.</li>
<li><a href="methods.html">Methods</a>: the keyword search, codebook v1.1, the analysis plan, the coding samples
and the planned bench.</li>
<li><a href="quotes.html">Quotes</a>: a short list of interview quotes reviewed by the study owner.</li>
<li><a href="contribute.html">Contribute</a>: the data rules, the open questions and how to send changes.</li>
</ul>"""


def findings() -> str:
    over = rows(TAB / "barrier_overall.csv")
    seg = rows(TAB / "segmentation_coverage.csv")
    n_all = sum(int(float(r["n"])) for r in seg)
    by_lang = rows(TAB / "by_language.csv")
    n_en = next(int(float(r["n"])) for r in by_lang if r["language"] == "en")
    prec = {r["barrier"]: r for r in rows(TAB / "precision.csv") if r["lang"] == "en"}
    label = {r["barrier"]: r["label"] for r in over}
    scan = f'{src("scripts/explore/lexscan.py")} (keyword scan), {src("scripts/explore/report.py")} (table)'
    cohort = ("All public interviews, run from September 29 to October 7, 2026, in every language; participant "
              "turns only. A barrier to care counts only "
              "when a health-care term sits within about 100 characters of the keyword (30 in Japanese and "
              "Chinese, 60 in Korean). Social needs need no health-care term.")
    s: list[str] = []

    # ---- intro
    ins, cost = prec["insurance_coverage"], prec["cost_affordability"]
    wl = {(r["language"], r["country"]): r for r in rows(TAB / "by_country_within_language.csv")}
    us, gb, ca = wl[("en", "US")], wl[("en", "GB")], wl[("en", "CA")]
    s.append(f"""<h1>Findings so far</h1>
<p class="scope">Keyword map of {n_all:,} public interviews. Counts are keyword candidates, not prevalence.</p>
<p class="provisional">{PROVISIONAL}. This applies to every precision figure on this page and to every number
built on one.</p>
<p>Three kinds of number appear below, and each table says which it holds.</p>
<ul>
<li><strong>Keyword count.</strong> Interviews or turns where a listed term appears. No model and no person
judged the text.</li>
<li><strong>Model output.</strong> Labels that one AI model (Claude) gave to a sample of keyword hits. No person
has graded them yet, so the <strong>human grade</strong> is “Not assessed” throughout.</li>
<li><strong>Statistical estimate.</strong> An interval or test computed from the counts or from the model's
labels. An interval built on model labels reflects sample size only, not labelling error.</li>
</ul>
<h2 id="summary">Summary</h2>
<ul>
<li>People more often name a barrier as something they want AI to fix than describe it as something that
happened to them (model output, provisional; source {src("docs/sdoh_map/MORNING.md")}).</li>
<li>Among barriers to care, the keywords most often find cost and insurance, then trouble understanding
results and finding the way through the system, then waits and staff shortages, then paperwork (keyword
counts, Table 1).</li>
<li>Of {ins["n_reviewed"]} insurance candidates the model labelled, {ins["n_personal"]} were the speaker's own
or a relative's experience. Of {cost["n_reviewed"]} cost-of-care candidates, {int(cost["n_lenient"]) - int(cost["n_strict"])}
only implied a cost problem through a wish, {cost["n_strict"]} stated it as a present fact, and
{cost["n_personal"]} were personal accounts (model output, provisional, Table 2).</li>
<li>Within English-language interviews, cost and insurance stand out in the United States
({float(us["cost_affordability"]):.0f} and {float(us["insurance_coverage"]):.0f} candidates per 1,000
interviews), and waits stand out in Britain and Canada ({float(gb["wait_availability"]):.0f} and
{float(ca["wait_availability"]):.0f} per 1,000, against {float(us["wait_availability"]):.0f} in the United
States) (keyword counts, Table 5).</li>
<li>Codebook v1.1 has a full code for the barriers to care the keywords find most often. Its in-scope gaps
are paperwork, disability access, distrust after a past experience, immigration status and digital access
(Table 8).</li>
</ul>
<h2 id="contents">Tables and charts</h2>
<ol>
<li><a href="#t1">How often each category is found</a></li>
<li><a href="#t2">How many keyword hits state the barrier (provisional)</a></li>
<li><a href="#t3">Estimated stated mentions in English interviews (provisional)</a></li>
<li><a href="#t4">By interview language</a></li>
<li><a href="#t5">By country, within one language</a></li>
<li><a href="#t6">Where in the interview barriers appear</a></li>
<li><a href="#t7">Barriers that appear together</a></li>
<li><a href="#t8">Codebook v1.1 coverage and gaps</a></li>
<li><a href="#t9">The coding samples against the full set</a></li>
<li><a href="#limits">What these numbers cannot tell</a></li>
</ol>""")

    # ---- 1 candidates per 1,000
    order = sorted(over, key=lambda r: -float(r["candidate_per_1000"]))
    vmax = nice_max(max(float(r["candidate_per_1000"]) for r in over))
    charts = "".join(
        panel(f"{KINDS[k]} ({sum(r['kind'] == k for r in over)} categories)",
              bars(f"Candidates per 1,000 interviews, {KINDS[k].lower()}",
                   [(SHORT[r["barrier"]], float(r["candidate_per_1000"])) for r in order if r["kind"] == k],
                   vmax, unit=" per 1,000 interviews"),
              f"Bar length: interviews with a candidate per 1,000 interviews, 0 to {vmax:g}. Same scale in both "
              "panels.")
        for k in ("access", "social_need"))
    body = [[esc(r["label"]), KIND[r["kind"]], f"{int(r['candidate_interviews']):,}",
             f"{float(r['candidate_per_1000']):.1f}", esc(r["codebook_status"])] for r in order]
    s.append(f"""<h2 id="t1">1. How often each category is found</h2>
<p>Question: which barriers to care and social needs do the keywords find most often?</p>
<div class="panels">{charts}</div>
{facts([("Measure", "Interviews with at least one keyword candidate for the category."),
        ("Unit", "Interviews (count), and interviews per 1,000."),
        ("Denominator", f"n = {n_all:,} public interviews."),
        ("Cohort and filter", cohort),
        ("Kind of number", "Keyword count. Not a model output and not a human grade. A candidate is not a person "
                           "with a barrier."),
        ("Made by", scan),
        ("Data", src("docs/sdoh_map/tables/barrier_overall.csv"))])}
{table(f"Table 1. Keyword candidates by category, all languages (n = {n_all:,} interviews)",
       [("Category", "text"), ("Kind", "text"), ("Interviews with a candidate (count)", "num"),
        ("Per 1,000 interviews", "num"), ("Codebook v1.1 status", "text")], body, "w-56")}""")

    # ---- 2 precision
    ps = sorted(prec.values(), key=lambda r: -float(r["precision"]))
    n_lab = sum(int(r["n_reviewed"]) for r in ps)
    chart = panel("Strict share with its 95% interval, English",
                  intervals("Share of model-labelled keyword candidates that state the barrier",
                            [(SHORT[r["barrier"]], float(r["precision"]), float(r["ci_low"]), float(r["ci_high"]))
                             for r in ps]),
                  "Dot: share of labelled candidates that state the barrier (0 to 1). Line: 95% Wilson interval. "
                  "Model output, provisional.")
    body = [[esc(label[r["barrier"]]), r["n_reviewed"], r["n_strict"], f"{float(r['precision']):.2f}",
             f"{float(r['ci_low']):.2f} to {float(r['ci_high']):.2f}", f"{float(r['precision_lenient']):.2f}",
             (f"{float(r['personal_share_of_strict']):.0%}" if r["personal_share_of_strict"] and int(r["n_strict"])
              else "Not applicable"), "Not assessed"] for r in ps]
    s.append(f"""<h2 id="t2">2. How many keyword hits state the barrier</h2>
<p class="provisional">{PROVISIONAL}.</p>
<p>Question: when a keyword matches, how often does the passage state the barrier, and how often is it only a
wish or something else?</p>
<div class="panels">{chart}</div>
{facts([("Measure", "Strict share: labelled candidates whose passage states the barrier as experienced or as a "
                    "present fact. Lenient share adds passages that only imply it through a wish, proposal or "
                    "hypothetical. Personal share: strict passages about the speaker or someone close."),
        ("Unit", "Proportion, 0 to 1. Personal share in percent."),
        ("Denominator", f"n = {n_lab} labelled candidates in all, about 20 per category; each row gives its n."),
        ("Cohort and filter", "English-language interviews. One seeded random candidate per interview. Interviews "
                              "with a suicide or self-harm content warning were left out of the sample."),
        ("Kind of number", "Model output: one AI model (Claude) labelled every passage, not blind, with no second "
                           "labeller. Human grade: Not assessed. The interval is a statistical estimate (95% "
                           "Wilson interval) computed on the model's labels; it reflects sample size, not "
                           "labelling error."),
        ("Next step", f"A person re-labels the same passages blind, from "
                      f"{src('docs/sdoh_map/relabel/precision_relabel_blind.csv')}. The report then switches to "
                      "the human labels and reports agreement with the model."),
        ("Made by", f"{src('scripts/explore/build_precision.py')}, {src('scripts/explore/report.py')}"),
        ("Data", src("docs/sdoh_map/tables/precision.csv"))])}
{table(f"Table 2. Model-labelled keyword candidates, English (n = {n_lab} passages). {PROVISIONAL}.",
       [("Category", "text"), ("Labelled (n)", "num"), ("Strict (count)", "num"),
        ("Strict share, model output", "num"), ("95% interval, statistical estimate", "num"),
        ("Lenient share, model output", "num"), ("Personal share of strict, model output", "num"),
        ("Human grade", "text")], body, "w-64")}""")

    # ---- 3 estimated stated
    est = sorted((r for r in over if r["est_stated_en"]), key=lambda r: -float(r["est_stated_en"]))
    per = lambda r, c: 1000 * float(r[c]) / n_en  # noqa: E731
    vmax3 = nice_max(max(per(r, "est_stated_en_high") for r in est))
    chart = panel("Estimated stated mentions per 1,000 English interviews",
                  intervals("Estimated stated mentions per 1,000 English interviews",
                            [(SHORT[r["barrier"]], per(r, "est_stated_en"), per(r, "est_stated_en_low"),
                              per(r, "est_stated_en_high")) for r in est], vmax3),
                  f"Dot: estimate per 1,000 English interviews (0 to {vmax3:g}). Line: 95% interval carried over "
                  "from Table 2. Statistical estimate built on model output, provisional.")
    body = [[esc(r["label"]), f"{int(r['candidate_interviews_en']):,}", f"{float(r['precision_en']):.2f}",
             f"{per(r, 'est_stated_en'):.1f}",
             f"{per(r, 'est_stated_en_low'):.1f} to {per(r, 'est_stated_en_high'):.1f}"] for r in est]
    s.append(f"""<h2 id="t3">3. Estimated stated mentions in English interviews</h2>
<p class="provisional">{PROVISIONAL}.</p>
<p>Question: after discounting keyword hits that do not state the barrier, roughly how often is each one
stated?</p>
<div class="panels">{chart}</div>
{facts([("Measure", "English interviews with a keyword candidate, multiplied by the strict share from Table 2."),
        ("Unit", "Estimated interviews per 1,000 English-language interviews."),
        ("Denominator", f"n = {n_en:,} English-language interviews."),
        ("Cohort and filter", "English-language interviews only, because the strict share was measured in "
                              "English. " + cohort),
        ("Kind of number", "Statistical estimate built on model output. The interval carries over the 95% Wilson "
                           "interval of the strict share. It does not include keyword misses (recall is "
                           "unmeasured) or labelling error. Human grade: Not assessed."),
        ("Made by", src("scripts/explore/report.py")),
        ("Data", src("docs/sdoh_map/tables/barrier_overall.csv"))])}
{table(f"Table 3. Estimated stated mentions per 1,000 English interviews (n = {n_en:,}). {PROVISIONAL}.",
       [("Category", "text"), ("English interviews with a candidate (count)", "num"),
        ("Strict share, model output", "num"), ("Estimate per 1,000", "num"),
        ("95% interval per 1,000", "num")], body, "w-56")}""")

    # ---- 4 by language
    care = [("cost_affordability", "Cost of care"), ("insurance_coverage", "Insurance"),
            ("wait_availability", "Waits and shortages")]
    vmax4 = nice_max(max(float(r[c]) for r in by_lang for c, _ in care))
    charts = "".join(
        panel(name, bars(f"{name}: candidates per 1,000 interviews by interview language",
                         [(LANG[r["language"]], float(r[c])) for r in by_lang], vmax4,
                         unit=" per 1,000 interviews"),
              f"Per 1,000 interviews in each language, 0 to {vmax4:g}. Same scale in all three panels.")
        for c, name in care)
    cols4 = ["cost_affordability", "insurance_coverage", "wait_availability", "health_literacy_navigation",
             "employment", "social_isolation", "financial_strain", "caregiving"]
    body = [[LANG[r["language"]], f"{int(float(r['n'])):,}"] + [f"{float(r[c]):.1f}" for c in cols4]
            for r in by_lang]
    s.append(f"""<h2 id="t4">4. By interview language</h2>
<p>Question: do the same barriers come up across interview languages?</p>
<p>Differences between languages mix real differences with how complete each language's term list is. The
term lists outside English have not been reviewed by native speakers. Comparisons within one language
(Table 5) are cleaner.</p>
<div class="panels">{charts}</div>
{facts([("Measure", "Interviews with at least one keyword candidate for the category."),
        ("Unit", "Interviews per 1,000 interviews in that language."),
        ("Denominator", "Interviews in each language; each row gives its n. The 13 languages with a term list "
                        f"cover {sum(int(float(r['n'])) for r in by_lang):,} of {n_all:,} interviews."),
        ("Cohort and filter", cohort + " English terms are also run on interviews in every other language."),
        ("Kind of number", "Keyword count. Not a model output and not a human grade."),
        ("Made by", scan),
        ("Data", src("docs/sdoh_map/tables/by_language.csv"))])}
{table("Table 4. Keyword candidates per 1,000 interviews, by interview language",
       [("Interview language", "text"), ("Interviews (n)", "num")] + [(SHORT[c], "num") for c in cols4], body,
       "w-64")}""")

    # ---- 5 within language by country
    pairs = [("en", c) for c in ("US", "GB", "CA", "AU", "IN", "NG")] + \
            [("es", c) for c in ("MX", "AR", "CO", "ES", "CL", "PE")]
    pairs = [p for p in pairs if p in wl]
    eng = [p for p in pairs if p[0] == "en"]
    vmax5 = nice_max(max(float(wl[p][c]) for p in eng for c, _ in care))
    charts = "".join(
        panel(f"{name}, English-language interviews",
              bars(f"{name}: candidates per 1,000 English-language interviews by country",
                   [(COUNTRY[p[1]], float(wl[p][c])) for p in eng], vmax5, unit=" per 1,000 interviews"),
              f"Per 1,000 English-language interviews in each country, 0 to {vmax5:g}. Same scale in all three "
              "panels.")
        for c, name in care)
    cols5 = ["cost_affordability", "insurance_coverage", "wait_availability", "health_literacy_navigation",
             "housing_instability", "food_insecurity"]
    body = [[f"{LANG[p[0]]}, {COUNTRY[p[1]]}", f"{int(float(wl[p]['n'])):,}"] +
            [f"{float(wl[p][c]):.1f}" for c in cols5] for p in pairs]
    s.append(f"""<h2 id="t5">5. By country, within one language</h2>
<p>Question: with the interview language held fixed, so that the term list is the same, do countries
differ?</p>
<div class="panels">{charts}</div>
{facts([("Measure", "Interviews with at least one keyword candidate for the category."),
        ("Unit", "Interviews per 1,000 interviews in that language and country."),
        ("Denominator", "Interviews in each language and country pair; each row gives its n."),
        ("Cohort and filter", "English-language interviews from six countries and Spanish-language interviews "
                              "from six countries, the pairs with the most interviews. " + cohort),
        ("Kind of number", "Keyword count. Not a model output and not a human grade."),
        ("Made by", scan),
        ("Data", src("docs/sdoh_map/tables/by_country_within_language.csv"))])}
{table("Table 5. Keyword candidates per 1,000 interviews, by country within one interview language",
       [("Interview language, country", "text"), ("Interviews (n)", "num")] + [(SHORT[c], "num") for c in cols5],
       body, "w-56")}""")

    # ---- 6 where in the interview
    def turns(r):
        return sum(int(r[c]) for c in ("turns_pre_q6", "turns_q6", "turns_q7", "turns_q8_q9"))

    both = sum(float(r["q7"]) * float(r["n"]) for r in seg) / n_all  # question 7 is only sought after question 6
    loc = sorted((r for r in over if turns(r)), key=lambda r: -float(r["share_turns_outside_q6"]))
    charts = ""
    for k in ("access", "social_need"):
        sub = [r for r in loc if r["kind"] == k]
        base = 100 * float(sub[0]["baseline_turns_outside_q6"])
        charts += panel(
            KINDS[k],
            bars(f"Share of candidate turns outside question 6, {KINDS[k].lower()}",
                 [(SHORT[r["barrier"]], 100 * float(r["share_turns_outside_q6"])) for r in sub], 100,
                 fmt="{:.0f}%", tick="{:g}%", ref=base),
            f"Bar: percent of candidate turns outside question 6. Dark tick: baseline of {base:.0f}%, the share "
            "of comparable participant turns that fall outside question 6 anyway.")
    body = [[esc(r["label"]), KIND[r["kind"]], f"{turns(r):,}", f"{100 * float(r['share_turns_outside_q6']):.0f}",
             f"{100 * float(r['baseline_turns_outside_q6']):.0f}"] for r in loc]
    s.append(f"""<h2 id="t6">6. Where in the interview barriers appear</h2>
<p>Question: do barriers come up when the interviewer asks what AI should change (question 6, whose prompt
names health care), or elsewhere in the interview?</p>
<div class="panels">{charts}</div>
{facts([("Measure", "Candidate turns that fall outside the answer to question 6. Each turn counts once, however "
                    "many terms it holds."),
        ("Unit", "Percent of candidate turns."),
        ("Denominator", "Candidate turns in interviews where the question 6 and question 7 prompts were both "
                        "located; each row gives its n."),
        ("Cohort and filter", f"Interviews with both prompts located ({both:.1%} of all interviews). Baseline: among "
                              "the same interviews, the share of health-anchored participant turns outside "
                              "question 6 (for barriers to care) or of all participant turns (for social needs)."),
        ("Kind of number", "Keyword count. Not a model output and not a human grade."),
        ("Made by", scan),
        ("Data", src("docs/sdoh_map/tables/barrier_overall.csv"))])}
{table("Table 6. Candidate turns outside question 6, against the baseline for that kind of text",
       [("Category", "text"), ("Kind", "text"), ("Candidate turns (n)", "num"), ("Outside question 6 (%)", "num"),
        ("Baseline (%)", "num")], body, "w-56")}""")

    # ---- 7 co-occurrence
    co = sorted((r for r in rows(TAB / "cooccurrence.csv") if int(r["n_both"]) >= 100),
                key=lambda r: -float(r["lift"]))
    body = [[f"{SHORT[r['a']]} with {SHORT[r['b']].lower()}", f"{int(r['n_a']):,}", f"{int(r['n_b']):,}",
             f"{int(r['n_both']):,}", f"{float(r['lift']):.1f}"] for r in co]
    s.append(f"""<h2 id="t7">7. Barriers that appear together</h2>
<p>Question: which pairs of categories turn up in the same interview more often than chance would give?</p>
{facts([("Measure", "Lift: interviews with both categories, divided by the number expected if the two were "
                    "independent. A lift of 1 is chance."),
        ("Unit", "Ratio. Counts are interviews."),
        ("Denominator", f"n = {n_all:,} public interviews."),
        ("Cohort and filter", "Pairs with at least 100 interviews holding both categories. " + cohort),
        ("Kind of number", "Keyword count and a ratio of counts. Not a model output and not a human grade."),
        ("Made by", scan),
        ("Data", src("docs/sdoh_map/tables/cooccurrence.csv"))])}
{table(f"Table 7. Category pairs found in the same interview (n = {n_all:,} interviews)",
       [("Pair", "text"), ("Interviews with the first (count)", "num"),
        ("Interviews with the second (count)", "num"), ("Interviews with both (count)", "num"),
        ("Lift (ratio)", "num")], body, "w-56")}""")

    # ---- 8 codebook coverage
    gaps = md_table(MAP / "codebook_gaps.md", "| Category | Codebook codes (reviewed) | Scope |")
    body = [[esc(g[0]), md_inline(g[1]) if g[1] != "-" else "No code", esc(g[2]), g[4]] for g in gaps]
    s.append(f"""<h2 id="t8">8. Codebook v1.1 coverage and gaps</h2>
<p>Question: which keyword categories does codebook v1.1 already code, and which barriers to care does it
leave without a full code?</p>
<p>Social needs are outside the codebook's scope by design: v1.1 codes barriers to care. The map from
categories to codes is a reading of the codebook, not a test.</p>
{facts([("Measure", "Whether a codebook v1.1 code covers the category in full or in part, and the keyword "
                    "candidates for it in the coder sample."),
        ("Unit", "Interviews (count)."),
        ("Denominator", "n = 2,500 interviews in the coder sample."),
        ("Cohort and filter", "The coder sample listed in " + src("data/sample_ids_coder.txt") + ". " + cohort),
        ("Kind of number", "Keyword count, beside a hand-made map from categories to codes. Not a model label "
                           "and not a human grade of any interview."),
        ("Made by", f"{src('scripts/explore/crosswalk.py')}, with the map in "
                    f"{src('scripts/explore/codebook_map.yaml')}"),
        ("Data", src("docs/sdoh_map/codebook_gaps.md"))])}
{table("Table 8. Keyword categories against codebook v1.1 (coder sample, n = 2,500 interviews)",
       [("Category", "text"), ("Codebook v1.1 codes", "text"), ("Scope", "text"),
        ("Coder-sample interviews with a candidate (count)", "num")], body, "w-56")}""")

    # ---- 9 sample comparisons
    comps = [("sample_comparison_coder.csv", "Coder sample (2,500) against all public interviews",
              "Health fields, by design; longer interviews; more English and fewer Japanese interviews; more "
              "from the United States and Britain, fewer from Japan; more content warnings; four keyword "
              "categories."),
             ("sample_comparison_coder_vs_health_proxy.csv", "Coder sample (2,500) against a health proxy",
              "Only health relevance. 11.4% of the sample has no health signal in the keyword index."),
             ("sample_comparison_blind200.csv", "Triple-coded sample (200) against all public interviews",
              "Health fields, any keyword candidate, and cost of care."),
             ("sample_comparison_blind200_vs_coder.csv", "Triple-coded sample (200) against the coder sample",
              "Nothing. Consistent with a random draw from the 2,500.")]
    body = []
    for f, name, what in comps:
        rr = rows(MAP / f)
        body.append([name, str(sum(r["flag"] == "differs" for r in rr)), str(len(rr)), what])
    s.append(f"""<h2 id="t9">9. The coding samples against the full set</h2>
<p>Question: do the two samples being coded look like the interviews they were drawn from?</p>
{facts([("Measure", "Fields on which a sample differs from its reference: language, country, length, health "
                    "relevance, content warnings and keyword categories."),
        ("Unit", "Fields (count)."),
        ("Denominator", "78 fields tested in each comparison."),
        ("Cohort and filter", "Coder sample: 2,500 interviews. Triple-coded sample: 200 of those. Health proxy: "
                              "every interview with a health-care keyword or one of Anthropic's health tags "
                              "(96,675); it only approximates the study's own health filter, which is not yet "
                              "documented."),
        ("Kind of number", "Statistical test on keyword counts and dataset fields: exact binomial tests "
                           "(hypergeometric for the 200 within the 2,500), Holm-adjusted; “differs” means "
                           "adjusted p below 0.05. Not a model output and not a human grade."),
        ("Made by", src("scripts/explore/compare_sample.py")),
        ("Data", f"{src('docs/sdoh_map/sample_comparison_coder.csv')} and the three files beside it")])}
{table("Table 9. Fields on which each sample differs from its reference (78 fields tested)",
       [("Comparison", "text"), ("Fields that differ (count)", "num"), ("Fields tested (count)", "num"),
        ("What differs", "text")], body, "w-56")}""")

    # ---- limits
    s.append(f"""<h2 id="limits">What these numbers cannot tell</h2>
<ul>
<li><strong>Prevalence.</strong> A candidate is not a person with a barrier. The strict share in Table 2
ranges from {min(float(r["precision"]) for r in ps):.2f} to {max(float(r["precision"]) for r in ps):.2f}
(model output, provisional). Recall is unmeasured: there is no reference set, and wording without a listed
term is missed.</li>
<li><strong>Experience or wish.</strong> Only reading separates someone who went without care from someone
who hopes AI will lower prices. The model's labels show the mix but cover about 20 passages per category.</li>
<li><strong>Negation, irony and who is affected</strong>, beyond what those labels show.</li>
<li><strong>Comparison across languages.</strong> Rates partly reflect how complete each language's term list
is. Interviews in the roughly 70 other languages are searched with English terms only.</li>
<li><strong>Who answered.</strong> {n_all:,} of 490,074 interviewees agreed to publication, and all are Claude
users. The interviewer's opening turn asks people not to share health details, which likely suppresses
personal health accounts. The question 6 prompt names health care as an example, which likely raises health
talk there.</li>
<li><strong>Content warnings</strong> in the dataset may be missing or wrong; the dataset's own notes say
so.</li>
</ul>
<p>The full working notes, including what has not been checked, are in {src("docs/sdoh_map/MORNING.md")}.</p>""")
    return "\n".join(s)


def md_inline(text: str) -> str:
    """Backticked code spans to <code>; everything else escaped."""
    return re.sub(r"`([^`]+)`", lambda m: f"<code>{esc(m.group(1))}</code>", esc(text).replace("&#x27;", "'"))


def md_table(path: Path, header_starts: str) -> list[list[str]]:
    """Rows of the Markdown table whose header line starts with `header_starts`."""
    lines = path.read_text(encoding="utf-8").splitlines()
    i = next(k for k, line in enumerate(lines) if line.startswith(header_starts))
    out = []
    for line in lines[i + 2:]:
        if not line.startswith("|"):
            break
        out.append([c.strip() for c in line.strip().strip("|").split("|")])
    return out


def methods() -> str:
    seg = {r["language"]: r for r in rows(TAB / "segmentation_coverage.csv")}
    n_all = sum(int(float(r["n"])) for r in seg.values())
    q6 = sum(float(r["q6"]) * float(r["n"]) for r in seg.values()) / n_all
    return f"""<h1>Methods</h1>
<p class="scope">How the numbers on this site were made, and what is not yet documented.</p>
<ol>
<li><a href="#provenance">Who and what made this</a></li>
<li><a href="#data">Data</a></li>
<li><a href="#keywords">Keyword map</a></li>
<li><a href="#codebook">Codebook v1.1</a></li>
<li><a href="#plan">Analysis plan</a></li>
<li><a href="#coders">Coder setup</a></li>
<li><a href="#bench">Bench after MedRedFlag</a></li>
</ol>

<h2 id="provenance">Who and what made this</h2>
<p>The study owner directs the work and reviews each change before it is merged. The keyword map and this
site were drafted by Claude, an AI model, in Claude Code sessions. So were the readable copy of the codebook,
the analysis plan and the MedRedFlag note below. Codex updated the sampling and coding details from the
project’s public records. Claude then filled in the <a href="#coders">coder setup</a> from the pipeline's code
and run records, which are not public yet. Where a document says “I” or “my reading”, that is the model
speaking.</p>
<p>The labels behind every precision figure are model output from one of those sessions. No person has graded
them yet.</p>

<h2 id="data">Data</h2>
<p>Anthropic's public <a href="{DATASET}">Your thoughts on AI</a> dataset holds {n_all:,} interviews whose
participants agreed to publication, out of 490,074 that Anthropic's interviewer ran with Claude users. It was
released on December 10, 2026 under <a href="{CC_BY}">CC BY 4.0</a>. Each interview has an ID, a country, a
language, the turns, Anthropic's question tags and content warnings.</p>
<p>The data is not in the repository or on this site. Contributors download it to a folder that git ignores.
Interviews with a suicide or self-harm content warning stay in every count and are never quoted or
described.</p>

<h2 id="keywords">Keyword map</h2>
<p>The keyword map is a transparent search over every public interview. It uses no model and no paid service.
Its outputs are keyword candidates, not prevalence.</p>
<ul>
<li><strong>Term lists.</strong> 25 categories with terms in 13 languages, in
{src("scripts/explore/lexicon.yaml")}. English terms also run on every other interview. The term lists outside
English have not been reviewed by native speakers.</li>
<li><strong>Participant turns only.</strong> The question 6 prompt itself names health care, so interviewer
text is never searched.</li>
<li><strong>Care context.</strong> A barrier to care counts only when a health-care term sits within about 100
characters of the keyword (30 in Japanese and Chinese, 60 in Korean). Social needs need no health-care
term.</li>
<li><strong>Question positions.</strong> The script finds where question 6 starts from the interviewer's
wording; it is located in {q6:.1%} of interviews. Coverage by language is in
{src("docs/sdoh_map/tables/segmentation_coverage.csv")}.</li>
<li><strong>Noisy terms.</strong> Terms that matched other meanings were removed after review, and
{src("docs/sdoh_map/tables/term_noise.csv")} flags the terms that still fall mostly outside care talk.</li>
<li><strong>Precision check.</strong> One AI model labelled about 20 candidates per category in English.
{PROVISIONAL}. The blind re-label file and its instructions are in
{src("docs/sdoh_map/relabel/README.md")}.</li>
</ul>
<p>Run order and setup: {src("scripts/explore/README.md")}. Working notes: {src("docs/sdoh_map/MORNING.md")}.</p>

<h2 id="codebook">Codebook v1.1</h2>
<p class="secondary">Rendered from {src("docs/codebook_v1.md")}. The source of truth is
{src("config/codebook.yaml")}; a test checks that the two list the same codes.</p>
{md(DOCS / "codebook_v1.md")}

<h2 id="plan">Analysis plan</h2>
<p class="secondary">Rendered from {src("docs/analysis_plan_v1.md")}. It records what the repository and the
pipeline's run records state, and marks each gap “to fill”.</p>
{md(DOCS / "analysis_plan_v1.md")}

<h2 id="coders">Coder setup</h2>
<p><strong>The sources for this section are not public yet.</strong> It comes from the study's pipeline code
and run records, and nobody outside the project can check it against them until they are published.</p>
<p>The code and prompts are on the pipeline branch <code>{PIPELINE_BRANCH}</code> (commit
<code>{PIPELINE_COMMIT}</code>), which is not public. The run outputs under <code>out/</code> stay off GitHub
because they hold codes for individual interviews. Each statement below names its source by path, without a
link: those paths are on that branch or in its run outputs, not in this repository. The call log,
{rec("out/call_log.jsonl")}, records every paid call with its step, model, tokens and cost, and no interview
text. Only the two ID lists, from <a href="{REPO}/pull/1">pull request #1</a>, are public now. The
<a href="#keywords">keyword precision check</a> is a separate exercise.</p>

<h3>Which interviews count as health interviews</h3>
<ol>
<li><strong>Candidates, without a model.</strong> An interview became a candidate if it carried one of 11
listed health tags among Anthropic's question tags, a content warning for a mental health crisis or for drugs
or addiction, or, in English interviews only, an English health keyword in a participant turn. That gave
109,758 candidates. Source: {rec("docs/data_pipeline.md")}, step 1.</li>
<li><strong>The HEALTH filter.</strong> Claude Haiku 5.5, at low effort, read each candidate whole and
labelled it HEALTH or NOT_HEALTH from the participant's words only. Where the words left real doubt, the
prompt said HEALTH. On December 10, 2026 it labelled 109,757 candidates: 91,835 HEALTH and 17,922
NOT_HEALTH. One had no readable answer after two tries. Interviews that were never candidates count as
NOT_HEALTH. Sources: {rec("scripts/prefilter.py")}, {rec("prompts/prefilter_prompt_v2.md")}, the
<code>prefilter</code> section of {rec("out/pipeline/report_numbers.json")} and the
<code>prefilter_full</code> rows of the call log.</li>
<li><strong>Flagged interviews.</strong> Interviews with the suicide or self-harm content warning went to the
filter like any other: 1,448 of the 1,458 are HEALTH. Sources: the <code>prefilter</code> block of
{rec("config/study.yaml")} and the <code>prefilter</code> section of
{rec("out/pipeline/report_numbers.json")}. The public release marks 1,654 interviews with this warning
(<code>never_quote</code> in {src("docs/sdoh_map/interview_index.csv.gz")}). Why the pipeline's records count
1,458 has not been checked.</li>
<li><strong>No check by people yet.</strong> No person has checked the HEALTH labels. The planned audit,
which would code 2,000 NOT_HEALTH interviews to estimate what the filter missed, has not been run, and the
call log has no such step. Source: {rec("docs/data_pipeline.md")}, “Not built yet”.</li>
</ol>

<h3>Order and samples</h3>
<p>Every HEALTH interview, in all languages together, sits in one fixed order, sorted by the SHA-256 hash of
the seed <code>20261210</code> and the interview ID. Nothing is stratified, and no HEALTH interview is left
out of the order. Positions 0 to 99 are the dev sample and positions 100 to 1,099 the agreement sample; the
rest follow. Any first N positions form a simple random sample of HEALTH interviews. Sources:
{rec("src/barriers/sample.py")}, <code>study_order</code> in {rec("src/barriers/pipeline.py")} and the
<code>samples</code> block of {rec("config/study.yaml")}.</p>
<ul>
<li><strong>Coding sample.</strong> The <a href="{BLOB}data/sample_ids_coder.txt">first 2,500
interviews</a>, positions 0 to 2,499, including the dev sample.</li>
<li><strong>Blind comparison sample.</strong> The <a href="{BLOB}data/sample_ids_blind200.txt">first 200
interviews</a>, positions 0 to 199: the 100 dev positions and the first 100 of the agreement sample. The 200
IDs match the start of the larger list in order.</li>
</ul>

<h3>The coders, and what each could see</h3>
<ul>
<li><strong>Two Claude coders.</strong> On December 10, 2026, Claude Sonnet 5.5 and Claude Opus 5.5 each
coded positions 0 to 2,499 at low effort. Each request held only coder prompt v1, codebook v1 and one whole
interview, with a JSON schema for the answer. Neither model saw the other's codes. Sources:
{rec("scripts/code_interviews.py")}, {rec("src/barriers/code_llm.py")}, {rec("prompts/coder_prompt_v1.md")},
the <code>coders</code> block of {rec("config/study.yaml")} and the <code>coder_pilot</code> rows of the call
log.</li>
<li><strong>Separate, but from one company.</strong> Both coders are Claude models. They can share a mistake
more easily than models from two companies, so their agreement says less than it would otherwise. Source:
the <code>coders</code> block of {rec("config/study.yaml")}.</li>
<li><strong>Usable codings.</strong> Sonnet returned a coding that passed the pipeline's checks on the answer
for 2,499 interviews, and Opus for 2,498; both did for the same 2,498. These checks are on the answer's form, not
on whether the codes are right. One interview has a coding from Sonnet only, and one has none from
either model. Source: the <code>coders</code> section of {rec("out/pipeline/report_numbers.json")}.
<a href="{REPO}/pull/1">Pull request #1</a> said that two interviews each had a coding from only one model;
that was wrong.</li>
<li><strong>A third coder from another company.</strong> Gemini 4 Neon (<code>gemini-4-neon-xhigh</code>)
then coded positions 0 to 199. It received the same coder prompt v1, codebook v1 and interview, and never saw
the Claude codes. All 200 of its codings passed the same checks. Sources: {rec("scripts/gemini_addon.py")} and
{rec("out/gemini/agreement.json")}. Each of its calls is logged in {rec("out/gemini/calls.jsonl")}.</li>
<li><strong>What “blind” means here.</strong> No coder saw another coder's codes. The Claude codings of the
200 are the first 200 of their 2,500, not a separate run.</li>
</ul>

<h3>Settling disagreements</h3>
<ul>
<li><strong>Who settled, and where.</strong> Claude Fable 5.2, at medium effort, settled disputed codes only
in positions 0 to 1,099, the dev and agreement samples together. The pipeline branch's analysis plan names
only the 1,000-interview agreement sample; the run also covered the 100 dev positions. Sources:
{rec("scripts/settle.py")} and the <code>adjudicator</code> block of {rec("config/study.yaml")}.</li>
<li><strong>What it saw.</strong> The codebook, the interview and only the disputed codes, with the two
values labelled Coder 1 and Coder 2 in an order drawn at random for each interview. It could choose either
value or neither. Sources: {rec("prompts/adjudicator_prompt_v1.md")} and {rec("src/barriers/code_llm.py")}.</li>
<li><strong>What it did.</strong> On December 10, 310 interviews in those positions had at least one disputed
code. Fable settled all 310, covering 573 disputed codes. It chose Opus's value 454 times (79%) and Sonnet's
119 times, and never chose neither. The pipeline branch's analysis plan asks for any share above 65% to be
reported. Sources: the <code>tie_breaks</code> section of {rec("out/pipeline/report_numbers.json")} and the
<code>tie_breaks</code> rows of the call log.</li>
<li><strong>Final codes.</strong> A value both coders gave stands. Inside positions 0 to 1,099 a disputed code
takes Fable's value. Past position 1,099 nothing is settled: both codings are kept, and prevalence is reported
as a range from “both coders said yes” to “either coder said yes”. Sources: {rec("scripts/settle.py")} and
<code>prevalence_section</code> in {rec("scripts/report.py")}.</li>
<li><strong>The codebook v1.1 recode.</strong> On December 11, both Claude coders recoded positions 0 to 199
with coder prompt v2 and codebook v1.1. 64 interviews had a disputed code. Fable settled 53 before the run's
$6 cap was reached, and 11 remain unsettled. Sources: {rec("scripts/recode_compare.py")},
{rec("out/pipeline/RECODE_V1_1.md")} and the <code>code_v1_1</code> and <code>settle_v1_1</code> rows of the
call log.</li>
<li><strong>No step for people yet.</strong> The pipeline has no step in which a person reviews codes or
Fable's decisions. The pipeline branch's analysis plan records the study owner's decision to have no
human-coded reference sample for now. Source: {rec("docs/analysis_plan_v1.md")} on the pipeline branch,
“Validation without a human gold sample”.</li>
</ul>

<h3>Agreement statistics</h3>
<p>{rec("scripts/report.py")}, with {rec("src/barriers/agreement.py")}, reports for each yes-or-no code the
share of identical answers, Cohen's kappa with a 95% percentile bootstrap interval (500 resamples of
interviews, seed <code>20261210</code>) and Gwet's AC1, which depends less on how rare a code is.
<code>ai_role</code> and <code>outcome</code> are compared by the share of identical answers. These figures
measure agreement between coders, not whether the codes are right.</p>
{table("Agreement between Claude Sonnet 5.5 and Claude Opus 5.5, December 10, 2026, coder prompt v1 "
       "(n = 2,498 interviews coded by both). Statistical estimates on two models' codes; no person has coded "
       "these interviews.",
       [("Code", "text"), ("Same answer", "num"), ("Cohen's kappa (95% interval)", "num"), ("Gwet's AC1", "num")],
       [[f"<code>{c}</code>", same, k, ac1] for c, same, k, ac1 in CODER_AGREEMENT], "w-56")}
<p>The two coders disagreed on at least one code in 745 of the 2,498 interviews (29.8%). They gave the same
<code>ai_role</code> in 97.4% and the same <code>outcome</code> in 97.7%; under codebook v1,
<code>outcome</code> was coded only for an experienced barrier. Source: the <code>coders</code> section of
{rec("out/pipeline/report_numbers.json")}.</p>
<p>For the 200, {rec("scripts/gemini_addon.py")} compares Gemini with the Claude value (the shared value, or
Fable's where it settled one) and leaves out codes still in dispute. It reports Cohen's kappa for each pair
and Fleiss' kappa across all three, without intervals. Claude against Gemini: <code>barrier_experienced</code>
0.72, <code>barrier_view</code> 0.77 and <code>primed</code> 0.93. Fleiss' kappa: 0.75, 0.80 and 0.71. On
<code>primed</code>, Gemini agreed with Opus (0.93) far more than with Sonnet (0.58). Source:
{rec("out/gemini/agreement.json")}. After the v1.1 recode, kappa on <code>outcome</code> rose from 0.61 to 0.86
for Sonnet against Opus, and from 0.19 to 0.87 for Claude against Gemini. Source:
{rec("out/pipeline/RECODE_V1_1.md")}.</p>
<p>The pipeline branch's analysis plan counts a code as a primary result only if, among other conditions, the
two coders reach a kappa of at least 0.70 and each coder reaches at least 0.80 against its own repeat runs.
The repeat runs and the planted-barrier checks have not been run, and the call log has no such steps, so no
code has met that bar yet. Source: {rec("docs/analysis_plan_v1.md")} on the pipeline branch, “When a category
counts as primary”.</p>

<h3>What is not yet documented or measured</h3>
<ul>
<li>The code that built the candidate list, and its English health keyword list, are kept with the local
copy of the data, outside the pipeline branch.</li>
<li>How many health interviews the HEALTH filter misses, and how many it admits without health content, has
not been measured.</li>
<li>None of the sources above can yet be checked from this repository.</li>
</ul>

<h2 id="bench">Bench after MedRedFlag</h2>
<p>The study plans a bench that follows the method of MedRedFlag, a published test of whether language models
redirect a patient's false assumption. The bench itself is not in the repository yet, so the table below
still has its bench columns to fill. No MedRedFlag code or data is in the repository or on this site; only
the citation is.</p>
<p class="secondary">Rendered from {src("docs/medredflag.md")}, which includes the full author list and
BibTeX entry.</p>
{md(DOCS / "medredflag.md")}"""


QUOTE_LINE = re.compile(r"^Interview `(?P<id>[^`]+)`, turn (?P<turn>\d+)\. Category: (?P<cat>.+?)\. "
                        r"Type: (?P<type>\w+)\.")
QUOTE_TYPES = [("barrier", "Barriers to care",
                "Each states a barrier to care in one sentence of 25 words or fewer."),
               ("ai_limited_by_real_world", "AI limited by the real world",
                "Each shows AI help running into something in the real world, such as a wait, a cost, a rule or "
                "the system around it. Up to two adjacent sentences, 40 words or fewer.")]


def listed_quotes() -> list[dict]:
    """The quotes in docs/quotes.md: a one-line blockquote, then its attribution line."""
    lines = (DOCS / "quotes.md").read_text(encoding="utf-8").splitlines()
    out = []
    for k, line in enumerate(lines):
        if line.startswith(">"):
            m = QUOTE_LINE.match(next((x for x in lines[k + 1:] if x.strip()), ""))
            if not m:
                raise SystemExit(f"docs/quotes.md line {k + 1}: quote without a complete attribution line")
            out.append({"quote": line[1:].strip(), **m.groupdict()})
    return out


def quotes() -> str:
    listed = listed_quotes()
    parts = [f"""<h1>Quotes</h1>
<p class="scope">{len(listed)} quotes from the interviews, each picked and reviewed by the study owner.</p>
<p>These quotes illustrate what the tables count. They are not a sample, and they say nothing about how common
a view is. Each is word for word from one participant turn, spelling included, in Anthropic's
<a href="{DATASET}">Your thoughts on AI</a> release, used under <a href="{CC_BY}">CC BY 4.0</a>. The interview ID
and turn number point to the exact place in that release.</p>
<p>Candidates were drawn by {src("scripts/explore/quote_candidates.py")} from English-language interviews and
screened to leave out interviews with a content warning, sensitive topics, named diagnoses, names, places
smaller than a country, employers, ages and dates. The screens are keyword lists, so the owner read every
quote before it was added. An automatic check confirms each quote against its interview turn. No other page
on this site holds interview text.</p>"""]
    for key, title, note in QUOTE_TYPES:
        group = [q for q in listed if q["type"] == key]
        if not group:
            continue
        parts.append(f"<h2>{title}</h2>\n<p>{note}</p>")
        for q in group:
            parts.append(
                f'<figure class="quote"><blockquote><p>{esc(q["quote"])}</p></blockquote>'
                f'<figcaption>{esc(q["cat"])}. Interview <code>{esc(q["id"])}</code>, turn {q["turn"]}. '
                f'Source: Anthropic, Your thoughts on AI, CC BY 4.0.</figcaption></figure>')
    return "\n".join(parts)


def contribute() -> str:
    return f"""<h1>Contribute</h1>
<p class="scope">How to take part, and the rules that protect the people interviewed.</p>
<h2>Start here</h2>
<ul>
<li>Read <a href="{BLOB}CONTRIBUTING.md">CONTRIBUTING.md</a>: branches, pull requests, the privacy checks to
run before a commit, how paid model calls are approved, and code style.</li>
<li>Read the data rules in the <a href="{BLOB}README.md">README</a> before touching any data.</li>
</ul>
<h2>Open questions</h2>
<ul>
<li><a href="{REPO}/issues/4">Issue 4: Barriers to formal care and AI use, across all 187,098 interviews</a></li>
<li><a href="{REPO}/issues/5">Issue 5: Proposed code: what let people spot an AI mistake about health</a></li>
</ul>
<h2>Rules in short</h2>
<ul>
<li>No interview text or names in the repository, in issues or in pull requests. The one exception is
{src("docs/quotes.md")}, and only after the owner has reviewed each quote.</li>
<li>The data is downloaded to your own machine and stays in a folder that git ignores.</li>
<li>Interviews with a suicide or self-harm content warning are counted and flagged, and never quoted or
described.</li>
<li>No paid model calls without the owner's written approval.</li>
</ul>
<p>The repository is at <a href="{REPO}">{REPO.removeprefix("https://")}</a>.</p>"""


def build_note() -> str:
    try:
        sha, day = subprocess.run(["git", "log", "-1", "--format=%h %cs"], cwd=ROOT, capture_output=True,
                                  text=True, check=True).stdout.split()
        return f"Built from commit <code>{sha}</code> of {day}."
    except (subprocess.CalledProcessError, ValueError, OSError):
        return ""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "_site")
    out = ap.parse_args().out
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ASSETS, out)
    note = build_note()
    for (file, name), body in zip(PAGES, (home(), findings(), methods(), quotes(), contribute())):
        page(out, file, name, body, note)
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built {len(PAGES)} pages in {out}")


if __name__ == "__main__":
    main()

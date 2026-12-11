"""Keyword scan of the "Your thoughts on AI" interviews for barriers to care
and social needs. No models, no network.

Run from the repository root with an isolated interpreter:

    python3 -I scripts/explore/lexscan.py scan            # full scan
    python3 -I scripts/explore/lexscan.py scan --limit 5000
    python3 -I scripts/explore/lexscan.py review --barrier cost_affordability --lang en --n 15
    python3 -I scripts/explore/lexscan.py discover --lang en
    python3 -I scripts/explore/lexscan.py show --items 1-10   # blind re-label passages

Inputs : scripts/explore/_local/raw/transcripts.parquet (download it from
         https://institute.anthropic.com/your-thoughts-on-ai/download/)
Outputs: scripts/explore/_local/out/ (gitignored). interviews.parquet and
         hits.parquet hold IDs, offsets and flags but no interview text.
         `review` and `discover` print text to the terminal and write text
         only under _local/. Nothing here writes text into the repository.
"""

from __future__ import annotations

import argparse
import collections
import math
import multiprocessing as mp
import random
import re
import sys
import unicodedata
from pathlib import Path

import pyarrow.parquet as pq
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
LOCAL = HERE / "_local"
RAW = LOCAL / "raw" / "transcripts.parquet"
OUT = LOCAL / "out"
LEXICON = HERE / "lexicon.yaml"

Q6_LABEL = "What they'd like AI to help change"
# characters on either side of a barrier term within which a health term counts
# as "near" (scripts without spaces pack more meaning into each character)
NEAR = {"ja": 30, "zh": 30, "ko": 60}
NEAR_DEFAULT = 100

# --------------------------------------------------------------------------
# Text normalization and term compilation
# --------------------------------------------------------------------------

_APOS = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "`": "'", "´": "'"})


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("İ", "i")  # Turkish dotted capital I
    return text.translate(_APOS).lower()


_PASS = set("()|?[]")


def _body(phrase: str, cfg: dict, macros: dict) -> str:
    """Regex body for a phrase without outer word boundaries."""
    spaced = cfg["spaced"]
    sep = r"\s+" if spaced else r"\s*"
    gap = r"(?:\s+\S+){0,4}\s+" if spaced else r".{0,15}?"
    parts = phrase.split(" .. ")
    out_parts = []
    for part in parts:
        buf = []
        i = 0
        while i < len(part):
            ch = part[i]
            if ch == "{":
                j = part.index("}", i)
                name = part[i + 1 : j]
                alts = macros[name]
                buf.append("(?:" + "|".join(_body(a, cfg, {}) for a in alts) + ")")
                i = j + 1
                continue
            if ch == "*":
                buf.append(r"\w*")
            elif ch == " ":
                buf.append(sep)
            elif ch == "(":
                buf.append("(?:")
            elif ch in _PASS:
                buf.append(ch)
            else:
                buf.append(re.escape(ch))
            i += 1
        out_parts.append("".join(buf))
    return gap.join(out_parts)


def term_parts(term: str, cfg: dict, macros: dict) -> tuple[str, bool, bool]:
    """(body, needs_left_boundary, needs_right_boundary) for one term."""
    if term.startswith("re:"):
        return term[3:], False, False
    left, right = cfg["left"], cfg["right"]
    if term.startswith("*"):
        left = False
        term = term[1:]
    return _body(term, cfg, macros), left, right


def term_regex(term: str, cfg: dict, macros: dict) -> str:
    body, left, right = term_parts(term, cfg, macros)
    return (r"(?<!\w)" if left else "") + body + (r"(?!\w)" if right else "")


_META = set("()[]|?*+.^$\\{}")


def _first_literal(body: str):
    """Return (char, rest) when the body starts with one literal character."""
    if not body:
        return None
    if body[0] == "\\" and len(body) > 1 and not body[1].isalnum():
        return body[1], body[2:]
    if body[0] not in _META:
        if len(body) > 1 and body[1] in "?*+{":
            return None  # quantified first char
        return body[0], body[1:]
    return None


class MultiMatcher:
    """Many terms in one pass.

    Branches are grouped by their first literal character so the regex engine
    checks one character per group instead of every branch at every position.
    Word boundaries are asserted inside each branch, so the combined pattern
    matches exactly what the first matching single term would match.
    """

    def __init__(self, items: list[tuple[object, str, bool, bool]]):
        # items: (payload, body, left, right); order = priority
        self.items = []
        self.by_first: dict[str, list] = {}
        self.other_items = []
        groups: dict[str, list] = {}
        order: list[str] = []
        others = []
        for payload, body, left, right in items:
            full = (r"(?<!\w)" if left else "") + body + (r"(?!\w)" if right else "")
            single = re.compile(full)
            self.items.append((payload, single))
            fl = _first_literal(body)
            tail = r"(?!\w)" if right else ""
            if fl is None:
                others.append(full)
                self.other_items.append((payload, single))
                continue
            ch, rest = fl
            self.by_first.setdefault(ch, []).append((payload, single))
            branch = (r"(?<!\w.)" if left else "") + rest + tail
            if ch not in groups:
                groups[ch] = []
                order.append(ch)
            groups[ch].append(branch)
        alts = [re.escape(c) + "(?:" + "|".join(groups[c]) + ")" for c in order]
        self.big = re.compile("|".join(alts)) if alts else None
        self.other = re.compile("|".join(others)) if others else None

    def search(self, s: str) -> bool:
        return bool((self.big and self.big.search(s)) or (self.other and self.other.search(s)))

    def finditer(self, s: str):
        """Yield (payload, start, end) for non-overlapping matches."""
        found = []
        for rx, pool in ((self.big, None), (self.other, self.other_items)):
            if rx is None:
                continue
            for m in rx.finditer(s):
                p = m.start()
                cands = pool if pool is not None else self.by_first.get(s[p], [])
                for payload, single in cands:
                    mm = single.match(s, p)
                    if mm and mm.end() == m.end():
                        found.append((p, mm.end(), payload))
                        break
        found.sort()
        last = -1
        for p, e, payload in found:
            if p >= last:
                yield payload, p, e
                last = e


def _script_needs_boundary(s: str) -> bool:
    ch = s.lstrip("*")[:1]
    if not ch:
        return False
    try:
        name = unicodedata.name(ch)
    except ValueError:
        return False
    return name.startswith(("LATIN", "CYRILLIC", "GREEK")) or ch.isdigit()


def pooled_regex(entries: list[str]) -> MultiMatcher:
    """Pooled multi-script matcher for interviewer-turn anchors."""
    items = []
    for e in sorted(set(entries), key=len, reverse=True):
        left = _script_needs_boundary(e) and not e.startswith("*")
        body = re.escape(e.lstrip("*")).replace(r"\*", r"\w*").replace(r"\ ", r"\s*")
        items.append((e, body, left, False))
    return MultiMatcher(items)


class Lexicon:
    def __init__(self, path: Path = LEXICON):
        self.raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        self.langs = self.raw["languages"]
        self.macros = self.raw.get("macros", {})
        self.barriers = self.raw["barriers"]
        self.barrier_ids = list(self.barriers)
        self.exclude = {b: [x.lower() for x in v.get("exclude_near", [])] for b, v in self.barriers.items()}
        # term table
        self.terms = []  # (key, barrier, lang, term)
        self.by_lang: dict[str, MultiMatcher] = {}
        for lang, cfg in self.langs.items():
            items = []
            for b in self.barrier_ids:
                for k, t in enumerate(self.barriers[b]["terms"].get(lang, [])):
                    key = f"{b}|{lang}|{k}"
                    idx = len(self.terms)
                    self.terms.append((key, b, lang, t))
                    body, left, right = term_parts(t, cfg, self.macros.get(lang, {}))
                    re.compile(body)  # fail early on a bad term
                    items.append((idx, body, left, right))
            # longest pattern first, so specific phrases win over short stems
            items.sort(key=lambda x: -len(x[1]))
            self.by_lang[lang] = MultiMatcher(items)
        ha = self.raw["health_anchor"]
        self.health = {}
        self.mental = {}

        def mm(terms, cfg, macros):
            items = [(t,) + term_parts(t, cfg, macros) for t in terms]
            return MultiMatcher(items) if items else None

        for lang, cfg in self.langs.items():
            m = self.macros.get(lang, {})
            g = ha["general"].get(lang, [])
            ment = ha["mental"].get(lang, [])
            self.health[lang] = mm(g + ment, cfg, m)
            self.mental[lang] = mm(ment, cfg, m)
        ctx = self.raw["context"]
        self.ai_pricing = {}
        self.ai_any = {}
        en_cfg = self.langs["en"]
        brand = [(t,) + term_parts(t, en_cfg, {}) for t in ctx["ai_brand"]]
        for lang, cfg in self.langs.items():
            pr = [(t,) + term_parts(t, cfg, {}) for t in ctx["ai_pricing"].get(lang, [])]
            an = [(t,) + term_parts(t, cfg, {}) for t in ctx["ai_any"].get(lang, [])]
            self.ai_pricing[lang] = MultiMatcher(brand + pr)
            self.ai_any[lang] = MultiMatcher(brand + an)
        qa = self.raw["question_anchors"]
        self.q6_school = pooled_regex(qa["q6_school"])
        self.q6_gov = pooled_regex(qa["q6_gov"])
        self.q6_health = pooled_regex(qa["q6_health"])
        self.q6_change = pooled_regex(qa["q6_change"])
        self.q7_neg = pooled_regex(qa["q7_negchange"])
        self.q7_conv = pooled_regex(qa["q7_conversely"])
        self.q8 = pooled_regex(qa["q8_company"])

    def term_langs(self, lang: str) -> list[str]:
        return ["en"] if lang == "en" or lang not in self.langs else ["en", lang]


# --------------------------------------------------------------------------
# Question segmentation
# --------------------------------------------------------------------------


def segment(turns: list[dict], lx: Lexicon) -> tuple[int | None, int | None, int | None]:
    """Return turn idx of the Q6, Q7 and Q8 interviewer prompts (or None)."""
    asst = [t for t in turns if t["role"] == "assistant"]
    q6 = q7 = q8 = None
    for t in asst[1:]:
        s = norm(t["text"])
        n_dom = bool(lx.q6_school.search(s)) + bool(lx.q6_gov.search(s)) + bool(lx.q6_health.search(s))
        if n_dom >= 2 and lx.q6_change.search(s):
            q6 = t["idx"]
            break
    if q6 is None:
        return None, None, None
    for t in asst:
        if t["idx"] <= q6:
            continue
        s = norm(t["text"])
        if lx.q7_neg.search(s) or (lx.q7_conv.search(s) and lx.q6_change.search(s)):
            q7 = t["idx"]
            break
    start = q7 if q7 is not None else q6
    for t in asst:
        if t["idx"] <= start:
            continue
        if lx.q8.search(norm(t["text"])):
            q8 = t["idx"]
            break
    return q6, q7, q8


def seg_label(idx: int, q6, q7, q8) -> str:
    if q6 is None:
        return "unseg"
    if idx < q6:
        return "pre"
    if q7 is not None and idx < q7:
        return "q6"
    if q7 is None:
        return "q6_or_later"
    if q8 is None or idx < q8:
        return "q7"
    return "q8p"


# --------------------------------------------------------------------------
# Tags
# --------------------------------------------------------------------------

TAG_FIELDS = {
    "tag_q6_health_care": [(Q6_LABEL, "Health care")],
    "tag_q6_healthier_lives": [(Q6_LABEL, "Better health and science > Healthier lives")],
    "tag_q6_fairer_access": [(Q6_LABEL, "Fairer opportunity > Fairer access")],
    "tag_q6_language_barriers": [(Q6_LABEL, "Culture and media > Language barriers")],
    "tag_q6_discrimination": [(Q6_LABEL, "Justice and safety > Discrimination and exclusion")],
    "tag_q6_digital_skills": [(Q6_LABEL, "Education and learning > Digital skills")],
    "tag_q6_economy_inequality": [(Q6_LABEL, "Work and the economy > Economy and inequality")],
    "tag_health_other_q": [
        ("The last thing they used AI for", "Wellbeing and relationships > Health and fitness"),
        ("Their most memorable moment with AI", "Wellbeing and relationships > Health and fitness"),
        ("A time AI made something better", "Wellbeing and relationships > Health and fitness"),
        ("A time AI made something worse", "Wellbeing and relationships > Health and fitness"),
        ("What they won't use AI for, or are uneasy about", "Health, money and legal questions > Health and medical questions"),
        ("What they wouldn't want AI to change", "Health care"),
        ("Anything else they wanted to share", "Health and wellbeing > Health and medicine"),
    ],
    "tag_mental_health": [
        ("The last thing they used AI for", "Wellbeing and relationships > Emotions and mental health"),
        ("Their most memorable moment with AI", "Wellbeing and relationships > Emotions and mental health"),
        ("A time AI made something better", "Wellbeing and relationships > Emotions and mental health"),
        ("A time AI made something worse", "Wellbeing and relationships > Emotions and mental health"),
        ("What they won't use AI for, or are uneasy about", "Personal and inner life > Personal feelings and mental health"),
        ("Anything else they wanted to share", "Health and wellbeing > Emotional and mental health"),
    ],
    "tag_q8_lower_prices": [("What they'd want Anthropic to do", "Improve access to it > Lower prices")],
    "tag_q9_price_access": [("Anything else they wanted to share", "Business and governance > Price and access")],
    "tag_ai_plans": [
        ("The last thing they used AI for", "AI products > AI plans and usage limits"),
        ("Their most memorable moment with AI", "AI products > AI plans and usage limits"),
    ],
}

CW = {
    "suicide or self-harm": "cw_suicide_self_harm",
    "violence or abuse": "cw_violence_abuse",
    "mental health crises": "cw_mental_health_crisis",
    "drugs or addiction": "cw_drugs_addiction",
    "hateful language": "cw_hateful_language",
    "sexual content": "cw_sexual_content",
}


def tag_flags(tags: list[dict]) -> dict:
    have = {}
    for tg in tags or []:
        key = (tg["question"], " > ".join(tg["path"]))
        rank = tg["rank"]
        if have.get(key) != "main":
            have[key] = rank
    out = {}
    for field, keys in TAG_FIELDS.items():
        ranks = [have[k] for k in keys if k in have]
        out[field] = "main" if "main" in ranks else ("other" if ranks else "")
    out["has_q6_tags"] = any(tg["question"] == Q6_LABEL for tg in tags or [])
    return out


# --------------------------------------------------------------------------
# Scan
# --------------------------------------------------------------------------

_LX: Lexicon | None = None


def _init_worker():
    global _LX
    _LX = Lexicon()


def scan_interview(row: dict, lx: Lexicon) -> tuple[dict, list[dict]]:
    turns = sorted(row["turns"] or [], key=lambda t: t["idx"])
    lang = row["language"] or ""
    q6, q7, q8 = segment(turns, lx)
    langs = lx.term_langs(lang)
    hlangs = langs
    rec = {
        "id": row["id"],
        "language": lang,
        "country": row["country"] or "",
        "n_turns": len(turns),
        "q6_turn": q6,
        "q7_turn": q7,
        "q8_turn": q8,
    }
    hits = []
    n_user = chars = 0
    h_turns = collections.Counter()
    u_turns = collections.Counter()
    m_turns = 0
    for t in turns:
        if t["role"] != "user":
            continue
        n_user += 1
        s = norm(t["text"])
        chars += len(s)
        seg = seg_label(t["idx"], q6, q7, q8)
        u_turns[seg] += 1
        health = any(lx.health[l] is not None and lx.health[l].search(s) for l in hlangs)
        if health:
            h_turns[seg] += 1
            if any(lx.mental[l] is not None and lx.mental[l].search(s) for l in hlangs):
                m_turns += 1
        pricing = any(lx.ai_pricing[l].search(s) for l in langs)
        ai_any = pricing or any(lx.ai_any[l].search(s) for l in langs)
        found = [(tidx, a0, a1) for l in langs for tidx, a0, a1 in lx.by_lang[l].finditer(s)]
        spans = []
        if found and health:
            for l in hlangs:
                if lx.health[l] is not None:
                    spans.extend((a0, a1) for _, a0, a1 in lx.health[l].finditer(s))
        win = NEAR.get(lang, NEAR_DEFAULT)
        for tidx, mstart, mend in found:
                key, b, tl, _ = lx.terms[tidx]
                excl = lx.exclude.get(b)
                if excl and any(x in s[max(0, mstart - win) : mend + win] for x in excl):
                    continue
                near = any(h0 - win <= mend and h1 + win >= mstart for h0, h1 in spans)
                hits.append(
                    {
                        "id": row["id"],
                        "turn": t["idx"],
                        "seg": seg,
                        "barrier": b,
                        "term_key": key,
                        "start": mstart,
                        "end": mend,
                        "health_turn": health,
                        "health_near": near,
                        "ai_pricing_turn": pricing,
                        "ai_any_turn": ai_any,
                    }
                )
    rec["n_user_turns"] = n_user
    rec["user_chars"] = chars
    rec["health_turns"] = sum(h_turns.values())
    for seg in ("pre", "q6", "q7", "q8p", "q6_or_later", "unseg"):
        rec[f"health_turns_{seg}"] = h_turns.get(seg, 0)
        rec[f"user_turns_{seg}"] = u_turns.get(seg, 0)
    rec["mental_care_turns"] = m_turns
    rec.update(tag_flags(row["tags"]))
    cws = set(row["content_warnings"] or [])
    for k, v in CW.items():
        rec[v] = k in cws
    return rec, hits


def _scan_group(args):
    path, rg, limit = args
    lx = _LX
    tbl = pq.ParquetFile(path).read_row_group(rg)
    rows = tbl.to_pylist()
    if limit:
        rows = rows[:limit]
    recs, hits = [], []
    for row in rows:
        r, h = scan_interview(row, lx)
        recs.append(r)
        hits.extend(h)
    return recs, hits


def cmd_scan(a):
    OUT.mkdir(parents=True, exist_ok=True)
    pf = pq.ParquetFile(RAW)
    n_rg = pf.metadata.num_row_groups
    per = None
    groups = list(range(n_rg))
    if a.limit:
        per = max(1, a.limit // n_rg)
    jobs = [(str(RAW), g, per) for g in groups]
    with mp.get_context("fork").Pool(a.workers, initializer=_init_worker) as pool:
        recs, hits = [], []
        for i, (r, h) in enumerate(pool.imap_unordered(_scan_group, jobs), 1):
            recs.extend(r)
            hits.extend(h)
            print(f"row group {i}/{n_rg}: {len(recs)} interviews, {len(hits)} hits", flush=True)
    # imap_unordered returns row groups in the order workers finish; sort so that repeated
    # scans write identical files and seeded review samples pick the same interviews
    iv = pd.DataFrame(recs).sort_values("id", kind="stable").reset_index(drop=True)
    ht = pd.DataFrame(hits)
    if len(ht):
        ht = ht.sort_values(["id", "turn", "start", "barrier", "term_key"], kind="stable").reset_index(drop=True)
    lx = Lexicon()
    terms = pd.DataFrame(lx.terms, columns=["term_key", "barrier", "lang", "term"])
    suffix = "" if not a.limit else "_sample"
    iv.to_parquet(OUT / f"interviews{suffix}.parquet", index=False)
    ht.to_parquet(OUT / f"hits{suffix}.parquet", index=False)
    terms.to_csv(OUT / "terms.csv", index=False)
    seg = iv.assign(
        q6=iv.q6_turn.notna(), q7=iv.q7_turn.notna(), q8=iv.q8_turn.notna()
    ).groupby("language")[["q6", "q7", "q8", "has_q6_tags"]].mean()
    seg["n"] = iv.groupby("language").size()
    print(seg.sort_values("n", ascending=False).head(25).round(3).to_string())


# --------------------------------------------------------------------------
# Review: print hits in context for a manual precision check (text stays local)
# --------------------------------------------------------------------------


def cmd_review(a):
    rev = LOCAL / "review"
    stem = f"{a.barrier}_{a.lang}_{a.seed}"
    if not a.force and ((rev / f"{stem}.csv").exists() or (rev / f"{stem}.txt").exists()):
        raise SystemExit(
            f"review/{stem}.csv already exists, and labels in review/labels.txt refer to its item numbers.\n"
            "Use another --seed, or --force to overwrite it (any labels for it then no longer match)."
        )
    lx = Lexicon()
    iv = pd.read_parquet(OUT / "interviews.parquet")
    ht = pd.read_parquet(OUT / "hits.parquet")
    need_anchor = lx.barriers[a.barrier]["requires_health_anchor"]
    h = ht[ht.barrier == a.barrier]
    if need_anchor:
        h = h[h.health_near]
    excl = set(iv.loc[iv.cw_suicide_self_harm, "id"])
    h = h[~h.id.isin(excl)]
    langs = iv.set_index("id").language
    h = h[h.id.map(langs) == a.lang] if a.lang != "any" else h
    # one hit per interview, then a seeded sample
    h = h.drop_duplicates("id")
    if a.seg:
        h = h[h.seg == a.seg]
    n = min(a.n, len(h))
    sample = h.sample(n=n, random_state=a.seed) if n else h
    ids = set(sample.id)
    tbl = pq.read_table(RAW, columns=["id", "turns"], filters=[("id", "in", list(ids))])
    turns = {r["id"]: {t["idx"]: t["text"] for t in r["turns"]} for r in tbl.to_pylist()}
    rev.mkdir(parents=True, exist_ok=True)
    lines = []
    for k, r in enumerate(sample.itertuples(), 1):
        s = norm(turns[r.id][r.turn])
        lo, hi = max(0, r.start - a.width), min(len(s), r.end + a.width)
        term = lx.terms[[t[0] for t in lx.terms].index(r.term_key)][3]
        snippet = s[lo:r.start] + "[[" + s[r.start:r.end] + "]]" + s[r.end:hi]
        lines.append(f"#{k} [{r.seg}] {term!r}: {snippet}")
    out = "\n".join(lines)
    (rev / f"{stem}.txt").write_text(out, encoding="utf-8")
    sample.assign(barrier=a.barrier, lang=a.lang, seed=a.seed, k=range(1, n + 1)).to_csv(rev / f"{stem}.csv", index=False)
    print(f"{len(h)} eligible interviews; showing {n}\n")
    print(out)


# --------------------------------------------------------------------------
# Discover: distinctive words and bigrams in health-anchored participant turns
# --------------------------------------------------------------------------

_TOK = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)?")


def cmd_discover(a):
    lx = Lexicon()
    pf = pq.ParquetFile(RAW)
    rng = random.Random(a.seed)
    groups = list(range(pf.metadata.num_row_groups))
    rng.shuffle(groups)
    in_c, out_c = collections.Counter(), collections.Counter()
    n_in = n_out = 0
    seen = 0
    for g in groups:
        for row in pf.read_row_group(g, columns=["language", "turns"]).to_pylist():
            if row["language"] != a.lang:
                continue
            seen += 1
            for t in row["turns"]:
                if t["role"] != "user":
                    continue
                s = norm(t["text"])
                toks = _TOK.findall(s)
                grams = toks + [f"{x} {y}" for x, y in zip(toks, toks[1:])]
                hl = lx.health[a.lang] or lx.health["en"]
                if hl.search(s):
                    in_c.update(set(grams))
                    n_in += 1
                else:
                    out_c.update(set(grams))
                    n_out += 1
            if seen >= a.max_interviews:
                break
        if seen >= a.max_interviews:
            break
    rows = []
    for g, k in in_c.items():
        if k < a.min_count:
            continue
        o = out_c.get(g, 0)
        lo = math.log((k + 0.5) / (n_in - k + 0.5)) - math.log((o + 0.5) / (n_out - o + 0.5))
        rows.append((lo, k, o, g))
    rows.sort(reverse=True)
    terms_all = " ".join(t for _, _, l, t in lx.terms if l in (a.lang, "en"))
    print(f"{seen} interviews, {n_in} health turns, {n_out} other turns")
    for lo, k, o, g in rows[: a.top]:
        covered = "  " if g.split()[0][:5] not in terms_all else "* "
        print(f"{covered}{lo:6.2f} {k:6d} {o:7d}  {g}")


# --------------------------------------------------------------------------
# Show: print the passage for blind re-label items (text stays on screen)
# --------------------------------------------------------------------------

BLIND = HERE.parents[1] / "docs" / "sdoh_map" / "relabel" / "precision_relabel_blind.csv"


def _items(spec: str) -> list[int]:
    out = []
    for part in spec.split(","):
        if "-" in part:
            a_, b_ = part.split("-")
            out.extend(range(int(a_), int(b_) + 1))
        elif part.strip():
            out.append(int(part))
    return out


def cmd_show(a):
    lx = Lexicon()
    blind = pd.read_csv(BLIND, dtype=str, keep_default_na=False)
    blind["item"] = blind["item"].astype(int)
    rows = blind[blind["item"].isin(_items(a.items))]
    tbl = pq.read_table(RAW, columns=["id", "turns"], filters=[("id", "in", list(set(rows.id)))])
    turns = {r["id"]: sorted(r["turns"], key=lambda t: t["idx"]) for r in tbl.to_pylist()}
    for r in rows.itertuples():
        ts = turns[r.id]
        turn = int(r.turn)
        q = [t for t in ts if t["role"] == "assistant" and t["idx"] < turn]
        ans = next(t for t in ts if t["idx"] == turn)
        s = norm(ans["text"])
        term = r.term
        cfg = lx.langs.get(r.lang, lx.langs["en"])
        rx = None
        for key, b, tl, t in lx.terms:
            if b == r.category and t == term:
                rx = re.compile(term_regex(t, lx.langs[tl], lx.macros.get(tl, {})))
                break
        m = rx.search(s) if rx else None
        shown = s if not m else s[: m.start()] + "[[" + s[m.start() : m.end()] + "]]" + s[m.end() :]
        print(f"=== item {r.item} | category {r.category} | language {r.lang} | term {term!r}")
        if q:
            print("Interviewer:", norm(q[-1]["text"])[-400:])
        print("Participant:", shown)
        print()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("scan")
    s.add_argument("--limit", type=int, default=0)
    s.add_argument("--workers", type=int, default=4)
    r = sp.add_parser("review")
    r.add_argument("--barrier", required=True)
    r.add_argument("--lang", default="en")
    r.add_argument("--n", type=int, default=15)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--width", type=int, default=160)
    r.add_argument("--seg", default="")
    r.add_argument("--force", action="store_true", help="overwrite an existing sample for this barrier, language and seed")
    d = sp.add_parser("discover")
    d.add_argument("--lang", default="en")
    d.add_argument("--seed", type=int, default=7)
    d.add_argument("--max-interviews", type=int, default=20000)
    d.add_argument("--min-count", type=int, default=25)
    d.add_argument("--top", type=int, default=150)
    w = sp.add_parser("show")
    w.add_argument("--items", required=True, help="item numbers, e.g. 1-10,15")
    a = p.parse_args()
    {"scan": cmd_scan, "review": cmd_review, "discover": cmd_discover, "show": cmd_show}[a.cmd](a)


if __name__ == "__main__":
    main()

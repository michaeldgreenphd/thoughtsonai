"""Candidate quotes for the owner to review (output stays in the gitignored _local/ folder).

    python scripts/explore/quote_candidates.py            # writes _local/quotes/candidates.csv
    python scripts/explore/quote_candidates.py --show     # also prints them, numbered
    python scripts/explore/quote_candidates.py --mode ai_limited --out scripts/explore/_local/quotes/round2_pool.csv

--mode barrier (round 1): one sentence of 25 words or fewer stating a barrier.
--mode ai_limited (round 2): turns where AI help runs into a real-world barrier.
A participant turn qualifies when it mentions AI, holds a wait, cost,
insurance, distance or paperwork candidate (with a health term nearby), and
has a limiting word (LIMIT below). The quote is up to two adjacent sentences,
40 words or fewer, holding the barrier term, a health term and a limiting
word. Q4 turns ("AI made something worse") rank first, then Q3 ("made
something better"); the question is found from the interviewer's wording.
The script prints how many turns pass each step.

Picks up to 5 single sentences of 25 words or fewer per in-scope barrier category
(codebook scope in codebook_map.yaml, without immigration status), from English
interviews only. A candidate sentence contains a category term and, for access
barriers, a health-care term. Nothing here goes into the repository: the owner
picks quotes from the printed list, and only those go into docs/quotes.md.

Excluded, as the owner asked:
  - interviews with any content warning (all six kinds, including every
    suicide or self-harm warning);
  - interviews whose participant turns mention suicide or self-harm, abuse or
    violence, sexual health, substance use, a mental health crisis or
    immigration status (keyword screen, below);
  - turns that name a diagnosis (keyword screen, below);
  - sentences with a capitalized word other than the first word and a short
    allowlist (catches names, places, employers), an age, a date, a year, or
    markdown or link characters.
Also excluded: the 2,500 coder-sample interviews and the blind re-label items,
so the quotes don't prime the coders or the re-labellers.

The screens are keyword lists, so they miss things. The owner's review is the
real check.
"""

from __future__ import annotations

import argparse
import random
import re
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import lexscan  # noqa: E402

LOCAL = HERE / "_local"  # gitignored (.gitignore: scripts/explore/_local/)
OUT = LOCAL / "quotes" / "candidates.csv"
PER_CATEGORY = 5
MAX_WORDS, MIN_WORDS = 25, 8
SEED = 2026


def rx(*words: str) -> re.Pattern:
    return re.compile(r"\b(?:" + "|".join(words) + r")", re.I)


# Interview-level topic screen (any participant turn).
SENSITIVE = rx(
    r"suicid", r"kill (?:my|him|her)sel", r"end(?:ed)? (?:my|it all)", r"take my (?:own )?life", r"want(?:ed)? to die",
    r"self[- ]?harm", r"cutting myself", r"hurt(?:ing)? myself", r"overdos",
    r"abus", r"assault", r"rape", r"molest", r"domestic violence", r"grooming", r"stalk", r"trafficking",
    r"sex", r"std\b", r"sti\b", r"contracepti", r"birth control", r"abortion", r"pregnan", r"miscarr",
    r"fertility", r"ivf\b", r"erectile", r"viagra", r"condom", r"porn", r"libido", r"genital", r"vagin", r"penis",
    r"alcohol", r"drunk", r"addict", r"substance", r"drug (?:use|abuse|habit)", r"recreational drug", r"cocaine",
    r"heroin", r"meth\b", r"opioid", r"opiate", r"fentanyl", r"cannabis", r"marijuana", r"weed\b", r"rehab",
    r"sober", r"relapse", r"smok", r"vap(?:e|ing)\b", r"nicotine", r"gambl",
    r"crisis", r"breakdown", r"psych(?:iatric)? (?:ward|hold|hospital|unit)", r"sectioned", r"5150", r"manic",
    r"psychos", r"psychotic", r"panic attack",
    r"immigra", r"visa", r"undocumented", r"asylum", r"refugee", r"green card", r"deport", r"citizenship",
    r"residence permit", r"work permit", r"migrant",
)

# Turn-level screen: a named diagnosis anywhere in the turn the quote comes from.
DIAGNOSIS = rx(
    r"\w+itis\b", r"\w*cancer", r"carcinoma", r"tumou?r", r"leukemia", r"lymphoma", r"melanoma",
    r"diabet", r"asthma", r"copd", r"hiv\b", r"aids\b", r"lupus", r"multiple sclerosis", r"\bms\b",
    r"parkinson", r"alzheimer", r"dementia", r"autis", r"adhd", r"depress", r"anxiety", r"bipolar",
    r"schizo", r"ptsd", r"ocd\b", r"eating disorder", r"anorexi", r"bulimi", r"epilep", r"seizure", r"stroke",
    r"heart (?:attack|disease|failure|condition)", r"hypertension", r"high blood pressure", r"cholesterol",
    r"kidney", r"dialysis", r"crohn", r"\bibs\b", r"endometriosis", r"pcos", r"fibromyalgia", r"migraine",
    r"covid", r"thyroid", r"celiac", r"coeliac", r"chronic fatigue", r"me/cfs", r"ehlers", r"\beds\b", r"\bpots\b",
    r"apnea", r"obes", r"scoliosis", r"dyslexi", r"glaucoma", r"cataract", r"pneumonia", r"sclerosis",
    r"cirrhosis", r"gout", r"psoriasis", r"eczema", r"allerg", r"concussion", r"disease", r"disorder",
    r"syndrome", r"insomnia", r"dementia", r"tinnitus", r"vertigo", r"hernia", r"ulcer", r"cyst",
    r"infection", r"virus", r"cardiac", r"neurolog", r"oncolog", r"chemo", r"insulin", r"inhaler",
)

AGE_DATE = re.compile(
    r"\byears? old\b|\byear-old\b|\baged\b|\bage of\b|\bmy (?:teens|twenties|thirties|forties|fifties|sixties|"
    r"seventies|eighties|nineties)\b|\b\d0s\b|\b(?:19|20)\d\d\b|\b\d{1,2}(?:st|nd|rd|th)\b|\b\d+/\d+\b|"
    r"\b(?:i['’]m|i am|im) \d+\b|\b(?:jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)\b|\b(?:january|february|march|"
    r"april|june|july|august|september|october|november|december|monday|tuesday|wednesday|thursday|friday|"
    r"saturday|sunday)\b|\bbirthday\b",
    re.I,
)
MARKUP = re.compile(r"[*_`<>\[\]#|\\~@]|https?:|www\.")
ALLOW_CAPS = {"I", "I'm", "I've", "I'd", "I'll", "I’m", "I’ve", "I’d", "I’ll", "AI", "AIs", "OK", "ER", "ICU",
              "MRI", "GP", "GPs", "NHS", "US", "USA", "UK", "ChatGPT", "Claude", "Gemini", "Copilot", "GPT",
              "Medicare", "Medicaid"}
FIRST_PERSON = re.compile(r"\b(?:i|i'm|i've|i'd|my|me|we|our|us)\b", re.I)
WISH = re.compile(r"\b(?:could|would|should|wish|hope|if|imagine|maybe)\b", re.I)
SENT = re.compile(r"[^.!?\n]+[.!?]*")
HONORIFIC = re.compile(r"\b(?:dr|mr|mrs|ms|mx|prof|st|mt|jr|sr)\.\s*$", re.I)  # "Dr. Smith" splits into two sentences


def sentences(text: str):
    for m in SENT.finditer(text):
        s = m.group(0).strip()
        if s:
            yield s


def turn_sentences(text: str):
    """Sentences of a turn, skipping any that starts right after "Dr." and the like, where it would start with a name."""
    for m in SENT.finditer(text):
        if m.group(0).strip() and not HONORIFIC.search(text[: m.start()]):
            yield m.group(0).strip()


def clean_sentence(s: str, max_words: int = MAX_WORDS) -> bool:
    if not MIN_WORDS <= len(s.split()) <= max_words or MARKUP.search(s) or AGE_DATE.search(s):
        return False
    if any(HONORIFIC.search(x) for x in sentences(s)):
        return False
    for sent in sentences(s):
        for w in sent.split()[1:]:  # a capitalized word after a sentence's first, outside the allowlist, may be a name
            w = w.strip(".,!?;:\"'()“”‘’-")
            if w[:1].isupper() and w not in ALLOW_CAPS:
                return False
    return True


# Round 2 (--mode ai_limited)
AI_LIMITED_CATS = ["wait_availability", "cost_affordability", "insurance_coverage", "distance_transport",
                   "admin_bureaucracy"]
LIMIT = re.compile(r"\b(?:but|still|had to|have to|couldn[’']?t|could not|can[’']?t|cannot|even though|until|"
                   r"waiting list|wait list|waitlist)\b", re.I)
Q_ANCHORS = [("Q1", re.compile(r"last thing you used ai", re.I)), ("Q2", re.compile(r"memorable moment", re.I)),
             ("Q3", re.compile(r"made something better|another time ai made", re.I)),
             ("Q4", re.compile(r"made something worse|on the flip side", re.I)),
             ("Q5", re.compile(r"decided not to use ai|not to use ai for", re.I))]
MAX_WORDS_AI_LIMITED = 40
QUOTED = ROOT / "docs" / "quotes.md"


def question_labels(turns: list[dict], q6, q7, q8) -> dict[int, str]:
    """Question each participant turn answers: the last interviewer anchor before it (Q1-Q5 from wording, Q6-Q8 from the scan)."""
    marks, after = [], -1
    for label, rx in Q_ANCHORS:
        idx = next((t["idx"] for t in turns if t["role"] == "assistant" and t["idx"] > after and rx.search(t["text"] or "")), None)
        if idx is not None:
            marks.append((idx, label))
            after = idx
    marks += [(int(v), lab) for v, lab in ((q6, "Q6"), (q7, "Q7"), (q8, "Q8-9")) if pd.notna(v)]
    marks.sort()
    out = {}
    for t in turns:
        if t["role"] == "user":
            prior = [lab for i, lab in marks if i < t["idx"]]
            out[t["idx"]] = prior[-1] if prior else "unknown"
    return out


def windows(text: str):
    """One sentence, or two adjacent sentences, as exact spans of the turn (whitespace collapsed)."""
    spans = [(m.start(), m.end()) for m in SENT.finditer(text) if m.group(0).strip()]
    for i in range(len(spans)):
        if HONORIFIC.search(text[: spans[i][0]]):
            continue  # this sentence starts with a name after "Dr." and the like
        for j in (i, i + 1):
            if j < len(spans):
                yield " ".join(text[spans[i][0]:spans[j][1]].split())


def ai_limited(a, lx, skip):
    need = {b: v["requires_health_anchor"] for b, v in lx.barriers.items()}
    iv = pd.read_parquet(lexscan.OUT / "interviews.parquet", columns=["id", "language", "q6_turn", "q7_turn", "q8_turn"])
    ht = pd.read_parquet(lexscan.OUT / "hits.parquet")
    en = set(iv.loc[iv.language == "en", "id"])
    ht = ht[ht.barrier.isin(AI_LIMITED_CATS) & ht.id.isin(en) & (ht.health_near | ~ht.barrier.map(need))]
    ht = ht.drop_duplicates(["id", "turn", "barrier"])
    funnel = {"barrier_turns": ht[["id", "turn"]].drop_duplicates().shape[0]}
    ht = ht[ht.ai_any_turn]
    funnel["with_ai_mention"] = ht[["id", "turn"]].drop_duplicates().shape[0]
    raw = {r["id"]: r for r in pq.read_table(lexscan.RAW, columns=["id", "turns", "content_warnings"],
                                              filters=[("id", "in", sorted(set(ht.id)))]).to_pylist()}
    text = {(i, t["idx"]): t["text"] or "" for i, r in raw.items() for t in r["turns"] or [] if t["role"] == "user"}
    ht = ht[[bool(LIMIT.search(text.get((r.id, r.turn), ""))) for r in ht.itertuples()]]
    funnel["caught_with_limiting_word"] = ht[["id", "turn"]].drop_duplicates().shape[0]
    caught_by_cat = ht.groupby("barrier").size().to_dict()

    quoted = set(re.findall(r"^Interview `([^`]+)`", QUOTED.read_text(encoding="utf-8"), flags=re.M)) if QUOTED.exists() else set()
    drop = {"coder_sample_or_relabel": 0, "already_quoted": 0, "content_warning": 0, "sensitive_topic": 0,
            "named_diagnosis": 0, "no_clean_quote": 0}
    qmeta = iv.set_index("id")
    rng = random.Random(SEED)
    health, ai_any = lx.health["en"], lx.ai_any["en"]
    rows, seen = [], set()
    for r in ht.itertuples():
        key = (r.id, r.turn)
        if key in seen:
            continue
        rec = raw[r.id]
        user = [t for t in rec["turns"] or [] if t["role"] == "user"]
        if r.id in skip:
            reason = "coder_sample_or_relabel"
        elif r.id in quoted:
            reason = "already_quoted"
        elif rec["content_warnings"]:
            reason = "content_warning"
        elif SENSITIVE.search(" ".join(t["text"] or "" for t in user)):
            reason = "sensitive_topic"
        elif DIAGNOSIS.search(text[key]):
            reason = "named_diagnosis"
        else:
            reason = None
        if reason:
            drop[reason] += 1
            seen.add(key)
            continue
        cats = ht[(ht.id == r.id) & (ht.turn == r.turn)].barrier.tolist()
        best = None
        for b in cats:
            terms = {i for i, t in enumerate(lx.terms) if t[1] == b and t[2] == "en"}
            for w in windows(text[key]):
                nw = lexscan.norm(w)
                if not any(p in terms for p, _, _ in lx.by_lang["en"].finditer(nw)) or not LIMIT.search(w):
                    continue
                if (need[b] and not health.search(nw)) or (b == "cost_affordability" and lx.ai_pricing["en"].search(nw)):
                    continue
                if any(x in nw for x in lx.exclude.get(b, [])) or not clean_sentence(w, MAX_WORDS_AI_LIMITED):
                    continue
                cand = (not ai_any.search(nw), len(w.split()), b, w)
                best = min(best, cand) if best else cand
        seen.add(key)
        if not best:
            drop["no_clean_quote"] += 1
            continue
        m = qmeta.loc[r.id]
        q = question_labels(sorted(rec["turns"], key=lambda t: t["idx"]), m.q6_turn, m.q7_turn, m.q8_turn).get(r.turn, "unknown")
        rank = {"Q4": 0, "Q3": 1}.get(q, 2)
        rows.append({"rank": rank, "ai_in_quote": not best[0], "r": rng.random(), "category": best[2],
                     "label": lx.barriers[best[2]]["label"], "id": r.id, "turn": int(r.turn), "question": q,
                     "language": "en", "words": best[1], "quote": best[3]})
    df = pd.DataFrame(rows).sort_values(["rank", "ai_in_quote", "r"], ascending=[True, False, True])
    df = df.drop(columns=["rank", "r"]).reset_index(drop=True)
    df.insert(0, "n", range(1, len(df) + 1))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.out, index=False)
    funnel.update({f"dropped_{k}": v for k, v in drop.items()})
    funnel["with_clean_quote"] = len(df)
    print("turns at each step (English, one count per turn):")
    for k, v in funnel.items():
        print(f"  {k}: {v:,}")
    print("caught turns by category (a turn can hold more than one):", caught_by_cat)
    print("candidates by question:", df.question.value_counts().to_dict() if len(df) else {})
    print(f"written to {a.out.resolve().relative_to(ROOT)} (gitignored)")
    return df


def format_candidates(df: pd.DataFrame) -> str:
    """Numbered candidates by category, for the screen only (never paste them anywhere)."""
    lines = []
    for _, g in df.groupby("category", sort=False):
        lines.append(f"\n## {g.label.iloc[0]}")
        for r in g.itertuples():
            q = f", {r.question}" if "question" in g.columns else ""
            lines.append(f"{r.n}. [{r.id}, turn {r.turn}{q}] {r.quote}")
    return "\n".join(lines)


def check_out(path: Path) -> Path:
    """Candidates hold interview text, so they may be written only under scripts/explore/_local/."""
    out = path.resolve()
    if not out.is_relative_to(LOCAL.resolve()):
        raise SystemExit(f"--out must be inside {LOCAL.relative_to(ROOT)}/, which git ignores")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true", help="print the candidates, numbered (screen only)")
    ap.add_argument("--per", type=int, default=PER_CATEGORY, help="candidates per category (default 5)")
    ap.add_argument("--out", type=Path, default=OUT, help="output CSV; keep it under _local/")
    ap.add_argument("--mode", choices=["barrier", "ai_limited"], default="barrier")
    a = ap.parse_args()
    a.out = check_out(a.out)

    lx = lexscan.Lexicon()
    cmap = yaml.safe_load((HERE / "codebook_map.yaml").read_text(encoding="utf-8"))
    out_of_scope = {b for b, v in cmap.get("scope", {}).items() if v == "social_need_out_of_scope"}
    cats = [b for b in lx.barrier_ids if b not in out_of_scope and b != "immigration_status"]

    skip = set((ROOT / "data" / "sample_ids_coder.txt").read_text(encoding="utf-8").split())
    blind = ROOT / "docs" / "sdoh_map" / "relabel" / "precision_relabel_blind.csv"
    skip |= set(pd.read_csv(blind).id)
    if a.mode == "ai_limited":
        df = ai_limited(a, lx, skip)
        if a.show:
            print(format_candidates(df))
        return

    ht = pd.read_parquet(lexscan.OUT / "hits.parquet")
    iv = pd.read_parquet(lexscan.OUT / "interviews.parquet", columns=["id", "language"])
    need = {b: v["requires_health_anchor"] for b, v in lx.barriers.items()}
    ht = ht[ht.barrier.isin(cats) & (ht.health_near | ~ht.barrier.map(need))]
    en = set(iv.loc[iv.language == "en", "id"])
    ht = ht[ht.id.isin(en) & ~ht.id.isin(skip)]

    tbl = pq.read_table(lexscan.RAW, columns=["id", "turns", "content_warnings"],
                        filters=[("id", "in", sorted(set(ht.id)))]).to_pylist()
    turns, dropped = {}, {"content_warning": 0, "sensitive_topic": 0}
    for r in tbl:
        if r["content_warnings"]:
            dropped["content_warning"] += 1
            continue
        user = {t["idx"]: t["text"] or "" for t in r["turns"] or [] if t["role"] == "user"}
        if SENSITIVE.search(" ".join(user.values())):
            dropped["sensitive_topic"] += 1
            continue
        turns[r["id"]] = user

    rng = random.Random(SEED)
    health = lx.health["en"]
    rows = []
    for b in cats:
        pool = {}
        terms = {i for i, t in enumerate(lx.terms) if t[1] == b and t[2] == "en"}
        for r in ht[ht.barrier == b].drop_duplicates(["id", "turn"]).itertuples():
            text = turns.get(r.id, {}).get(r.turn)
            if not text or r.id in pool or DIAGNOSIS.search(text):
                continue
            for s in turn_sentences(text):
                ns = lexscan.norm(s)
                if not any(p in terms for p, _, _ in lx.by_lang["en"].finditer(ns)):
                    continue
                if need[b] and not health.search(ns):
                    continue
                if b == "cost_affordability" and lx.ai_pricing["en"].search(ns):
                    continue
                if any(x in ns for x in lx.exclude.get(b, [])) or not clean_sentence(s):
                    continue
                rank = 0 if FIRST_PERSON.search(s) and not WISH.search(s) else (1 if FIRST_PERSON.search(s) else 2)
                pool[r.id] = (rank, rng.random(), r.turn, s)
                break
        best = sorted(pool.items(), key=lambda kv: kv[1][:2])[: a.per]
        for i, (q, (rank, _, turn, s)) in enumerate(best):
            rows.append({"category": b, "label": lx.barriers[b]["label"], "id": q, "turn": int(turn),
                         "language": "en", "words": len(s.split()), "first_person": rank < 2, "quote": s})
    df = pd.DataFrame(rows)
    df.insert(0, "n", range(1, len(df) + 1))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.out, index=False)
    print(f"{len(df)} candidates in {df.category.nunique() if len(df) else 0} of {len(cats)} categories; "
          f"interviews dropped: {dropped}; written to {a.out.resolve().relative_to(ROOT)} (gitignored)")
    if a.show:
        print(format_candidates(df))


if __name__ == "__main__":
    main()

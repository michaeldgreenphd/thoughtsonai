"""Candidate quotes for the owner to review (output stays in the gitignored _local/ folder).

    python scripts/explore/quote_candidates.py            # writes _local/quotes/candidates.csv
    python scripts/explore/quote_candidates.py --show     # also prints them, numbered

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

OUT = HERE / "_local" / "quotes" / "candidates.csv"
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
    r"\b(?:i'm|i am|im) \d+\b|\b(?:jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec)\b|\b(?:january|february|march|"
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


def sentences(text: str):
    for m in SENT.finditer(text):
        s = m.group(0).strip()
        if s:
            yield s


def clean_sentence(s: str) -> bool:
    words = s.split()
    if not MIN_WORDS <= len(words) <= MAX_WORDS or MARKUP.search(s) or AGE_DATE.search(s):
        return False
    for w in words[1:]:  # any capitalized word after the first, outside the allowlist, may be a name
        w = w.strip(".,!?;:\"'()“”‘’-")
        if w[:1].isupper() and w not in ALLOW_CAPS:
            return False
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true", help="print the candidates, numbered (screen only)")
    ap.add_argument("--per", type=int, default=PER_CATEGORY, help="candidates per category (default 5)")
    ap.add_argument("--out", type=Path, default=OUT, help="output CSV; keep it under _local/")
    a = ap.parse_args()
    if "_local" not in a.out.resolve().parts:
        raise SystemExit("--out must be inside the gitignored _local/ folder")

    lx = lexscan.Lexicon()
    cmap = yaml.safe_load((HERE / "codebook_map.yaml").read_text(encoding="utf-8"))
    out_of_scope = {b for b, v in cmap.get("scope", {}).items() if v == "social_need_out_of_scope"}
    cats = [b for b in lx.barrier_ids if b not in out_of_scope and b != "immigration_status"]

    skip = set((ROOT / "data" / "sample_ids_coder.txt").read_text(encoding="utf-8").split())
    blind = ROOT / "docs" / "sdoh_map" / "relabel" / "precision_relabel_blind.csv"
    skip |= set(pd.read_csv(blind).id)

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
            for s in sentences(text):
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
        for b, g in df.groupby("category", sort=False):
            print(f"\n## {g.label.iloc[0]}")
            for r in g.itertuples():
                print(f"{r.n}. [{r.id}, turn {r.turn}] {r.quote}")


if __name__ == "__main__":
    main()

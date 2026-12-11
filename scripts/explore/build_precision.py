"""Join the model's precision labels to the reviewed hits; write a hidden label
file and a blind re-label file for a person.

    python3 -I scripts/explore/build_precision.py

Reads  scripts/explore/_local/review/labels.txt      (labels typed during review)
       scripts/explore/_local/review/<barrier>_<lang>_<seed>.csv (sampled hits)
       scripts/explore/_local/review/<barrier>_<lang>_<seed>.txt (term strings)
       scripts/explore/_local/out/hits.parquet       (final scan)
Writes scripts/explore/_local/relabel/model_labels_hidden.csv (the model's labels;
           gitignored, never committed, do not open before re-labelling)
       docs/sdoh_map/relabel/precision_relabel_blind.csv (item, IDs, turn, language,
           category, term, empty label column)

Labels: 1p = the speaker or someone they know experienced the barrier or need;
1g = stated as a present fact about the system or people in general;
2 = implied by a wish, proposal or hypothetical; 0 = not about the barrier.
Only hits that are still candidates after the final lexicon changes (same
interview, turn, start offset and category) go into the blind file.

The blind file is never overwritten once any label in it is filled in.
"""

from __future__ import annotations

import random
import re
from pathlib import Path

import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
REV = HERE / "_local" / "review"
OUT = HERE / "_local" / "out"
RELABEL = HERE.parents[1] / "docs" / "sdoh_map" / "relabel"
HIDDEN = HERE / "_local" / "relabel" / "model_labels_hidden.csv"  # gitignored
BLIND = RELABEL / "precision_relabel_blind.csv"


def main():
    lx = yaml.safe_load((HERE / "lexicon.yaml").read_text(encoding="utf-8"))
    need = {b: v["requires_health_anchor"] for b, v in lx["barriers"].items()}
    ht = pd.read_parquet(OUT / "hits.parquet", columns=["id", "turn", "start", "barrier", "health_near", "term_key"])
    ht["cand"] = ~ht.barrier.map(need) | ht.health_near
    c = ht[ht.cand].merge(pd.read_csv(OUT / "terms.csv")[["term_key", "term"]], on="term_key", how="left")
    live = {(r.id, r.turn, r.start, r.barrier): r.term for r in c.itertuples()}
    rows = []
    for line in (REV / "labels.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        head, body = line.split(" : ")
        barrier, lang, seed = head.split()
        labels = dict(kv.split("=") for kv in body.split())
        samp = pd.read_csv(REV / f"{barrier}_{lang}_{seed}.csv")
        txt = (REV / f"{barrier}_{lang}_{seed}.txt").read_text(encoding="utf-8")
        terms = dict(re.findall(r"^#(\d+) \[[^\]]*\] '(.*?)': ", txt, flags=re.M))
        terms.update(dict(re.findall(r'^#(\d+) \[[^\]]*\] "(.*?)": ', txt, flags=re.M)))
        for r in samp.itertuples():
            k = str(r.k)
            if k not in labels:
                continue
            rows.append({"barrier": barrier, "lang": lang, "seed": int(seed), "k": int(k), "id": r.id,
                         "turn": int(r.turn), "seg": r.seg, "term_at_review": terms.get(k, ""),
                         "term": live.get((r.id, int(r.turn), int(r.start), barrier), ""), "model_label": labels[k],
                         "still_candidate": (r.id, int(r.turn), int(r.start), barrier) in live})
    df = pd.DataFrame(rows)

    # item numbers: grouped by category, shuffled within it with a fixed seed
    rng = random.Random(2026)
    df["order"] = [rng.random() for _ in range(len(df))]
    cats = list(lx["barriers"])
    df["cat_rank"] = df.barrier.map({b: i for i, b in enumerate(cats)})
    df = df.sort_values(["still_candidate", "cat_rank", "order"], ascending=[False, True, True]).reset_index(drop=True)
    df.insert(0, "item", range(1, len(df) + 1))
    df.loc[~df.still_candidate, "item"] = 0  # dropped hits are not re-labelled

    RELABEL.mkdir(parents=True, exist_ok=True)
    HIDDEN.parent.mkdir(parents=True, exist_ok=True)
    if BLIND.exists():
        cur = pd.read_csv(BLIND, dtype=str, keep_default_na=False)
        if (cur.get("label", pd.Series(dtype=str)) != "").any():
            raise SystemExit(f"{BLIND.name} already holds labels; not overwriting it.")
    df[["item", "barrier", "lang", "seed", "k", "id", "turn", "seg", "term", "term_at_review", "model_label", "still_candidate"]].to_csv(HIDDEN, index=False)
    blind = df[df.still_candidate].rename(columns={"barrier": "category"})
    blind = blind.assign(label="")[["item", "id", "turn", "lang", "category", "term", "label"]]
    blind.to_csv(BLIND, index=False)
    print(f"{len(df)} model labels -> {HIDDEN.name}; {len(blind)} items -> {BLIND.name}")


if __name__ == "__main__":
    main()

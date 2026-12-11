"""Join manual precision labels to the reviewed hits and write an ID-only table.

    python3 -I scripts/explore/build_precision.py

Reads  scripts/explore/_local/review/labels.txt      (labels typed during review)
       scripts/explore/_local/review/<barrier>_<lang>_<seed>.csv (sampled hits)
       scripts/explore/_local/review/<barrier>_<lang>_<seed>.txt (term strings)
       scripts/explore/_local/out/hits.parquet       (final scan)
Writes docs/sdoh_map/precision_review.csv (IDs, turn numbers, labels; no text)

Labels: 1p = the speaker or someone they know experienced the barrier or need;
1g = stated as a present fact about the system or people in general;
2 = implied by a wish, proposal or hypothetical; 0 = not about the barrier.
A reviewed hit is kept only if it is still a candidate after the final lexicon
changes (same interview, turn, start offset and category).
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
REV = HERE / "_local" / "review"
OUT = HERE / "_local" / "out"
DOCS = HERE.parents[1] / "docs" / "sdoh_map"


def main():
    lx = yaml.safe_load((HERE / "lexicon.yaml").read_text(encoding="utf-8"))
    need = {b: v["requires_health_anchor"] for b, v in lx["barriers"].items()}
    ht = pd.read_parquet(OUT / "hits.parquet", columns=["id", "turn", "start", "barrier", "health_near", "term_key"])
    ht["cand"] = ~ht.barrier.map(need) | ht.health_near
    live = set(zip(ht.loc[ht.cand, "id"], ht.loc[ht.cand, "turn"], ht.loc[ht.cand, "start"], ht.loc[ht.cand, "barrier"]))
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
            rows.append(
                {
                    "barrier": barrier,
                    "lang": lang,
                    "seed": int(seed),
                    "k": int(k),
                    "id": r.id,
                    "turn": int(r.turn),
                    "seg": r.seg,
                    "term": terms.get(k, ""),
                    "label": labels[k],
                    "still_candidate": (r.id, int(r.turn), int(r.start), barrier) in live,
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(DOCS / "precision_review.csv", index=False)
    s = df[df.still_candidate].groupby(["barrier", "lang"]).label.value_counts().unstack(fill_value=0)
    print(s.to_string())
    print(len(df), "labels;", int(df.still_candidate.sum()), "still candidates")


if __name__ == "__main__":
    main()

"""Render the framework crosswalk and, when the project codebook exists,
draft a mapping from codebook codes to crosswalk categories and list the gaps.

    python3 -I scripts/explore/crosswalk.py

Reads  scripts/explore/frameworks.yaml, scripts/explore/lexicon.yaml,
       config/codebook.yaml (optional), docs/sdoh_map/tables/barrier_overall.csv
       (optional, written by report.py; used to rank gaps by frequency)
Writes docs/sdoh_map/crosswalk.md, docs/sdoh_map/codebook_gaps.md

The codebook mapping is a keyword draft for a person to check, not a decision.
"""

from __future__ import annotations

import csv
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DOCS = ROOT / "docs" / "sdoh_map"
CODEBOOK = ROOT / "config" / "codebook.yaml"
FIT = {"named": "named", "related": "related", "none": "-"}


def load():
    fw = yaml.safe_load((HERE / "frameworks.yaml").read_text(encoding="utf-8"))
    lx = yaml.safe_load((HERE / "lexicon.yaml").read_text(encoding="utf-8"))
    return fw, lx


def crosswalk_md(fw, lx) -> str:
    cw = fw["crosswalk"]
    rows = [
        "| Category | Kind | Healthy People 2030 | AHC HRSN tool | PRAPARE | Levesque 2013 |",
        "|---|---|---|---|---|---|",
    ]
    for b, m in cw.items():
        lab = lx["barriers"][b]["label"]
        kind = lx["barriers"][b]["kind"].replace("_", " ")
        cells = []
        for f in ("hp2030", "ahc", "prapare", "levesque"):
            fit, item = m[f]["fit"], m[f]["item"]
            cells.append(FIT[fit] if fit == "none" else f"{FIT[fit]}: {item}")
        rows.append(f"| {lab} (`{b}`) | {kind} | " + " | ".join(cells) + " |")
    cites = "\n".join(
        f"- **{c['short']}.** {c['full']}"
        + (f" Supporting: {c['supporting']}" if c.get("supporting") else "")
        + f" *Verification:* {c['verified']}."
        for c in fw["citations"].values()
    )
    ns = "\n".join(f"- {n['framework']}: {n['item']}. {n['reason']}." for n in fw["not_searched"])
    return (
        "# Framework crosswalk\n\n"
        "Each row is a barrier or social-need category used in the keyword search "
        "(`scripts/explore/lexicon.yaml`). *named* means the framework lists it as a "
        "domain, item or determinant; *related* means it falls under a broader one; "
        "- means the framework does not cover it.\n\n"
        + "\n".join(rows)
        + "\n\n## Framework items not searched\n\n"
        + ns
        + "\n\n## Sources\n\n"
        + cites
        + "\n"
    )


def _codes(cb) -> list[dict]:
    """Pull a flat list of codes out of an unknown codebook layout."""
    out = []

    def walk(node, parent=""):
        if isinstance(node, dict):
            ident = node.get("id") or node.get("code") or node.get("name") or node.get("key")
            text = " ".join(
                str(node.get(k, "")) for k in ("label", "name", "description", "definition", "include", "examples")
            )
            if ident and text.strip():
                out.append({"code": str(ident), "parent": parent, "text": f"{ident} {text}".lower()})
            for k, v in node.items():
                if isinstance(v, (dict, list)):
                    walk(v, str(ident or k))
        elif isinstance(node, list):
            for v in node:
                walk(v, parent)

    walk(cb)
    return out


def gaps_md(fw, lx) -> str:
    rates = {}
    bo = DOCS / "tables" / "barrier_overall.csv"
    if bo.exists():
        with bo.open() as f:
            for r in csv.DictReader(f):
                rates[r["barrier"]] = float(r["candidate_per_1000"])
    if not CODEBOOK.exists():
        return (
            "# Codebook gaps\n\n"
            "`config/codebook.yaml` was not in the repository when this ran, so no gap "
            "list against the codebook could be made. Run `python3 -I "
            "scripts/explore/crosswalk.py` after the codebook is committed; this file "
            "will then list each crosswalk category with the codebook codes that appear "
            "to cover it, and the categories no code covers, ranked by keyword "
            "candidate rate.\n"
        )
    cb = yaml.safe_load(CODEBOOK.read_text(encoding="utf-8"))
    codes = _codes(cb)
    rows = ["| Category | Candidate interviews per 1,000 | Codebook codes that mention it (draft) |", "|---|---:|---|"]
    gaps = []
    for b, m in fw["crosswalk"].items():
        hit = sorted({c["code"] for c in codes if any(s in c["text"] for s in m["synonyms"])})
        rate = rates.get(b, float("nan"))
        rows.append(f"| {lx['barriers'][b]['label']} | {rate:.1f} | {', '.join(hit) or '**none (gap)**'} |")
        if not hit:
            gaps.append((rate, b))
    gaps.sort(reverse=True)
    gl = "\n".join(f"{i}. {lx['barriers'][b]['label']} (`{b}`): {r:.1f} per 1,000" for i, (r, b) in enumerate(gaps, 1))
    return (
        "# Codebook gaps\n\n"
        f"Read {len(codes)} codes from `config/codebook.yaml`. Matching is by keyword "
        "overlap between each code's text and the category synonyms in "
        "`frameworks.yaml`; check every row by hand.\n\n"
        + "\n".join(rows)
        + "\n\n## Gaps ranked by keyword candidate rate\n\n"
        + (gl or "No category lacks a matching code.")
        + "\n"
    )


def main():
    fw, lx = load()
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "crosswalk.md").write_text(crosswalk_md(fw, lx), encoding="utf-8")
    (DOCS / "codebook_gaps.md").write_text(gaps_md(fw, lx), encoding="utf-8")
    print("wrote", DOCS / "crosswalk.md", "and", DOCS / "codebook_gaps.md")


if __name__ == "__main__":
    main()

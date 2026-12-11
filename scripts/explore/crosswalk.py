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


META_KEYS = {"version", "unit", "population", "levesque_ability", "definition"}


def _codes(cb) -> list[dict]:
    """Flat list of codes from codebook YAML.

    Handles `name: description` pairs (v1.1 subcodes, ai_role, outcome,
    failure_type) and `name: {definition: ...}` blocks (v1.1 binary fields).
    Derived lists (barrier_kind) are skipped.
    """
    out = []

    def walk(node, path):
        if not isinstance(node, dict):
            return
        for k, v in node.items():
            if k in META_KEYS:
                continue
            if isinstance(v, str):
                out.append({"code": str(k), "section": "/".join(path), "text": f"{k} {v}".lower()})
            elif isinstance(v, dict) and isinstance(v.get("definition"), str):
                out.append({"code": str(k), "section": "/".join(path), "text": f"{k} {v['definition']}".lower()})
            elif isinstance(v, dict):
                walk(v, path + [str(k)])

    walk(cb, [])
    return out


def _coder_sample_counts() -> tuple[dict, int]:
    """Keyword candidates per category inside data/sample_ids_coder.txt, if present."""
    ids_path = ROOT / "data" / "sample_ids_coder.txt"
    idx_path = DOCS / "interview_index.csv.gz"
    if not (ids_path.exists() and idx_path.exists()):
        return {}, 0
    import pandas as pd

    ids = set(ids_path.read_text(encoding="utf-8").split())
    idx = pd.read_csv(idx_path, dtype={"id": str}, keep_default_na=False)
    s = idx[idx.id.isin(ids)]
    return {c[2:]: int((s[c] != "").sum()) for c in s.columns if c.startswith("b_")}, len(s)


def gaps_md(fw, lx) -> str:
    rows_overall = {}
    bo = DOCS / "tables" / "barrier_overall.csv"
    if bo.exists():
        with bo.open() as f:
            for r in csv.DictReader(f):
                rows_overall[r["barrier"]] = r
    if not CODEBOOK.exists():
        return (
            "# Codebook gaps\n\n"
            "`config/codebook.yaml` was not in the repository when this ran, so no gap "
            "list against the codebook could be made.\n"
        )
    cb = yaml.safe_load(CODEBOOK.read_text(encoding="utf-8"))
    codes = _codes(cb)
    cmap_path = HERE / "codebook_map.yaml"
    cmap = yaml.safe_load(cmap_path.read_text(encoding="utf-8")) if cmap_path.exists() else {"map": {}, "scope": {}}
    version = cb.get("version", "unknown")
    if cmap.get("codebook_version") and cmap["codebook_version"] != version:
        warn = (f"\n**Warning:** `codebook_map.yaml` was reviewed against {cmap['codebook_version']}, "
                f"but the codebook is now {version}. Review the map before using it.\n")
    else:
        warn = ""
    n_en = 93372
    samp, n_samp = _coder_sample_counts()
    barrier_codes = [c for c in codes if c["section"].startswith("dimensions/")]
    sections = {}
    for c in codes:
        sections.setdefault(c["section"].split("/")[0] or "(top)", 0)
        sections[c["section"].split("/")[0] or "(top)"] += 1

    def stated(b):
        r = rows_overall.get(b)
        if not r or not r.get("est_stated_en"):
            return float("nan"), float("nan"), float("nan")
        return tuple(1000 * float(r[k]) / n_en for k in ("est_stated_en", "est_stated_en_low", "est_stated_en_high"))

    # table 1: codebook barrier subcodes
    t1 = ["| Codebook dimension | Code | Keyword categories (reviewed map) | Keyword draft (synonym overlap) |", "|---|---|---|---|"]
    for c in barrier_codes:
        dim = c["section"].split("/")[1]
        rev = [f"{b} ({e['fit']})" for b, ents in cmap["map"].items() for e in ents if e["code"] == c["code"]]
        draft = sorted(b for b, m in fw["crosswalk"].items() if any(s in c["text"] for s in m["synonyms"]))
        t1.append(f"| {dim} | `{c['code']}` | {', '.join(rev) or '**none**'} | {', '.join(draft) or '-'} |")
    # table 2: categories
    t2 = ["| Category | Codebook codes (reviewed) | Scope | Candidates per 1,000 (all) | Candidates in coder sample (of "
          f"{n_samp:,}) | Stated per 1,000 English, PROVISIONAL (95% CI) |", "|---|---|---|---:|---:|---:|"]
    gaps_in, gaps_out = [], []
    for b in fw["crosswalk"]:
        ents = cmap["map"].get(b, [])
        codes_txt = ", ".join(f"`{e['code']}` ({e['fit']})" for e in ents) or "-"
        joint = b in cmap.get("jointly_full", [])
        full = joint or any(e["fit"] == "full" for e in ents)
        scope = ("covered jointly" if joint else "covered") if full else cmap["scope"].get(b, "in_scope_gap").replace("_", " ")
        r = rows_overall.get(b, {})
        est, lo, hi = stated(b)
        t2.append(f"| {lx['barriers'][b]['label']} | {codes_txt} | {scope} | {float(r.get('candidate_per_1000', 'nan')):.1f} | "
                  f"{samp.get(b, 0)} | {est:.1f} ({lo:.1f} to {hi:.1f}) |")
        if not full:
            (gaps_out if scope.startswith("social need") else gaps_in).append((est, b, scope, samp.get(b, 0)))
    gaps_in.sort(reverse=True)
    gaps_out.sort(reverse=True)
    gl_in = "\n".join(f"{i}. {lx['barriers'][b]['label']} (`{b}`, {sc}): {e:.1f} per 1,000 English interviews; "
                       f"{k} keyword candidates in the coder sample" for i, (e, b, sc, k) in enumerate(gaps_in, 1))
    gl_out = "\n".join(f"{i}. {lx['barriers'][b]['label']} (`{b}`): {e:.1f} per 1,000 English interviews; "
                        f"{k} keyword candidates in the coder sample" for i, (e, b, sc, k) in enumerate(gaps_out, 1))
    mapped_full = {e["code"] for ents in cmap["map"].values() for e in ents if e["fit"] == "full"}
    mapped_any = {e["code"] for ents in cmap["map"].values() for e in ents}
    partial_only = [c["code"] for c in barrier_codes if c["code"] in mapped_any and c["code"] not in mapped_full]
    unmapped = [c["code"] for c in barrier_codes if c["code"] not in mapped_any]
    labels = "\n".join(f"- `{k}`: {v}" for k, v in cmap.get("labels", {}).items())
    sec = ", ".join(f"{k} {v}" for k, v in sections.items())
    return f"""# Codebook gaps

Codebook: `config/codebook.yaml`, version `{version}`. Codes read: {len(codes)} ({sec}).
Generated by `scripts/explore/crosswalk.py` from the reviewed map in
`scripts/explore/codebook_map.yaml` (a hand judgment, not a test result).
{warn}
"Stated" rates multiply English keyword candidates by strict precision from the
hand check. **Every precision-based number here is provisional: one model
labeller (the Claude session that built the map), no human check.** The blind
re-label file is `precision_relabel_blind.csv`.

## Codebook barrier codes and the keyword categories that cover them

{chr(10).join(t1)}

Codes that keyword search covers only in part: {', '.join(f'`{c}`' for c in partial_only) or 'none'}.
Codes with no keyword category: {', '.join(f'`{c}`' for c in unmapped) or 'none'}.

## Keyword categories and the codebook

{chr(10).join(t2)}

## Gaps inside the codebook's scope (barriers to care with no full code), ranked

{gl_in or 'None.'}

## Social needs outside the codebook's scope, ranked

The codebook codes barriers to care (Levesque et al. 2013). These AHC and
PRAPARE domains are not barriers to care in that sense, so their absence is by
design; they are listed for completeness.

{gl_out or 'None.'}

## Codebook fields that match the hand-check labels

{labels}
"""


def main():
    fw, lx = load()
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "crosswalk.md").write_text(crosswalk_md(fw, lx), encoding="utf-8")
    (DOCS / "codebook_gaps.md").write_text(gaps_md(fw, lx), encoding="utf-8")
    print("wrote", DOCS / "crosswalk.md", "and", DOCS / "codebook_gaps.md")


if __name__ == "__main__":
    main()

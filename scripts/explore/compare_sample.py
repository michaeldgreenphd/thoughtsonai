"""Compare a coded sample of interview IDs with the full public set.

    python3 -I scripts/explore/compare_sample.py --ids path/to/sample_ids.csv
    python3 -I scripts/explore/compare_sample.py --ids sample.txt --out docs/sdoh_map/sample_comparison.md

--ids is a CSV with an `id` column, or a text file with one ID per line.
Reads docs/sdoh_map/interview_index.csv.gz (IDs and derived flags only).

For each field the table gives the share in the sample, the share in the full
set, the difference in percentage points, Cohen's h, and z = difference divided
by the standard error a simple random sample of the same size would have.
Many rows are tested, so expect about 1 in 20 rows with |z| > 2 by chance. If
the sample was drawn on purpose from a subset (for example health-relevant
interviews), differences on the fields used to draw it are by design.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
INDEX = ROOT / "docs" / "sdoh_map" / "interview_index.csv.gz"


def read_ids(path: Path) -> list[str]:
    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path, dtype=str)
        col = "id" if "id" in df.columns else df.columns[0]
        return df[col].dropna().str.strip().tolist()
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def rows_for(name, full_flag, samp_flag, n):
    pf, ps = full_flag.mean(), samp_flag.mean()
    se = math.sqrt(pf * (1 - pf) / n) if 0 < pf < 1 else float("nan")
    h = 2 * math.asin(math.sqrt(ps)) - 2 * math.asin(math.sqrt(pf))
    return {"field": name, "sample_pct": 100 * ps, "full_pct": 100 * pf, "diff_pp": 100 * (ps - pf), "cohen_h": h,
            "z_vs_random_sample": (ps - pf) / se if se and se == se and se > 0 else float("nan")}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ids", required=True, type=Path)
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()
    idx = pd.read_csv(INDEX, dtype={"id": str}, keep_default_na=False)
    ids = read_ids(a.ids)
    found = idx.id.isin(set(ids))
    missing = len(set(ids) - set(idx.id))
    s = idx[found]
    n = len(s)
    if n == 0:
        raise SystemExit("none of the IDs are in the index")
    out = []
    top_lang = idx.language.value_counts().index[:13]
    for v in list(top_lang) + ["(other)"]:
        f = idx.language.isin(top_lang) == False if v == "(other)" else idx.language == v  # noqa: E712
        out.append(rows_for(f"language = {v}", f, f[found], n))
    top_c = idx.country.value_counts().index[:20]
    for v in list(top_c) + ["(other)"]:
        f = idx.country.isin(top_c) == False if v == "(other)" else idx.country == v  # noqa: E712
        out.append(rows_for(f"country = {v}", f, f[found], n))
    for v in ["none", "low", "medium", "high"]:
        f = idx.health_relevance == v
        out.append(rows_for(f"health relevance = {v}", f, f[found], n))
    for v in ["main", "other", ""]:
        f = idx.tag_q6_health_care == v
        out.append(rows_for(f"Q6 health care tag = {v or 'none'}", f, f[found], n))
    f = idx.n_barriers > 0
    out.append(rows_for("any barrier candidate", f, f[found], n))
    for c in [c for c in idx.columns if c.startswith("b_")]:
        f = idx[c] != ""
        out.append(rows_for(f"candidate: {c[2:]}", f, f[found], n))
    for c in ["any_content_warning", "cw_suicide_self_harm", "cw_violence_abuse", "cw_mental_health_crisis"]:
        f = idx[c].astype(int) == 1
        out.append(rows_for(c, f, f[found], n))
    for v in ["q6_q7_q8", "q6_q7", "q6_only", "none"]:
        f = idx.seg_status == v
        out.append(rows_for(f"segmentation = {v}", f, f[found], n))
    df = pd.DataFrame(out)
    head = (
        f"# Coded sample compared with the full public set\n\n"
        f"Sample IDs given: {len(ids):,}; found in the index: {n:,}; not found: {missing:,}. "
        f"Full set: {len(idx):,} interviews.\n\n"
        "z is the difference divided by the standard error of a simple random sample of the "
        "same size. Rows with |z| > 2 are marked; about 1 in 20 rows would be marked by chance.\n\n"
    )
    lines = ["| Field | Sample % | Full % | Diff (pp) | Cohen's h | z | |", "|---|---:|---:|---:|---:|---:|---|"]
    for r in df.itertuples():
        mark = "**" if r.z_vs_random_sample == r.z_vs_random_sample and abs(r.z_vs_random_sample) > 2 else ""
        lines.append(f"| {r.field} | {r.sample_pct:.1f} | {r.full_pct:.1f} | {r.diff_pp:+.1f} | {r.cohen_h:+.2f} | {r.z_vs_random_sample:+.1f} | {mark} |")
    text = head + "\n".join(lines) + "\n"
    if a.out:
        a.out.write_text(text, encoding="utf-8")
        df.to_csv(a.out.with_suffix(".csv"), index=False, float_format="%.4f")
        print("wrote", a.out)
    else:
        print(text)


if __name__ == "__main__":
    main()

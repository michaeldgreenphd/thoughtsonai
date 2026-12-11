"""Compare a list of interview IDs with a reference set, field by field.

    python3 -I scripts/explore/compare_sample.py --ids data/sample_ids_coder.txt \
        --out docs/sdoh_map/sample_comparison_coder.md
    python3 -I scripts/explore/compare_sample.py --ids data/sample_ids_blind200.txt \
        --reference-ids data/sample_ids_coder.txt --out docs/sdoh_map/sample_comparison_blind200_vs_coder.md
    python3 -I scripts/explore/compare_sample.py --ids data/sample_ids_coder.txt --reference health_proxy

--ids          CSV with an `id` column, or a text file with one ID per line.
--reference    `all` (default): every interview in the index.
               `health_proxy`: interviews with health_score >= 1 (any health-care
               keyword turn or any health tag). This only approximates the
               project's HEALTH filter, which is defined elsewhere.
--reference-ids  use the interviews in this ID file as the reference instead.

Reads docs/sdoh_map/interview_index.csv.gz (IDs and derived flags only).

For each field: share in the sample, share in the reference, difference in
percentage points, Cohen's h, and z = difference / standard error of a simple
random sample of the same size from the reference (with a finite-population
correction when the sample lies inside the reference). p-values are exact and
two-sided: hypergeometric when the sample lies inside a reference of under
100,000 interviews, binomial otherwise. They are Holm-adjusted across all rows. "differs" = Holm-adjusted p < 0.05;
"nominal" = unadjusted p < 0.05 only (expect about 1 row in 20 by chance).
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


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=lambda i: (math.isnan(ps[i]), ps[i]))
    m = sum(1 for p in ps if not math.isnan(p))
    adj = [float("nan")] * len(ps)
    running = 0.0
    for rank, i in enumerate(order):
        if math.isnan(ps[i]):
            continue
        running = max(running, min(1.0, (m - rank) * ps[i]))
        adj[i] = running
    return adj


def _lpmf_binom(k, n, p):
    if p <= 0:
        return 0.0 if k == 0 else float("-inf")
    if p >= 1:
        return 0.0 if k == n else float("-inf")
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(p) + (n - k) * math.log1p(-p)


def _lpmf_hyper(k, N, K, n):
    if k < max(0, n - (N - K)) or k > min(n, K):
        return float("-inf")
    lc = lambda a, b: math.lgamma(a + 1) - math.lgamma(b + 1) - math.lgamma(a - b + 1)
    return lc(K, k) + lc(N - K, n - k) - lc(N, n)


def exact_p(x, n, pr, N=None, K=None):
    """Two-sided exact p: sum of outcome probabilities no larger than the observed one."""
    if N is not None:
        lp = [_lpmf_hyper(k, N, K, n) for k in range(n + 1)]
    else:
        lp = [_lpmf_binom(k, n, pr) for k in range(n + 1)]
    obs = lp[x]
    return min(1.0, sum(math.exp(v) for v in lp if v <= obs + 1e-9))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ids", type=Path, help="required unless --plot is given")
    ap.add_argument("--plot", type=Path, default=None,
                    help="draw the language and keyword figure from the sample_comparison_*.csv files and exit")
    ap.add_argument("--reference", choices=["all", "health_proxy"], default="all")
    ap.add_argument("--reference-ids", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()
    if a.plot:
        plot(a.plot)
        return
    if not a.ids:
        ap.error("--ids is required")
    idx = pd.read_csv(INDEX, dtype={"id": str}, keep_default_na=False)
    ids = read_ids(a.ids)
    in_s = idx.id.isin(set(ids))
    missing = len(set(ids) - set(idx.id))
    if a.reference_ids:
        in_r = idx.id.isin(set(read_ids(a.reference_ids)))
        ref_name = f"the {int(in_r.sum()):,} interviews in `{a.reference_ids.name}`"
    elif a.reference == "health_proxy":
        in_r = idx.health_score >= 1
        ref_name = f"the health proxy ({int(in_r.sum()):,} interviews with health_score >= 1)"
    else:
        in_r = pd.Series(True, index=idx.index)
        ref_name = f"all {len(idx):,} public interviews"
    s, r = idx[in_s], idx[in_r]
    n, N = len(s), len(r)
    if n == 0:
        raise SystemExit("none of the IDs are in the index")
    inside = bool((in_s & in_r).sum() == n)
    fpc = (N - n) / (N - 1) if inside and N > 1 else 1.0

    fields = []  # (group, label, boolean Series over idx)
    top_lang = idx.language.value_counts().index[:13]
    for v in top_lang:
        fields.append(("language", v, idx.language == v))
    fields.append(("language", "(other)", ~idx.language.isin(top_lang)))
    top_c = idx.country.value_counts().index[:20]
    for v in top_c:
        fields.append(("country", v, idx.country == v))
    fields.append(("country", "(other)", ~idx.country.isin(top_c)))
    for v in ["none", "low", "medium", "high"]:
        fields.append(("health relevance", v, idx.health_relevance == v))
    for v, lab in [("main", "main"), ("other", "other"), ("", "none")]:
        fields.append(("Q6 health care tag", lab, idx.tag_q6_health_care == v))
    fields.append(("health tag in another question", "yes", idx.tag_health_other_q != ""))
    fields.append(("keyword candidate", "any category", idx.n_barriers > 0))
    for c in [c for c in idx.columns if c.startswith("b_")]:
        fields.append(("keyword candidate", c[2:], idx[c] != ""))
    for c in ["any_content_warning", "cw_suicide_self_harm", "cw_violence_abuse", "cw_mental_health_crisis"]:
        fields.append(("content warning", c, idx[c].astype(int) == 1))
    med = idx.user_chars.median()
    fields.append(("length", "participant text above the full-set median", idx.user_chars > med))
    for v in ["q6_q7_q8", "q6_q7", "q6_only", "none"]:
        fields.append(("segmentation", v, idx.seg_status == v))

    rows = []
    use_hyper = inside and N < 100000
    for g, lab, f in fields:
        x = int(f[in_s].sum())
        ps_, pr_ = x / n, f[in_r].mean()
        se = math.sqrt(pr_ * (1 - pr_) / n * fpc) if 0 < pr_ < 1 else float("nan")
        z = (ps_ - pr_) / se if se == se and se > 0 else float("nan")
        p = exact_p(x, n, pr_, N, int(f[in_r].sum())) if use_hyper else exact_p(x, n, pr_)
        h = 2 * math.asin(math.sqrt(ps_)) - 2 * math.asin(math.sqrt(pr_))
        rows.append({"group": g, "field": lab, "sample_n": int(f[in_s].sum()), "sample_pct": 100 * ps_,
                     "reference_pct": 100 * pr_, "diff_pp": 100 * (ps_ - pr_), "cohen_h": h, "z": z, "p": p})
    df = pd.DataFrame(rows)
    df["p_holm"] = holm(df.p.tolist())
    df["flag"] = ["differs" if q < 0.05 else ("nominal" if pv < 0.05 else "") for q, pv in zip(df.p_holm, df.p)]

    diff = df[df.flag == "differs"].sort_values("p_holm")
    summary = "\n".join(
        f"- {r.group}: {r.field}: {r.sample_pct:.1f}% in the sample against {r.reference_pct:.1f}% "
        f"({r.diff_pp:+.1f} points, h = {r.cohen_h:+.2f})" for r in diff.itertuples()
    ) or "- None after Holm adjustment."
    head = (
        "# Sample compared with a reference set\n\n"
        f"Sample: `{a.ids.name}`, {len(ids):,} IDs, {n:,} found in the index, {missing:,} not found.  \n"
        f"Reference: {ref_name}.  \n"
        f"Finite-population correction: {'applied (sample lies inside the reference)' if inside and fpc < 0.999 else 'not needed'}.\n\n"
        "Keyword candidates are keyword matches, not codes. Generated by "
        "`scripts/explore/compare_sample.py`.\n\n"
        f"## Fields that differ (Holm-adjusted p < 0.05)\n\n{summary}\n\n## All fields\n\n"
    )
    lines = ["| Group | Field | Sample n | Sample % | Reference % | Diff (pp) | Cohen's h | z | Holm p | |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in df.itertuples():
        lines.append(f"| {r.group} | {r.field} | {r.sample_n} | {r.sample_pct:.1f} | {r.reference_pct:.1f} | "
                     f"{r.diff_pp:+.1f} | {r.cohen_h:+.2f} | {r.z:+.1f} | {r.p_holm:.3f} | {r.flag} |")
    text = head + "\n".join(lines) + "\n"
    if a.out:
        a.out.write_text(text, encoding="utf-8")
        df.to_csv(a.out.with_suffix(".csv"), index=False, float_format="%.4f")
        print("wrote", a.out.relative_to(ROOT) if a.out.is_absolute() else a.out)
    print(f"\n{a.ids.name} vs {ref_name}: {len(diff)} fields differ (Holm), "
          f"{int((df.flag == 'nominal').sum())} nominal only, of {len(df)}")
    for r in diff.itertuples():
        print(f"  {r.group}: {r.field}: {r.sample_pct:.1f}% vs {r.reference_pct:.1f}% (h {r.cohen_h:+.2f}, Holm p {r.p_holm:.3g})")


def plot(path: Path):
    """Dot plot: full set, health proxy, coder sample and triple-coded sample."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import yaml

    d = ROOT / "docs" / "sdoh_map"
    full = pd.read_csv(d / "sample_comparison_coder.csv")
    prox = pd.read_csv(d / "sample_comparison_coder_vs_health_proxy.csv")
    blind = pd.read_csv(d / "sample_comparison_blind200.csv")
    bvc = pd.read_csv(d / "sample_comparison_blind200_vs_coder.csv")
    lx = yaml.safe_load((ROOT / "scripts" / "explore" / "lexicon.yaml").read_text(encoding="utf-8"))
    names = {"en": "English", "es": "Spanish", "pt": "Portuguese", "ja": "Japanese", "fr": "French", "de": "German",
             "ko": "Korean", "it": "Italian", "ru": "Russian", "zh": "Chinese", "id": "Indonesian", "ar": "Arabic",
             "tr": "Turkish", "(other)": "Other languages"}
    flagged = set()
    for t in (full, prox, blind, bvc):
        flagged |= set(t.loc[(t.group == "keyword candidate") & (t.flag == "differs"), "field"])
    kw = ["any category"] + sorted(flagged - {"any category"})
    panels = [("language", list(full[full.group == "language"].field), lambda f: names.get(f, f)),
              ("keyword candidate", kw, lambda f: "Any keyword category" if f == "any category" else lx["barriers"][f]["label"])]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, axes = plt.subplots(2, 1, figsize=(6.8, 0.26 * (len(panels[0][1]) + len(panels[1][1])) + 2.2),
                             gridspec_kw={"height_ratios": [len(panels[0][1]), len(panels[1][1])], "hspace": 0.35})
    styles = [("Full set", full, "reference_pct", dict(s=26, color="#9a9a9a")),
              ("Health proxy", prox, "reference_pct", dict(s=30, facecolor="white", edgecolor="#9a9a9a", linewidth=1.1)),
              ("Coder 2,500", full, "sample_pct", dict(s=26, color="#257de0")),
              ("Triple-coded 200", blind, "sample_pct", dict(s=34, facecolor="white", edgecolor="#257de0", linewidth=1.2))]
    for ax, (group, fields, lab) in zip(axes, panels):
        y = list(range(len(fields)))[::-1]
        pmax = max(t[(t.group == group) & (t.field.isin(fields))][col].max() for _, t, col, _ in styles)
        for yi, f in zip(y, fields):
            vals = [t[(t.group == group) & (t.field == f)][col].iloc[0] for _, t, col, _ in styles]
            ax.plot([min(vals), max(vals)], [yi, yi], color="#e6e6e6", lw=1, zorder=1)
            for (name, t, col, st), v in zip(styles, vals):
                ax.scatter([v], [yi], zorder=3, **st)
            ax.text(max(vals) + pmax * 0.035, yi, f"{vals[2]:.1f}", va="center", fontsize=7, color="#666666")
        ax.set_yticks(y)
        ax.set_ylim(-0.7, len(fields) - 0.4)
        ax.set_xlim(-pmax * 0.02, pmax * 1.12)
        ax.set_yticklabels([lab(f) for f in fields])
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color("#b3b3b3")
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", colors="#666666", labelsize=7)
        ax.set_xlabel("percent of interviews", fontsize=7.5, color="#666666")
    axes[0].set_title("Coded samples compared with the full set and a health proxy", loc="left", fontsize=9.5, pad=22)
    x0 = 0.0
    for name, _, _, st in styles:
        axes[0].scatter([], [], label=name, **st)
    axes[0].legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False, fontsize=7.5, handletextpad=0.3, columnspacing=1.2)
    fig.text(0.0, -0.01, "Number beside each row: coder sample percent. Keyword panel shows categories that differ in at least one comparison.\n"
             "Health proxy: interviews with any health keyword turn or health tag; it only approximates the project's HEALTH filter.",
             fontsize=7, color="#666666", ha="left", va="top")
    fig.savefig(path)
    plt.close(fig)
    print("wrote", path)


if __name__ == "__main__":
    main()

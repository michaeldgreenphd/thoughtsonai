"""Aggregate keyword hits into tables, figures and the interview index.

    python3 -I scripts/explore/report.py

Reads  scripts/explore/_local/out/{interviews,hits}.parquet (from lexscan.py scan)
       scripts/explore/lexicon.yaml, scripts/explore/frameworks.yaml
       scripts/explore/_local/relabel/model_labels_hidden.csv (the model's precision
           labels; gitignored, never committed)
       docs/sdoh_map/relabel/precision_relabel_blind.csv (human labels, once filled)
Writes docs/sdoh_map/tables/*.csv, docs/sdoh_map/figures/*.png,
       docs/sdoh_map/interview_index.csv.gz, docs/sdoh_map/results.md

Every output holds interview IDs, counts and lexicon terms only. No interview
text leaves _local/.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "_local" / "out"
DOCS = ROOT / "docs" / "sdoh_map"
TAB = DOCS / "tables"
FIG = DOCS / "figures"

INK = "#191919"
INK2 = "#666666"
FAINT = "#b3b3b3"
BLUE = "#257de0"

BRIEF_GAPS = ["language_access", "digital_access", "immigration_status", "caregiving", "distrust_discrimination"]
LANG_NAMES = {
    "en": "English", "es": "Spanish", "pt": "Portuguese", "ja": "Japanese", "fr": "French", "de": "German",
    "ko": "Korean", "it": "Italian", "ru": "Russian", "zh": "Chinese", "id": "Indonesian", "ar": "Arabic", "tr": "Turkish",
}
OUTSIDE = ("pre", "q7", "q8p")


def style():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "axes.grid": False,
            "xtick.bottom": False,
            "xtick.labelbottom": False,
            "ytick.left": False,
            "ytick.color": INK,
            "text.color": INK,
            "figure.dpi": 100,
            "savefig.dpi": 200,
            "savefig.bbox": "tight",
            "savefig.facecolor": "white",
        }
    )


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0, c - h), min(1, c + h)


def load():
    lx = yaml.safe_load((HERE / "lexicon.yaml").read_text(encoding="utf-8"))
    fw = yaml.safe_load((HERE / "frameworks.yaml").read_text(encoding="utf-8"))
    iv = pd.read_parquet(OUT / "interviews.parquet")
    ht = pd.read_parquet(OUT / "hits.parquet")
    terms = pd.read_csv(OUT / "terms.csv")
    return lx, fw, iv, ht, terms


def candidates(lx, ht):
    need = {b: v["requires_health_anchor"] for b, v in lx["barriers"].items()}
    ht = ht.copy()
    # main rule: a health term within the proximity window; loose rule: same turn
    ht["cand"] = ~ht.barrier.map(need) | ht.health_near
    ht["cand_loose"] = ~ht.barrier.map(need) | ht.health_turn
    return ht


def per_interview(ht, iv, barriers):
    """Location of candidate hits per interview and barrier: q6, out, both, unseg."""
    c = ht[ht.cand]
    segd = set(iv.loc[iv.q7_turn.notna(), "id"])
    g = c.groupby(["id", "barrier"]).seg.agg(lambda s: set(s))

    def loc(row_id, segs):
        if row_id not in segd:
            return "unseg"
        q6 = "q6" in segs
        out = bool(segs & set(OUTSIDE))
        return "both" if q6 and out else ("q6" if q6 else ("out" if out else "unseg"))

    recs = [(k[0], k[1], loc(k[0], v)) for k, v in g.items()]
    locs = pd.DataFrame(recs, columns=["id", "barrier", "loc"])
    wide = locs.pivot(index="id", columns="barrier", values="loc").reindex(columns=barriers)
    return wide


def health_relevance(iv):
    score = (
        iv.health_turns.clip(upper=5)
        + 2 * (iv.tag_q6_health_care == "main")
        + 1 * (iv.tag_q6_health_care == "other")
        + 1 * (iv.tag_health_other_q != "")
    )
    tier = pd.cut(score, [-1, 0, 1, 3, 100], labels=["none", "low", "medium", "high"])
    return score, tier.astype(str)


# --------------------------------------------------------------------------
# Tables
# --------------------------------------------------------------------------


RELABEL = DOCS / "relabel"
HIDDEN_LABELS = HERE / "_local" / "relabel" / "model_labels_hidden.csv"  # gitignored, not in the repo


def codebook_status(barriers):
    """Category -> status against config/codebook.yaml via scripts/explore/codebook_map.yaml."""
    path = HERE / "codebook_map.yaml"
    if not path.exists() or not (ROOT / "config" / "codebook.yaml").exists():
        return {b: "" for b in barriers}
    cm = yaml.safe_load(path.read_text(encoding="utf-8"))
    out = {}
    for b in barriers:
        ents = cm["map"].get(b, [])
        if b in cm.get("jointly_full", []):
            out[b] = "covered jointly"
        elif any(e["fit"] == "full" for e in ents):
            out[b] = "covered"
        else:
            out[b] = cm.get("scope", {}).get(b, "in_scope_gap").replace("_", " ")
    return out
PROVISIONAL = "PROVISIONAL: one model labeller, no human check"
CB_STATUS: dict = {}


def _kappa(a, b):
    a, b = list(a), list(b)
    n = len(a)
    if n == 0:
        return float("nan")
    cats = sorted(set(a) | set(b))
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def precision_table(lx):
    """Strict = 1p or 1g; lenient adds 2 (implied); personal = 1p among strict.

    Uses the model's labels (HIDDEN_LABELS, in the gitignored _local folder) until every item in
    relabel/precision_relabel_blind.csv has a human label; then uses the human
    labels, with or without the model's file. Agreement is written whenever any
    human label exists and the model's file is present.
    Returns (table, source) where source is "model", "human" or "none".
    """
    hidden = HIDDEN_LABELS
    blind = RELABEL / "precision_relabel_blind.csv"
    if not hidden.exists():
        # without the model's labels, use the human labels if every item has one
        if not blind.exists():
            return pd.DataFrame(), "none"
        b = pd.read_csv(blind, dtype=str, keep_default_na=False)
        if (b.label.str.strip() == "").any():
            return pd.DataFrame(), "none"
        m = b.rename(columns={"category": "barrier"})
        source = "human"
    else:
        m = pd.read_csv(hidden, dtype={"model_label": str})
        m = m[m.still_candidate].copy()
        m["label"] = m.model_label
        source = "model"
    if hidden.exists() and blind.exists():
        b = pd.read_csv(blind, dtype=str, keep_default_na=False)
        filled = b[b.label.str.strip() != ""]
        if len(filled):
            j = m.merge(filled[["item", "label"]].astype({"item": int}), on="item", suffixes=("_model", "_human"))
            strict = lambda s: s.isin(["1p", "1g"])
            agree = pd.DataFrame([{
                "n_items": len(j),
                "kappa_4_labels": _kappa(j.label_human, j.label_model),
                "kappa_strict_yes_no": _kappa(strict(j.label_human), strict(j.label_model)),
                "raw_agreement_4_labels": (j.label_human == j.label_model).mean(),
            }])
            agree.to_csv(TAB / "relabel_agreement.csv", index=False, float_format="%.3f")
            if len(filled) == len(b):
                m = m.drop(columns="label").merge(filled[["item", "label"]].astype({"item": int}), on="item")
                source = "human"
    m["grp"] = np.where(m.lang == "en", "en", "other")
    rows = []
    for (bb, grp), g in m.groupby(["barrier", "grp"]):
        n = len(g)
        k = int(g.label.isin(["1p", "1g"]).sum())
        kl = int(g.label.isin(["1p", "1g", "2"]).sum())
        kp = int((g.label == "1p").sum())
        p, lo, hi = wilson(k, n)
        pl, llo, lhi = wilson(kl, n)
        rows.append({"barrier": bb, "lang": grp, "langs": ",".join(sorted(g.lang.unique())), "n_reviewed": n,
                     "n_strict": k, "n_lenient": kl, "n_personal": kp,
                     "precision": p, "ci_low": lo, "ci_high": hi,
                     "precision_lenient": pl, "lenient_low": llo, "lenient_high": lhi,
                     "personal_share_of_strict": kp / k if k else np.nan, "source": source,
                     "status": "PROVISIONAL" if source == "model" else "human-labelled"})
    return pd.DataFrame(rows), source


def barrier_overall(lx, iv, ht, wide, prec):
    N = len(iv)
    segd = iv.q7_turn.notna()
    # baselines: share of turns outside Q6 among segmented interviews
    ut = iv.loc[segd, [f"user_turns_{s}" for s in ("pre", "q6", "q7", "q8p")]].sum()
    hb = iv.loc[segd, [f"health_turns_{s}" for s in ("pre", "q6", "q7", "q8p")]].sum()
    base_all = 1 - ut["user_turns_q6"] / ut.sum()
    base_health = 1 - hb["health_turns_q6"] / hb.sum()
    rows = []
    for b, meta in lx["barriers"].items():
        h = ht[ht.barrier == b]
        c = h[h.cand]
        cs = c[c.id.isin(iv.loc[segd, "id"])]
        # one row per candidate turn: a turn with several matching terms counts once,
        # so the shares below are comparable with the turn-based baselines
        ct = cs.drop_duplicates(["id", "turn"])
        col = wide[b] if b in wide else pd.Series(dtype=object)
        n_c = int(col.notna().sum())
        locs = col.value_counts()
        n_seg = int(locs.get("q6", 0) + locs.get("out", 0) + locs.get("both", 0))
        turn_out = (ct.seg.isin(OUTSIDE)).sum() / max(1, len(ct))
        pr = prec[(prec.barrier == b) & (prec.lang == "en")] if len(prec) else pd.DataFrame()
        po = prec[(prec.barrier == b) & (prec.lang == "other")] if len(prec) else pd.DataFrame()
        en_ids = set(iv.loc[iv.language == "en", "id"])
        n_c_en = int(col[col.index.isin(en_ids)].notna().sum()) if len(col) else 0
        rows.append(
            {
                "barrier": b,
                "label": meta["label"],
                "kind": meta["kind"],
                "requires_health_anchor": meta["requires_health_anchor"],
                "raw_interviews": int(h.id.nunique()),
                "candidate_loose_interviews": int(h[h.cand_loose].id.nunique()),
                "candidate_interviews": n_c,
                "candidate_per_1000": 1000 * n_c / N,
                "cand_q6_only": int(locs.get("q6", 0)),
                "cand_outside_only": int(locs.get("out", 0)),
                "cand_both": int(locs.get("both", 0)),
                "share_interviews_outside_only": locs.get("out", 0) / n_seg if n_seg else np.nan,
                "share_turns_outside_q6": turn_out,
                "baseline_turns_outside_q6": base_health if meta["requires_health_anchor"] else base_all,
                "turns_pre_q6": int((ct.seg == "pre").sum()),
                "turns_q6": int((ct.seg == "q6").sum()),
                "turns_q7": int((ct.seg == "q7").sum()),
                "turns_q8_q9": int((ct.seg == "q8p").sum()),
                "precision_en": float(pr.precision.iloc[0]) if len(pr) else np.nan,
                "precision_en_low": float(pr.ci_low.iloc[0]) if len(pr) else np.nan,
                "precision_en_high": float(pr.ci_high.iloc[0]) if len(pr) else np.nan,
                "precision_en_n": int(pr.n_reviewed.iloc[0]) if len(pr) else 0,
                "precision_en_lenient": float(pr.precision_lenient.iloc[0]) if len(pr) else np.nan,
                "personal_share_en": float(pr.personal_share_of_strict.iloc[0]) if len(pr) else np.nan,
                "precision_other": float(po.precision.iloc[0]) if len(po) else np.nan,
                "precision_other_n": int(po.n_reviewed.iloc[0]) if len(po) else 0,
                "precision_other_langs": po.langs.iloc[0] if len(po) else "",
                "candidate_interviews_en": n_c_en,
                "est_stated_en": n_c_en * float(pr.precision.iloc[0]) if len(pr) else np.nan,
                "est_stated_en_low": n_c_en * float(pr.ci_low.iloc[0]) if len(pr) else np.nan,
                "est_stated_en_high": n_c_en * float(pr.ci_high.iloc[0]) if len(pr) else np.nan,
                "brief_named_gap": b in BRIEF_GAPS,
                "codebook_status": CB_STATUS.get(b, ""),
                "precision_source": "model (provisional)" if len(pr) and pr.source.iloc[0] == "model" else ("human" if len(pr) else ""),
            }
        )
    df = pd.DataFrame(rows).sort_values("candidate_per_1000", ascending=False)
    return df


def rates_by(iv, wide, key, min_n, keep=None):
    w = wide.reindex(iv.id).notna()
    w.index = iv.index
    grp = iv[key]
    n = grp.value_counts()
    groups = [g for g in n.index if n[g] >= min_n and (keep is None or g in keep)]
    out = []
    for g in groups:
        m = grp == g
        r = 1000 * w[m].sum() / m.sum()
        r["n"] = int(m.sum())
        r[key] = g
        out.append(r)
    return pd.DataFrame(out).set_index(key)


def cooccurrence(wide, N):
    w = wide.notna()
    cols = list(w.columns)
    rows = []
    for i, a in enumerate(cols):
        for b in cols[i + 1 :]:
            both = int((w[a] & w[b]).sum())
            na, nb = int(w[a].sum()), int(w[b].sum())
            if both == 0:
                continue
            exp = na * nb / N
            rows.append({"a": a, "b": b, "n_a": na, "n_b": nb, "n_both": both, "lift": both / exp, "jaccard": both / (na + nb - both)})
    return pd.DataFrame(rows).sort_values("n_both", ascending=False)


def term_noise(ht, terms, lx):
    g = ht.groupby("term_key")
    t = pd.DataFrame(
        {
            "hits": g.size(),
            "interviews": g.id.nunique(),
            "share_health_turn": g.health_turn.mean(),
            "share_health_near": g.health_near.mean(),
            "share_ai_pricing_no_health": g.apply(lambda d: (d.ai_pricing_turn & ~d.health_turn).mean(), include_groups=False),
            "share_ai_any": g.ai_any_turn.mean(),
            "share_q8_q9": g.apply(lambda d: (d.seg == "q8p").mean(), include_groups=False),
            "share_ai_pricing_among_health": g.apply(
                lambda d: (d.ai_pricing_turn[d.health_turn]).mean() if d.health_turn.any() else np.nan, include_groups=False
            ),
        }
    ).reset_index()
    t = terms.merge(t, on="term_key", how="left").fillna({"hits": 0, "interviews": 0})
    need = {b: v["requires_health_anchor"] for b, v in lx["barriers"].items()}
    t["requires_health_anchor"] = t.barrier.map(need)
    flags = []
    for r in t.itertuples():
        f = []
        if r.hits >= 20:
            if r.requires_health_anchor and r.share_health_near < 0.1:
                f.append("mostly outside health talk (raw count misleading)")
            if r.share_ai_pricing_no_health >= 0.3:
                f.append("AI pricing or product context")
            if r.share_q8_q9 >= 0.4:
                f.append("concentrated in Q8-Q9 (Anthropic, anything else)")
            if r.requires_health_anchor and r.share_ai_pricing_among_health >= 0.3:
                f.append("anchored hits still often in AI-pricing turns")
            if not r.requires_health_anchor and r.share_ai_any >= 0.6:
                f.append("mostly in turns about AI")
        flags.append("; ".join(f))
    t["noise_flags"] = flags
    return t.sort_values(["barrier", "hits"], ascending=[True, False])


def tag_agreement(iv, wide):
    pairs = [
        ("language_access", "tag_q6_language_barriers"),
        ("distrust_discrimination", "tag_q6_discrimination"),
        ("digital_access", "tag_q6_digital_skills"),
        ("financial_strain", "tag_q6_economy_inequality"),
        ("cost_affordability", "tag_q6_fairer_access"),
        ("cost_affordability", "tag_q8_lower_prices"),
    ]
    w = wide.reindex(iv.id).notna()
    w.index = iv.index
    rows = []
    for b, tag in pairs:
        lex = w[b]
        tg = iv[tag] != ""
        rows.append(
            {
                "barrier": b,
                "tag": tag,
                "n_keyword": int(lex.sum()),
                "n_tag": int(tg.sum()),
                "n_both": int((lex & tg).sum()),
                "share_of_tag_found_by_keywords": (lex & tg).sum() / max(1, tg.sum()),
                "share_of_keyword_hits_with_tag": (lex & tg).sum() / max(1, lex.sum()),
            }
        )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Figures
# --------------------------------------------------------------------------


def fig_dot_ranked(df, value, label, path, title, highlight=None, fmt="{:.1f}", note=None, ref=None, ref_label=None):
    df = df.iloc[::-1]
    h = 0.24 * len(df) + 0.9
    fig, ax = plt.subplots(figsize=(6.4, h))
    y = np.arange(len(df))
    vmax = df[value].max()
    for yi, (_, r) in zip(y, df.iterrows()):
        col = BLUE if (highlight is None or r[highlight]) else FAINT
        ax.plot([0, r[value]], [yi, yi], color="#e6e6e6", lw=1, zorder=1)
        ax.scatter([r[value]], [yi], s=26, color=col, zorder=3, edgecolor="white", linewidth=0.8)
        ax.text(r[value] + vmax * 0.02, yi, fmt.format(r[value]), va="center", fontsize=7.5, color=INK2)
    if ref is not None:
        ax.axvline(ref, color=INK2, lw=0.8, ls=(0, (2, 2)), zorder=0)
        ax.text(ref, len(df) - 0.3, ref_label, fontsize=7.5, color=INK2, ha="center", va="bottom")
    ax.set_yticks(y)
    ax.set_yticklabels(df[label])
    ax.set_xlim(0, vmax * 1.18)
    ax.set_ylim(-0.7, len(df) - 0.1 + (0.6 if ref is not None else 0))
    ax.set_title(title, loc="left", fontsize=9.5, color=INK, pad=10)
    if note:
        fig.text(0.0, -0.01, note, fontsize=7, color=INK2, ha="left", va="top", wrap=True)
    fig.savefig(path)
    plt.close(fig)


def fig_dot_table(mat, rows, cols, row_labels, col_labels, path, title, note=None):
    """A table drawn as dots: area ~ value, the number printed beside each dot."""
    nr, nc = len(rows), len(cols)
    fig, ax = plt.subplots(figsize=(0.74 * nc + 3.0, 0.34 * nr + 1.3))
    vmax = np.nanmax(mat.loc[rows, cols].values)
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            v = mat.loc[r, c]
            if not np.isfinite(v) or v <= 0:
                continue
            ax.scatter(j, i, s=8 + 240 * v / vmax, color=BLUE, alpha=0.85, edgecolor="white", linewidth=0.6, zorder=2)
            ax.text(j + 0.22, i, f"{v:.0f}" if v >= 9.5 else f"{v:.1f}", fontsize=6.3, color=INK2, va="center", ha="left", zorder=3)
    ax.set_xlim(-0.6, nc - 0.2)
    ax.set_ylim(nr - 0.4, -1.3)
    ax.set_yticks(range(nr))
    ax.set_yticklabels(row_labels)
    for j, c in enumerate(col_labels):
        ax.text(j, -0.75, c, ha="center", va="bottom", fontsize=6.6, color=INK, linespacing=1.15)
    ax.set_title(title, loc="left", fontsize=9.5, color=INK, pad=6)
    if note:
        fig.text(0.0, -0.01, note, fontsize=7, color=INK2, ha="left", va="top")
    fig.savefig(path)
    plt.close(fig)


def fig_crosswalk(fw, lx, overall, path):
    order = list(overall.barrier)
    fr = [("hp2030", "HP2030"), ("ahc", "AHC"), ("prapare", "PRAPARE"), ("levesque", "Levesque")]
    nr = len(order)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 0.27 * nr + 1.3), gridspec_kw={"width_ratios": [1.15, 1.6], "wspace": 0.05}, sharey=True)
    for i, b in enumerate(order):
        for j, (f, _) in enumerate(fr):
            fit = fw["crosswalk"][b][f]["fit"]
            if fit == "named":
                ax.scatter(j, i, s=34, color=INK, zorder=2)
            elif fit == "related":
                ax.scatter(j, i, s=34, facecolor="white", edgecolor=INK, linewidth=0.9, zorder=2)
    for j, (_, name) in enumerate(fr):
        ax.text(j, -0.9, name, ha="center", va="bottom", fontsize=7.5)
    ax.set_xlim(-0.6, len(fr) - 0.4)
    ax.set_ylim(nr - 0.4, -1.4)
    ax.set_yticks(range(nr))
    ax.set_yticklabels([lx["barriers"][b]["label"] for b in order], fontsize=7.5)
    ax.text(-0.5, nr + 0.4, "filled: framework names it   open: under a broader item", fontsize=6.8, color=INK2, va="top")
    vals = overall.set_index("barrier").loc[order, "candidate_per_1000"]
    vmax = vals.max()
    for i, b in enumerate(order):
        v = vals[b]
        ax2.plot([0, v], [i, i], color="#e6e6e6", lw=1, zorder=1)
        ax2.scatter(v, i, s=24, color=BLUE, zorder=2, edgecolor="white", linewidth=0.7)
        ax2.text(v + vmax * 0.02, i, f"{v:.1f}", va="center", fontsize=7, color=INK2)
    ax2.set_xlim(0, vmax * 1.2)
    ax2.text(0, -0.9, "keyword candidates per 1,000 interviews", fontsize=7.5, va="bottom")
    fig.suptitle("Framework coverage and how often each category appears", x=0.02, ha="left", fontsize=9.5, y=1.0)
    fig.savefig(path)
    plt.close(fig)


def fig_gaps(overall, n_en, path, source="model"):
    g = overall.dropna(subset=["est_stated_en"]).copy()
    for c in ("est_stated_en", "est_stated_en_low", "est_stated_en_high"):
        g[c] = 1000 * g[c] / n_en
    g = g.sort_values("est_stated_en", ascending=True)
    fig, ax = plt.subplots(figsize=(6.6, 0.24 * len(g) + 1.1))
    y = np.arange(len(g))
    vmax = g.est_stated_en_high.max()
    use_cb = g.codebook_status.astype(str).str.len().gt(0).any()
    is_gap = (g.codebook_status.isin(["in scope gap", "partly in scope"]) if use_cb else g.brief_named_gap).tolist()
    for yi, (_, r), gap in zip(y, g.iterrows(), is_gap):
        col = BLUE if gap else FAINT
        ax.plot([r.est_stated_en_low, r.est_stated_en_high], [yi, yi], color=col, lw=1.4, alpha=0.6, zorder=1)
        ax.scatter([r.est_stated_en], [yi], s=26, color=col, zorder=3, edgecolor="white", linewidth=0.8)
        ax.text(r.est_stated_en_high + vmax * 0.02, yi, f"{r.est_stated_en:.1f}", va="center", fontsize=7.5, color=INK2)
    ax.set_yticks(y)
    if use_cb:
        labs = [r.label + ("  [gap]" if gap else ("  [social need]" if r.codebook_status.startswith("social need") else ""))
                for (_, r), gap in zip(g.iterrows(), is_gap)]
    else:
        labs = [r.label + ("  *" if r.brief_named_gap else "") for _, r in g.iterrows()]
    ax.set_yticklabels(labs)
    ax.set_xlim(0, vmax * 1.15)
    ax.set_ylim(-0.7, len(g) - 0.3)
    title = "Estimated English interviews per 1,000 that state each barrier or need"
    if source == "model":
        title += "\nPROVISIONAL: precision from one model labeller, no human check"
    ax.set_title(title, loc="left", fontsize=9.5, pad=8)
    key = ("Blue and [gap]: barrier to care with no full code in codebook v1.1. [social need]: outside the codebook's scope.\n"
           if use_cb else "Blue and *: the five gaps named in the brief.\n")
    fig.text(0.0, -0.01, "Dot: keyword candidates times strict precision from 20 hand-checked hits; line: 95% interval of that precision.\n"
             + key + "English interviews only (93,372).",
             fontsize=7, color=INK2, ha="left", va="top")
    fig.savefig(path)
    plt.close(fig)


def fig_outside_q6(oq, path):
    df = oq.iloc[::-1]
    fig, ax = plt.subplots(figsize=(6.6, 0.24 * len(df) + 1.0))
    y = np.arange(len(df))
    for yi, (_, r) in zip(y, df.iterrows()):
        v, b = 100 * r.share_turns_outside_q6, 100 * r.baseline_turns_outside_q6
        ax.plot([0, v], [yi, yi], color="#e6e6e6", lw=1, zorder=1)
        ax.plot([b, b], [yi - 0.32, yi + 0.32], color=INK2, lw=1.1, zorder=2)
        ax.scatter([v], [yi], s=26, color=BLUE, zorder=3, edgecolor="white", linewidth=0.8)
        lx_ = b + 2 if 0 <= b - v < 6 else v + 2
        ax.text(lx_, yi, f"{v:.0f}", va="center", fontsize=7.5, color=INK2)
    ax.set_yticks(y)
    ax.set_yticklabels(df.label)
    ax.set_xlim(0, 108)
    ax.set_ylim(-0.7, len(df) - 0.3)
    ax.set_title("Percent of candidate turns that fall outside question 6", loc="left", fontsize=9.5, pad=8)
    fig.text(0.0, -0.01, "Gray tick: the percent expected if hits were spread like health talk (57%, care barriers)\n"
             "or like all participant turns (92%, social needs). Interviews with Q6 and Q7 both located.",
             fontsize=7, color=INK2, ha="left", va="top")
    fig.savefig(path)
    plt.close(fig)


# --------------------------------------------------------------------------


def changes_from(was, overall):
    """Every number in barrier_overall that differs from an earlier copy of the table."""
    old = was.set_index("barrier")
    new = overall.set_index("barrier")
    rows = []
    for b in new.index.intersection(old.index):
        for c in new.columns.intersection(old.columns):
            o, n = old.at[b, c], new.at[b, c]
            if isinstance(n, str) or (pd.isna(o) and pd.isna(n)):
                continue
            if pd.isna(o) or pd.isna(n) or round(float(o), 4) != round(float(n), 4):
                rows.append({"barrier": b, "column": c, "was": o, "now": n})
    return pd.DataFrame(rows, columns=["barrier", "column", "was", "now"])


def main():
    ap = argparse.ArgumentParser(description="Tables, figures, index and results.md from the keyword scan.")
    ap.add_argument("--allow-missing-labels", action="store_true",
                    help="write the other outputs without precision columns when no labels are found")
    ap.add_argument("--was", type=Path, metavar="CSV",
                    help="an earlier tables/barrier_overall.csv: mark changed outside-Q6 shares in results.md "
                         "as 'new (was old)' and list every changed number in tables/barrier_overall_changes.csv")
    a = ap.parse_args()
    style()
    TAB.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    lx, fw, iv, ht, terms = load()
    barriers = list(lx["barriers"])
    N = len(iv)
    ht = candidates(lx, ht)
    wide = per_interview(ht, iv, barriers)
    global CB_STATUS
    CB_STATUS = codebook_status(barriers)
    prec, prec_source = precision_table(lx)
    if prec_source == "none" and not a.allow_missing_labels:
        raise SystemExit(
            f"Precision labels not found at {HIDDEN_LABELS.relative_to(ROOT)} (gitignored; the model's labels are\n"
            "not in the repository so the re-label stays blind). Ask the repository owner for the file, or\n"
            "fill every label in docs/sdoh_map/relabel/precision_relabel_blind.csv. To regenerate the\n"
            "other outputs without precision columns, rerun with --allow-missing-labels."
        )
    if len(prec):
        prec.to_csv(TAB / "precision.csv", index=False, float_format="%.3f")

    overall = barrier_overall(lx, iv, ht, wide, prec)
    if a.was:
        was = pd.read_csv(a.was)  # read before overwriting, in case --was names the same file
        changes_from(was, overall).to_csv(TAB / "barrier_overall_changes.csv", index=False, float_format="%.4f")
    overall.to_csv(TAB / "barrier_overall.csv", index=False, float_format="%.4f")

    langs = [l for l in LANG_NAMES]
    by_lang = rates_by(iv, wide, "language", 1, keep=set(langs)).reindex(langs)
    by_lang.to_csv(TAB / "by_language.csv", float_format="%.2f")
    by_country = rates_by(iv, wide, "country", 1000)
    by_country = by_country.sort_values("n", ascending=False)
    by_country.to_csv(TAB / "by_country.csv", float_format="%.2f")
    # within-language country comparisons
    within = []
    for lang, min_n in (("en", 700), ("es", 700), ("pt", 500), ("fr", 400)):
        sub = iv[iv.language == lang]
        r = rates_by(sub, wide, "country", min_n)
        r.insert(0, "language", lang)
        within.append(r)
    within = pd.concat(within)
    within.to_csv(TAB / "by_country_within_language.csv", float_format="%.2f")

    co = cooccurrence(wide, N)
    co.to_csv(TAB / "cooccurrence.csv", index=False, float_format="%.3f")
    tn = term_noise(ht, terms, lx)
    tn.to_csv(TAB / "term_noise.csv", index=False, float_format="%.3f")
    ta = tag_agreement(iv, wide)
    ta.to_csv(TAB / "tag_agreement.csv", index=False, float_format="%.3f")

    # segmentation coverage
    seg = iv.assign(q6=iv.q6_turn.notna(), q7=iv.q7_turn.notna(), q8=iv.q8_turn.notna())
    segcov = seg.groupby("language")[["q6", "q7", "q8", "has_q6_tags"]].mean()
    segcov["n"] = seg.groupby("language").size()
    segcov = segcov.sort_values("n", ascending=False)
    segcov.to_csv(TAB / "segmentation_coverage.csv", float_format="%.4f")

    # ---------------- index (IDs only) ----------------
    score, tier = health_relevance(iv)
    idx = iv[["id", "language", "country", "n_turns", "n_user_turns", "user_chars"]].copy()
    idx["seg_status"] = np.select(
        [iv.q7_turn.notna() & iv.q8_turn.notna(), iv.q7_turn.notna(), iv.q6_turn.notna()],
        ["q6_q7_q8", "q6_q7", "q6_only"],
        "none",
    )
    for c in ["tag_q6_health_care", "tag_health_other_q", "tag_mental_health", "tag_q6_language_barriers",
              "tag_q6_discrimination", "tag_q6_digital_skills", "tag_q8_lower_prices"]:
        idx[c] = iv[c]
    idx["health_kw_turns"] = iv.health_turns
    idx["health_kw_turns_q6"] = iv.health_turns_q6
    idx["mental_care_kw_turns"] = iv.mental_care_turns
    idx["health_score"] = score
    idx["health_relevance"] = tier
    w = wide.reindex(iv.id)
    w.index = iv.index
    idx["n_barriers"] = w.notna().sum(axis=1)
    for b in barriers:
        idx[f"b_{b}"] = w[b].fillna("")
    for c in [c for c in iv.columns if c.startswith("cw_")]:
        idx[c] = iv[c].astype(int)
    idx["any_content_warning"] = iv[[c for c in iv.columns if c.startswith("cw_")]].any(axis=1).astype(int)
    idx["never_quote"] = iv.cw_suicide_self_harm.astype(int)
    idx.to_csv(DOCS / "interview_index.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})

    # ---------------- figures ----------------
    ov = overall.copy()
    ov["lab"] = ov.label
    fig_crosswalk(fw, lx, overall, FIG / "fig1_crosswalk.png")

    top = list(overall.barrier[:10])
    labs = [lx["barriers"][b]["label"] for b in top]
    fig_dot_table(
        by_lang.T, top, langs, labs, [f"{LANG_NAMES[l]}\n{int(by_lang.loc[l, 'n']):,}" for l in langs],
        FIG / "fig2_by_language.png",
        "Keyword candidates per 1,000 interviews, by interview language",
        note="Dot area and number: candidates per 1,000. Language rates mix real differences with differences in lexicon coverage.",
    )
    ctry = list(by_country.index[:20])
    fig_dot_table(
        by_country.T, top, ctry, labs, [f"{c}\n{int(by_country.loc[c, 'n']):,}" for c in ctry],
        FIG / "fig3_by_country.png",
        "Keyword candidates per 1,000 interviews, 20 countries with most interviews",
        note="Countries use ISO two-letter codes. All interview languages within a country are pooled.",
    )
    fig_gaps(overall, int((iv.language == "en").sum()), FIG / "fig4_gaps_ranked.png", prec_source)
    care = ["cost_affordability", "insurance_coverage", "wait_availability", "health_literacy_navigation", "housing_instability", "food_insecurity"]
    pairs = [("en", c) for c in ["US", "GB", "CA", "AU", "IN", "NG"]] + [("es", c) for c in ["MX", "AR", "CO", "ES", "CL", "PE"]]
    wl = within.reset_index().set_index(["language", "country"])
    wmat = pd.DataFrame({f"{LANG_NAMES[l]}, {c}": wl.loc[(l, c), care] for l, c in pairs if (l, c) in wl.index})
    fig_dot_table(
        wmat, care, list(wmat.columns), [lx["barriers"][b]["label"] for b in care],
        [f"{k.split(', ')[0]}\n{k.split(', ')[1]} ({int(wl.loc[(l, k.split(', ')[1]), 'n']):,})" for k, l in zip(wmat.columns, [l for l, c in pairs if (l, c) in wl.index])],
        FIG / "fig7_within_language.png",
        "Candidates per 1,000 interviews, countries compared within one interview language",
        note="Holding the interview language fixed removes differences in lexicon coverage from the comparison.",
    )
    oq = overall.dropna(subset=["share_turns_outside_q6"]).sort_values("share_turns_outside_q6", ascending=False).copy()
    fig_outside_q6(oq, FIG / "fig5_outside_q6.png")
    cop = co[co.n_both >= 100].sort_values("lift", ascending=False).head(15).copy()
    cop["pair"] = cop.a.map(lambda b: lx["barriers"][b]["label"].split(",")[0]) + "  +  " + cop.b.map(lambda b: lx["barriers"][b]["label"].split(",")[0])
    fig_dot_ranked(
        cop, "lift", "pair", FIG / "fig6_cooccurrence.png",
        "Barrier pairs that co-occur more than chance (lift, pairs with 100+ interviews)",
        fmt="{:.1f}x", ref=1.0, ref_label="chance",
    )

    # ---------------- results.md ----------------
    write_results(lx, iv, overall, by_lang, by_country, within, co, tn, ta, segcov, prec, idx, prec_source,
                  was if a.was else None)
    print("done:", N, "interviews")


def md_table(df, cols, fmt=None, header=None):
    fmt = fmt or {}
    header = header or cols
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            cells.append(fmt[c].format(v) if c in fmt and pd.notna(v) else ("" if pd.isna(v) else str(v)))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def write_results(lx, iv, overall, by_lang, by_country, within, co, tn, ta, segcov, prec, idx, prec_source="model", was=None):
    pv = " (PROVISIONAL)" if prec_source == "model" else ""
    N = len(iv)
    lab = {b: v["label"] for b, v in lx["barriers"].items()}
    o = overall.copy()
    o["precision"] = o.apply(
        lambda r: f"{r.precision_en:.2f} ({r.precision_en_low:.2f}-{r.precision_en_high:.2f}, n={r.precision_en_n})" if r.precision_en_n else "", axis=1
    )
    o["kind"] = o.kind.str.replace("_", " ")
    o["lenient"] = o.precision_en_lenient.map(lambda v: f"{v:.2f}" if pd.notna(v) else "")
    o["personal"] = o.personal_share_en.map(lambda v: f"{v:.0%}" if pd.notna(v) else "")
    o["outside_q6"] = o.share_turns_outside_q6.map(lambda v: f"{v:.0%}" if pd.notna(v) else "")
    marked = 0
    if was is not None:
        old = was.set_index("barrier").share_turns_outside_q6
        for i, r in o.iterrows():
            if r.barrier in old.index and pd.notna(old[r.barrier]) and f"{old[r.barrier]:.0%}" != r.outside_q6:
                o.at[i, "outside_q6"] = f"{r.outside_q6} (was {old[r.barrier]:.0%})"
                marked += 1
    was_note = (" Shares marked *(was ...)* changed from the previous run; `tables/barrier_overall_changes.csv`"
                " lists every changed number with its earlier value, and MORNING.md section 5 gives the reason."
                if marked else "")
    t1 = md_table(
        o,
        ["label", "kind", "raw_interviews", "candidate_loose_interviews", "candidate_interviews", "candidate_per_1000", "outside_q6", "precision", "lenient", "personal"],
        {"candidate_per_1000": "{:.1f}", "raw_interviews": "{:,}", "candidate_interviews": "{:,}", "candidate_loose_interviews": "{:,}"},
        ["Category", "Kind", "Any hit", "Health term in same turn", "Candidates (health term nearby)", "Per 1,000", "Candidate turns outside Q6", f"English strict precision{pv} (95% CI, n)", f"Lenient{pv}", f"Personal share of strict{pv}"],
    )
    top = list(overall.barrier[:10])
    bl = by_lang.copy()
    bl.index = [f"{LANG_NAMES[l]} ({int(bl.loc[l, 'n']):,})" for l in bl.index]
    t2 = bl[top].rename(columns=lab).T.round(1).to_markdown()
    bc = by_country.head(20)
    bc.index = [f"{c} ({int(bc.loc[c, 'n']):,})" for c in bc.index]
    t3 = bc[top].rename(columns=lab).T.round(1).to_markdown()
    wl = within.reset_index()
    wl["country"] = wl["country"] + " (" + wl["n"].astype(int).map("{:,}".format) + ")"
    care = ["cost_affordability", "insurance_coverage", "wait_availability", "health_literacy_navigation", "housing_instability", "food_insecurity"]
    t3b = wl.set_index(["language", "country"])[care].rename(columns=lab).round(1).to_markdown()
    co2 = co[co.n_both >= 100].sort_values("lift", ascending=False).head(15).copy()
    co2["a"] = co2.a.map(lab)
    co2["b"] = co2.b.map(lab)
    t4 = md_table(co2, ["a", "b", "n_both", "lift"], {"lift": "{:.1f}", "n_both": "{:,}"}, ["Category A", "Category B", "Interviews with both", "Lift"])
    noisy = tn[(tn.noise_flags != "") & (tn.hits >= 50)].sort_values("hits", ascending=False).head(40)
    t5 = md_table(noisy, ["barrier", "lang", "term", "hits", "share_health_near", "share_ai_pricing_no_health", "noise_flags"],
                  {"hits": "{:,.0f}", "share_health_near": "{:.0%}", "share_ai_pricing_no_health": "{:.0%}"},
                  ["Category", "Lang", "Term", "Hits", "Near a health term", "AI pricing, no health", "Flags"])
    ta2 = ta.copy()
    ta2["barrier"] = ta2.barrier.map(lab)
    t6 = md_table(ta2, ["barrier", "tag", "n_keyword", "n_tag", "n_both", "share_of_tag_found_by_keywords", "share_of_keyword_hits_with_tag"],
                  {"share_of_tag_found_by_keywords": "{:.0%}", "share_of_keyword_hits_with_tag": "{:.0%}"},
                  ["Keyword category", "Anthropic tag", "Keyword interviews", "Tagged interviews", "Both", "Tagged found by keywords", "Keyword hits with tag"])
    sc = segcov.head(15).copy()
    sc.index.name = "language"
    t7 = sc.reset_index().pipe(lambda d: md_table(d, ["language", "n", "q6", "q7", "q8", "has_q6_tags"],
                                                  {"q6": "{:.1%}", "q7": "{:.1%}", "q8": "{:.1%}", "has_q6_tags": "{:.1%}", "n": "{:,}"},
                                                  ["Language", "Interviews", "Q6 prompt found", "Q7 found", "Q8 found", "Has Q6 tags"]))
    tiers = idx.health_relevance.value_counts().reindex(["none", "low", "medium", "high"])
    hr = "\n".join(f"- {k}: {v:,} ({v / N:.1%})" for k, v in tiers.items())
    cw = {c: int(idx[c].sum()) for c in idx.columns if c.startswith("cw_")}
    text = f"""# Keyword map results (generated)

Generated by `scripts/explore/report.py` from {N:,} interviews. All numbers are
keyword candidates, not prevalence. Regenerate rather than edit.

## Categories overall

A *candidate* is an interview where a category term appears in a participant
turn; for access barriers a health-care term must also appear within about 100
characters (30 for Japanese and Chinese, 60 for Korean). "Health term in same
turn" is the looser rule, shown for comparison. {"**Precision is " + PROVISIONAL + ".** " if prec_source == "model" else ""}Strict precision counts hand-checked
hits that state the barrier as experienced or as a present fact; lenient adds
hits that only imply it (a wish or proposal). Candidate turns outside Q6 are
among interviews where both the Q6 and Q7 prompts were located, and a turn with
several matching terms counts once.{was_note}

{t1}

![Framework coverage](figures/fig1_crosswalk.png)

## By interview language (top 10 categories, per 1,000 interviews)

{t2}

![By language](figures/fig2_by_language.png)

## By country (20 countries with most interviews, per 1,000)

{t3}

![By country](figures/fig3_by_country.png)

### Within one interview language (per 1,000)

{t3b}

![Within language](figures/fig7_within_language.png)

## Co-occurring categories

{t4}

![Co-occurrence](figures/fig6_cooccurrence.png)

## Where in the interview

![Outside Q6](figures/fig5_outside_q6.png)

## Noisy terms (50+ hits with a flag)

{t5}

Full list: `tables/term_noise.csv`.

## Agreement with Anthropic's own tags

{t6}

## Question segmentation coverage

{t7}

## Health relevance tiers in the index

{hr}

Content warnings (interviews): {cw}
"""
    (DOCS / "results.md").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()

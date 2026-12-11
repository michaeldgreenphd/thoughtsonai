"""Checks on the keyword-map scripts that need no interview data."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
EXPLORE = ROOT / "scripts" / "explore"


def load(name):
    spec = importlib.util.spec_from_file_location(name, EXPLORE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lexscan = load("lexscan")
compare = load("compare_sample")
LX = lexscan.Lexicon()


def find(lang, text):
    s = lexscan.norm(text)
    return [(LX.terms[t][1], s[a:b]) for l in LX.term_langs(lang) for t, a, b in LX.by_lang[l].finditer(s)]


def test_lexicon_compiles_and_has_every_category():
    cats = {b for _, b, _, _ in LX.terms}
    assert cats == set(LX.barrier_ids)


def test_word_boundaries():
    # the longest matching term wins, so "could not afford" matches as one phrase
    assert ("cost_affordability", "could not afford") in find("en", "I could not afford it")
    # English "cost" must not match inside a Portuguese word.
    assert not any(b == "cost_affordability" for b, _ in find("pt", "eu costumo usar"))


@pytest.mark.xfail(strict=True, reason="known: afford* also matches 'affordance'. None of the 530 "
                   "cost candidates with a nearby health term is affected (checked 2026-12-11); fix in a "
                   "lexicon version bump, then delete this marker")
def test_afford_does_not_match_affordance():
    assert not find("en", "the affordance of the interface")


def test_question_anchors_find_q6_and_q7():
    turns = [
        {"idx": 1, "role": "assistant", "text": "Hello, ready to start?"},
        {"idx": 2, "role": "user", "text": "yes"},
        {"idx": 3, "role": "assistant", "text": "Thinking of school, health care or government: what should AI change?"},
        {"idx": 4, "role": "user", "text": "answer"},
        {"idx": 5, "role": "assistant", "text": "Conversely: what would you not want AI to change?"},
        {"idx": 6, "role": "user", "text": "answer"},
        {"idx": 7, "role": "assistant", "text": "What should Anthropic do differently?"},
    ]
    assert lexscan.segment(turns, LX) == (3, 5, 7)


def test_codebook_map_names_real_codes_and_categories():
    cb = yaml.safe_load((ROOT / "config" / "codebook.yaml").read_text(encoding="utf-8"))
    codes = {c for body in cb["dimensions"].values() for c in body["subcodes"]}
    cm = yaml.safe_load((EXPLORE / "codebook_map.yaml").read_text(encoding="utf-8"))
    assert cm["codebook_version"] == cb["version"]
    for cat, entries in cm["map"].items():
        assert cat in LX.barrier_ids, cat
        for e in entries:
            assert e["code"] in codes, e["code"]
            assert e["fit"] in {"full", "partial"}
    for cat in list(cm["scope"]) + list(cm.get("jointly_full", [])):
        assert cat in LX.barrier_ids, cat


def test_holm_and_exact_p():
    adj = compare.holm([0.01, 0.04, 0.03])
    assert [round(x, 2) for x in adj] == [0.03, 0.06, 0.06]
    assert abs(compare.exact_p(5, 10, 0.5) - 1.0) < 1e-9
    assert compare.exact_p(0, 50, 0.5) < 1e-10


def test_precision_uses_complete_human_labels_without_model_file(tmp_path):
    report = load("report")
    (tmp_path / "relabel").mkdir()
    rows = "item,id,turn,lang,category,term,label\n" + "\n".join(
        f"{i},r1-x{i},3,{'en' if i <= 4 else 'es'},cost_affordability,cost,{lab}"
        for i, lab in enumerate(["1p", "1g", "2", "0", "1p"], 1)
    )
    (tmp_path / "relabel" / "precision_relabel_blind.csv").write_text(rows + "\n", encoding="utf-8")
    report.RELABEL = tmp_path / "relabel"
    report.HIDDEN_LABELS = tmp_path / "missing.csv"
    table, source = report.precision_table(None)
    assert source == "human"
    en = table[table.lang == "en"].iloc[0]
    assert (en.n_reviewed, en.n_strict, en.n_lenient, en.n_personal) == (4, 2, 3, 1)


def test_precision_needs_labels_when_model_file_missing(tmp_path):
    report = load("report")
    (tmp_path / "relabel").mkdir()
    (tmp_path / "relabel" / "precision_relabel_blind.csv").write_text(
        "item,id,turn,lang,category,term,label\n1,r1-x1,3,en,cost_affordability,cost,\n", encoding="utf-8")
    report.RELABEL = tmp_path / "relabel"
    report.HIDDEN_LABELS = tmp_path / "missing.csv"
    assert report.precision_table(None)[1] == "none"


def test_outside_q6_share_counts_each_turn_once():
    # one Q6 turn with nine matching terms and one turn outside Q6 with one: 50%, not 10%
    import pandas as pd

    report = load("report")
    lx = {"barriers": {"cost_affordability": {"label": "Cost", "kind": "access", "requires_health_anchor": True}}}
    iv = pd.DataFrame({"id": ["r1-a"], "language": ["en"], "q7_turn": [9],
                       **{f"user_turns_{s}": [1] for s in ("pre", "q6", "q7", "q8p")},
                       **{f"health_turns_{s}": [1] for s in ("pre", "q6", "q7", "q8p")}})
    ht = pd.DataFrame({"id": "r1-a", "barrier": "cost_affordability", "cand": True, "cand_loose": True,
                       "turn": [5] * 9 + [11], "seg": ["q6"] * 9 + ["q7"], "start": range(10)})
    wide = pd.DataFrame({"cost_affordability": ["both"]}, index=["r1-a"])
    row = report.barrier_overall(lx, iv, ht, wide, pd.DataFrame()).iloc[0]
    assert row.share_turns_outside_q6 == 0.5
    assert (row.turns_q6, row.turns_q7) == (1, 1)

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


def synthetic_interviews(path, order, group_size):
    import pyarrow as pa
    import pyarrow.parquet as pq

    rows = [{"id": f"r1-syn{i:02d}", "country": "US", "language": "en", "tags": [], "content_warnings": [],
             "turns": [{"idx": 0, "role": "assistant", "text": "Thanks for joining."},
                       {"idx": 1, "role": "user", "text": f"Paying the doctor was hard; I cannot afford it, case {i}."}]}
            for i in range(30)]
    pq.write_table(pa.Table.from_pylist([rows[i] for i in order]), path, row_group_size=group_size)


def test_same_seed_picks_same_interviews_across_scans(tmp_path, monkeypatch):
    # The same interviews in a different row order and row-group split stand in for workers
    # finishing in a different order; a seeded review must still pick the same interviews.
    import argparse
    import random
    import sys

    import pandas as pd

    monkeypatch.setitem(sys.modules, "lexscan", lexscan)  # the worker pool pickles functions by module name
    picks = []
    for run, (order, size) in enumerate([(list(range(30)), 7), (random.Random(3).sample(range(30), 30), 4)]):
        local = tmp_path / f"run{run}"
        (local / "raw").mkdir(parents=True)
        monkeypatch.setattr(lexscan, "LOCAL", local)
        monkeypatch.setattr(lexscan, "RAW", local / "raw" / "interviews.parquet")
        monkeypatch.setattr(lexscan, "OUT", local / "out")
        synthetic_interviews(lexscan.RAW, order, size)
        lexscan.cmd_scan(argparse.Namespace(limit=0, workers=2))
        review = argparse.Namespace(barrier="cost_affordability", lang="en", n=5, seed=11, width=40, seg="", force=False)
        lexscan.cmd_review(review)
        picks.append(list(pd.read_csv(local / "review" / "cost_affordability_en_11.csv").id))
        with pytest.raises(SystemExit, match="already exists"):
            lexscan.cmd_review(review)
    assert len(picks[0]) == 5 and picks[0] == picks[1]


def test_quote_candidates_write_only_under_the_gitignored_folder(tmp_path):
    import subprocess

    qc = load("quote_candidates")
    ok = qc.LOCAL / "quotes" / "candidates.csv"
    assert qc.check_out(ok) == ok.resolve()
    rel = ok.resolve().relative_to(ROOT)
    assert subprocess.run(["git", "check-ignore", "-q", str(rel)], cwd=ROOT).returncode == 0  # really ignored
    for bad in [ROOT / "docs" / "_local" / "candidates.csv", ROOT / "_local" / "x.csv", tmp_path / "_local" / "x.csv"]:
        with pytest.raises(SystemExit, match="which git ignores"):
            qc.check_out(bad)


def test_barrier_sentences_skip_a_name_after_an_honorific():
    qc = load("quote_candidates")
    turn = "I saw Dr. Quillfeather about the long queue. The marmalade clinic bill was far beyond my means."
    got = list(qc.turn_sentences(turn))
    assert not any(s.startswith("Quillfeather") for s in got)
    assert any(s.startswith("The marmalade") for s in got)


def test_show_prints_numbered_candidates_in_ai_limited_mode(monkeypatch, capsys):
    import sys

    import pandas as pd

    qc = load("quote_candidates")
    fake = pd.DataFrame([{"n": 1, "category": "wait_availability", "label": "Waits", "id": "r1-fake01", "turn": 4,
                          "question": "Q4", "quote": "An invented line about a marmalade queue."}])
    monkeypatch.setattr(qc, "ai_limited", lambda a, lx, skip: fake)
    monkeypatch.setattr(sys, "argv", ["quote_candidates.py", "--mode", "ai_limited", "--show"])
    qc.main()
    assert "1. [r1-fake01, turn 4, Q4] An invented line about a marmalade queue." in capsys.readouterr().out

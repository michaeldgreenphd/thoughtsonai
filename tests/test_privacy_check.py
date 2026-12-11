"""Unit tests for scripts/privacy_check.py on synthetic strings (no interview data)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("privacy_check", ROOT / "scripts" / "privacy_check.py")
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)

# Patterns are built from pieces so this file never matches its own checks.
HOME = "/" + "home" + "/alice/data.csv"
KEY = "sk-" + "ant-" + "A" * 24
MAIL = "someone" + "@" + "example.org"


def problems(path, text, allow=frozenset()):
    return pc.check_text(path, text, set(allow))


def test_clean_markdown_passes():
    assert problems("docs/note.md", "Interviews appear by ID only, e.g. r1-abc123.\n") == []


def test_local_path_email_and_key_fail():
    out = problems("docs/note.md", f"see {HOME}\ncontact {MAIL}\nkey {KEY}\n")
    assert any("absolute local path" in p for p in out)
    assert any("email" in p for p in out)
    assert any("API key" in p for p in out)


def test_noreply_email_allowed():
    assert problems("docs/note.md", "noreply" + "@" + "anthropic.com\n") == []


def test_csv_text_column_and_long_cell_fail():
    assert any("text-like column" in p for p in problems("t.csv", "id,quote\nr1-a,x\n"))
    assert any("longer than" in p for p in problems("t.csv", "id,note\nr1-a," + "x" * 400 + "\n"))
    assert problems("t.csv", "id,label\nr1-a,1p\n") == []


def test_paid_sdk_needs_allowlist():
    code = "imp" + "ort anth" + "ropic\n"
    assert any("paid model" in p for p in problems("scripts/x.py", code))
    assert problems("scripts/x.py", code, {"scripts/x.py"}) == []


def test_notebook_with_outputs_fails():
    nb = '{"cells": [{"cell_type": "code", "outputs": [{"text": "x"}], "source": []}]}'
    assert any("saved outputs" in p for p in problems("a.ipynb", nb))


def test_forbidden_paths():
    bad = ["scripts/explore/_local/raw/transcripts.parquet", "x.jsonl", "tests/__pycache__/a.pyc", ".env"]
    for path in bad:
        assert any(rx.search(path) for rx, _ in pc.FORBIDDEN_PATHS), path
    assert not any(rx.search("docs/sdoh_map/MORNING.md") for rx, _ in pc.FORBIDDEN_PATHS)


def test_shingles_are_ten_words():
    s = list(pc.shingles("one two three four five six seven eight nine ten eleven"))
    assert len(s) == 2 and s[0].split()[0] == "one"


# --against-data on a tiny synthetic interview file. The quote below is invented.
QUOTE = "the quiet lighthouse keeper counted every passing ship before dawn each morning"


def data_file(tmp_path, role="user", text=QUOTE):
    import pyarrow as pa
    import pyarrow.parquet as pq

    turns = [{"idx": 0, "role": "assistant", "text": "What would you like to change?"},
             {"idx": 1, "role": role, "text": text}]
    path = tmp_path / "interviews.parquet"
    pq.write_table(pa.table({"id": ["r1-test"], "turns": [turns]}), path)
    return path


def against(tmp_path, doc, **kw):
    return pc.check_against_data({"docs/note.md": doc}, data_file(tmp_path, **kw), show=False)


def test_quote_on_one_line_fails(tmp_path):
    out = against(tmp_path, f"Intro line.\n{QUOTE}\n")
    assert len(out) == 1 and out[0].startswith("docs/note.md:2:")
    assert "lighthouse" not in out[0]  # the words are never printed without --show


def test_quote_wrapped_over_two_lines_fails(tmp_path):
    w = QUOTE.split()
    out = against(tmp_path, "Intro line.\n" + " ".join(w[:6]) + "\n" + " ".join(w[6:]) + "\n")
    assert len(out) == 1 and out[0].startswith("docs/note.md:2:")


def test_quote_broken_by_bold_fails(tmp_path):
    doc = "The quiet lighthouse **keeper counted** every passing ship before dawn, each morning.\n"
    assert len(against(tmp_path, doc)) == 1


def test_quote_broken_by_bullet_fails(tmp_path):
    doc = "Notes:\n\n- The quiet lighthouse keeper counted\n- _every_ passing ship before dawn each morning\n"
    out = against(tmp_path, doc)
    assert len(out) == 1 and out[0].startswith("docs/note.md:3:")


def test_nine_words_or_interviewer_text_pass(tmp_path):
    nine = " ".join(QUOTE.split()[:9])
    assert against(tmp_path, nine + " and then something else entirely\n") == []
    assert against(tmp_path, QUOTE + "\n", role="assistant") == []


def test_words_are_normalized():
    assert pc.words("**Keeper**, counted_every #ship | `dawn`") == ["keeper", "counted", "every", "ship", "dawn"]

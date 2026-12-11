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

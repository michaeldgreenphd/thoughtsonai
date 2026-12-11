"""The docs/quotes.md exception in scripts/privacy_check.py, on synthetic data (the quotes are invented)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("privacy_check", ROOT / "scripts" / "privacy_check.py")
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)

QUOTE = "the quiet lighthouse keeper counted every passing ship before dawn each morning"
OTHER = "a second invented sentence about orange kites drifting slowly over the empty harbour wall"
TURN_TEXT = f"Some words first. {QUOTE}. And then {OTHER}."


@pytest.fixture
def data(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    def interview(iid, warnings):
        return {"id": iid, "content_warnings": warnings,
                "turns": [{"idx": 0, "role": "assistant", "text": "What would you like to change?"},
                          {"idx": 1, "role": "user", "text": TURN_TEXT}]}

    path = tmp_path / "interviews.parquet"
    pq.write_table(pa.Table.from_pylist([interview("r1-ok", []), interview("r1-warned", ["violence or abuse"])]), path)
    return path


def doc(quote=QUOTE, iid="r1-ok", turn=1, extra="", kind="barrier"):
    return (f"# Quotes\n\nIntro text.\n\n> {quote}\n\n"
            f'Interview `{iid}`, turn {turn}. Category: cost. Type: {kind}. '
            f'Source: Anthropic, "Your thoughts on AI", CC BY 4.0.\n{extra}')


def run(data, files):
    """The --all --against-data path of privacy_check.main for the given {path: text} files."""
    texts, quotes, problems = {}, [], []
    for path, text in files.items():
        problems += pc.check_text(path, text, set())
        text, listed = pc.strip_listed_quotes(path, text)
        quotes += listed
        texts[path] = text
    problems += pc.quotes_elsewhere(texts, quotes)
    return problems + pc.check_against_data(texts, data, False) + pc.check_quotes(quotes, data)


def test_listed_quote_in_quotes_md_passes(data):
    assert run(data, {pc.QUOTES: doc()}) == []


def test_same_quote_in_any_other_file_fails(data):
    out = run(data, {pc.QUOTES: doc(), "docs/notes.md": f"As one person put it: {QUOTE}.\n"})
    assert any(p.startswith("docs/notes.md") for p in out)
    assert any("quotes belong only there" in p for p in out)  # caught even without the data


def test_unlisted_participant_text_in_quotes_md_fails(data):
    out = run(data, {pc.QUOTES: doc(extra=f"\nA note that slips in {OTHER}.\n")})
    assert any("participant turn" in p for p in out)


def test_quote_must_be_word_for_word_in_the_named_turn(data):
    assert any("not word for word" in p for p in run(data, {pc.QUOTES: doc(quote=QUOTE.replace("quiet", "calm"))}))
    assert any("not a participant turn" in p for p in run(data, {pc.QUOTES: doc(turn=0)}))
    assert any("not in the data" in p for p in run(data, {pc.QUOTES: doc(iid="r1-missing")}))


def test_quote_from_interview_with_content_warning_fails(data):
    assert any("content warning" in p for p in run(data, {pc.QUOTES: doc(iid="r1-warned")}))


def test_format_rules_need_no_data():
    long = " ".join(["word"] * 26)
    assert any("longer than 25 words" in p for p in pc.check_text(pc.QUOTES, doc(quote=long), set()))
    no_attr = "# Quotes\n\n> " + QUOTE + "\n\nJust a sentence.\n"
    assert any("not followed by" in p for p in pc.check_text(pc.QUOTES, no_attr, set()))
    # a blockquote outside docs/quotes.md is not a listed quote
    assert pc.strip_listed_quotes("docs/other.md", doc()) == (doc(), [])


def test_quote_type_is_required_and_sets_the_word_limit():
    def fmt(quote, kind):
        return pc.check_text(pc.QUOTES, doc(quote=quote, kind=kind), set())

    words = lambda n: " ".join(["word"] * n)
    assert any("needs 'Type: barrier.'" in p for p in fmt(QUOTE, "opinion"))
    assert any("needs 'Type: barrier.'" in p for p in pc.check_text(pc.QUOTES, doc().replace(" Type: barrier.", ""), set()))
    assert fmt(words(25), "barrier") == [] and any("longer than 25" in p for p in fmt(words(26), "barrier"))
    assert fmt(words(40), "ai_limited_by_real_world") == []
    assert any("longer than 40" in p for p in fmt(words(41), "ai_limited_by_real_world"))


def test_quote_must_start_and_end_on_whole_words(data):
    turn = "I cannot afford treatment."
    assert not pc.in_turn("I can", turn)  # stops partway through "cannot" and reverses the meaning
    assert not pc.in_turn("annot afford", turn)  # starts partway through a word
    assert pc.in_turn("I cannot afford", turn) and pc.in_turn("I  cannot\nafford treatment.", turn)
    cut = " ".join(QUOTE.split()[:-1]) + " " + QUOTE.split()[-1][:3]  # last word cut short
    assert any("not word for word" in p for p in run(data, {pc.QUOTES: doc(quote=cut)}))

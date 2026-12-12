"""The public site: the build (site/build.py) and the privacy check on built output (privacy_check.py --dir)."""

from __future__ import annotations

import collections
import csv
import html
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pc = load("privacy_check", "scripts/privacy_check.py")
build = load("site_build", "site/build.py")
PAGES = [f for f, _ in build.PAGES]


@pytest.fixture(scope="module")
def site(tmp_path_factory, monkeypatch_module):
    out = tmp_path_factory.mktemp("site")
    monkeypatch_module.setattr("sys.argv", ["build.py", "--out", str(out)])
    build.main()
    return out


@pytest.fixture(scope="module")
def monkeypatch_module():
    mp = pytest.MonkeyPatch()
    yield mp
    mp.undo()


def text_of(page: str) -> str:
    """Visible text, without the interview quotes (which are verbatim and exempt from wording rules)."""
    page = re.sub(r"<blockquote>.*?</blockquote>", " ", page, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", page))


def test_pages_exist_with_one_title_and_the_same_navigation(site):
    for f in PAGES:
        page = (site / f).read_text(encoding="utf-8")
        assert len(re.findall(r"<h1[ >]", page)) == 1, f
        nav = re.search(r'<nav class="site-nav".*?</nav>', page, flags=re.S).group(0)
        assert re.findall(r'href="([^"]+)"', nav) == PAGES
        assert re.findall(r'<a href="([^"]+)" aria-current="page"', nav) == [f]


def test_no_scripts_and_nothing_loaded_from_other_sites(site):
    for f in PAGES:
        page = (site / f).read_text(encoding="utf-8")
        assert "<script" not in page and "<iframe" not in page and "<img" not in page
        assert re.findall(r'<link[^>]+href="([^"]+)"', page) == ["style.css"]
    css = (site / "style.css").read_text(encoding="utf-8")
    assert "http" not in css and all((site / u).exists() for u in re.findall(r'url\("([^"]+)"\)', css))


def test_ids_are_unique_and_local_links_resolve(site):
    for f in PAGES:
        page = (site / f).read_text(encoding="utf-8")
        ids = re.findall(r'\bid="([^"]+)"', page)
        assert [k for k, n in collections.Counter(ids).items() if n > 1] == [], f
        for href in re.findall(r'href="([^"]+)"', page):
            if href.startswith("#"):
                assert href[1:] in ids, (f, href)
            elif not href.startswith("http"):
                assert (site / href.split("#")[0]).exists(), (f, href)


def test_links_into_this_repository_point_to_files_that_exist(site):
    # Files that are not public (the pipeline branch, its run outputs) are named, never linked: a link would 404.
    for f in PAGES:
        for href in re.findall(r'href="([^"]+)"', (site / f).read_text(encoding="utf-8")):
            if href.startswith(build.BLOB):
                assert (ROOT / href[len(build.BLOB):].split("#")[0]).is_file(), (f, href)


def test_methods_counts_match_the_public_record(site):
    # The self-harm-warned count in the public index, which the Methods page sets beside the pipeline's count.
    import gzip

    with gzip.open(ROOT / "docs/sdoh_map/interview_index.csv.gz", "rt", encoding="utf-8") as f:
        flagged = sum(r["never_quote"] == "1" for r in csv.DictReader(f))
    section = " ".join(text_of((site / "methods.html").read_text(encoding="utf-8")).split())
    assert f"The public release marks {flagged:,} interviews with this warning" in section
    # The published page never carried PR #1's line about two interviews; only PR #1 did.
    assert "An earlier version of this page" not in section


def test_coder_agreement_is_labelled_as_an_estimate_on_model_output(site):
    page = (site / "methods.html").read_text(encoding="utf-8")
    captions = [c for c in re.findall(r"<caption>(.*?)</caption>", page, flags=re.S) if "Agreement between" in c]
    assert captions and all("Statistical estimates on two models' codes" in c for c in captions)
    # "passed validation" reads as "validated"; the page says what the checks cover instead
    assert "passed validation" not in text_of(page)


def test_methods_says_plainly_that_the_pipeline_sources_are_not_public(site):
    section = text_of((site / "methods.html").read_text(encoding="utf-8").split('<h2 id="coders">', 1)[1])
    assert "The sources for this section are not public yet." in " ".join(section.split())


def test_every_findings_table_states_measure_unit_denominator_cohort_and_script(site):
    page = (site / "findings.html").read_text(encoding="utf-8")
    sections = re.split(r'<h2 id="t\d+">', page)[1:]
    assert len(sections) == 9
    for k, sec in enumerate(sections, 1):
        sec = sec.split('<h2 id="limits">')[0]
        for label in ("Measure", "Unit", "Denominator", "Cohort and filter", "Kind of number", "Made by", "Data"):
            assert f"<dt>{label}</dt>" in sec, (k, label)
        assert re.search(r"<dt>Made by</dt><dd>.*?/blob/main/scripts/", sec, flags=re.S), k
        assert sec.count("<table>") == 1 and "<caption>" in sec, k
        assert re.search(r"<dt>Denominator</dt><dd>[^<]*\d", sec) or "each row gives its n" in sec, k


def test_precision_figures_carry_the_provisional_label(site):
    page = (site / "findings.html").read_text(encoding="utf-8")
    label = build.PROVISIONAL
    assert label == "Provisional: self-labelled, awaiting blind human re-label"
    checked = 0
    for sec in re.split(r'<h2 id="t\d+">', page)[1:]:
        if "Strict share" in sec or "Estimate per 1,000" in sec:  # sections 2 and 3: built on the model's labels
            assert f'<p class="provisional">{label}.</p>' in sec, sec[:60]
            assert "Human grade: Not assessed" in sec
            checked += 1
    assert checked == 2
    for caption in re.findall(r"<caption>(.*?)</caption>", page, flags=re.S):
        if re.search(r"model|estimated", caption, flags=re.I):
            assert label in caption, caption
    assert label in (site / "methods.html").read_text(encoding="utf-8")


def test_no_unsupported_claims(site):
    banned = re.compile(r"\b(validated|accurate|trusted|clinically proven|proven|guaranteed)\b", re.I)
    for f in PAGES:
        found = banned.findall(text_of((site / f).read_text(encoding="utf-8")))
        assert found == [], (f, found)
    for f in PAGES:
        assert "not peer reviewed" in text_of((site / f).read_text(encoding="utf-8")).lower()


def test_coder_setup_matches_the_sample_lists_and_cites_the_draw(site):
    sample = (ROOT / "data/sample_ids_coder.txt").read_text(encoding="utf-8").splitlines()
    blind = (ROOT / "data/sample_ids_blind200.txt").read_text(encoding="utf-8").splitlines()
    assert len(sample) == len(set(sample)) == 2500 and all(sample)
    assert blind == sample[:200]

    page = (site / "methods.html").read_text(encoding="utf-8")
    section = page.split('<h2 id="coders">', 1)[1].split("<h2", 1)[0]
    for url in (build.REPO + "/pull/1", build.BLOB + "data/sample_ids_coder.txt",
                build.BLOB + "data/sample_ids_blind200.txt"):
        assert f'href="{url}"' in section
    text = " ".join(text_of(section).split())
    documented, marker, gaps = text.partition("not yet documented")
    for detail in ("first 2,500", "first 200", "20261210", "Sonnet 5.5", "Opus 5.5", "Gemini 4 Neon",
                   "blind", "Haiku 5.5", "91,835 HEALTH", "Fable 5.2", "positions 0 to 1,099",
                   "one has none from either model", "Cohen's kappa", "Gwet's AC1",
                   build.PIPELINE_BRANCH, build.PIPELINE_COMMIT):
        assert detail in documented
    for code, same, kappa, ac1 in build.CODER_AGREEMENT:
        assert all(x in documented for x in (code, same, kappa, ac1)), code
    assert marker and "keyword list" in gaps and "not been measured" in gaps
    # The pipeline branch and its run outputs are not public: cite them by path, never as a dead link.
    assert 'href="' + build.BLOB + "out/" not in section and "barriers-pipeline-v1/" not in section


def test_methods_links_to_the_full_citation_without_printing_the_author_list(site):
    page = (site / "methods.html").read_text(encoding="utf-8")
    assert build.src("docs/medredflag.md") in page
    assert "arXiv:2601.09853" in page and "10.1186/1475-9276-12-18" in page
    assert "author={" not in page and "repository-only" not in page


def test_numbers_match_the_tables(site):
    page = text_of((site / "findings.html").read_text(encoding="utf-8"))
    assert "187,098 public interviews" in page and "n = 93,372 English-language interviews" in page
    rows = re.findall(r"against[^\d]*?(\d+)\s+78\b", page)  # Table 9: fields that differ, then fields tested
    assert rows == ["19", "2", "9", "0"], rows


def test_built_site_passes_the_privacy_check(site):
    listed = pc.parse_quotes((ROOT / pc.QUOTES).read_text(encoding="utf-8"))[0]
    files, texts, problems = pc.check_dir(site, listed, set())
    assert problems == [] and set(PAGES) <= set(files)


def test_quotes_page_shows_exactly_the_quotes_listed_in_docs_quotes_md(site):
    page = (site / "quotes.html").read_text(encoding="utf-8")
    shown = [html.unescape(q) for q in re.findall(r"<blockquote><p>(.*?)</p></blockquote>", page, flags=re.S)]
    listed = pc.parse_quotes((ROOT / pc.QUOTES).read_text(encoding="utf-8"))[0]
    assert sorted(shown) == sorted(q["quote"] for q in listed) and len(shown) == len(set(shown))
    captions = re.findall(r"<figcaption>(.*?)</figcaption>", page, flags=re.S)
    assert len(captions) == len(listed)
    for q in listed:
        assert any(f"<code>{q['id']}</code>, turn {q['turn']}." in c and "CC BY 4.0" in c for c in captions), q["id"]
    for f in PAGES:  # no other page holds a quote
        if f != "quotes.html":
            assert "<blockquote" not in (site / f).read_text(encoding="utf-8"), f


# ---- privacy_check.py --dir on a synthetic site (the quote is invented)

QUOTE = "the quiet lighthouse keeper counted every passing ship before dawn each morning"
OTHER = "a second invented sentence about orange kites drifting slowly over the empty harbour wall"
LISTED = [{"line": 1, "quote": QUOTE, "id": "r1-ok", "turn": 1}]


@pytest.fixture
def data(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    turns = [{"idx": 0, "role": "assistant", "text": "What would you like to change?"},
             {"idx": 1, "role": "user", "text": f"Some words first. {QUOTE}. And then {OTHER}."}]
    path = tmp_path / "interviews.parquet"
    pq.write_table(pa.Table.from_pylist([
        {"id": "r1-ok", "content_warnings": [], "turns": turns},
        {"id": "r1-warned", "content_warnings": ["suicide or self-harm"], "turns": turns}]), path)
    return path


def run_dir(tmp_path, data, pages, listed=LISTED):
    """What `privacy_check.py --dir DIR --against-data DATA` reports for these pages and listed quotes."""
    base = tmp_path / "built"
    base.mkdir(parents=True)
    for name, body in pages.items():
        (base / name).write_text(f"<!doctype html><html><body>{body}</body></html>", encoding="utf-8")
    return pc.check_dir(base, listed, set(), data)[2]


def test_listed_quote_is_allowed_on_the_quotes_page_only(tmp_path, data):
    quote = f"<blockquote><p>{QUOTE.capitalize().replace('keeper', '<em>keeper</em>')}</p></blockquote>"
    exact = f"<blockquote><p>{QUOTE}</p></blockquote>"
    assert run_dir(tmp_path / "a", data, {"quotes.html": exact, "index.html": "<p>Nothing quoted here.</p>"}) == []
    out = run_dir(tmp_path / "b", data, {"quotes.html": exact, "index.html": exact})
    assert any(p.startswith("index.html") and "quotes belong only there" in p for p in out)
    assert any(p.startswith("index.html") and "participant turn" in p for p in out)
    # a quote that is altered (here: case and markup) is no longer the listed quote, so it is checked as text
    assert any(p.startswith("quotes.html") for p in run_dir(tmp_path / "c", data, {"quotes.html": quote}))


def test_other_interview_text_fails_anywhere_even_inside_markup(tmp_path, data):
    hidden = OTHER.replace("orange kites", "<strong>orange</strong> <a href='x.html'>kites</a>")
    for name in ("quotes.html", "findings.html"):
        out = run_dir(tmp_path / name, data, {name: f"<p>{hidden}</p>"})
        assert any(p.startswith(name) and "participant turn" in p for p in out), name



def test_a_listed_quote_that_fails_its_own_check_is_not_exempt_on_the_site(tmp_path, data):
    # Listing a quote in docs/quotes.md must not be enough to publish it: the quote has to pass against the data.
    page = {"quotes.html": f"<blockquote><p>{QUOTE}</p></blockquote>"}
    for name, bad, why in [("warned", {"id": "r1-warned"}, "content warning"),
                           ("turn", {"turn": 0}, "not a participant turn"),
                           ("missing", {"id": "r1-nowhere"}, "not in the data")]:
        out = run_dir(tmp_path / name, data, page, [{**LISTED[0], **bad}])
        assert any(p.startswith(pc.QUOTES) and why in p and "no exemption" in p for p in out), (name, out)
    # the content-warned interview does hold these words, so the page itself is flagged too
    out = run_dir(tmp_path / "warned2", data, page, [{**LISTED[0], "id": "r1-warned"}])
    assert any(p.startswith("quotes.html") and "participant turn" in p for p in out)
    assert run_dir(tmp_path / "good", data, page) == []

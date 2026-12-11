"""Privacy and cost checks for files in this repository.

    python scripts/privacy_check.py --staged          # files staged for commit (pre-commit hook)
    python scripts/privacy_check.py --all             # every tracked file
    python scripts/privacy_check.py --diff origin/main  # files changed against a base
    python scripts/privacy_check.py --all --against-data scripts/explore/_local/raw/transcripts.parquet
    python scripts/privacy_check.py --dir _site       # the built site (python site/build.py), not tracked by git

Fails (exit 1) when a checked file:
  1. is interview data or local output: anything under _local/, .parquet,
     .jsonl, .jsonl.zip, a file named like transcripts, compiled Python, .env;
  2. is a notebook with saved outputs;
  3. contains an absolute local path, an email address, or something shaped
     like an API key or private key;
  4. is a CSV with a text-like column (text, turns, quote, snippet, ...) or any
     cell longer than 300 characters;
  5. imports a paid model SDK or names a paid model API endpoint, unless the
     file is listed in .github/paid_calls_allowlist.txt (owner approval only);
  6. with --against-data: shares a run of 10 consecutive words with any
     participant turn in the downloaded interviews. Words are taken from each
     file's whole text, not line by line: the text is NFKC-normalized and
     lowercased, and a word is a run of letters and digits, so line breaks,
     punctuation and markdown symbols (* _ # > | - and backticks) are ignored.
     A quote still matches when it is wrapped, bolded or split by a bullet.
     The same rule is applied to participant turns. Only the file and the line
     where the run starts are printed, never the matching words, so the check
     is safe in public CI logs. Scripts without spaces, such as Japanese and
     Chinese, are not covered: a run of such characters counts as one word.
  7. breaks the quote rules. docs/quotes.md is the only file that may hold
     participant text, and only the quotes it lists: each a one-line
     blockquote followed by an "Interview `ID`, turn N" line that names its
     type, "Type: barrier." (25 words or fewer) or
     "Type: ai_limited_by_real_world." (40 words or fewer). Its other lines
     get check 6 like any file. With --against-data,
     each listed quote must appear word for word in that participant turn,
     from an interview with no content warning. A listed quote that appears in
     any other tracked file also fails. The owner reviews every quote before it
     is added.
  8. with --dir: the same checks on every file of a built folder. Pages are
     read as visible text, so markup cannot hide or break a match. The listed
     quotes may appear on the site's quotes page (quotes.html) and nowhere
     else; everything else on that page is checked like any other text.
     With --against-data, each listed quote is first checked against its
     interview turn (word for word, no content warning); one that fails is
     reported and gets no exemption.

Uses only the standard library, plus pyarrow for --against-data.
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST = ROOT / ".github" / "paid_calls_allowlist.txt"

FORBIDDEN_PATHS = [
    (re.compile(r"(^|/)_local/"), "local data folder"),
    (re.compile(r"\.parquet$"), "parquet data file"),
    (re.compile(r"\.jsonl(\.zip|\.gz)?$"), "JSON Lines data file"),
    (re.compile(r"(^|/)transcripts[^/]*$", re.I), "transcript file"),
    (re.compile(r"(^|/)__pycache__/|\.py[co]$"), "compiled Python (embeds local paths)"),
    (re.compile(r"(^|/)\.env(\..*)?$"), "environment file"),
    (re.compile(r"(^|/)\.ipynb_checkpoints/"), "notebook checkpoint"),
]
TEXT_SUFFIXES = {".py", ".md", ".txt", ".csv", ".tsv", ".yaml", ".yml", ".json", ".toml", ".cfg",
                 ".ini", ".sh", ".r", ".qmd", ".rmd", ".ipynb", ".html", ""}
LOCAL_PATH = re.compile(r"(?<![\w.])/(?:home|Users|root)/[\w.-]+|[A-Za-z]:\\Users\\|/tmp/claude", re.I)
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
EMAIL_OK = re.compile(r"^(noreply|no-reply)@", re.I)
SECRETS = re.compile(
    r"sk-ant-[A-Za-z0-9_-]{10,}|\bsk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}|\bghp_[A-Za-z0-9]{20,}"
    r"|\bhf_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
TEXT_COLUMNS = {"text", "turns", "turn_text", "content", "quote", "quotes", "snippet", "snippets",
                "transcript", "utterance", "message", "answer", "answer_text", "excerpt", "passage"}
MAX_CELL = 300
PAID_IMPORT = re.compile(r"^\s*(?:import|from)\s+(?:anthropic|openai|google\.generativeai|google\.genai|cohere|mistralai)\b", re.M)
PAID_ENDPOINT = re.compile(r"api\.anthropic\.com|api\.openai\.com|generativelanguage\.googleapis\.com")
SHINGLE = 10
WORD = re.compile(r"[^\W_]+")  # letters and digits; underscores, punctuation and symbols split words
SELF = {"scripts/privacy_check.py", "tests/test_privacy_check.py"}
QUOTES = "docs/quotes.md"
SITE_QUOTES_PAGE = "quotes.html"  # the one built page that may show the listed quotes
QUOTE_TYPES = {"barrier": 25, "ai_limited_by_real_world": 40}  # type: most words
ATTRIBUTION = re.compile(r"^Interview `(?P<id>[^`]+)`, turn (?P<turn>\d+)\b")
QUOTE_TYPE = re.compile(r"\bType: (?P<type>\w+)\.")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def select_files(mode: str, base: str | None) -> list[str]:
    if mode == "staged":
        out = git("diff", "--cached", "--name-only", "--diff-filter=ACMR")
    elif mode == "diff":
        out = git("diff", "--name-only", "--diff-filter=ACMR", f"{base}...HEAD")
    else:
        out = git("ls-files")
    return [l for l in out.splitlines() if l.strip()]


def read(path: str, staged: bool) -> bytes:
    if staged:
        return subprocess.run(["git", "show", f":{path}"], cwd=ROOT, capture_output=True, check=True).stdout
    return (ROOT / path).read_bytes()


def allowlisted() -> set[str]:
    if not ALLOWLIST.exists():
        return set()
    return {l.strip() for l in ALLOWLIST.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}


def check_text(path: str, text: str, allow: set[str]) -> list[str]:
    problems = []
    suffix = Path(path).suffix.lower()
    if path not in SELF:
        for n, line in enumerate(text.splitlines(), 1):
            if LOCAL_PATH.search(line):
                problems.append(f"{path}:{n}: absolute local path")
            for m in EMAIL.finditer(line):
                if not EMAIL_OK.match(m.group(0)):
                    problems.append(f"{path}:{n}: email address")
            if SECRETS.search(line):
                problems.append(f"{path}:{n}: looks like an API key or private key")
        if suffix in {".py", ".ipynb", ".sh", ".r", ".qmd", ".rmd"} and path not in allow:
            if PAID_IMPORT.search(text) or PAID_ENDPOINT.search(text):
                problems.append(f"{path}: paid model SDK or endpoint; needs the owner's approval in "
                                f".github/paid_calls_allowlist.txt")
    if suffix in {".csv", ".tsv"}:
        try:
            rows = csv.reader(io.StringIO(text), delimiter="\t" if suffix == ".tsv" else ",")
            header = next(rows, [])
            bad = sorted(TEXT_COLUMNS & {h.strip().lower() for h in header})
            if bad:
                problems.append(f"{path}: text-like column(s) {bad}")
            for n, row in enumerate(rows, 2):
                if any(len(c) > MAX_CELL for c in row):
                    problems.append(f"{path}:{n}: cell longer than {MAX_CELL} characters")
                    break
        except csv.Error as e:
            problems.append(f"{path}: unreadable CSV ({e})")
    if path == QUOTES:
        problems += parse_quotes(text)[1]
    if suffix == ".ipynb":
        try:
            nb = json.loads(text)
            if any(c.get("outputs") for c in nb.get("cells", [])):
                problems.append(f"{path}: notebook has saved outputs; clear them before committing")
        except json.JSONDecodeError:
            problems.append(f"{path}: notebook is not valid JSON")
    return problems


def parse_quotes(text: str) -> tuple[list[dict], list[str]]:
    """Quotes listed in docs/quotes.md: a one-line '> ' blockquote, then an 'Interview `ID`, turn N' line."""
    quotes, problems = [], []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.startswith(">"):
            continue
        quote = line[1:].strip()
        nxt = next((l for l in lines[i + 1 :] if l.strip()), "")
        m, t = ATTRIBUTION.match(nxt), QUOTE_TYPE.search(nxt)
        if not m:
            problems.append(f"{QUOTES}:{i + 1}: quote is not followed by an 'Interview `ID`, turn N' line")
        elif not t or t["type"] not in QUOTE_TYPES:
            problems.append(f"{QUOTES}:{i + 1}: attribution needs 'Type: barrier.' or 'Type: ai_limited_by_real_world.'")
        elif len(quote.split()) > QUOTE_TYPES[t["type"]]:
            problems.append(f"{QUOTES}:{i + 1}: quote is longer than {QUOTE_TYPES[t['type']]} words for its type")
        else:
            quotes.append({"line": i + 1, "quote": quote, "id": m["id"], "turn": int(m["turn"])})
    return quotes, problems


def strip_listed_quotes(path: str, text: str) -> tuple[str, list[dict]]:
    """For docs/quotes.md, blank the lines of its listed quotes (the rest is checked as usual)."""
    if path != QUOTES:
        return text, []
    quotes = parse_quotes(text)[0]
    keep = {q["line"] for q in quotes}
    return "\n".join("" if n in keep else l for n, l in enumerate(text.splitlines(), 1)), quotes


def quotes_elsewhere(texts: dict[str, str], quotes: list[dict]) -> list[str]:
    """A listed quote may appear only in docs/quotes.md (works without the data)."""
    def flat(t):
        return " " + " ".join(words(t)) + " "

    out = []
    for path, text in texts.items():
        if path == QUOTES:
            continue
        body = flat(text)
        out += [f"{path}: repeats the quote on {QUOTES}:{q['line']}; quotes belong only there"
                for q in quotes if flat(q["quote"]).strip() and flat(q["quote"]) in body]
    return out


def site_text(path: str, text: str, quotes: list[dict]) -> str:
    """Visible text of a built file. On the site's quotes page the listed quotes are blanked, the rest is kept."""
    if Path(path).suffix.lower() in {".html", ".htm", ".svg"}:
        text = re.sub(r"<[^>]*>", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)  # tags to spaces, lines kept
        text = html.unescape(text)
    if path == SITE_QUOTES_PAGE:
        for q in quotes:
            exact = r"\s+".join(re.escape(w) for w in q["quote"].split())
            text = re.sub(r"(?<!\w)" + exact + r"(?!\w)", " | ", text)
    return text


def in_turn(quote: str, text: str) -> bool:
    """The quote appears word for word in the turn, starting and ending on whole words (spacing aside)."""
    q, t = " ".join(quote.split()), " ".join(text.split())
    return bool(q) and re.search(r"(?<!\w)" + re.escape(q) + r"(?!\w)", t) is not None


def quote_problems(quotes: list[dict], data: Path) -> dict[int, str]:
    """What is wrong with each listed quote, keyed by its line in docs/quotes.md. A quote that passes is absent.

    A quote passes when it is word for word in the named participant turn of an interview with no content warning.
    """
    import pyarrow.parquet as pq

    if not quotes:
        return {}
    ids = sorted({q["id"] for q in quotes})
    tbl = pq.read_table(data, columns=["id", "turns", "content_warnings"], filters=[("id", "in", ids)])
    rows = {r["id"]: r for r in tbl.to_pylist()}
    bad = {}
    for q in quotes:
        r = rows.get(q["id"])
        if r is None:
            bad[q["line"]] = f"interview {q['id']} is not in the data"
        elif r["content_warnings"]:
            bad[q["line"]] = f"interview {q['id']} has a content warning and may not be quoted"
        else:
            turn = next((t for t in r["turns"] or [] if t["idx"] == q["turn"]), None)
            if turn is None or turn["role"] != "user":
                bad[q["line"]] = f"turn {q['turn']} of {q['id']} is not a participant turn"
            elif not in_turn(q["quote"], turn["text"] or ""):
                bad[q["line"]] = f"quote is not word for word in turn {q['turn']} of {q['id']}"
    return bad


def check_quotes(quotes: list[dict], data: Path) -> list[str]:
    return [f"{QUOTES}:{line}: {why}" for line, why in sorted(quote_problems(quotes, data).items())]


def words(text: str) -> list[str]:
    """Normalized words: NFKC, lowercase, runs of letters and digits only."""
    return WORD.findall(unicodedata.normalize("NFKC", text).lower())


def shingles(text: str):
    toks = words(text)
    for i in range(len(toks) - SHINGLE + 1):
        yield " ".join(toks[i : i + SHINGLE])


def file_shingles(text: str):
    """Shingles over a file's whole text, each with the line its first word is on."""
    toks, lines = [], []
    for n, line in enumerate(text.splitlines(), 1):
        for w in words(line):
            toks.append(w)
            lines.append(n)
    for i in range(len(toks) - SHINGLE + 1):
        yield " ".join(toks[i : i + SHINGLE]), lines[i]


def check_against_data(texts: dict[str, str], data: Path, show: bool) -> list[str]:
    import pyarrow.parquet as pq

    where: dict[int, tuple[str, int]] = {}
    for path, text in texts.items():
        for s, n in file_shingles(text):
            where.setdefault(hash(s), (path, n))
    if not where:
        return []
    hits: dict[tuple[str, int], str] = {}
    pf = pq.ParquetFile(data)
    for g in range(pf.metadata.num_row_groups):
        for row in pf.read_row_group(g, columns=["id", "turns"]).to_pylist():
            for t in row["turns"] or []:
                if t["role"] != "user":
                    continue
                for s in shingles(t["text"] or ""):
                    loc = where.get(hash(s))
                    if loc and loc not in hits:
                        hits[loc] = s
    out = []
    for (path, n), s in sorted(hits.items()):
        msg = f"{path}:{n}: {SHINGLE} consecutive words starting on this line match a participant turn"
        out.append(msg + (f" [{s}]" if show else ""))
    return out


def readable(path: str, raw: bytes) -> bool:
    return Path(path).suffix.lower() in TEXT_SUFFIXES and len(raw) <= 20_000_000 and b"\0" not in raw[:4096]


def check_dir(base: Path, quotes: list[dict], allow: set[str], data: Path | None = None,
              show: bool = False) -> tuple[list[str], dict[str, str], list[str]]:
    """Files, visible texts and problems for a built folder (--dir), given the quotes listed in docs/quotes.md.

    With `data`, each listed quote is first checked against its interview turn. A quote that fails is reported
    and gets no exemption, so the page that shows it is also caught by the participant-text check.
    """
    failed = quote_problems(quotes, data) if data else {}
    problems = [f"{QUOTES}:{line}: {why}; no exemption on the site" for line, why in sorted(failed.items())]
    exempt = [q for q in quotes if q["line"] not in failed]
    files = sorted(f.relative_to(base).as_posix() for f in base.rglob("*") if f.is_file())
    texts = {}
    for path in files:
        problems += [f"{path}: {why}" for rx, why in FORBIDDEN_PATHS if rx.search(path)]
        raw = (base / path).read_bytes()
        if readable(path, raw):
            text = raw.decode("utf-8", errors="replace")
            problems += check_text(path, text, allow)
            texts[path] = site_text(path, text, exempt)
    problems += quotes_elsewhere(texts, exempt)
    if data:
        problems += check_against_data(texts, data, show)
    return files, texts, problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--staged", action="store_true")
    g.add_argument("--all", action="store_true")
    g.add_argument("--diff", metavar="BASE")
    g.add_argument("--dir", type=Path, metavar="DIR", help="check every file under a built folder, such as _site")
    ap.add_argument("--against-data", type=Path, metavar="PARQUET")
    ap.add_argument("--show", action="store_true",
                    help="print the matching words for --against-data (local use only, never in CI)")
    a = ap.parse_args()
    allow = allowlisted()
    listed = parse_quotes((ROOT / QUOTES).read_text(encoding="utf-8"))[0] if (ROOT / QUOTES).exists() else []
    if a.dir:
        files, texts, problems = check_dir(a.dir.resolve(), listed, allow, a.against_data, a.show)
    else:
        mode = "staged" if a.staged else ("diff" if a.diff else "all")
        files = select_files(mode, a.diff)
        problems, texts, quotes = [], {}, []
        for path in files:
            problems += [f"{path}: {why}" for rx, why in FORBIDDEN_PATHS if rx.search(path)]
            try:
                raw = read(path, mode == "staged")
            except (OSError, subprocess.CalledProcessError):
                continue
            if not readable(path, raw):
                continue
            text = raw.decode("utf-8", errors="replace")
            problems += check_text(path, text, allow)
            text, found = strip_listed_quotes(path, text)
            quotes += found
            if path not in SELF:
                texts[path] = text
        if not quotes and mode != "all":
            quotes = listed
        problems += quotes_elsewhere(texts, quotes)
        if a.against_data:
            problems += check_against_data(texts, a.against_data, a.show)
            problems += check_quotes(quotes, a.against_data)
    for p in problems:
        print("FAIL", p)
    print(f"privacy check: {len(files)} files, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

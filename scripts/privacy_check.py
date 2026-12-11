"""Privacy and cost checks for files in this repository.

    python scripts/privacy_check.py --staged          # files staged for commit (pre-commit hook)
    python scripts/privacy_check.py --all             # every tracked file
    python scripts/privacy_check.py --diff origin/main  # files changed against a base
    python scripts/privacy_check.py --all --against-data scripts/explore/_local/raw/transcripts.parquet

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

Uses only the standard library, plus pyarrow for --against-data.
"""

from __future__ import annotations

import argparse
import csv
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
    if suffix == ".ipynb":
        try:
            nb = json.loads(text)
            if any(c.get("outputs") for c in nb.get("cells", [])):
                problems.append(f"{path}: notebook has saved outputs; clear them before committing")
        except json.JSONDecodeError:
            problems.append(f"{path}: notebook is not valid JSON")
    return problems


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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--staged", action="store_true")
    g.add_argument("--all", action="store_true")
    g.add_argument("--diff", metavar="BASE")
    ap.add_argument("--against-data", type=Path, metavar="PARQUET")
    ap.add_argument("--show", action="store_true",
                    help="print the matching words for --against-data (local use only, never in CI)")
    a = ap.parse_args()
    mode = "staged" if a.staged else ("diff" if a.diff else "all")
    files = select_files(mode, a.diff)
    allow = allowlisted()
    problems, texts = [], {}
    for path in files:
        for rx, why in FORBIDDEN_PATHS:
            if rx.search(path):
                problems.append(f"{path}: {why}")
        if Path(path).suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            raw = read(path, mode == "staged")
        except (OSError, subprocess.CalledProcessError):
            continue
        if len(raw) > 20_000_000 or b"\0" in raw[:4096]:
            continue
        text = raw.decode("utf-8", errors="replace")
        problems += check_text(path, text, allow)
        if path not in SELF:
            texts[path] = text
    if a.against_data:
        problems += check_against_data(texts, a.against_data, a.show)
    for p in problems:
        print("FAIL", p)
    print(f"privacy check: {len(files)} files, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

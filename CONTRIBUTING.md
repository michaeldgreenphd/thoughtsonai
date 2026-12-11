# Contributing

Thanks for helping. Read the data rules in `README.md` first; everything below
assumes them.

## Branches and pull requests

1. Start from an issue. Open issues are on GitHub and listed in
   `docs/issues/README.md`. To propose a new one, add a draft to `docs/issues/`;
   the owner opens it on GitHub.
2. Branch from an up-to-date `main`:
   `git switch main && git pull && git switch -c <your-github-handle>/<short-topic>`.
3. Keep each pull request to one question or change. Commit in small steps with
   messages that say what changed and why.
4. Push your branch and open a **draft** pull request against `main`. Fill in the
   template, including the privacy checklist.
5. CI runs the tests and the privacy checks. A pull request needs CI passing and
   the owner's review.
6. The owner merges (squash merge). Don't merge your own pull request, push to
   `main`, or force-push a branch someone else is working on.

## Privacy checks before every commit

Turn on the hook once per clone:

```bash
git config core.hooksPath .githooks
```

It runs `python3 scripts/privacy_check.py --staged` on every commit and blocks
the commit if a staged file:

- is interview data or local output (`_local/`, `.parquet`, `.jsonl`, compiled
  Python, `.env`), or a notebook with saved outputs;
- contains an absolute local path, an email address, or something shaped like an
  API key;
- is a CSV with a text-like column (`text`, `quote`, `snippet`, ...) or a cell
  longer than 300 characters;
- imports a paid model SDK without approval (see below).

Before you open a pull request, with the data downloaded, also run the check for
interview text:

```bash
python scripts/privacy_check.py --all --against-data scripts/explore/_local/raw/transcripts.parquet
```

It fails if any tracked file contains 10 consecutive words that also appear, in
the same order, in a participant turn. How the words are compared:

- Each file is read as one text, not line by line, so a quote still matches
  when it is wrapped over lines, split across bullets, or broken by bold or
  italics.
- Files and participant turns get the same treatment: NFKC normalization,
  lowercase, and a word is a run of letters and digits. Line breaks,
  punctuation and markdown symbols (`*`, `_`, `#`, `>`, `|`, `-`, backticks)
  are ignored. An apostrophe or hyphen splits a word in two, on both sides.
- Any changed, added or dropped word breaks the run, and so does anything that
  adds words inside a quote, such as a link URL.
- Only text files are read (`.md`, `.py`, `.csv`, `.txt`, `.yaml`, `.json` and
  similar, and files with no extension). Compressed files such as `.csv.gz`,
  binary files and files over 20 MB are not. Interviewer turns are not compared, and the check skips its own
  script and tests.

It takes about 1 to 2 minutes. CI runs the same check. It prints the file and
the line where the matching run starts, never the words. To see the matching
words on your own machine, add `--show`; never paste them anywhere.

The checks can't catch everything: paraphrase, a name inside a short phrase,
Japanese or Chinese text, and screenshots all get through. So also check by eye
that nothing you add (docs, figure labels, issue and pull request text, commit
messages) quotes or closely paraphrases an interview outside `docs/quotes.md`,
and that interviews with `never_quote = 1` are not described at all.

If a check fails on something you didn't mean to add, unstage it
(`git restore --staged <file>`). If it already reached GitHub, tell the owner
rather than rewriting history yourself.

## Quotes

Quotes go only in `docs/quotes.md`, and only after the owner has reviewed them.
To propose some:

1. Run `python scripts/explore/quote_candidates.py --show` for barrier quotes,
   or add `--mode ai_limited` for AI help that runs into a real-world barrier.
   It writes candidates to the gitignored `scripts/explore/_local/quotes/` and
   prints them, numbered.
   It skips interviews with a content warning, the sensitive topics listed in
   its docstring, and sentences with names, places, ages or dates. Its screens
   are keyword lists, so read every candidate yourself.
2. Tell the owner which candidates you suggest by number and interview ID, never
   by their text: not in an issue, a pull request or a message. The script gives
   the same list on the owner's machine.
3. Add only the quotes the owner approves, in the format at the top of
   `docs/quotes.md`.

The privacy check allows participant text in `docs/quotes.md` only for the
quotes it lists. It checks each one word for word against the named turn,
rejects a quote with no type, one over its type's word limit (25 for
`barrier`, 40 for `ai_limited_by_real_world`) or one from an interview with a
content warning, and
fails if a listed quote appears in any other file. It can't judge whether a
quote is appropriate; that is what the owner's review is for.

## The site

If you change `site/` or a file the site is built from, build it and check the
output too:

```bash
python site/build.py
python scripts/privacy_check.py --dir _site --against-data scripts/explore/_local/raw/transcripts.parquet
```

The check reads the visible text of each built page. The reviewed quotes may
appear on `quotes.html` and on no other page. Read `docs/design/rulebook.md`
before changing how a page looks, and keep every table's measure, unit,
denominator, cohort and script beside it.

## Paid model calls

Calls to paid model APIs (Anthropic, OpenAI, Google and others) are approved by
the repository owner, @michaeldgreenphd, and by no one else. Approval comes
before any call is made, in writing on the issue or pull request, and covers:

- the purpose and the question it answers;
- the model, the number of calls and tokens, and the estimated cost;
- which interviews (an ID file in `data/`) and which fields are sent;
- where outputs go (`scripts/explore/_local/`, never the repository).

After approving, the owner adds the script's path to
`.github/paid_calls_allowlist.txt`. CI fails on paid-model imports or endpoints
in any other file. Never commit API keys, and don't add them to CI. Try the free
route first: the keyword scripts, the index, and reading locally.

## Code style

Clear, concise, simple to audit:

- One script per task. Its docstring says how to run it, what it reads and what
  it writes.
- Plain Python with pandas, pyarrow, PyYAML and matplotlib. Add a dependency only
  with a reason in the pull request.
- Paths relative to the repository root (`Path(__file__)`), never absolute.
- Fixed random seeds: the same inputs give the same outputs. Generated files
  (`docs/sdoh_map/results.md`, tables, figures) are regenerated by their script,
  not edited by hand.
- Short functions, names that say what they hold, comments that say why.
- Tests in `tests/` for anything that parses the codebook or changes counts.
  Tests must run without the interview data.
- Codebook changes go to the owner as a proposal (an issue), not as an edit to
  `config/codebook.yaml`.

## Blind re-label

`docs/sdoh_map/relabel/precision_relabel_blind.csv` is for a person who has not
seen the model's labels. Those labels are not in the repository. If you fill in
the blind file, don't look at earlier versions of the keyword-map files in the
git history first.

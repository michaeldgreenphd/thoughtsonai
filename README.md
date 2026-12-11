# thoughtsonai

Analysis of September 29 to October 7, 2026 Anthropic interviews of users on
their conversations with Claude: what people say gets in the way of health care,
and how they use AI around it.

## The study

- **Data.** Anthropic's public "Your thoughts on AI" dataset: 187,098 interviews
  whose participants agreed to publication, out of 490,074 that Anthropic
  Interviewer ran with Claude users (released December 10, 2026, CC BY 4.0,
  <https://institute.anthropic.com/your-thoughts-on-ai/>). Each interview has an
  ID, country, language, the turns, Anthropic's question tags and content
  warnings.
- **Codebook.** `config/codebook.yaml` (v1.1; readable copy in
  `docs/codebook_v1.md`) codes one row per health interview: whether the
  participant experienced a barrier to care or states one as a view, which
  barrier (Levesque's five access dimensions), what role AI played, the outcome
  of health uses of AI, and how AI failed.
- **Samples.** `data/sample_ids_coder.txt` (2,500 health interviews) and
  `data/sample_ids_blind200.txt` (200 of those, coded three times to measure
  agreement). How they were selected: `docs/analysis_plan_v1.md`.
- **Keyword map.** `scripts/explore/` and `docs/sdoh_map/`: a transparent keyword
  search over all interviews for barriers to care and social needs. Its counts
  are candidates, not prevalence, and its precision figures are provisional.

## Data rules

1. **No interview text in the repository, except reviewed quotes in
   `docs/quotes.md`.** No excerpts or close paraphrases anywhere else, and no
   names of participants or of anyone they mention. Refer to interviews by ID
   only. This covers code, docs, figures, issues, pull requests and commit
   messages. Quotes go only in `docs/quotes.md`, 25 words or fewer each (40
   for two-sentence quotes of AI limited by the real world), and only after
   the owner has reviewed them (`CONTRIBUTING.md`, "Quotes").
2. **Data stays on your machine.** Download it with the one-line command below.
   It lands in `scripts/explore/_local/`, which git ignores; keep every output
   that contains text there too.
3. **Self-harm warnings.** Interviews with a suicide or self-harm content
   warning stay in every count and are flagged (`never_quote = 1` in
   `docs/sdoh_map/interview_index.csv.gz`). Never quote or describe them, in the
   repository or anywhere else.
4. **The dataset's terms.** Don't try to identify or contact anyone in it.
   Credit Anthropic and link the license when you use it.
5. **No paid model calls** without the owner's written approval
   (`CONTRIBUTING.md`).

## Setup

```bash
git clone https://github.com/michaeldgreenphd/thoughtsonai.git && cd thoughtsonai
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements.txt
git config core.hooksPath .githooks   # runs the privacy check before each commit
python -m pytest -q
```

Download the interviews (275 MB) with this one line:

```bash
mkdir -p scripts/explore/_local/raw && curl -fsSL -o scripts/explore/_local/raw/transcripts.parquet https://institute.anthropic.com/your-thoughts-on-ai/download/transcripts.parquet
```

The tests need no data. The keyword scripts do; their run order is in
`scripts/explore/README.md`.

## Where to start

1. `docs/sdoh_map/MORNING.md`: what the keyword map found, and its limits.
2. `docs/codebook_v1.md` and `docs/analysis_plan_v1.md`: what is coded, and for
   which interviews.
3. Issues [#4](https://github.com/michaeldgreenphd/thoughtsonai/issues/4) and
   [#5](https://github.com/michaeldgreenphd/thoughtsonai/issues/5): two starter
   questions, each with the data fields that apply and a first step.
4. `CONTRIBUTING.md`: branches, pull requests, privacy checks and code style,
   before your first pull request.
5. `docs/medredflag.md`: how this work relates to MedRedFlag.

| Path | What it holds |
|---|---|
| `config/codebook.yaml` | Codebook v1.1, the source of truth for codes |
| `data/` | Sample ID lists (IDs only) |
| `docs/` | Codebook copy, analysis plan, MedRedFlag note, issue links and drafts, keyword-map results |
| `scripts/explore/` | Keyword map: lexicon, scan, report, crosswalk, sample comparison |
| `scripts/privacy_check.py` | Checks run by the pre-commit hook and by CI |
| `tests/` | Tests run by CI on every pull request |
| `site/` | Generator for the public site (`site/build.py`), its stylesheet and font files |

## Site

`python site/build.py` writes the public site to `_site/` (ignored by git): five
plain HTML pages built from the Markdown and CSV files in `docs/`, with charts
as static SVG and no JavaScript. `.github/workflows/pages.yml` builds, checks
and publishes it with GitHub Pages on every push to `main`. The design follows
`docs/design/rulebook.md`. The site reads no interview data; the only interview
text it can show is the reviewed quotes in `docs/quotes.md`, on its Quotes page.
The font files in `site/assets/fonts/` are Source Sans 3 under the SIL Open
Font License (`OFL.txt` beside them), not the MIT License.

The code and documentation in this repository are under the MIT License
(`LICENSE`), copyright Michael Green. The interviews are Anthropic's, released
under CC BY 4.0. They are not in this repository, and the MIT License does not
cover them; the tables and the index in `docs/sdoh_map/` are derived from them,
so credit Anthropic when you reuse those.

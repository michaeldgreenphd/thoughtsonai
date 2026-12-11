# scripts/explore: keyword map of barriers to care and social needs

Transparent keyword search over Anthropic's public "Your thoughts on AI"
interviews (CC BY 4.0, https://institute.anthropic.com/your-thoughts-on-ai/).
No models and no API calls. Results are in `docs/sdoh_map/`; start with
`docs/sdoh_map/MORNING.md`.

## Data rules

- `_local/` is gitignored. It holds the downloaded data and every output that
  contains interview text (review snippets). Never commit it.
- Committed outputs hold interview IDs, counts and lexicon terms only.
- `quote_candidates.py` writes candidate quotes to `_local/quotes/` for the
  owner's review (`--mode barrier` or `--mode ai_limited`). Only quotes the
  owner picks go into `docs/quotes.md`.
- Interviews with a suicide or self-harm content warning stay in all counts and
  carry `never_quote = 1` in the index. The review sampler skips them.
- The `question_anchors` lists in `lexicon.yaml` are fragments of Anthropic's
  scripted interviewer questions, used only to find where Q6 and Q7 start; they
  contain no participant text.

## Setup

```bash
mkdir -p scripts/explore/_local/raw
curl -L -o scripts/explore/_local/raw/transcripts.parquet \
  https://institute.anthropic.com/your-thoughts-on-ai/download/transcripts.parquet
pip install pyarrow pandas matplotlib pyyaml tabulate
```

## Run order (from the repository root)

```bash
python3 -I scripts/explore/lexscan.py scan        # about 4 minutes on 4 cores
python3 -I scripts/explore/build_precision.py     # hidden model labels + blind re-label file
python3 -I scripts/explore/report.py              # tables, figures, index, results.md
python3 -I scripts/explore/crosswalk.py           # crosswalk.md and codebook_gaps.md (reads config/codebook.yaml)
python3 -I scripts/explore/compare_sample.py --ids data/sample_ids_coder.txt --out docs/sdoh_map/sample_comparison_coder.md
python3 -I scripts/explore/compare_sample.py --ids data/sample_ids_blind200.txt --reference-ids data/sample_ids_coder.txt \
    --out docs/sdoh_map/sample_comparison_blind200_vs_coder.md
python3 -I scripts/explore/lexscan.py show --items 1-20   # passages for the blind re-label (screen only)
```

## Files

| File | What it does |
|---|---|
| `lexicon.yaml` | Barrier categories, terms per language (13 languages), health-care anchor terms, noise markers, question anchors, matching rules |
| `frameworks.yaml` | Crosswalk of each category to Healthy People 2030, the AHC HRSN screening tool, PRAPARE and Levesque et al. 2013, with citations and verification status |
| `codebook_map.yaml` | Reviewed map from each category to the codes in `config/codebook.yaml` (v1.1), with fit and scope; a hand judgment |
| `lexscan.py` | `scan`: segments each interview by question and matches participant turns. `review`: prints a seeded sample of hits in context for a precision check (text stays in `_local/review/`). `discover`: lists words that are over-represented near health terms. `show`: prints the passage for blind re-label items |
| `build_precision.py` | Reads the model's labels from `_local/review/labels.txt` and writes `_local/relabel/model_labels_hidden.csv` (gitignored, never committed) and the blind file `precision_relabel_blind.csv` (IDs, no text); never overwrites a blind file that holds labels |
| `report.py` | Writes `docs/sdoh_map/tables/*.csv`, `figures/*.png`, `interview_index.csv.gz` and `results.md` |
| `crosswalk.py` | Writes `docs/sdoh_map/crosswalk.md` and `codebook_gaps.md` |
| `compare_sample.py` | Compares a list of interview IDs with the full set, a health proxy, or another ID list; exact tests, Holm-adjusted |

## How matching works

1. **Question segmentation.** The interviewer's question 6 prompt names school,
   health care and government as examples. The scanner marks the first
   interviewer turn that names at least two of those plus a word for "change"
   (pooled across about 30 languages, since the `language` field does not always
   match the language spoken), then the next turn that asks what people would
   *not* want changed (Q7), then the next turn that names Anthropic (Q8).
   Q6 is located in 99.2% of interviews; Q6 and Q7 both in 98.4%.
2. **Participant turns only.** Interviewer text is never searched.
3. **Terms.** English terms apply to every interview; another language's terms
   apply only when the interview's `language` field is that language.
4. **Health proximity.** Access barriers (cost, insurance, waits and so on)
   count as candidates only when a health-care term appears within about 100
   characters (30 for Japanese and Chinese, 60 for Korean). Social needs (food,
   housing, job loss and so on) need no health term.
5. **Exclusions.** A few categories drop hits next to known confounders, for
   example "medicare" next to "hacked" (news of an AI model hacking Medicare)
   or "cost" next to "subscription".

## Hand labels

The labels behind every precision figure so far come from one model labeller
(the Claude session that built the map) and are provisional. A person can
re-label them blind; see `docs/sdoh_map/relabel/README.md`.

`review` prints sampled candidates; labels go in `_local/review/labels.txt`,
one line per sample:

```
cost_affordability en 101 : 1=2 2=0 3=1g ...
```

`1p` the speaker or someone they know experienced it; `1g` stated as a present
fact about the system or people in general; `2` implied by a wish, proposal or
hypothetical; `0` not about this barrier.

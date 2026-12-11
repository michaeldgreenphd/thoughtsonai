# Methods handoff

Check out `astra/methods-coder-setup`, build the site and open `_site/methods.html#coders`.
The base is `claude/pages-site` at `dfc624a`, the head of [PR #9](https://github.com/michaeldgreenphd/thoughtsonai/pull/9).
GitHub already showed that PR as merged when this work began. No new PR or merge.

## Changes by file

| File | Change |
| --- | --- |
| `site/build.py` | Replaced the Coder setup placeholder with the sample order, model roles, two single-coding exceptions and open questions. Linked the source records and distinguished the separate keyword precision check. Omitted repository-only bibliography text from rendered Markdown. |
| `docs/analysis_plan_v1.md` | Updated section 3, which also appears on Methods. Distinguished the reported draw from the observed ID order and corrected the count of distinct interviews. |
| `docs/codebook_v1.md` | Used the study owner's role and the journal citation with DOI on Methods. No definitions or codes changed. |
| `docs/medredflag.md` | Kept the author list in the source BibTeX and used linked publication details and roles on the site. |
| `tests/test_site.py` | Added checks for the ID lists, source links, coder details, limits and the display of citations. |
| `HANDOFF.md` | Recorded the evidence, remaining questions and checks. |

The ID files, machine-readable codebook, quotes, findings and precision labels are unchanged.
The generated site stays out of Git.

## Evidence and limits

- [Merged PR #1](https://github.com/michaeldgreenphd/thoughtsonai/pull/1) reports the random order (seed `20261210`), Claude Sonnet 5.5 and Claude Opus 5.5 on the first 2,500, and only one usable coding for two interviews. Gemini 4 Neon joined both models for blind coding of the first 200. The [commit adding the lists](https://github.com/michaeldgreenphd/thoughtsonai/commit/bcf6ef51b7da96e18c6c7a5f0f9629cb7eee95ea) corroborates the positions and model families. The README gives the purpose as measuring agreement.
- Checked the files directly. The 2,500 IDs are distinct, all appear in the public index and the 200 match the first 200 in order. That check cannot establish how the random order was generated.
- The Pages branch contains no `RUN_NOTES` or interview-coding run log. The keyword-map notes and blind human re-label instructions concern a separate exercise. Codebook v1.1 defines the coding unit and evidence. The public records do not establish which version every run used.

## Not yet documented in the public repository (before the update below)

- Whether the two primary models worked independently across the full sample and exactly what the blind coders could see.
- Whether Fable 5.2 resolved disagreements, which interviews went to a tie-breaker, how final codes were selected and which agreement statistics were used. Commit co-authorship alone cannot establish a coding role.
- The HEALTH filter, the algorithm that produced the fixed order, any stratification or exclusions and the handling of the two single-coding cases.

Before filling those gaps, obtain a citable, text-free protocol or run summary that distinguishes the blind 200 from any adjudication sample.

## Update: checked against the pipeline records (December 11, Claude Code)

The Coder setup on Methods now follows the study's pipeline code and run records. They are not public: the code is on the
local branch `barriers-pipeline-v1` (commit `a774490`), and the run outputs under `out/` stay off GitHub because they hold
codes for individual interviews. The page names each source by path, without a link. No interview text, interview IDs,
per-interview codes or names were added.

| Point | Before | What the runs did | Sources |
| --- | --- | --- | --- |
| Coder independence | Open question | Sonnet 5.5 and Opus 5.5 coded positions 0–2,499 in separate requests holding only coder prompt v1, codebook v1 and one interview; neither saw the other's codes. Gemini 4 Neon then coded 0–199 with the same inputs and never saw the Claude codes. "Blind" means no coder saw another's codes; the Claude codings of the 200 are part of the 2,500 run. | `scripts/code_interviews.py`, `src/barriers/code_llm.py`, `scripts/gemini_addon.py`, `config/study.yaml` |
| Fable adjudication | Open question | Fable 5.2 settled disputed codes in positions 0–1,099 only (dev and agreement samples), seeing the two values as Coder 1 and Coder 2 in random order. December 10: 310 interviews, 573 codes, Opus's value 454 times (79%), Sonnet's 119. Past 1,099 both codings stand. December 11 v1.1 recode of 0–199: 53 of 64 settled, 11 unsettled at the $6 cap. | `scripts/settle.py`, `prompts/adjudicator_prompt_v1.md`, `out/pipeline/report_numbers.json`, `out/pipeline/RECODE_V1_1.md`, `out/call_log.jsonl` |
| HEALTH filter and order | Not documented | Candidates from 11 health tags, two content warnings and English keywords (109,758), then Haiku 5.5 on whole interviews: 91,835 HEALTH. Order by SHA-256 of seed and ID; no stratification or exclusions. No human check yet. | `docs/data_pipeline.md`, `scripts/prefilter.py`, `src/barriers/sample.py`, `src/barriers/pipeline.py`, `out/pipeline/report_numbers.json` |
| Agreement statistics | Not documented | Per code: share of identical answers, Cohen's kappa with a 500-resample bootstrap 95% interval, Gwet's AC1. Sonnet vs Opus on 2,498: `barrier_experienced` 0.73, `barrier_view` 0.80, `primed` 0.49. For the 200: Cohen's kappa per pair and Fleiss' kappa, no intervals. | `scripts/report.py`, `src/barriers/agreement.py`, `out/gemini/agreement.json` |

**Correction.** "Only one usable coding for two interviews" (PR #1 and the previous page) was wrong. Sonnet's coding
passed validation for 2,499 interviews and Opus's for 2,498: one interview has Sonnet's coding only, and one has none.

**Also on the page:** the pipeline branch's analysis plan names only the agreement sample for tie-breaks, but the run
covered the dev positions too; Fable's 79% share for Opus is above the plan's 65% reporting line; and no code can be a
primary result yet, because the repeat runs and planted-barrier checks have not run.

**Still not documented:** the code that built the candidate list and its English keyword list (kept with the local
data); any measure of what the HEALTH filter misses or wrongly admits; and the sources themselves, until the pipeline
branch is published.

Files changed: `site/build.py` (Coder setup, provenance line), `docs/analysis_plan_v1.md` (sections 2 and 3, new
`[pipeline]` tag), `tests/test_site.py` (checks the new details and that unpublished sources are not linked) and this
file.

| Check | Result |
| --- | --- |
| `python site/build.py` | 5 pages built |
| `python -m pytest -q -rxX -p no:cacheprovider` | 52 passed, 1 expected failure (unchanged) |
| `python scripts/privacy_check.py --dir _site` | 10 files, 0 problems, also with `--against-data` |
| `python scripts/privacy_check.py --all --against-data` | 77 files, 0 problems |

## Local checks

| Check | Result |
| --- | --- |
| `python site/build.py` | 5 pages built |
| `python -m pytest -q -rxX -p no:cacheprovider` | 52 passed, 1 expected failure, 4 multiprocessing deprecation warnings |
| `python scripts/privacy_check.py --dir _site` | 10 files, 0 problems, also passed with `--against-data` |
| `python scripts/privacy_check.py --all` | 77 files, 0 problems, also passed with `--against-data` |
| `python scripts/privacy_check.py --staged` | 6 files, 0 problems |
| `git diff --cached --check` | Passed |

The baseline was 50 passed and the same expected failure. The existing
`test_afford_does_not_match_affordance` marker reserves the keyword change for a
lexicon version update. The new tests both passed.

The data checks used a local copy of the public release. Its 187,098 IDs
matched the repository index. The checks covered all 19 listed quotes and
scanned for matching runs of 10 words. They cannot rule out every short
phrase, name or paraphrase. I also reviewed the rendered Methods text and
checked the existing Provisional labels.

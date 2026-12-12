# Analysis plan v1

Written on 2026-12-11 from `config/codebook.yaml` (v1.1), the other project
files and the public history of the two sample lists. Sections 2 and 3 were
then checked against the study's pipeline code and run records.

- **[stated]** means a project file, commit or linked pull request records it.
- **[pipeline]** means the study's pipeline code or run records state it. These
  sources are not public yet: the code is on the branch `barriers-pipeline-v1`
  (commit `a774490`), which is not published, and the run outputs under `out/`
  stay off GitHub. The coder setup on the Methods page names the file for each.
- **[observed]** means a measurement from the cited files.
- **[inferred]** marks my interpretation. Check it before relying on it.
- **[to fill]** marks information the public repository does not yet document.

## 1. What is coded

**[stated]** One row per interview (`unit: interview`). Evidence is participant
turns only (`role == "user"`). The fields are `barrier_experienced`,
`barrier_view` and `primed` (binary); one or more barrier subcodes in the
five access dimensions; `ai_role` (only when `barrier_experienced == 1`); `outcome`
(for any health use of AI, from v1.1); `failure_type` (only when `outcome` is
`failed` or `mixed`); and the derived `barrier_kind`. Definitions:
`docs/codebook_v1.md`.

**[to fill]** The research questions and the planned analyses of these fields.

## 2. Population: the HEALTH filter

**[stated]** `population: health_interviews  # interviews the healthcare filter
marked HEALTH (see docs/analysis_plan_v1.md)`. That comment is everything the
public repository says about the filter.

**[pipeline]** The filter has two steps.

- **Candidates, without a model.** An interview is a candidate if it carries
  one of 11 listed health tags, a content warning for a mental health crisis or
  for drugs or addiction, or (English interviews only) an English health
  keyword in a participant turn: 109,758 candidates.
- **Prefilter.** Claude Haiku 5.5 read each candidate whole and labelled it
  HEALTH or NOT_HEALTH from the participant's words only, saying HEALTH when
  the words left real doubt. On December 10, 2026 it labelled 109,757
  candidates, 91,835 of them HEALTH; one had no readable answer. Interviews
  that were never candidates count as NOT_HEALTH. The 1,458 interviews with the
  suicide or self-harm content warning went through like the others (1,448
  HEALTH).

**[observed]** The public release marks 1,654 interviews with the suicide or
self-harm warning (`never_quote` in `docs/sdoh_map/interview_index.csv.gz`).
Why the pipeline's records count 1,458 has not been checked.

**[to fill]** The code that built the candidate list and its English keyword
list, which are kept with the local copy of the data. No person has checked the
labels, and the planned audit of 2,000 NOT_HEALTH interviews has not been run.

**[stated]** Related: `primed` is defined by reference to "the interviewer
question that names healthcare as an example", and is "filled from the question
tags where the schema allows; otherwise the coder decides from turn order".
**[pipeline]** In the December runs no rule set it, so `primed` is each coder's
own judgment.

**[observed]** From `docs/sdoh_map/sample_comparison_coder_vs_health_proxy.md`:
286 of the 2,500 coder-sample interviews (11.4%) have neither a health-care
keyword in a participant turn nor any of Anthropic's health tags, using the
keyword index in `docs/sdoh_map/interview_index.csv.gz`.

**[inferred]** The candidate rule is wider than that proxy (109,758 interviews
against 96,675): it also counts content warnings and tags the proxy may not,
and the prefilter read the whole interview. Which of these accounts for the 286,
and whether some of them lack health content, has not been checked.

## 3. Samples

**[stated]** [Pull request #1](https://github.com/michaeldgreenphd/thoughtsonai/pull/1)
reports a fixed random order of health interviews (seed `20261210`). The
[commit adding the lists](https://github.com/michaeldgreenphd/thoughtsonai/commit/bcf6ef51b7da96e18c6c7a5f0f9629cb7eee95ea)
identifies positions 0–2,499 for Sonnet and Opus and positions 0–199 for
blind coding by Sonnet, Opus and Gemini. The [study overview](https://github.com/michaeldgreenphd/thoughtsonai/blob/main/README.md#the-study)
says the three codings are used to measure agreement.

**[observed]** `data/sample_ids_coder.txt` lists 2,500 distinct IDs, all in the
public dataset. The 200 IDs in `data/sample_ids_blind200.txt` are the first
200 entries of that list in the same order.

**[observed]** Against every public interview, the 2,500 differ on health
fields, interview length, language (English 56.0% against 49.9%; Japanese 3.8%
against 6.3%) and country. Against a health proxy (interviews with any health
keyword or health tag) only health relevance differs. The 200 differ from the
2,500 on none of 78 fields. Source: `docs/sdoh_map/sample_comparison_*.md`.

**[pipeline]** The order sorts every HEALTH interview, all languages
together, by the SHA-256 hash of the seed and the ID. Nothing is stratified or
left out. Positions 0–99 are the dev sample and 100–1,099 the agreement sample.
Sonnet and Opus coded positions 0–2,499 separately, neither seeing the other's
codes; Gemini 4 Neon then coded 0–199 without seeing the Claude codes. Claude
Fable 5.2 settled disputed codes in positions 0–1,099 only. Agreement is Cohen's
kappa with a bootstrap interval and Gwet's AC1 for each code. Details and
numbers: the coder setup on the Methods page.

## 4. Analyses

**[to fill]** The planned estimates and tables. **[inferred]** Fields the
codebook makes available, listed only as a starting point:

- the share of health interviews with `barrier_experienced == 1` or `barrier_view == 1`;
- the distribution of barrier subcodes and of `barrier_kind`;
- `ai_role` among interviews with an experienced barrier;
- `outcome`, and `failure_type` among failed or mixed outcomes;
- `primed` as a sensitivity split, since the Q6 prompt names healthcare.

## 5. Relation to the keyword map

**[stated]** The keyword map in `scripts/explore/` and `docs/sdoh_map/` is
exploratory. Its counts are keyword candidates, and its precision figures are
provisional (one model labeller, no human check). It is not part of this plan
unless the owner adds it.

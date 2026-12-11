# Analysis plan v1

Written on 2026-12-11 from `config/codebook.yaml` (v1.1), the other project
files and the public history of the two sample lists.

- **[stated]** means a project file, commit or linked pull request records it.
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
repository says about the filter.

**[stated]** Related: `primed` is defined by reference to "the interviewer
question that names healthcare as an example", and is "filled from the question
tags where the schema allows; otherwise the coder decides from turn order".

**[to fill]** The filter itself:

- what it reads (participant turns, interviewer turns, Anthropic's tags);
- how it decides (keywords, a model, people), with the exact rule or prompt and
  any threshold;
- when it was run, on which version of the dataset, and by whom;
- how many of the 187,098 public interviews it marked HEALTH;
- whether it was checked against human judgment, and how.

**[observed]** From `docs/sdoh_map/sample_comparison_coder_vs_health_proxy.md`:
286 of the 2,500 coder-sample interviews (11.4%) have neither a health-care
keyword in a participant turn nor any of Anthropic's health tags, using the
keyword index in `docs/sdoh_map/interview_index.csv.gz`.

**[inferred]** So the HEALTH filter either uses information the keyword index
does not (for example a model reading the full text), or marks some interviews
without health content as HEALTH. Reading a few of those 286 locally would tell
which.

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

**[to fill]** The sampling algorithm, any stratification or exclusions and
the blinding procedure are not yet documented. The public record also leaves
open whether the primary coders worked independently across the full sample,
how disagreements were handled and which agreement statistics were used.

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

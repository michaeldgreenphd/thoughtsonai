# Barriers to formal care and AI use, across all 187,098 interviews

*Draft issue. The owner opens it on GitHub.*

## Question

Do people who describe a barrier to formal health care use AI for health more
often, and when they do, is AI a substitute for care or a bridge to it? Does the
pattern differ by country and language?

The coded sample answers this for 2,500 health interviews. This issue asks
whether a measure checked against those codes can carry the question to the full
public set, which is 75 times larger and covers far more countries.

## Data fields that apply

**Dataset** (`scripts/explore/_local/raw/transcripts.parquet`, downloaded locally):

- `country`, `language`.
- `tags`: health use of AI in the first three questions, path `Wellbeing and
  relationships > Health and fitness` (21,257 interviews; 516 in the coder
  sample); health and medical questions people hold back from AI (question 5,
  9,825); health care as something AI should change (question 6, `Health care`,
  42,524).
- `content_warnings`.

**Keyword index** (`docs/sdoh_map/interview_index.csv.gz`, IDs only):
`b_cost_affordability`, `b_insurance_coverage`, `b_wait_availability`,
`b_distance_transport`, `b_time_work_conflict`, `b_health_literacy_navigation`,
`health_kw_turns`, `health_kw_turns_q6`, `health_relevance`, `seg_status`,
`never_quote`.

**Codebook v1.1** (coded sample): `barrier_experienced`, `barrier_view`, the
affordability and availability subcodes, `ai_role` (`substitute`, `bridge`),
`outcome`, `primed`.

## First step

Once the 2,500 are coded, measure how well the keyword index predicts the codes:
for each access-barrier `b_*` column against `barrier_experienced == 1` (and the
matching subcode), report sensitivity and precision with 95% intervals, overall
and for English and Spanish. No model calls are needed.

Go to the full set only if those numbers are acceptable. Then estimate barrier
by health-use-of-AI by country, using the coded sample to correct the keyword
rates.

Until the codes exist, a count-only cross-tab of access-barrier candidates
against the health-use tags in the full set shows how much there is to work with.

## Cautions

- Keyword precision is provisional (one model labeller, no human check).
- The interviewer's opening turn asks people not to share health details, so
  personal accounts are likely under-reported.
- The question 6 prompt names health care, which raises health talk there
  (`primed`).

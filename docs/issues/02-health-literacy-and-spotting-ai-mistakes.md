# Proposed code: what let people spot an AI mistake about health

*Draft issue. The owner opens it on GitHub. This proposes a new code; it does not
change `config/codebook.yaml`.*

## Question

When people say AI gave them wrong health information, what let them notice? In
particular, do health literacy or past experience with the medical system (a
chronic illness, a past misdiagnosis, caring for someone) help people catch AI
mistakes, compared with checking with a clinician or another source?

## Proposed code (draft for codebook v1.2)

`error_noticed_by`, coded when the participant says AI gave wrong or unsafe
health information (`failure_type == wrong_or_unsafe`):

| Value | Meaning |
|---|---|
| `health_training` | The participant's own clinical or health training |
| `lived_experience_with_care` | Their own or a family member's history with the medical system |
| `checked_with_clinician` | A clinician told them, or they asked one |
| `checked_other_source` | Another AI, a search, a pharmacist, a leaflet |
| `consequence` | They acted on it and the outcome showed it was wrong |
| `not_stated` | They don't say how they noticed |

Possibly also `health_background_stated` (binary): the participant states health
training or long experience with care anywhere in the interview, whether or not
they report a mistake.

## Data fields that apply

**Dataset tags** (local download):

- question 4 "What went wrong": `False information` (31,473 interviews);
- with question 4's topic `Wellbeing and relationships > Health and fitness`:
  1,434 interviews, only 33 of them in the coder sample;
- `Harm to others > Errors passed on unchecked` (10,455).

**Codebook v1.1:** `outcome` (`failed`, `mixed`), `failure_type`
(`wrong_or_unsafe`), `barrier_experienced`, `understanding_information`,
`fragmented_or_poor_quality`.

**Keyword index:** `b_health_literacy_navigation`, `b_quality_appropriateness`,
`b_distrust_discrimination`, `health_relevance`, `never_quote`.

## First step

The coder sample holds too few cases (33), so start from the full set. Draw 50
IDs at random with a fixed seed from the 1,434 interviews tagged both false
information and health, excluding `never_quote == 1`. Read them locally (no text
in the issue or the repository), draft the values and decision rules above, and
have two people code the same 50 to measure agreement before proposing the code
for v1.2.

## Cautions

- These are self-reports: people who noticed a mistake are the ones who can
  report one, so this cannot estimate how often mistakes go unnoticed.
- Health training is stated by the participant, not verified.

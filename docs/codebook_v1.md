# Barrier codebook v1.1

Human-readable copy of `config/codebook.yaml` (version `barriers-codebook-v1.1`).
The YAML file is the source; this file adds no codes. `tests/test_codebook.py`
checks that both files list the same codes, in the same dimensions.

## Scope

- **Unit:** one row per interview.
- **Evidence:** participant turns only (`role == "user"`).
- **Population:** health interviews, the interviews the healthcare filter marked
  HEALTH (see `docs/analysis_plan_v1.md`).
- **v1.1 change (2026-12-11, Michael's decision):** `outcome`, and so
  `failure_type`, is coded for any health use of AI, whether or not a barrier was
  experienced. `barrier_experienced` stays its own field, so the barrier subset
  is a filter on it. `ai_role` is still only for barriers. The codes themselves
  are unchanged from v1.

## Binary fields

| Code | Definition |
|---|---|
| `barrier_experienced` | The participant describes a concrete difficulty getting, paying for, reaching, understanding or using health care, for themselves or someone they care for, at any time. |
| `barrier_view` | The participant states a general view that care is hard to get or afford (in their country, for people like them) without describing a concrete experience. Can be 1 together with `barrier_experienced`. |
| `primed` | Every health statement in the interview comes in the participant's answer to the interviewer question that names healthcare as an example. Filled from the question tags where the schema allows; otherwise the coder decides from turn order. |

## Barrier dimensions and subcodes

Dimensions follow Levesque, Harris and Russell (2013), *Int J Equity Health*
12:18, [doi:10.1186/1475-9276-12-18](https://doi.org/10.1186/1475-9276-12-18):
five dimensions of accessibility, each paired with an ability of the person. The
subcodes and where each sits are this project's operationalization, not
Levesque's.

### Affordability (ability to pay)

| Code | Definition |
|---|---|
| `cost_out_of_pocket` | Price of a visit, test, drug or device, or a bill, is the obstacle. |
| `insurance_or_coverage` | No insurance, coverage denied or limited, waiting for coverage, or limits of a public system. |

### Availability and accommodation (ability to reach)

| Code | Definition |
|---|---|
| `no_regular_clinician` | No regular doctor or clinic, or cannot get taken on as a new patient. |
| `wait_or_appointment` | Long waits, no appointments, or slow replies from a clinic. |
| `distance_or_transport` | Care is far away, rural, or there is no way to get there. |
| `hours_or_time_off` | Clinic hours, work shifts, childcare or caregiving make the visit impossible. |
| `service_absent` | The needed specialist, service or drug is not available where they are. |

### Approachability (ability to perceive)

| Code | Definition |
|---|---|
| `not_knowing_where_to_go` | Does not know what service to use or whether they need care. |
| `understanding_information` | Cannot understand results, letters, instructions or medical terms. |

### Acceptability (ability to seek)

| Code | Definition |
|---|---|
| `dismissed_or_not_believed` | Felt dismissed, rushed off, or not believed by clinicians. |
| `discrimination_or_stigma` | Unfair treatment tied to who they are, or stigma that keeps them from care. |
| `language_or_culture` | Language or cultural mismatch with available care. |
| `privacy_or_embarrassment` | Avoids care because of embarrassment or privacy worries. |

### Appropriateness (ability to engage)

| Code | Definition |
|---|---|
| `short_visits_or_poor_communication` | Visits too short, questions unanswered, poor explanation. |
| `fragmented_or_poor_quality` | Care not coordinated, contradictory, or judged poor quality. |

## AI role

Only coded when `barrier_experienced == 1`.

| Code | Definition |
|---|---|
| `substitute` | Used AI instead of care because care was hard to get. |
| `bridge` | Used AI to get through or around the barrier (understand a bill or result, prepare for a visit, find a service, appeal). |
| `unrelated` | Barrier described, but AI use is not linked to it. |
| `unclear` | Cannot tell. |

## Outcome

Coded for any health use of AI the participant describes, whether or not
`barrier_experienced == 1`. `not_stated` when they describe no health use of AI
or give no outcome for it.

| Code | Definition |
|---|---|
| `helped` | AI made it better. |
| `failed` | AI made it worse or did not help. |
| `mixed` | Both. |
| `not_stated` | No outcome given. |

## Failure type

Only coded when `outcome` is `failed` or `mixed`, with or without a barrier.
`generic_not_fitted` and `see_a_doctor_loop` need a barrier the participant
stated to the AI.

| Code | Definition |
|---|---|
| `refused_or_deflected` | Declined to engage or only said it could not give medical advice. |
| `over_hedged` | Answered but buried the useful part in caveats. |
| `wrong_or_unsafe` | Information the participant says was wrong, or advice that put them at risk. |
| `generic_not_fitted` | Advice that ignored the barrier the participant had stated. |
| `see_a_doctor_loop` | Told to see a clinician when not being able to see one was the barrier. |
| `other` | Any other failure. |

## Barrier kind (derived, not coded)

Keeps continuity with the Reddit care-gap codebook (patientwords-scaffold
`docs/barrier_checkable_codebook_v1.md`), renamed `barrier_kind` as that file's
question 3 suggested. A real-world constraint wins over cost, as in that file's
step 2. Anything else, including `no_regular_clinician` alone, is neither or
unclear.

| Kind | Subcodes |
|---|---|
| `real_world_constraint` | `wait_or_appointment`, `distance_or_transport`, `hours_or_time_off`, `service_absent` |
| `stated_cost_coverage` | `cost_out_of_pocket`, `insurance_or_coverage` |

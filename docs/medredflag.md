# MedRedFlag and this project

## Citation

Sambara S, Pu Y, Ali [given name not confirmed], Mishra V, Wong L, Agrawal M.
**MedRedFlag: Investigating how LLMs Redirect Misconceptions in Real-World Health
Communication.** Findings of the Association for Computational Linguistics: ACL
2026. arXiv:2601.09853. ACL Anthology ID 2026.findings-acl.1771.

**Verification status.** The title, the six author surnames and their order, the
venue, the arXiv ID and the Anthology ID come from web search results (the ACL
Anthology listing, Duke's Center for Computational and Digital Health Innovation
page, and the arXiv listing) read on 2026-12-11. The paper itself could not be
opened from the session that wrote this file (arxiv.org and aclanthology.org
were blocked by its network policy). The third author's given name and the page
numbers are not confirmed. Take the BibTeX from the Anthology entry before
citing.

## What MedRedFlag does

From the same search results, not from reading the paper; check each point
against the paper:

- **Question.** Whether large language models catch a false assumption in a
  real patient's question and redirect the conversation, as clinicians do,
  instead of answering the question as asked.
- **Data.** More than 1,100 health questions from Reddit's r/AskDocs in which the
  asker holds a false assumption and a verified clinician chose to redirect
  rather than answer as asked. The dataset was built with a semi-automated
  pipeline: annotation with GPT-5, then manual inspection and clean-up.
- **Evaluation.** Responses from four language models are compared with the
  clinicians' responses on two measures: whether the response addresses the
  false assumption, and whether it still supplies the requested information in a
  way that would reinforce the misconception.
- **Finding.** The models often fail to redirect, even when the false
  assumption is detectable.

## How this project relates to it

**What "the bench" is still has to be filled in.** There is no benchmark or
evaluation harness in this repository, so this file cannot yet say step by step
how the bench follows MedRedFlag's method. The owner should add, for each step,
what the bench does and how it matches or departs from MedRedFlag:

| MedRedFlag step | The bench | Same, adapted, or different |
|---|---|---|
| Source of questions | [to fill] | [to fill] |
| Selecting questions that need redirection | [to fill] | [to fill] |
| Clinician reference responses | [to fill] | [to fill] |
| Models tested | [to fill] | [to fill] |
| Scoring: assumption addressed | [to fill] | [to fill] |
| Scoring: misconception reinforced | [to fill] | [to fill] |
| Judge and its validation against people | [to fill] | [to fill] |

What is in this repository, and how far it lines up:

- **Different unit.** MedRedFlag scores a model's response to a question. The
  interviews here hold participants' accounts of their own AI use; we see what
  people say a model did, not the model's response.
- **Related codes.** In codebook v1.1, `failure_type` records how AI failed in
  the participant's account. `generic_not_fitted` (advice that ignored a barrier
  the participant had stated) and `see_a_doctor_loop` (told to see a clinician
  when that was the barrier) are about responses that answer as asked without
  engaging with the person's situation. That is close in spirit to MedRedFlag's
  failure to redirect, but it is not the same construct: MedRedFlag's trigger is
  a false premise in the question, ours is a barrier to care.
- **Shared source type.** The codebook's `barrier_kind` keeps continuity with a
  Reddit care-gap codebook from another project (patientwords-scaffold), and
  MedRedFlag also draws on Reddit. That codebook is not in this repository.

## Code and data

MedRedFlag's authors publish their code and data on GitHub
(`srsambara-1/MedRedFlag`, according to the search results). None of it is in
this repository, pending Monica Agrawal's permission. Until that permission is
recorded here, don't copy their code, prompts, rubric wording or data into this
repository; cite the paper and link their repository instead.

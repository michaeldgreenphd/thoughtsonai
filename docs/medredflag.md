# MedRedFlag and this project

## Citation

Sambara S, Pu Y, Ali A, Mishra V, Wong L, Agrawal M. **MedRedFlag: Investigating
how LLMs Redirect Misconceptions in Real-World Health Communication.**
arXiv:2601.09853, 2026. Also listed as Findings of the Association for
Computational Linguistics: ACL 2026, ACL Anthology ID 2026.findings-acl.1771.

**Verification status** (checked 2026-12-11):

- **From the authors' repository README** ([srsambara-1/MedRedFlag](https://github.com/srsambara-1/MedRedFlag),
  commit `d36bb97`, dated 2026-07-09): the title, the six authors with given
  names and their order, the arXiv ID, and the BibTeX below.
- **From web search results only** (the ACL Anthology listing and Duke's Center
  for Computational and Digital Health Innovation page): the Findings of ACL
  2026 venue and the Anthology ID. The README cites only the arXiv preprint.
- **Not confirmed:** page numbers. The paper itself was not opened: arxiv.org
  and aclanthology.org were blocked by the network policy of the session that
  wrote this file.

The authors' BibTeX, from their README:

```bibtex
@misc{sambara2026medredflaginvestigatingllmsredirect,
      title={MedRedFlag: Investigating how LLMs Redirect Misconceptions in Real-World Health Communication},
      author={Sraavya Sambara and Yuan Pu and Ayman Ali and Vishala Mishra and Lionel Wong and Monica Agrawal},
      year={2026},
      eprint={2601.09853},
      archivePrefix={arXiv},
      primaryClass={cs.CL},
      url={https://arxiv.org/abs/2601.09853},
}
```

To cite the Findings version, take its BibTeX from the
[Anthology entry](https://aclanthology.org/2026.findings-acl.1771/).

## What MedRedFlag does

**Confirmed from the authors' README:**

- **Base data.** MedRedFlag is built from MedRedQA
  ([Nguyen et al. 2023](https://aclanthology.org/2023.ijcnlp-main.42/)).
- **Dataset formation.** An automatic pipeline filters MedRedQA, tags the cases
  that were redirected, removes cases missing context, and extracts and cleans
  each question's false assumptions. Every annotation step used GPT-5. The
  authors inspected and cleaned the results by hand, outside the pipeline. The
  examples in their published prompts are redacted for data privacy.
- **Responses.** A baseline, plus three mitigation strategies: Identify and
  Respond, Oracle Assumptions Provided, and retrieval-augmented generation with
  MedRAG ([Xiong et al. 2024](https://aclanthology.org/2024.findings-acl.372/)).
  The paper evaluated four models: GPT-5, Claude Opus 4.5,
  Llama-3.3-70B-Instruct and MedGemma-27b-it.
- **Scoring.** Two labels per response: "False Assumptions Addressed" and "False
  Assumptions Accommodated". GPT-5 was the judge. The Accommodated label needs
  supporting conditions for each question, which clinicians wrote, outside the
  published pipeline.
- **Data access.** The dataset is in the
  [Duke Research Data Repository](https://research.repository.duke.edu/record/542).
  Downloading it means stating that you have ethics approval from your
  institution, a condition set by the creator of MedRedQA.

**From web search results only; check each point against the paper:**

- **Question.** Whether language models catch a false assumption in a real
  patient's question and redirect the conversation, as clinicians do, instead of
  answering the question as asked.
- **Size and source.** More than 1,100 questions from Reddit's r/AskDocs in which
  the asker holds a false assumption and a verified clinician chose to redirect.
- **What the labels mean.** Addressed: the response engages with the false
  assumption. Accommodated: the response supplies what was asked in a way that
  goes along with the misconception.
- **Finding.** The models often fail to redirect, even when the false
  assumption is detectable.

## How this project relates to it

**What "the bench" is still has to be filled in.** There is no benchmark or
evaluation harness in this repository, so this file cannot yet say step by step
how the bench follows MedRedFlag's method. The MedRedFlag column comes from the
authors' README unless marked *search*. The owner should fill in the other two
columns:

| Step | MedRedFlag | The bench | Same, adapted, or different |
|---|---|---|---|
| Source of questions | MedRedQA; r/AskDocs (*search*) | [to fill] | [to fill] |
| Selecting questions that need redirection | Filter, redirection tagging, removal of cases missing context; GPT-5, then manual clean-up | [to fill] | [to fill] |
| False assumptions per question | Extracted and cleaned with GPT-5, then by hand | [to fill] | [to fill] |
| Clinician input | Supporting conditions per question, written by clinicians | [to fill] | [to fill] |
| Models tested | GPT-5, Claude Opus 4.5, Llama-3.3-70B-Instruct, MedGemma-27b-it | [to fill] | [to fill] |
| Mitigation strategies | Identify and Respond; Oracle Assumptions Provided; MedRAG | [to fill] | [to fill] |
| Scoring | False Assumptions Addressed; False Assumptions Accommodated | [to fill] | [to fill] |
| Judge and its validation against people | GPT-5 judge; validation not described in the README | [to fill] | [to fill] |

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
  MedRedFlag also draws on Reddit through MedRedQA (r/AskDocs, according to
  search results). That codebook is not in this repository.

## Code and data

MedRedFlag's code is at
[github.com/srsambara-1/MedRedFlag](https://github.com/srsambara-1/MedRedFlag)
and its dataset is in the Duke Research Data Repository. None of either is in
this repository, pending Monica Agrawal's permission. Until that permission is
recorded here, don't copy their code, prompts, rubric wording or data into this
repository; cite the paper and link their repository instead. The BibTeX above
is the one exception, because the authors publish it for citation.

Two more reasons to hold to this:

- **No license.** Their repository had no license file at commit `d36bb97`.
  Without one, default copyright applies: GitHub's terms let others view and
  fork the repository on GitHub, but give no right to reuse the code elsewhere.
- **Ethics approval for the data.** A contributor who wants the MedRedFlag
  dataset needs ethics approval from their own institution before downloading
  it. That is separate from Monica Agrawal's permission for the code.

How this was checked: a read-only copy of their repository was cloned outside
this repository, and only its README was read. Nothing from it was copied here
except the BibTeX.

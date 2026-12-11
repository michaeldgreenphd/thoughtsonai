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

## Not yet documented in the public repository

- Whether the two primary models worked independently across the full sample and exactly what the blind coders could see.
- Whether Fable 5.2 resolved disagreements, which interviews went to a tie-breaker, how final codes were selected and which agreement statistics were used. Commit co-authorship alone cannot establish a coding role.
- The HEALTH filter, the algorithm that produced the fixed order, any stratification or exclusions and the handling of the two single-coding cases.

Before filling those gaps, obtain a citable, text-free protocol or run summary that distinguishes the blind 200 from any adjudication sample.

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

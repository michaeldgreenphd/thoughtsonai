# Blind re-label of the keyword precision sample

Every precision figure in `MORNING.md`, `results.md`, `codebook_gaps.md` and
Figure 4 is **provisional**: one model labeller (the Claude session that built
the keyword map), no human check. This folder lets a person re-label the same
hits without seeing those labels.

| File | Contents |
|---|---|
| `precision_relabel_blind.csv` | 598 items: `item`, `id`, `turn`, `lang`, `category`, `term`, and an empty `label` column. Fill in `label`. |

The model's labels for the same items are **not in the repository**. They live
in `scripts/explore/_local/relabel/model_labels_hidden.csv`, which git ignores;
the owner keeps the file outside the repository. `report.py` needs that file only to show the provisional
figures; once every item here is labelled it uses your labels and doesn't need it.

`turn` and `category` are there so you can find the passage and know which
barrier to judge; neither carries the model's label. Items are grouped by
category and shuffled within it. The sample already excludes every interview
with a suicide or self-harm content warning.

## Steps

1. Download the data (see `scripts/explore/README.md`, Setup).
2. Print the passages, a few at a time (text stays on your screen):

   ```bash
   python3 -I scripts/explore/lexscan.py show --items 1-20
   ```

   Each item shows the interviewer's preceding question and the participant's
   answer, with the matched term in `[[ ]]`.
3. Type one label per row in `label`: `1p`, `1g`, `2` or `0`.
4. When every row is labelled, run `python3 -I scripts/explore/report.py`. It
   switches to your labels, drops the "provisional" marks, and writes
   `docs/sdoh_map/tables/relabel_agreement.csv` (Cohen's kappa against the model
   on the four labels and on strict yes/no) when the model's file is present.
   Agreement is also written while the file is only partly filled.

## Labels

Judge whether the matched term, in this passage, refers to the named category
as a barrier to care or a social need.

| Label | Meaning | Closest codebook v1.1 field |
|---|---|---|
| `1p` | The speaker, or someone they know or care for, experienced it. A clinician describing their own patients counts. | `barrier_experienced` |
| `1g` | Stated as a present fact about care or people in general ("care here is too expensive"). | `barrier_view` |
| `2` | Only implied: a wish, proposal or hypothetical ("AI should make care cheaper"). | none |
| `0` | The term means something else here, or the passage is not about this category. | none |

Strict precision counts `1p` and `1g`; lenient precision adds `2`.

# Morning summary: barriers to care and social needs in "Your thoughts on AI"

Keyword map of all 187,098 public interviews (Anthropic, released December 10,
2026, CC BY 4.0). No models, no paid calls. Interviews appear by ID only.

## Update after PR #1 (codebook v1.1 and sample IDs)

- **No number from last night changed.** I regenerated every table and the
  index after rebasing on `main`; all values match last night's value for
  value. The only differences are new columns and the provisional marks below.
- **[new]** Codebook v1.1 crosswalk and gap list (sections 1 and 4,
  `codebook_gaps.md`, map in `scripts/explore/codebook_map.yaml`).
- **[new]** The 2,500-interview coder sample and the 200 triple-coded IDs
  compared with the full set (section 7).
- **[changed]** The three codebook changes are now proposals checked against
  v1.1 (section 6). Two of last night's proposals are withdrawn because v1.1
  already covers them. The codebook itself is untouched.
- **[changed]** Every precision figure, and every number built on one, is
  marked *provisional*: one model labeller (this Claude session), no human
  check. My labels are out of the repository (in the gitignored
  `scripts/explore/_local/relabel/`, kept by the owner);
  `relabel/precision_relabel_blind.csv` is ready for a person to re-label
  blind (instructions in `relabel/README.md`). `precision_review.csv` is gone.
- **[changed]** Figure 4 now highlights the gaps against codebook v1.1 rather
  than the five gaps named in last night's brief.
- **[changed]** `lexicon.yaml` keeps the interviewer question fragments, with a
  comment (and a README line) saying they are Anthropic's scripted interviewer
  questions, used only to find where Q6 and Q7 start, with no participant text.

## Update after the Codex review of PR #2

- **[changed]** Section 5 counts each candidate turn once. Shares moved by at
  most 3.5 points (immigration status, 60% to 57%) and the section's
  conclusions held. Changed shares are marked with their old value there and
  in `results.md`; `tables/barrier_overall_changes.csv` lists all 112 changed
  numbers. No other table, figure or the index changed.

## What people say gets in the way of care

People in these interviews more often name a barrier as something they want AI
to fix than describe it as something that happened to them. Within that, the
care barriers that come up most are insurance and cost, then trouble
understanding results and finding one's way through the system, then waits and
staff shortages, then paperwork. Among care barriers, insurance carries the
most first-hand accounts: 6 of 19 hand-checked insurance hits were the
speaker's own or a relative's experience (*provisional*). Cost of care is
mostly a wish: 11 of 20 cost hits only implied a cost problem through a hope
such as cheaper healthcare, 3 stated it as a present fact, and none was a
personal account (*provisional*). Country patterns hold when the interview
language is held fixed. Among English-language interviews, cost and insurance
stand out in the United States (48 and 30 candidates per 1,000), while waits
stand out in Britain and Canada (10 and 11 per 1,000, against 4 in the United
States). Among social needs, job loss and loneliness are the most frequent in
the text, but 68% of job-loss hits sit in turns that mention AI, and much
loneliness talk concerns using AI for company. Personal accounts cluster
outside question 6. Among hand-checked hits that stated a barrier, 67% of
those outside Q6 were personal, against 26% inside Q6, where 46% of all
checked hits were wishes (*provisional*). Four of the five gaps named in last
night's brief (language access, immigration status, digital access, distrust
from discrimination) are rare once care context is required: 0.2 or fewer per
1,000 English interviews (*provisional*). Caregiving, the fifth, sits at 1.7
per 1,000 and every clear caregiving hit I checked was personal
(*provisional*).

**[new]** Codebook v1.1 has a full code for every care barrier the keyword
search finds often (cost, insurance, understanding information, waits), and
for distance, quality, language and time off; being dismissed and stigma are
each covered jointly by two codes. Its in-scope gaps are paperwork, disability
access, distrust after a past experience, immigration status and digital
access, plus caregiving beyond its role as a time constraint. Together they
have 78 keyword candidates in the 2,500-interview coder sample (an interview
counted once per category), roughly 21 stated mentions (*provisional*). The coder sample differs from the full set mainly through its
health filter: against a health proxy, only health relevance itself differs.
The triple-coded 200 match the 2,500 on every field.

## 1. Framework crosswalk

*named*: the framework lists the category as a domain, item or determinant.
*related*: it falls under a broader one. *-*: not covered. "(part)" in the
codebook column: the code covers part of the category (details in
`codebook_gaps.md`). Item-level detail and every citation are in
`crosswalk.md`. Candidates are keyword matches; the last column multiplies
English candidates by strict precision from the hand check and is
**provisional** (one model labeller, no human check).

| Category | HP2030 | AHC | PRAPARE | Levesque | Codebook v1.1 **[new]** | Candidates per 1,000 (all languages) | Stated per 1,000 English interviews, provisional (95% CI) |
|---|---|---|---|---|---|---:|---:|
| Unemployment and job loss | named | named | named | related | - | 39.4 | 21.1 (12.1 to 30.9) |
| Loneliness and lack of social support | related | named | named | related | - | 17.9 | 15.5 (11.0 to 18.3) |
| Poverty, low income, debt and cost of living | named | named | named | related | - | 22.1 | 7.9 (4.1 to 12.7) |
| Health insurance coverage, denials and authorizations | related | - | named | named | `insurance_or_coverage` | 8.2 | 5.8 (3.4 to 8.4) |
| Food insecurity and hunger | named | named | named | - | - | 13.6 | 5.1 (2.5 to 8.9) |
| Cost of care, medicines or insurance premiums | related | related | named | named | `cost_out_of_pocket` | 19.7 | 4.6 (1.6 to 11.1) |
| Understanding results and jargon, knowing where to go | named | - | related | named | `understanding_information`, `not_knowing_where_to_go` (part) | 6.7 | 4.6 (2.5 to 7.1) |
| Housing instability, homelessness and housing cost | named | named | named | - | - | 8.6 | 2.5 (1.2 to 4.3) |
| Low literacy or limited schooling | named | named | named | related | - | 5.6 | 2.1 (1.0 to 3.7) |
| Waits, appointment availability and workforce shortages | related | - | - | named | `wait_or_appointment`, `service_absent` (part), `no_regular_clinician` (part) | 4.1 | 1.8 (1.0 to 2.6) |
| Caregiving duties and child or elder care | related | related | related | related | `hours_or_time_off` (part) | 7.9 | 1.7 (0.8 to 3.3) |
| Paperwork, referrals and administrative hurdles in care | related | - | - | related | `insurance_or_coverage` (part), `fragmented_or_poor_quality` (part) | 4.0 | 1.3 (0.7 to 2.1) |
| Utility bills and shutoffs | related | named | named | - | - | 2.4 | 1.1 (0.6 to 1.7) |
| Misdiagnosis, errors and care that did not fit the need | related | - | - | named | `fragmented_or_poor_quality` | 2.2 | 1.1 (0.7 to 1.6) |
| Disability and physical or sensory accessibility | related | named | - | related | - | 2.2 | 1.0 (0.6 to 1.5) |
| Not listened to, rushed visits, dismissed by clinicians | related | - | - | named | `dismissed_or_not_believed` (part), `short_visits_or_poor_communication` (part) | 1.8 | 0.6 (0.3 to 1.0) |
| Interpersonal violence and safety at home | related | named | named | - | - | 2.3 | 0.6 (0.3 to 0.9) |
| Stigma, shame or fear of being judged when seeking care | - | - | - | named | `discrimination_or_stigma` (part), `privacy_or_embarrassment` (part) | 1.7 | 0.5 (0.2 to 1.0) |
| Distance, rural location and transportation | related | named | named | named | `distance_or_transport` | 3.1 | 0.4 (0.1 to 1.0) |
| Incarceration and criminal-legal history | named | - | named | - | - | 4.6 | 0.4 (0.1 to 1.8) |
| Distrust of clinicians or the system, discrimination | named | - | - | named | `discrimination_or_stigma` (part) | 2.0 | 0.2 (0.1 to 0.5) |
| Language barriers and interpreters in care | related | related | named | related | `language_or_culture` | 0.8 | 0.1 (0.1 to 0.2) |
| Immigration status, visas and fear linked to status | related | - | named | related | - | 1.1 | 0.1 (0.0 to 0.2) |
| Internet, device or digital-skill barriers | related | - | related | related | - | 0.2 | 0.0 (0.0 to 0.1) |
| Time off work, clinic hours and time constraints | related | - | related | named | `hours_or_time_off` | 0.4 | 0.0 (0.0 to 0.0) |

![Framework coverage and frequency](figures/fig1_crosswalk.png)

**Sources.** Verified against PubMed records in this session unless marked
*recall*.

- Levesque JF, Harris MF, Russell G. Patient-centred access to health care:
  conceptualising access at the interface of health systems and populations.
  *Int J Equity Health.* 2013;12:18. [doi:10.1186/1475-9276-12-18](https://doi.org/10.1186/1475-9276-12-18).
  Five dimensions and five abilities verified from the abstract; the
  determinants listed under each (hours of opening, health insurance, caregiver
  support, trust) are *recall*.
- Healthy People 2030, Social Determinants of Health (ODPHP). Five domains
  verified through Avorgbedor et al. 2025, [doi:10.18103/mra.v13i8.6906](https://doi.org/10.18103/mra.v13i8.6906);
  background in Gómez et al., *J Public Health Manag Pract.* 2021;27(Suppl 6):S249-S257,
  [doi:10.1097/PHH.0000000000001297](https://doi.org/10.1097/PHH.0000000000001297).
  Key issues under each domain are *recall*.
- CMS Accountable Health Communities HRSN Screening Tool: Billioux A,
  Verlander K, Anthony S, Alley D. NAM Perspectives, 2017 (*recall*; not in
  PubMed). Model described in Alley et al., *N Engl J Med.* 2016;374(1):8-11,
  [doi:10.1056/NEJMp1512532](https://doi.org/10.1056/NEJMp1512532). Five core
  domains verified through Murray et al., *Am J Emerg Med.* 2022;54:323.e1-323.e4,
  [doi:10.1016/j.ajem.2021.09.071](https://doi.org/10.1016/j.ajem.2021.09.071).
  Supplemental domains are *recall*.
- PRAPARE (NACHC). Weir et al., *J Health Care Poor Underserved.*
  2020;31(2):1018-1035, [doi:10.1353/hpu.2020.0075](https://doi.org/10.1353/hpu.2020.0075);
  Wan et al., *J Am Board Fam Med.* 2022;35(4):668-679,
  [doi:10.3122/jabfm.2022.04.200462](https://doi.org/10.3122/jabfm.2022.04.200462).
  Limited English proficiency, education, insurance, stress, unemployment,
  housing status, social isolation and poverty verified from these abstracts;
  item wording, the material-security list and optional items are *recall*.

## 2. Lexical discovery: how the search works

- **Lexicon** (`scripts/explore/lexicon.yaml`): 25 categories with terms in
  13 languages (English, Spanish, Portuguese, Japanese, French, German, Korean,
  Italian, Russian, Chinese, Indonesian, Arabic, Turkish; 97.7% of interviews).
  English terms also run on every other interview, because many interviews
  switch to English.
- **Participant turns only.** The question 6 prompt itself names health care,
  so interviewer text is never searched.
- **Care context.** Access barriers count only when a health-care term sits
  within about 100 characters (30 in Japanese and Chinese, 60 in Korean).
  Requiring the term anywhere in the same turn instead raises cost of care from
  3,687 to 5,839 candidates; in the first review pass, most of the extra hits
  were answers that list health care, education and government together in one
  sentence.
- **Question segmentation.** Q6 is located in 99.2% of interviews; Q6 and Q7
  together in 98.4% (Arabic Q7 85%; Hebrew and Urdu poor; table in
  `results.md`).
- **Noisy terms removed.** The hand check and the language and country spikes
  showed these English terms matching other meanings: "cost" about AI pricing,
  "premium" plans, "translate" (almost always about putting medical jargon into
  plain words, which is a health-literacy signal), "blind" (blindly trust),
  "jail" (jailbreak), "medicare" (news of a model hacking Medicare), and
  "single mom" matching "single moment". Words that mean something else in
  another language also had to go: Portuguese *costumo* (matched by English
  "cost*"), *visto*, *fila* in *filantrópico*, *preso*; Italian *parole* and *attese*;
  Arabic *وحيد* ("only"); Turkish *yalnız* ("only"); Russian *в первую очередь*
  ("first of all") and *побочные* ("side effects"); German *gekündigt*
  (cancelled a subscription) and *Missbrauch* (AI misuse).
  `tables/term_noise.csv` flags the terms that still fall mostly outside care
  talk or inside AI-pricing talk.

Treat every count here as a candidate rate, not prevalence.

## 3. Top barriers by language and country

Candidates per 1,000 interviews. Cross-language differences mix real
differences with differences in how complete each language's lexicon is.
Comparisons within one language are cleaner (third table).

| Language (interviews) | 1st | 2nd | 3rd | Cost of care | Insurance | Waits |
|---|---|---|---|---:|---:|---:|
| English (93,372) | Job loss 47 | Cost of care 31 | Poverty, cost of living 22 | 30.8 | 12.3 | 4.0 |
| Spanish (23,744) | Job loss 39 | Poverty, cost of living 29 | Housing 12 | 9.6 | 2.6 | 2.8 |
| Portuguese (12,765) | Job loss 32 | Poverty, cost of living 23 | Hunger 20 | 10.3 | 2.5 | 5.8 |
| Japanese (11,787) | Caregiving 36 | Loneliness 34 | Job loss 22 | 5.6 | 3.5 | 9.7 |
| French (11,561) | Poverty, cost of living 30 | Job loss 29 | Caregiving 15 | 12.9 | 7.5 | 5.5 |
| German (7,024) | Job loss 37 | Loneliness 22 | Insurance 11 | 2.6 | 11.4 | 3.1 |
| Korean (6,308) | Loneliness 32 | Job loss 30 | Housing 24 | 12.5 | 4.6 | 1.6 |
| Italian (5,276) | Job loss 24 | Poverty, cost of living 20 | Cost of care 11 | 11.2 | 3.4 | 2.6 |
| Russian (3,345) | Job loss 48 | Loneliness 25 | Housing 19 | 5.7 | 3.9 | 3.9 |
| Chinese (2,426) | Job loss 66 | Loneliness 25 | Poverty, cost of living 24 | 9.1 | 6.6 | 2.9 |
| Indonesian (1,844) | Job loss 27 | Poverty, cost of living 25 | Loneliness 15 | 5.4 | 2.7 | 0.5 |
| Arabic (1,074) | Poverty, cost of living 47 | Hunger 25 | Job loss 23 | 10.2 | 0.0 | 1.9 |
| Turkish (976) | Job loss 78 | Poverty, cost of living 32 | Housing 17 | 8.2 | 3.1 | 1.0 |

![By language](figures/fig2_by_language.png)

| Country (interviews) | 1st | 2nd | 3rd | Cost of care | Insurance | Waits |
|---|---|---|---|---:|---:|---:|
| US (32,003) | Job loss 53 | Cost of care 45 | Insurance 28 | 45.1 | 28.1 | 3.7 |
| JP (12,883) | Loneliness 33 | Caregiving 33 | Job loss 24 | 6.9 | 3.8 | 8.9 |
| BR (12,411) | Job loss 31 | Poverty, cost of living 23 | Hunger 19 | 11.0 | 2.5 | 5.5 |
| IN (11,992) | Job loss 50 | Cost of care 24 | Loneliness 17 | 24.2 | 3.4 | 1.8 |
| DE (8,948) | Job loss 38 | Loneliness 23 | Poverty, cost of living 12 | 9.8 | 10.1 | 2.9 |
| FR (7,739) | Job loss 30 | Poverty, cost of living 29 | Caregiving 15 | 14.9 | 6.5 | 6.6 |
| KR (6,248) | Loneliness 31 | Job loss 29 | Housing 23 | 13.0 | 4.2 | 1.4 |
| IT (5,837) | Job loss 24 | Poverty, cost of living 19 | Cost of care 12 | 12.2 | 3.3 | 2.9 |
| MX (5,590) | Job loss 35 | Poverty, cost of living 25 | Loneliness 13 | 12.7 | 5.2 | 2.0 |
| GB (4,987) | Job loss 54 | Cost of care 27 | Loneliness 26 | 27.1 | 4.2 | 9.8 |
| AR (4,271) | Job loss 47 | Poverty, cost of living 29 | Hunger 16 | 9.6 | 3.3 | 1.4 |
| CA (4,156) | Job loss 51 | Cost of care 27 | Loneliness 26 | 26.7 | 5.3 | 9.9 |

![By country](figures/fig3_by_country.png)

| Interview language, country (interviews) | Cost of care | Insurance | Waits | Understanding and navigating | Housing | Hunger |
|---|---:|---:|---:|---:|---:|---:|
| English, US (29,890) | 47.7 | 29.6 | 3.8 | 17.1 | 14.5 | 23.9 |
| English, GB (4,736) | 28.3 | 4.2 | 10.1 | 9.1 | 7.2 | 18.4 |
| English, CA (3,453) | 28.4 | 4.9 | 11.0 | 12.5 | 13.6 | 22.3 |
| English, AU (2,323) | 17.6 | 10.3 | 4.3 | 13.8 | 11.2 | 23.2 |
| English, IN (11,491) | 25.0 | 3.5 | 1.8 | 10.9 | 5.7 | 10.7 |
| English, NG (3,373) | 15.4 | 0.3 | 0.9 | 3.9 | 1.8 | 9.8 |
| Spanish, MX (4,862) | 9.9 | 4.3 | 1.6 | 2.9 | 2.5 | 7.8 |
| Spanish, AR (3,971) | 8.8 | 3.3 | 1.3 | 1.8 | 13.1 | 15.6 |
| Spanish, CO (3,457) | 9.0 | 3.5 | 2.6 | 2.3 | 9.5 | 11.6 |
| Spanish, ES (3,045) | 9.5 | 0.7 | 6.6 | 2.0 | 38.1 | 9.5 |
| Spanish, CL (1,793) | 13.9 | 4.5 | 8.9 | 5.0 | 13.4 | 8.9 |
| Spanish, PE (1,547) | 11.6 | 1.9 | 1.3 | 0.0 | 9.0 | 10.3 |

![Within language](figures/fig7_within_language.png)

Patterns I would trust enough to check by reading: cost and insurance in the
United States, waits in Britain, Canada, Spain and Chile, housing in Spain,
caregiving (介護, elder care) in Japan, and job loss in Chinese- and
Turkish-language interviews. Anything that rests on a single language's
lexicon (for example Korean loneliness) needs a native-speaker check first.

## 4. Codebook gaps against v1.1 **[new]**

`crosswalk.py` read 32 codes from `config/codebook.yaml` (version
`barriers-codebook-v1.1`): 15 barrier subcodes across Levesque's five
dimensions, 3 binary fields, and the `ai_role`, `outcome` and `failure_type`
codes. The code-to-category map is my reading of v1.1
(`scripts/explore/codebook_map.yaml`), not a test; a keyword-overlap draft is
printed beside it in `codebook_gaps.md`. The two disagree on five codes
(`insurance_or_coverage`, `no_regular_clinician`, `not_knowing_where_to_go`,
`language_or_culture`, `fragmented_or_poor_quality`), which is why the reviewed
map is the one used.

**Gaps inside the codebook's scope** (barriers to care with no full code),
ranked by stated rate. Counts in the coder sample are keyword candidates;
"stated" multiplies them by English strict precision and is **provisional**.

| Rank | Category | Nearest v1.1 code | Stated per 1,000 English interviews, provisional | Candidates in coder sample (of 2,500) | Rough stated in coder sample, provisional |
|---:|---|---|---:|---:|---:|
| 1 | Caregiving duties and child or elder care | `hours_or_time_off` (part) | 1.7 | 33 | 8 |
| 2 | Paperwork, referrals and administrative hurdles in care | `insurance_or_coverage`, `fragmented_or_poor_quality` (part) | 1.3 | 18 | 6 |
| 3 | Disability and physical or sensory accessibility | - | 1.0 | 12 | 5 |
| 4 | Distrust of clinicians or the system, discrimination | `discrimination_or_stigma` (part) | 0.2 | 7 | 1 |
| 5 | Immigration status, visas and fear linked to status | - | 0.1 | 8 | 1 |
| 6 | Internet, device or digital-skill barriers | - | 0.0 | 0 | 0 |

**Social needs outside the codebook's scope.** v1.1 codes barriers to care
after Levesque et al. 2013, so the AHC and PRAPARE social-need domains (job
loss, loneliness, poverty, hunger, housing, low literacy, utilities, violence
at home, incarceration) are absent by design, not by oversight. In the coder
sample they still have keyword candidates (job loss 122, loneliness 81, poverty
64, hunger 37), so coders will meet them.

**Codes keyword search covers only in part.** `no_regular_clinician`,
`service_absent`, `not_knowing_where_to_go`, `dismissed_or_not_believed`,
`discrimination_or_stigma`, `privacy_or_embarrassment` and
`short_visits_or_poor_communication`. Keyword rates say little about these.

Candidate counts for every category in the coder sample are in
`codebook_gaps.md`.

**Precision check (provisional).** I read 20 seeded candidate hits per category
in English (476 still candidates under the final lexicon) and 8 per language
for four categories in Spanish, Portuguese, French, German and Japanese.
Labels: *personal* (speaker or someone close experienced it), *general*
(stated as a present fact), *implied* (a wish, proposal or hypothetical), *not
relevant*. Strict precision = personal + general; lenient adds implied. **All
of these labels come from one model labeller with no human check.** The blind
re-label file is `relabel/precision_relabel_blind.csv`.

| Rank | Category | Codebook v1.1 **[changed]** | Candidates, all languages | Strict precision, English (n), provisional | Lenient, provisional | Personal share of strict, provisional | Stated per 1,000 English interviews, provisional (95% CI) |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | Unemployment and job loss | social need out of scope | 7,364 | 0.45 (20) | 0.60 | 78% | 21.1 (12.1 to 30.9) |
| 2 | Loneliness and lack of social support | social need out of scope | 3,349 | 0.75 (20) | 0.95 | 67% | 15.5 (11.0 to 18.3) |
| 3 | Poverty, low income, debt and cost of living | social need out of scope | 4,141 | 0.35 (20) | 0.95 | 29% | 7.9 (4.1 to 12.7) |
| 4 | Health insurance coverage, denials and authorizations | covered | 1,539 | 0.47 (19) | 0.89 | 67% | 5.8 (3.4 to 8.4) |
| 5 | Food insecurity and hunger | social need out of scope | 2,549 | 0.30 (20) | 0.80 | 17% | 5.1 (2.5 to 8.9) |
| 6 | Cost of care, medicines or insurance premiums | covered | 3,687 | 0.15 (20) | 0.70 | 0% | 4.6 (1.6 to 11.1) |
| 7 | Understanding results and jargon, knowing where to go | covered | 1,256 | 0.40 (20) | 0.65 | 38% | 4.6 (2.5 to 7.1) |
| 8 | Housing instability, homelessness and housing cost | social need out of scope | 1,608 | 0.30 (20) | 0.55 | 33% | 2.5 (1.2 to 4.3) |
| 9 | Low literacy or limited schooling | social need out of scope | 1,054 | 0.30 (20) | 0.55 | 33% | 2.1 (1.0 to 3.7) |
| 10 | Waits, appointment availability and workforce shortages | covered | 763 | 0.45 (20) | 0.80 | 33% | 1.8 (1.0 to 2.6) |
| 11 | Caregiving duties and child or elder care | partly in scope | 1,480 | 0.25 (20) | 0.50 | 100% | 1.7 (0.8 to 3.3) |
| 12 | Paperwork, referrals and administrative hurdles in care | in scope gap | 756 | 0.35 (20) | 0.85 | 0% | 1.3 (0.7 to 2.1) |
| 13 | Utility bills and shutoffs | social need out of scope | 456 | 0.40 (20) | 0.80 | 62% | 1.1 (0.6 to 1.7) |
| 14 | Misdiagnosis, errors and care that did not fit the need | covered | 407 | 0.50 (20) | 0.60 | 30% | 1.1 (0.7 to 1.6) |
| 15 | Disability and physical or sensory accessibility | in scope gap | 407 | 0.45 (20) | 0.95 | 89% | 1.0 (0.6 to 1.5) |
| 16 | Not listened to, rushed visits, dismissed by clinicians | covered jointly | 344 | 0.35 (17) | 0.41 | 50% | 0.6 (0.3 to 1.0) |
| 17 | Interpersonal violence and safety at home | social need out of scope | 422 | 0.35 (20) | 0.65 | 100% | 0.6 (0.3 to 0.9) |
| 18 | Stigma, shame or fear of being judged when seeking care | covered jointly | 309 | 0.25 (20) | 0.35 | 0% | 0.5 (0.2 to 1.0) |
| 19 | Distance, rural location and transportation | covered | 577 | 0.15 (20) | 0.65 | 33% | 0.4 (0.1 to 1.0) |
| 20 | Incarceration and criminal-legal history | social need out of scope | 858 | 0.06 (16) | 0.19 | 100% | 0.4 (0.1 to 1.8) |
| 21 | Distrust of clinicians or the system, discrimination | in scope gap | 365 | 0.15 (20) | 0.65 | 67% | 0.2 (0.1 to 0.5) |
| 22 | Language barriers and interpreters in care | covered | 142 | 0.25 (20) | 0.70 | 80% | 0.1 (0.1 to 0.2) |
| 23 | Immigration status, visas and fear linked to status | in scope gap | 197 | 0.10 (20) | 0.20 | 50% | 0.1 (0.0 to 0.2) |
| 24 | Internet, device or digital-skill barriers | in scope gap | 39 | 0.10 (20) | 0.25 | 0% | 0.0 (0.0 to 0.1) |
| 25 | Time off work, clinic hours and time constraints | covered | 68 | 0.50 (4) | 0.75 | 100% | 0.0 (0.0 to 0.0) |

![Gaps ranked](figures/fig4_gaps_ranked.png)

Notes on the ranking:

- Language barriers in general are not rare. Anthropic's own Q6 tag "Language
  barriers" marks 1,283 interviews, but only 27 of those also have a care-anchored
  keyword hit. The same holds for discrimination (3,111 tagged, 69 overlap) and
  digital skills (7,743 tagged, 6 overlap). People raise these topics, but
  seldom tied to getting care.
- Precision outside English was checked only for four categories (all
  *provisional*). Strict precision was similar for waits (20 of 35, 0.57) and
  lower for insurance (6 of 37, 0.16), job loss (10 of 35, 0.29) and cost (3 of
  15, 0.20). The stated-per-1,000 column is English only for that reason.
- 42% of English utility-bill candidates mention data centers in the same turn:
  people describe AI infrastructure raising their electricity bills.

## 5. Where in the interview barriers appear

Percent of candidate turns outside question 6 (interviews where Q6 and Q7 were
both located). The baseline is where the same kind of text falls anyway: 57% of
health-anchored participant turns and 92% of all participant turns are outside
Q6.

**[changed]** Each candidate turn now counts once. The first version counted a
turn once per matching term, so turns with several terms weighed more, while the
baselines count turns (found in the Codex review of PR #2). Shares marked *(was
...)* show the old value; rows are re-sorted by the new value. The largest change
is immigration status, from 60% to 57%, level with its baseline. The conclusions
below did not change. `tables/barrier_overall_changes.csv` lists every changed
number, including the per-question turn counts.

| Category | Kind | Candidate turns outside Q6 | Baseline |
|---|---|---:|---:|
| Utility bills and shutoffs | social need | 92% | 92% |
| Loneliness and lack of social support | social need | 92% | 92% |
| Interpersonal violence and safety at home | social need | 89% (was 88%) | 92% |
| Unemployment and job loss | social need | 84% | 92% |
| Incarceration and criminal-legal history | social need | 79% | 92% |
| Caregiving duties and child or elder care | social need | 73% (was 72%) | 92% |
| Housing instability, homelessness and housing cost | social need | 73% (was 72%) | 92% |
| Stigma, shame or fear of being judged when seeking care | access | 71% | 57% |
| Language barriers and interpreters in care | access | 66% | 57% |
| Poverty, low income, debt and cost of living | social need | 66% | 92% |
| Low literacy or limited schooling | social need | 64% | 92% |
| Not listened to, rushed visits, dismissed by clinicians | access | 64% (was 63%) | 57% |
| Food insecurity and hunger | social need | 62% | 92% |
| Distrust of clinicians or the system, discrimination | access | 60% (was 58%) | 57% |
| Understanding results and jargon, knowing where to go | access | 60% (was 57%) | 57% |
| Immigration status, visas and fear linked to status | access | 57% (was 60%) | 57% |
| Time off work, clinic hours and time constraints | access | 54% | 57% |
| Health insurance coverage, denials and authorizations | access | 47% (was 46%) | 57% |
| Disability and physical or sensory accessibility | access | 44% (was 45%) | 57% |
| Misdiagnosis, errors and care that did not fit the need | access | 43% | 57% |
| Internet, device or digital-skill barriers | access | 42% | 57% |
| Distance, rural location and transportation | access | 34% | 57% |
| Cost of care, medicines or insurance premiums | access | 31% (was 30%) | 57% |
| Paperwork, referrals and administrative hurdles in care | access | 20% (was 19%) | 57% |
| Waits, appointment availability and workforce shortages | access | 17% (was 18%) | 57% |

![Outside Q6](figures/fig5_outside_q6.png)

Mostly outside Q6: every social need, and the interpersonal care barriers
(stigma, language, not being listened to), which also run above their 57%
baseline. Concentrated in Q6: system-level barriers people list as things AI
should fix (waits, paperwork, cost, distance). In absolute terms social needs
sit mostly outside Q6, but relative to the 92% baseline most are
over-represented in Q6, again because people list them as problems for AI to
solve.

**Co-occurring barriers** (pairs with at least 100 interviews; lift = observed
over expected by chance):

| Category A | Category B | Interviews with both | Lift |
|---|---|---:|---:|
| Insurance | Understanding and navigating | 114 | 11.0 |
| Cost of care | Insurance | 293 | 9.7 |
| Hunger | Poverty, cost of living | 375 | 6.6 |
| Hunger | Housing | 141 | 6.4 |
| Housing | Poverty, cost of living | 151 | 4.2 |
| Cost of care | Understanding and navigating | 105 | 4.2 |
| Hunger | Job loss | 274 | 2.7 |
| Poverty, cost of living | Job loss | 405 | 2.5 |

![Co-occurrence](figures/fig6_cooccurrence.png)

## 6. Three proposed codebook changes **[changed]**

Proposals only; `config/codebook.yaml` is unchanged. Two of last night's
proposals are withdrawn because v1.1 already does what they asked: it codes the
whole interview and flags `primed` (last night's proposal 2), and it keeps
`insurance_or_coverage` separate from `cost_out_of_pocket` (part of last
night's proposal 3). The "AI as cause" flag for social needs is also dropped,
because social needs are outside v1.1's scope.

1. **Add a decision rule to `barrier_view` for wishes and proposals.** v1.1
   defines `barrier_view` as a stated general view that care is hard to get or
   afford. A wish such as cheaper care through AI implies that view without
   stating it, and the codebook does not say which way to code it. Among
   hand-checked English hits that concerned the barrier at all, half were wishes
   (151 of 304); wishes were 46% of all checked hits inside Q6 and 11 of 20 cost
   hits (all *provisional*). In the coder sample,
   98 interviews have a cost candidate, so the rule decides whether
   `barrier_view` and `cost_out_of_pocket` come out frequent or rare. Suggested
   wording: "A wish or proposal for change counts as `barrier_view` only when the
   participant also says the problem exists." If coders split on this, it will
   show as low agreement on `barrier_view` in the triple-coded 200.
2. **Prefill `primed` from question positions and have coders confirm it.** v1.1
   says `primed` is filled from the question tags where the schema allows and
   otherwise from turn order. The dataset's tags carry no turn positions; the
   index does, from the located Q6 and Q7 prompts (2,466 of the 2,500 coder-sample
   interviews). Of the 1,962 coder-sample interviews with a health keyword turn
   and located prompts, 755 (38%) have every health keyword turn inside the Q6
   answer. A tag rule (Q6 health care tag and no health tag in another question)
   flags 834 of the 2,500. The two rules agree on 1,583 of the 1,962 (81%).
   Prefilling from turn positions would leave coders to settle the 379
   disagreements and the 529 interviews with no health keyword turn, and would
   make `primed` reproducible. Keywords stand in for "health statement", so a
   coder still decides edge cases. Columns: `health_kw_turns` and
   `health_kw_turns_q6` in `interview_index.csv.gz`.
3. **Add one "other access barrier, specify" subcode rather than separate codes
   for the remaining gaps.** The in-scope gaps (paperwork, disability access,
   distrust after a past experience, immigration status, digital access) have
   18, 12, 7, 8 and 0 keyword candidates in the coder sample, roughly 6, 5, 1, 1
   and 0 stated mentions (*provisional*). That is too few for separate codes.
   Without a catch-all, coders are likely to put paperwork under
   `insurance_or_coverage`, which would inflate affordability, and to drop the
   rest. A free-text field keeps them countable for v2.

## 7. The index and the sample comparisons

`interview_index.csv.gz` has one row per interview (187,098 rows, 53 columns,
IDs and derived fields only; column guide in `README.md`). It records language,
country, length, which question prompts were located, Anthropic's health and
related tags, health-term counts, a health-relevance tier, where each
category's candidates fall (`q6`, `out`, `both`), and the content warnings.

- Health relevance: none 90,423; low 30,427; medium 48,945; high 17,303.
- 28,418 interviews (15.2%) have at least one keyword candidate.
- 1,654 interviews carry a suicide or self-harm warning. They stay in every
  count and have `never_quote = 1`; the review sampler skipped them, and no
  text from any interview is in this repository.

**Sample comparisons [new].** All 2,500 coder-sample IDs and all 200
triple-coded IDs are in the index; the 200 are a subset of the 2,500. Each
comparison tests 78 fields with exact tests (binomial against the full set,
hypergeometric for the 200 within the 2,500), Holm-adjusted. "Differs" means
Holm-adjusted p < 0.05. Full tables: `sample_comparison_*.md`.

| Comparison | Fields that differ | What differs |
|---|---:|---|
| Coder 2,500 vs full set | 19 of 78 | Health fields (by design), longer interviews (60.9% above the full-set median length), English 56.0% vs 49.9%, Japanese 3.8% vs 6.3%, US 21.4% vs 17.1%, Japan 4.3% vs 6.9%, Britain 3.9% vs 2.7%, any content warning 4.1% vs 2.6%, and four keyword categories (below) |
| Coder 2,500 vs health proxy | 2 of 78 | Only health relevance: 11.4% of the sample has no health signal in my index (the proxy has none by definition), and fewer low-relevance interviews (21.4% vs 31.5%) |
| Triple-coded 200 vs full set | 9 of 78 | Health fields, any keyword candidate (25.5% vs 15.2%), cost of care (6.0% vs 2.0%) |
| Triple-coded 200 vs coder 2,500 | 0 of 78 | Nothing; consistent with a random draw from the 2,500 |

The health proxy is every interview with `health_score >= 1` (96,675). It only
approximates the project's HEALTH filter, which is defined in
`docs/analysis_plan_v1.md`, a file not in this repository. Against the proxy, the language, country,
length and keyword differences disappear, so they come with health selection
rather than with how the 2,500 were drawn from the health interviews.

Languages:

| Language | Full set % | Health proxy % | Coder 2,500: n (%) | vs full set | vs health proxy | Triple-coded 200: n (%) | vs full set | vs coder 2,500 |
|---|---:|---:|---:|---|---|---:|---|---|
| English | 49.9 | 53.7 | 1399 (56.0) | differs |  | 117 (58.5) |  |  |
| Spanish | 12.7 | 12.9 | 300 (12.0) |  |  | 18 (9.0) |  |  |
| Portuguese | 6.8 | 6.4 | 147 (5.9) |  |  | 8 (4.0) |  |  |
| Japanese | 6.3 | 4.5 | 95 (3.8) | differs |  | 5 (2.5) |  |  |
| French | 6.2 | 6.3 | 143 (5.7) |  |  | 10 (5.0) |  |  |
| German | 3.8 | 3.7 | 95 (3.8) |  |  | 7 (3.5) |  |  |
| Korean | 3.4 | 2.6 | 61 (2.4) |  |  | 5 (2.5) |  |  |
| Italian | 2.8 | 3.0 | 71 (2.8) |  |  | 8 (4.0) |  |  |
| Russian | 1.8 | 1.9 | 49 (2.0) |  |  | 5 (2.5) |  |  |
| Chinese | 1.3 | 1.2 | 30 (1.2) |  |  | 3 (1.5) |  |  |
| Indonesian | 1.0 | 0.5 | 21 (0.8) |  |  | 4 (2.0) |  |  |
| Arabic | 0.6 | 0.6 | 10 (0.4) |  |  | 2 (1.0) |  |  |
| Turkish | 0.5 | 0.5 | 8 (0.3) |  |  | 0 (0.0) |  |  |
| Other | 3.0 | 2.1 | 71 (2.8) |  |  | 8 (4.0) |  |  |

Keyword categories that differ in any comparison (percent of interviews with a
candidate):

| Keyword category | Full set % | Health proxy % | Coder 2,500 % | vs full | vs proxy | Triple-coded 200 % | vs full | vs coder |
|---|---:|---:|---:|---|---|---:|---|---|
| any category | 15.2 | 21.6 | 22.5 | differs |  | 25.5 | differs |  |
| Cost of care, medicines or insurance premiums | 2.0 | 3.8 | 3.9 | differs |  | 6.0 | differs |  |
| Language barriers and interpreters in care | 0.1 | 0.1 | 0.3 | differs |  | 0.5 |  |  |
| Loneliness and lack of social support | 1.8 | 2.3 | 3.2 | differs |  | 5.0 |  |  |

![Sample comparisons](figures/fig8_samples.png)

Small cells: the coder sample has 8 Turkish, 10 Arabic and 21 Indonesian
interviews; the triple-coded 200 have none in Turkish and 2 in Arabic. Per-language
results from the coded samples will only be estimable for English, Spanish and
perhaps Portuguese and French.

## 8. What keyword search cannot tell us

- **Prevalence.** Candidates are not people with barriers. Strict precision
  ranges from 0.06 (incarceration) to 0.75 (loneliness) (*provisional*). Recall
  is unmeasured: there is no gold-standard set, and paraphrases without a listed
  term (skipping doses to stretch medicine) are missed.
- **Experience versus wish.** Only reading separates someone who went without
  care because of cost from someone who hopes AI will lower prices. The hand
  check shows the mix but covers 20 hits per category.
- **Negation, irony, and who is affected**, beyond what the hand check shows.
- **Cross-language comparison.** Rates partly reflect how complete each
  language's term list is. My translations have not been reviewed by native
  speakers. Interviews in the roughly 70 other languages (2.3%) are searched
  with English terms only.
- **Who answered.** 187,098 of 490,074 interviewees opted in to publication,
  and all are Claude users. The opening interviewer turn asks people not to
  share health details, which likely suppresses personal health accounts. The
  Q6 prompt names health care as an example, which likely raises health talk
  in Q6.

## 9. What I could not check

- **[changed]** Precision labels have one reviewer, this Claude session,
  unblinded, with no second coder and no agreement statistic. Every precision
  figure here is provisional until a person completes the blind re-label;
  `report.py` then switches to the human labels and reports kappa against mine.
  Time off work has only 4 English candidates checked.
- **[new]** `config/codebook.yaml` refers to `docs/codebook_v1.md`,
  `tests/test_codebook.py` and `docs/analysis_plan_v1.md`; none is in the
  repository. So the HEALTH filter that defines the codebook's population is
  unknown to me, and 286 coder-sample interviews (11.4%) have no health signal
  in my index. Either the filter catches health talk my keywords miss, or it
  admits some interviews without health content; reading a few of the 286 would
  tell which.
- **[new]** The code-to-category map is my judgment. Check it, especially the
  partial fits for paperwork and distrust.
- Framework source documents. The session's network policy blocked health.gov,
  cms.gov, prapare.org and nachc.org. Items marked *recall* above need a check
  against the source before they go in a paper.
- Segmentation: Q7 was located in 85% of Arabic interviews, and in only about
  35% of Hebrew and 56% of Urdu interviews; 0.8% of all interviews have no
  located question boundaries and 1.6% lack a located Q7.
- Content warnings may be missing or wrong (the dataset README says so).

## Files and how to rerun

- `scripts/explore/`: `lexicon.yaml`, `frameworks.yaml`, `codebook_map.yaml`,
  `lexscan.py`, `build_precision.py`, `report.py`, `crosswalk.py`,
  `compare_sample.py`, `README.md` (run order and setup).
- `docs/sdoh_map/`: this file, `crosswalk.md`, `codebook_gaps.md`,
  `results.md`, `sample_comparison_*.md` and `.csv`, `relabel/`,
  `interview_index.csv.gz`, `tables/`, `figures/`.
- Downloaded data and review snippets stay in `scripts/explore/_local/`, which
  is gitignored.

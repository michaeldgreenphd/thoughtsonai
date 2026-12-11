# A deliberate interface for medical AI conversation research

Research and proposed design standard · 10 December 2026

Build a quiet workbench around three tasks: managing conversations, reviewing evidence, and testing an assistant. Give the transcript, rubric, and review state more space than navigation or summary metrics. Credibility should come from readable evidence, reliable interactions, and honest limitations. Visual polish does not establish clinical validity.

The recommendation is a light neutral interface, one teal accent, a small sans-serif type scale, aligned tables, and open sections with few enclosing boxes. Keep numerical queues compact and clinical text comfortable to read. Use Tufte’s economy to remove decoration while retaining labels, denominators, uncertainty, and context. This direction is a **project proposal**, supported by the sources below; it has not been validated with this product’s users. [S01](#s01), [S02](#s02), [S12](#s12), [S20](#s20), [S40](#s40)

## Reading method and evidence limits

- **44 sources were read in Chrome.** Search results were used to locate pages, not as evidence. No accounts were signed into or forms submitted. No software was downloaded or installed, and no downloaded code was executed. The Economist PDF was read in Chrome’s viewer.
- Articles and guidance were read on their pages. For long discussion threads and Tufte’s multi-book image archive, the relevant passages were read; those limits are specified in the source list. Observable examples were inspected as visible notebook code. This is not a claim to have read the books those pages discuss.
- Dates below are publication dates, explicit update dates, or the latest visible changelog entry, as labeled. **Undated** means no reliable publication date was displayed. All sources were accessed on **10 December 2026**. A copyright year is not treated as a publication date.
- **WCAG** identifies a requirement from WCAG 2.2. **S** identifies guidance directly supported by a source. **P** identifies a proposed application or numerical choice for this product. Most rules combine S and P; exact sizes, thresholds, breakpoints, and tokens are P unless explicitly identified as WCAG.
- The source ranking is about usefulness to this project, not research quality. Vendor examples and community reports are useful design leads, not controlled evidence of improved clinician performance. The medical-device guidance is applied by analogy; this document does not determine the platform’s regulatory status.

## 1. Sources

**★ marks the 10 most useful sources for this project.** Source IDs link the rules to this bibliography.

### Diagnosing generic interfaces

<a id="s01"></a>
**S01 ★ — [Ten reasons your vibe-coded dashboard looks terrible](https://kucharski.substack.com/p/ten-reasons-your-vibe-coded-dashboard)** — Adam Kucharski. **2 September 2026.** Diagnoses a generated dashboard through its missing user journey, wasted space, weak hierarchy, duplicated information, and inconsistent type and spacing; the central article was read.

<a id="s05"></a>
**S05 ★ — [7 Practical Tips for Cheating at Design](https://medium.com/refactoring-ui/7-practical-tips-for-cheating-at-design-40c736799886)** — Adam Wathan and Steve Schoger, Refactoring UI. **20 February 2018.** Practical hierarchy through weight and color, fewer borders, correctly sized icons, and differentiated primary and secondary actions; not every decorative suggestion suits this project.

<a id="s37"></a>
**S37 — [Moving away from Tailwind, and learning to structure my CSS](https://news.ycombinator.com/item?id=48158400)** — Hacker News contributors. **Thread opened 16 May 2026.** Relevant AI and CSS discussion shows disagreement about utilities versus structured CSS; one contributor reports better Claude output from constrained components. Anecdotes, not a framework comparison study; relevant comments, not the entire thread, were read.

### Tufte and applied information design

<a id="s02"></a>
**S02 ★ — [Tufte CSS](https://edwardtufte.github.io/tufte-css/)** — Dave Liepmann and contributors; now an Edward Tufte project. **Undated, living page.** Demonstrates close integration of text, graphics, and notes, restrained hierarchy, and adaptation of print ideas to responsive web pages.

<a id="s26"></a>
**S26 — [Sparkline theory and practice](https://www.edwardtufte.com/notebook/sparkline-theory-and-practice-edward-tufte/)** — Edward Tufte. **27 May 2004; later additions include 2018.** Explains compact graphics embedded in text and tables, numerical context, comparable scales, and useful reference bands; main exposition and selected examples/comments were read, not all comments.

<a id="s35"></a>
**S35 — [Chartjunk](https://www.edwardtufte.com/notebook/chartjunk/)** — Edward Tufte. **29 January 2015; reproduces earlier books.** Primary excerpts on non-data ink and layering/separation. Visually read *The Visual Display of Quantitative Information*, p. 107, and *Envisioning Information*, pp. 52–53, not the entire image archive.

<a id="s36"></a>
**S36 — [Project Management Graphics (or Gantt Charts)](https://www.edwardtufte.com/notebook/project-management-graphics-or-gantt-charts/)** — David Person’s thread, with Edward Tufte and other contributors. **20 February 2002; later comments.** Tufte’s responses argue for more substantive evidence, implicit alignment, context, and lighter grids; opening discussion and relevant responses were read, not all 101 comments.

<a id="s28"></a>
**S28 — [Data Visualization for Human Perception](https://ixdf.org/literature/book/the-encyclopedia-of-human-computer-interaction-2nd-ed/data-visualization-for-human-perception)** — Stephen Few, *Encyclopedia of Human–Computer Interaction*, chapter 35. **Undated on page.** Explains tables for precise lookup, charts for patterns, common-position/length comparisons, grouping, and simultaneous views; Few’s chapter was read, not all subsequent commentaries.

<a id="s34"></a>
**S34 — [Better Data Visualizations: Conversation with Jonathan Schwabish](https://blog.indezine.com/2021/04/better-data-visualizations-conversation-with-jonathan-schwabish.html)** — Jonathan Schwabish, interviewed by Geetesh Bajaj. **29 April 2021; updated 8 March 2024.** Practitioner explanation of showing the data, reducing clutter, integrating labels, starting gray, and replacing spaghetti charts with small multiples. The interview, not the book, was read.

<a id="s27"></a>
**S27 — [What to consider when choosing colors for data visualization](https://www.datawrapper.de/blog/colors)** — Lisa Charlotte Muth, Datawrapper. **29 May 2018.** Color as an encoding or highlight, gray context, consistent category mappings, and color-vision considerations. Its numerical text-contrast advice is below current WCAG thresholds and is not adopted.

<a id="s30"></a>
**S30 — [Make grey your best friend](https://visualisingdata.com/2015/01/make-grey-best-friend/)** — Andy Kirk. **21 January 2015.** Shows gray carrying context, unselected data, reference information, and structure so that meaningful highlights retain force.

<a id="s31"></a>
**S31 — [Dashboard](https://observablehq.com/@mbostock/dashboard)** — Mike Bostock, Observable. **19 June 2022, displayed notebook date.** Visible code demonstrates a grid with independently sized chart cells; useful implementation evidence, not a prescription for a card dashboard or a usability study.

<a id="s33"></a>
**S33 — [Small Multiples](https://observablehq.com/@nyuvis/small-multiples)** — Dan Kerrigan / EBVL, Observable. **5 January 2025, displayed notebook date.** Visible code demonstrates repeated panels, shared domains, and treatment of missing observations; an implementation example rather than validation of a particular panel count.

<a id="s29"></a>
**S29 — [Financial Times Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary)** — Financial Times Visual Journalism team. **Undated repository guidance.** Organizes chart choice by the relationship to show: comparison, change, distribution, correlation, composition, and others; includes cautions about appropriate encodings.

<a id="s44"></a>
**S44 — [Visual Vocabulary: FT graphic templates](https://github.com/ft-interactive/visual-vocabulary)** — Financial Times Interactive team. **Undated repository.** README and linked visual index were read: examples are starting points for static graphics, not a complete current web UI standard; software licensing explicitly excludes FT branding/content.

<a id="s32"></a>
**S32 — [Tips for visualising data like The Economist](https://education.economist.com/blog/interviews/tips-for-visualising-data-like-the-economist)** — Elizabeth Lees, interviewed by Economist Education. **27 February 2024.** Explains disciplined chart form, limited color families, meaningful color exceptions, and chart types suited to comparison.

<a id="s41"></a>
**S41 — [The Economist visual style guide, v1.2](https://sa.ipaa.org.au/wp-content/uploads/2026/02/Economist-CHARTstyleguide_20170505.pdf)** — The Economist; Matt McLean identified on the cover. **Cover updated 4 May 2017.** All 25 PDF pages were visually reviewed: panel alignment, chart typography, tables with integrated graphics, direct labeling, and dual-axis cautions. Historical original guide on an IPAA-hosted mirror, not a claim about current Economist standards.

### Typography and interface craft

<a id="s03"></a>
**S03 — [Typography in ten minutes](https://practicaltypography.com/typography-in-ten-minutes.html)** — Matthew Butterick. **Undated.** Starts with body text and gives web size, line-height, and line-length ranges; the author’s preference for purchased fonts is not adopted because this project requires free fonts.

<a id="s04"></a>
**S04 — [Invisible Details of Interaction Design](https://rauno.me/craft/interaction-design)** — Rauno Freiberg. **July 2023.** Detailed practitioner reasoning about feedback, interruption, input intent, and why frequent keyboard interactions may need no animation.

<a id="s06"></a>
**S06 — [Using the updated type scale](https://design-system.service.gov.uk/get-started/new-type-scale/)** — GOV.UK Design System team. **Undated living guidance for Frontend 6.0.0 and later.** Removes the 14px scale point and explains testing the larger scale across breakpoints; a useful counterweight to excessively small expert-tool typography.

<a id="s07"></a>
**S07 — [Layout](https://design-system.service.gov.uk/styles/layout/)** — GOV.UK Design System team. **Undated living guidance.** Mobile-first grids, readable text width, and layouts chosen for the task; its standard page width is not a universal limit for clinical comparison work.

<a id="s18"></a>
**S18 — [How we redesigned the Linear UI (part II)](https://linear.app/now/how-we-redesigned-the-linear-ui)** — Karri Saarinen, Yann-Edern Gillet, Andreas Eldh, and Romain Cascino. **28 March 2024.** A firsthand redesign account with before/concept/after images: alignment, quieter navigation, theme consistency, contrast, and testing across actual application views.

<a id="s19"></a>
**S19 — [Set up your development environment](https://docs.stripe.com/get-started/development-environment)** — Stripe documentation team. **Undated live documentation.** Read and visually inspected as a reference for task headings, compact instructions, tabs, and examples next to the relevant explanation; not an article establishing universal design rules.

<a id="s43"></a>
**S43 — [Source Sans 3](https://github.com/adobe-fonts/source-sans) and [its license](https://github.com/adobe-fonts/source-sans/blob/release/LICENSE.md)** — Paul D. Hunt / Adobe and contributors. **Undated repository; license text is SIL OFL 1.1, 26 February 2007; copyright through 2024.** Confirms a font designed for UI use and its free, open font license. No font files were downloaded.

### Tables, forms, and review

<a id="s08"></a>
**S08 — [Table](https://design-system.service.gov.uk/components/table/)** — GOV.UK Design System team. **Living page; latest visible changelog February 2024.** Semantic captions and headers, number alignment, and simplifying tables before shrinking their text.

<a id="s11"></a>
**S11 ★ — [Table](https://designsystem.digital.gov/components/table/)** — U.S. Web Design System team. **Living page; latest visible changelog 18 August 2026.** Distinguishes compact numerical tables from text-heavy tables and explains responsive options, sorting, captions, and implementation limitations.

<a id="s16"></a>
**S16 ★ — [Data table: guidelines](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines)** — IBM Carbon Design System team. **Updated 30 September 2026.** Concrete density choices, toolbar and batch actions, expansion, selection, pagination, loading, and scoped AI attribution; live table example also inspected visually.

<a id="s40"></a>
**S40 ★ — [Data Tables: Four Major User Tasks](https://www.nngroup.com/articles/data-tables/)** — Page Laubheimer, Nielsen Norman Group. **3 April 2022.** Organizes table design around finding, comparing, inspecting/editing, and acting; supports readable identifiers, related columns, visible filters, and nonmodal detail views.

<a id="s42"></a>
**S42 — [Comparison Tables for Products, Services, and Features](https://www.nngroup.com/articles/comparison-tables/)** — Kate Moran and Taylor Dykes, Nielsen Norman Group. **9 February 2024.** Consistent attributes, adjacent alternatives, sticky headers, manageable comparison sets, and mobile tradeoffs; application to clinical answer comparison is an inference.

<a id="s09"></a>
**S09 — [Error summary](https://design-system.service.gov.uk/components/error-summary/)** — GOV.UK Design System team. **Latest visible changelog June 2026; guidance entry February 2025.** Links a focused page-level summary to matching inline errors, helping people locate and fix problems.

<a id="s10"></a>
**S10 — [Check answers](https://design-system.service.gov.uk/patterns/check-answers/)** — GOV.UK Design System team. **Undated living guidance.** Review before consequential submission, meaningful groups, direct change links, and explicit missing values; the full example was also inspected visually.

<a id="s15"></a>
**S15 — [How to write good questions for forms](https://service-manual.nhs.uk/content/how-to-write-good-questions-for-forms)** — NHS service manual team, drawing on Caroline Jarrett’s work. **Updated November 2019.** Introduces form design as service, interaction, and content design; the overview was read, not every linked chapter.

### Clinical context, accessibility, and appropriate trust

<a id="s12"></a>
**S12 — [Design principles](https://service-manual.nhs.uk/design-system/design-principles)** — NHS service manual team. **Updated April 2023.** People’s circumstances, inclusion, outcomes, reliable services, and testing assumptions rather than substituting the designer’s preferences.

<a id="s13"></a>
**S13 ★ — [How we write](https://service-manual.nhs.uk/content/how-we-write)** — NHS service manual team. **Updated August 2019.** Accurate, neutral, concrete language, short sentences, and plain English even for specialists; clinical content is checked by qualified clinicians.

<a id="s14"></a>
**S14 — [Error message](https://service-manual.nhs.uk/design-system/components/error-message)** — NHS service manual team. **Updated June 2026.** Explain the problem and repair, preserve answers, distinguish validation from other failures, and avoid errors appearing while someone is still answering.

<a id="s17"></a>
**S17 ★ — [WCAG 2.2 Quick Reference](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI. **Quick Reference updated 22 September 2025.** Criteria read for contrast, reflow, text spacing, keyboard access, focus, target size, errors, and status messages, with relevant passages checked against the [WCAG 2.2 Recommendation, 12 December 2024](https://www.w3.org/TR/WCAG22/). This is the normative accessibility basis, not a guarantee supplied by any component library.

<a id="s20"></a>
**S20 ★ — [Transparency for Machine Learning-Enabled Medical Devices: Guiding Principles](https://www.fda.gov/medical-devices/super-intelligence-enabled-medical-devices/transparency-machine-learning-enabled-medical-devices-guiding-principles)** — FDA, Health Canada, and MHRA. **13 June 2024.** Information about intended use, limitations, data gaps, performance, and the human–AI team should reach the right audience at the right point in its workflow.

<a id="s21"></a>
**S21 — [Explainability + Trust](https://pair.withgoogle.com/guidebook-v2/chapters/explainability-trust/)** — Google PAIR, *People + AI Guidebook*. **Archived 2021 edition.** Calibrating rather than maximizing trust; explanations should support action, and confidence displays can confuse or mislead. This is the accessible archived chapter, not the current edition.

### Giving coding agents usable design direction

<a id="s22"></a>
**S22 — [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices)** — Anthropic. **Undated living documentation.** Specific acceptance criteria, visual references, verification, and concise project instructions that record decisions the agent cannot infer from code.

<a id="s23"></a>
**S23 ★ — [Improving frontend design through Skills](https://claude.com/resources/articles/improving-frontend-design-through-skills)** — Prithvi Rajasekaran, Justin Wei, Alexander Bricken, Molly Vorwerck, and Ryan Whitehead, Anthropic. **12 November 2025.** Vendor examples of changing generated results with reusable domain, typography, and theme instructions; several visual prescriptions conflict with this project’s restrained clinical brief.

<a id="s24"></a>
**S24 — [Rules: Agents Window](https://docs.grok.com/build/agents-window/rules)** — Grok Build documentation team. **Updated 9 December 2026.** Scoped, actionable project rules and AGENTS.md. **Discovery caveat:** the [Cursor rules URL](https://cursor.com/docs/context/rules) redirected here during research; this is reported as the page actually read, not as independently verified current Cursor documentation.

<a id="s25"></a>
**S25 — [Text Prompting](https://v0.app/docs/text-prompting)** — Vercel v0 team. **Undated living documentation.** Replace broad requests with audience, function, stack, constraints, and incremental work that includes empty, loading, and error states.

<a id="s38"></a>
**S38 — [Show HN: I figured out how to get consistent UI from Claude Code](https://news.ycombinator.com/item?id=46699260)** — Dammyjay93 and commenters. **20 January 2026.** Firsthand report of domain-based prompting and persistent design decisions; commenters report repeated new defaults and question the evidence. Read the submission and visible discussion; anecdotal, not a benchmark.

<a id="s39"></a>
**S39 — [Interface Design: SKILL.md](https://github.com/Dammyjay93/interface-design/blob/main/.claude/skills/interface-design/SKILL.md)** — Dammyjay93 and contributors. **Undated living file.** Concrete instructions about task hierarchy, components, semantic tokens, state coverage, and visual checks. Read as a research artifact, not executed or installed; its blanket font judgments and imprecise WCAG target-size statement are not adopted.

## 2. Rulebook: 38 checkable rules

These rules are a starting contract for implementation and review. **P** choices should change when task testing supplies a reason; changes should update the tokens and shared components rather than create isolated exceptions.

The Tufte interpretation used here is specific: **data-ink economy** removes marks that contribute neither evidence nor necessary reading structure; **layering and separation** use placement, weight, and restrained contrast to distinguish information without enclosing everything; **small multiples** repeat a comparable frame; **sparklines** integrate trends into text or tables. There is no invented target percentage for data-ink ratio, and “minimal” does not mean sparse data or missing explanation. [S02](#s02), [S26](#s26), [S28](#s28), [S35](#s35)

### Typography

| # | Rule | Why | Basis |
|---|---|---|---|
| 01 | Set transcript text, form labels, and normal body text to **1rem / 1.5 line-height**: 16px/24px at the browser’s default size. Do not reduce them on mobile. Permit a user-selected larger reading size without clipping. | Clinical reading should not require deciphering small text; stable sizing also reduces responsive surprises. | P values; S [S03](#s03), [S06](#s06); resizing requirement [S17](#s17). |
| 02 | Limit prose and each transcript reading column to **68ch**, with a target of **60–75 characters per line** where space permits. Use available width below that; do not impose a minimum that causes horizontal scrolling. | Long lines make returning to the next line harder. Narrowing prose must not narrow the entire data workspace. | P narrowing of S [S03](#s03), [S07](#s07). |
| 03 | Use only **14/20, 16/24, 18/26, 22/28, 28/34px** type/line-height pairs and weights **400 and 600** initially. Use 14px only for secondary metadata or the compact table variant. One page title; no display-size hero heading. | A small vocabulary gives hierarchy without arbitrary type sizes or oversized titles consuming the work area. | P scale; S [S01](#s01), [S05](#s05), [S18](#s18). |
| 04 | Use `font-variant-numeric: tabular-nums` for aligned measures, changing counters, and dates in tables. Keep prose in the UI font; reserve monospace for code and exact identifiers. | Stable digit widths aid comparison and prevent shifting counters without turning the whole interface into a terminal. | S [S11](#s11), [S39](#s39); P font allocation. |

### Color

| # | Rule | Why | Basis |
|---|---|---|---|
| 05 | Require **4.5:1 contrast for all ordinary UI text**, including metadata, placeholders, chart labels, and text in hover/selected states. WCAG permits 3:1 for qualifying large text; this project keeps 4.5:1 for headings too. | A muted appearance is not a reason to make information unreadable. | WCAG 1.4.3 [S17](#s17); P stricter heading policy. |
| 06 | Essential input boundaries, state indicators, and graphical objects must meet **3:1 against adjacent colors** where WCAG 1.4.11 applies. Use the control-border token for inputs, not the faint divider token. | A readable label does not make an invisible control discoverable. | WCAG [S17](#s17); P token distinction. |
| 07 | Every status has a text label. Charts distinguish categories with labels and, where needed, shape or line style as well as hue. Never encode “correct,” “unsafe,” “selected,” or “missing” with color alone. | Red/green differences and subtle fills are not available to everyone. | WCAG 1.4.1 [S17](#s17); S [S27](#s27), [S32](#s32). |
| 08 | Use neutral surfaces and **one accent** for links, selection, and primary actions. Reserve error/warning/success colors for explicit meanings. For plots, start gray and highlight one comparison; prefer small multiples when more than four categorical series compete. No decorative gradients. | Limiting competing signals makes the remaining color informative. Four series is a project review trigger, not a perceptual law. | P limit; S [S27](#s27), [S30](#s30), [S34](#s34), [S41](#s41). |

### Layout and spacing

| # | Rule | Why | Basis |
|---|---|---|---|
| 09 | Use the spacing tokens **4, 8, 12, 16, 24, 32, 48px**. Default page padding is 24px on wide screens and 16px on narrow screens; use 8px within a control group, 16px between related fields, and 32px between sections. Document any exception. | Repeated spacing expresses relationships and removes arbitrary padding. | P values; S [S01](#s01), [S39](#s39). |
| 10 | At the top of each work screen show its task title, relevant scope/count, and next action. A review screen must expose conversation content and its rubric without scrolling past a hero, welcome card, or unrelated KPI row. | The first viewport should establish the job and begin the work. | P screen contract; S [S01](#s01), [S12](#s12), [S40](#s40). |
| 11 | Give each task region **at most one filled primary action**. Present secondary actions as outlined buttons or links, and place destructive actions apart from the normal progression. | Equal emphasis on every button hides the intended action and increases selection risk. | S [S05](#s05); P regional limit. |
| 12 | Begin with open sections, alignment, and spacing. Add at most one enclosing surface per independent region; do not wrap every field, metric, or table row in a card. Use 1px rules, 0–6px radii, and no persistent card shadows. A shadow may indicate an overlay. | Structure should come from the content, with stronger boundaries only where they explain grouping or depth. | P limits; S [S02](#s02), [S05](#s05), [S35](#s35), [S40](#s40). |
| 13 | For two-answer review, keep both answers at equal width, with identical heading and rubric order. Use side-by-side columns only when each has at least **20rem** of reading width; otherwise stack matched sections with repeated answer labels. Keep the grading controls adjacent to the evidence when space permits. | Comparable placement reduces memory demands. Stacking trades simultaneity for readable text and needs testing. | P layout/breakpoint rule; S [S28](#s28), [S40](#s40), [S42](#s42). |

### Tables and labeling queues

| # | Rule | Why | Basis |
|---|---|---|---|
| 14 | Use a real HTML table for tabular data, a descriptive caption, and correctly associated row/column headers. Make the first data column a stable, human-readable research label; keep exact record IDs available. Do not substitute patient names or identifiers merely to improve readability. | Users need to orient to a record and understand each value; semantics support assistive technology. | S [S08](#s08), [S40](#s40), [S17](#s17); P research-label choice. |
| 15 | Left-align text; right-align comparable numbers and their headers. State units in headers and use consistent precision within a measure. Distinguish **0**, **Not assessed**, **Not available**, and **Not applicable**; do not use one unexplained dash for all four. | Alignment supports scanning; ambiguous missingness can change the interpretation of research results. | S [S08](#s08), [S11](#s11), [S42](#s42); P missing-value vocabulary. |
| 16 | Default rows to **48px minimum** with 16px text. Offer a **40px / 14px** compact variant only for short metadata and numerical queues, after testing. Let wrapped rows grow. Never compress a transcript, dosing statement, or rubric explanation into that variant or ellipsize the only accessible copy. | Expert density helps scanning, but long clinical text needs a different reading surface. | P sizes; S [S11](#s11), [S16](#s16); tension with [S06](#s06) noted below. |
| 17 | Place related columns together. For tables longer or wider than the viewport, retain a visible header and, when needed, the record label. Confine horizontal overflow to the table; provide an obvious scroll affordance and keyboard access. Do not make the whole page scroll sideways. | Maintains context while preserving usable width for true two-dimensional data. | S [S11](#s11), [S40](#s40); WCAG reflow exception is limited [S17](#s17). |
| 18 | Show active filters, sort column/direction, visible result count, and a clear reset action. Sort controls must work by keyboard and expose their state. Never display a filtered count as if it were the dataset total. | Researchers need to know what population the current view represents. | S [S11](#s11), [S40](#s40); P count wording. |
| 19 | Separate row actions from batch actions. A batch bar must state the selection count and whether selection covers the current page or all matching records. Do not silently retain a selection after a filter change; clear it or explicitly show what remains selected. | Selection scope must be understood before changing multiple records. | S [S16](#s16), [S40](#s40); P scope behavior. |
| 20 | Open deep review in a dedicated view or nonmodal panel, not a cramped table cell or blocking modal. Returning to the queue must restore filters, sorting, page/scroll position, and selected record. Show remaining work and save state; never advance after a failed save. | Review is a repeated task. Losing context or work interrupts it and can cause omissions. | S [S40](#s40), [S16](#s16); P queue persistence and save contract. |

### Charts and integrated data

| # | Rule | Why | Basis |
|---|---|---|---|
| 21 | Write the question a chart answers in its specification. Use a table for exact lookup, bars/dots for category comparison, a line for ordered time, and a distribution display when variation is the question. Do not add a donut, gauge, or progress ring just to fill space. | The analytical task should choose the encoding. | S [S28](#s28), [S29](#s29); P specification requirement. |
| 22 | Start bar-length scales at zero. Use the same scale and time interval for small multiples intended for magnitude comparison; if scales differ, label that prominently and explain why. Prefer separate aligned panels to dual axes. Do not join across missing observations without explicit explanation. | Prevents visual differences being created by scale choice or invented continuity. | S [S29](#s29), [S33](#s33), [S41](#s41); P default against dual axes. |
| 23 | Put the measure, unit, time window, denominator/sample size, and relevant cohort/filter near every aggregate view. Label series directly where practical; include a source or method link and a readable data alternative. Essential interpretation must not depend on hover. | Removing explanatory ink can make a clean chart misleading. | S [S02](#s02), [S26](#s26), [S34](#s34), [S20](#s20); accessibility [S17](#s17). |
| 24 | Display intervals or uncertainty only when the underlying method supplies them; name the interval and method. Distinguish model output, human grade, and statistical estimate. Never turn a model’s self-reported confidence into a calibrated probability or label an answer “clinically safe” from appearance alone. | False precision and ambiguous authority can induce misplaced trust. | S [S20](#s20), [S21](#s21); P application to evaluation metrics. |
| 25 | Use a sparkline only with a named measure, period, and adjacent numerical context such as the latest value. Keep comparable sparklines on a shared scale, or explicitly disclose normalization. Use reference bands only when their source and meaning are available. | A small chart should add evidence, not become an unlabeled decorative squiggle. | S [S26](#s26), [S33](#s33); P labeling contract. |

### Forms and states

| # | Rule | Why | Basis |
|---|---|---|---|
| 26 | Give every field a persistent visible label. Put format, units, optional/required status, and relevant help before entry; never use the placeholder as the only label. Group related rubric choices with a fieldset and legend. Ask only for information the workflow actually needs. | People should understand a question while entering and reviewing its answer. | S [S15](#s15), [S17](#s17); P implementation contract. |
| 27 | Use **44×44px** minimum hit areas for normal controls. Dense table controls may use **24×24px** targets with clear spacing and no overlap. WCAG 2.2 AA has a 24px target-or-spacing criterion with exceptions; 44px is this project’s default, not an AA requirement. | Frequent use should not require precise pointing; dense mode still needs usable controls. | WCAG 2.5.8 [S17](#s17); P stricter default. |
| 28 | All operations must work by keyboard. Use a visible, high-contrast focus ring; keep focused controls fully visible beneath sticky headers and panels. Use native controls or established accessible primitives for menus/dialogs, with focus return and Escape behavior. | Visual minimalism must preserve interaction affordances and orientation. | WCAG 2.1.1, 2.4.7, 2.4.11 [S17](#s17); P fully-visible focus exceeds the AA “not entirely hidden” minimum; S [S39](#s39). |
| 29 | Validate on the first attempt to continue or submit, not while the user is still typing the initial answer. On failure, retain entered values and show a focused summary plus matching inline repair instructions. Distinguish a service failure from an invalid answer. | Early red errors punish unfinished input; precise feedback helps recovery. | S [S09](#s09), [S14](#s14). |
| 30 | For autosaved review work, show **Saving…**, **Saved**, or **Not saved — retry** based on actual persistence. A success state appears only after confirmation. Warn before navigation that would discard unsaved changes; preserve the draft where possible. | The reviewer must know whether the recorded grade matches the work on screen. | P state contract; S [S14](#s14), [S39](#s39); status-message accessibility [S17](#s17). |
| 31 | Specify separate loading, empty dataset, no matching results, permission failure, and service-error views. Each explains the situation and an available next step. Loading must not show fabricated values; no-results must retain the active filters. | An empty-looking screen has several meanings that require different responses. | S state coverage [S16](#s16), [S25](#s25), [S39](#s39); P taxonomy. |
| 32 | Before irreversible batch changes or final dataset submission, show a concise check-answers view with scope and direct edit links. Keep routine reversible labeling fast; do not require a confirmation modal for every grade. Provide undo where the operation permits it. | Consequential mistakes merit a review step; repeated low-risk confirmations add friction and invite habitual dismissal. | S [S10](#s10), [S40](#s40); P proportional application. |
| 33 | Label model-generated content and preserve provenance, model/version, rubric/version, and review status where available. In blinded studies, follow the protocol: show neutral answer labels to graders and retain provenance in authorized views. Never fabricate missing provenance or expose an identity that breaks blinding. | Transparency and valid evaluation both matter; a universal “show the model name” rule would conflict with blinded research. | S transparency [S20](#s20), [S21](#s21); P research-protocol adaptation. |

### Copy

| # | Rule | Why | Basis |
|---|---|---|---|
| 34 | Use task-specific verbs: **Upload conversations**, **Save grade**, **Resume review**, **Export labels**. For interface instructions, aim for sentences of at most 20 words and paragraphs of at most three sentences. Explain necessary specialist terms on first use. | Concrete language makes the next action clear without talking down to clinicians. | S [S13](#s13); P product vocabulary. |
| 35 | Do not use unsupported reassurance: “trusted,” “clinically proven,” “100% accurate,” or “secure” as decorative claims. State the actual evidence or state: “Reviewed by 2 physicians,” “Not yet reviewed,” or “Validation results unavailable,” only when true. | A polished interface must not imply more validation than the platform has. | S [S13](#s13), [S20](#s20), [S21](#s21); P example copy. |
| 36 | Preserve source conversations verbatim, including errors and uncertainty. Keep corrections, labels, and reviewer comments visibly separate from the source, with their author/type identified. Do not simplify clinical content merely to meet the interface’s sentence-length target. | Editing the evidence changes what the reviewer is evaluating; plain-language rules apply to the interface around it. | P research-integrity rule, informed by accuracy [S13](#s13) and transparency [S20](#s20). |

### Motion

| # | Rule | Why | Basis |
|---|---|---|---|
| 37 | Use **0ms** for repeated grading, keyboard navigation, and queue advancement. Limit optional fades to **100–150ms**; remove nonessential animation under `prefers-reduced-motion`. No staggered table entrances, pulsing decorations, or spring effects. | Frequent actions should feel immediate and keep evidence spatially stable. | P timing; S [S04](#s04). Reduced-motion handling is a project policy; do not mislabel all animation restrictions as WCAG AA. |
| 38 | Streaming chat must expose a working **Stop response** control and an explicit generating/interrupted/failed state. Once the user scrolls up, do not force them back to the bottom; offer **Jump to latest**. Announce useful status changes without reading every token. | Testers need control over interruptions and a stable place to read. | P application; S interruptibility [S04](#s04), state clarity [S21](#s21); WCAG status handling [S17](#s17). |

### Where sources disagree, and how to resolve it here

1. **Distinctive fonts versus quiet familiarity.** Anthropic and the community skill criticize default Inter/system-font output; Linear deliberately retained Inter. A familiar font is not itself evidence of bad design. Choose Source Sans 3 for this proposal, but prioritize hierarchy, legibility, and task fit over novelty. [S18](#s18), [S23](#s23), [S39](#s39)
2. **Exact tokens versus exploration.** Anthropic favors higher-level direction during generation; the HN author reports that fixed recipes made initial designs converge. Explore composition against the actual task, then freeze the selected production tokens. Do not re-explore fonts and colors on each new screen. This two-stage process is a synthesis, not a result established by a study. [S23](#s23), [S38](#s38)
3. **Dense text versus larger public-service type.** Butterick gives broad ranges; Carbon offers compact rows; GOV.UK removed 14px from its scale. Default to 16px, test an optional 14px numerical queue, and keep clinical reading at 16px or above. The compact option remains provisional. [S03](#s03), [S06](#s06), [S11](#s11), [S16](#s16)
4. **Sparse rules versus tracking across a wide table.** Tufte reduces heavy grids; NN/g supports rules, striping, and hover to maintain position. Start with alignment and light horizontal rules; add restrained row shading when wide-table testing shows lost place. Eliminating every border is not the objective. [S35](#s35), [S36](#s36), [S40](#s40)
5. **Minimalism versus sufficient explanation.** Remove chart decoration, not units, source details, denominator, limits, or uncertainty. Keep decision-critical information visible; use disclosure for secondary explanation. Do not copy mobile sidenote hiding for safety-critical content. [S02](#s02), [S20](#s20), [S21](#s21), [S26](#s26)
6. **Old style advice versus current accessibility.** Datawrapper’s 2018 numerical contrast advice is not the WCAG threshold. The community skill’s “44×44px (WCAG), 40 at minimum” is imprecise. Use WCAG 2.2 directly: normal text 4.5:1; target size AA 24px with its stated exceptions; 44px is the AAA criterion and our preferred default. Text-spacing override requirements are not mandatory default typography settings. [S17](#s17), [S27](#s27), [S39](#s39)
7. **Print graphics versus interactive web tools.** Economist sizes, proprietary fonts, red branding, and print-oriented contrast choices are not app tokens. Borrow alignment, direct labeling, and consistent visual grammar. The FT repositories supply vocabulary and examples, not a complete current clinical interface system. [S29](#s29), [S41](#s41), [S44](#s44)
8. **Gradient bans versus quantitative encoding.** Ban ornamental gradients on app surfaces. A documented sequential color scale may still encode a continuous measurement, provided it is interpretable and accessible; this exception requires an analytical reason. [S27](#s27)

## 3. Starting design tokens

**All tokens are proposed, not copied from a source or tested with clinicians.** They translate the sourced principles into a small, implementable light theme. No dark theme is specified; it would need its own contrast and state review.

### Fonts, sizes, and dimensions

Use **Source Sans 3**, weights 400 and 600, as the only additional font family. Adobe describes it as designed for UI environments and licenses it under SIL OFL 1.1. Retain that license when distributing it. The fallback stack uses fonts already on the device and requires no font purchase. Font licensing was checked; no font files were downloaded during this research. [S43](#s43)

| Token | Starting value | Use |
|---|---|---|
| UI family | `"Source Sans 3", ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif` | Interface and transcripts |
| Code/ID family | `ui-monospace, "SFMono-Regular", Consolas, "Liberation Mono", monospace` | Code and exact identifiers only |
| Secondary | 14px / 20px, 400 | Metadata; optional compact table |
| Body | 16px / 24px, 400 | Reading, labels, normal tables |
| Subheading | 18px / 26px, 600 | Local sections |
| Section heading | 22px / 28px, 600 | Major content sections |
| Page heading | 28px / 34px, 600 | One title per page |
| Spacing | 4, 8, 12, 16, 24, 32, 48px | Gaps and padding; 2px only for small optical corrections or focus separation |
| Prose width | 68ch maximum | Each reading column, not the whole application |
| Controls | 44px minimum height | Inputs and ordinary buttons; allow growth with wrapping/zoom |
| Table rows | 48px standard; 40px compact | Minimum intended row heights, never fixed clipping boxes |
| Border | 1px | Different colors for separators and essential control boundaries |
| Radius | 0, 2, 4, 6px | Tables/sections 0; small labels 2; controls 4; overlays 6 |
| Shadow | None by default | Overlay only: `0 4px 16px rgb(32 38 36 / 12%)` |
| Motion | 0ms frequent actions; 100–150ms optional fade | Reduced motion: remove nonessential animation |

### Palette and checked contrast

Ratios were calculated from the exact hex values using WCAG relative sRGB luminance and `(lighter + 0.05) / (darker + 0.05)`, then rounded to two decimals for display. They apply to opaque colors on the stated backgrounds. Opacity, blending, images, disabled styles, and additional states require new checks. Contrast passing alone does not establish WCAG conformance. [S17](#s17)

| Role | Hex | Permitted use / verified contrast |
|---|---|---|
| Paper | `#FAFAF8` | Main page background |
| Surface | `#FFFFFF` | Reading surface, inputs, overlays |
| Subtle surface | `#F3F4F2` | Header rows and restrained grouping |
| Primary text / focus | `#202624` | **15.39:1** on white; **14.73:1** on paper; **13.95:1** on subtle |
| Secondary text | `#53605A` | **6.59:1** on white; **6.30:1** on paper; **5.97:1** on subtle |
| Decorative divider | `#D8DDD9` | **1.38:1** on white; **1.32:1** on paper. Only redundant separation, never an essential input boundary or sole state indicator |
| Control border | `#7A847E` | **3.87:1** on white; **3.70:1** on paper; **3.51:1** on subtle. Do not use as normal text |
| Accent | `#006B5E` | Links and primary fill; **6.43:1** with white; **6.16:1** on paper |
| Accent hover | `#005347` | Primary hover fill; white text **9.02:1** |
| Accent tint | `#E6F2EF` | Selected/related context; accent text **5.61:1**; primary text **13.42:1**; secondary text **5.74:1** |
| Error text/fill | `#A32622` | **7.35:1** with white; **6.46:1** on error tint |
| Error tint | `#FCEDEC` | Light error background, always with text explanation |
| Warning text/fill | `#7A4B00` | **7.41:1** with white; **6.76:1** on warning tint |
| Warning tint | `#FFF4D6` | Warning background, not a generic highlight |
| Success text/fill | `#24613B` | **7.37:1** with white; **6.55:1** on success tint |
| Success tint | `#EAF4EC` | Completed-operation background, not an assertion of clinical correctness |
| Neutral plot mark | `#58675F` | **5.97:1** on white; **5.71:1** on paper |

Additional checked combinations: secondary text is **5.79:1 / 6.01:1 / 5.85:1** on error/warning/success tints. Control borders are **3.40:1 / 3.53:1 / 3.44:1** on those tints, and **3.37:1** on the accent tint. Use primary or secondary text for supporting content inside these surfaces.

Do not place accent and neutral chart marks on top of one another and assume they are distinguishable because both pass against white. Use labels, separate panels, markers, or line styles. The palette does not supply a general-purpose categorical chart scheme.

### CSS token seed for Next.js and Tailwind

Keep the canonical values in one stylesheet and map the existing Tailwind theme to these semantic names using the project’s installed version. Reuse shared component variants. The following is a portable starting declaration, not a dependency installation or a completed app theme.

```css
:root {
  color-scheme: light;
  --font-ui: "Source Sans 3", ui-sans-serif, system-ui, -apple-system,
    BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-code: ui-monospace, "SFMono-Regular", Consolas,
    "Liberation Mono", monospace;

  --text-secondary-size: 0.875rem;
  --text-body: 1rem;
  --text-subheading: 1.125rem;
  --text-section: 1.375rem;
  --text-page: 1.75rem;
  --leading-secondary: 1.25rem;
  --leading-body: 1.5rem;
  --leading-subheading: 1.625rem;
  --leading-section: 1.75rem;
  --leading-page: 2.125rem;
  --weight-regular: 400;
  --weight-strong: 600;

  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-6: 1.5rem;
  --space-8: 2rem;
  --space-12: 3rem;
  --reading-width: 68ch;
  --control-height: 2.75rem;
  --row-standard: 3rem;
  --row-compact: 2.5rem;

  --paper: #fafaf8;
  --surface: #ffffff;
  --surface-subtle: #f3f4f2;
  --text: #202624;
  --text-secondary: #53605a;
  --border-subtle: #d8ddd9;
  --border-control: #7a847e;
  --accent: #006b5e;
  --accent-hover: #005347;
  --accent-tint: #e6f2ef;
  --error: #a32622;
  --error-tint: #fcedec;
  --warning: #7a4b00;
  --warning-tint: #fff4d6;
  --success: #24613b;
  --success-tint: #eaf4ec;
  --plot-neutral: #58675f;

  --border-width: 1px;
  --radius-none: 0;
  --radius-small: 2px;
  --radius-control: 4px;
  --radius-overlay: 6px;
  --shadow-overlay: 0 4px 16px rgb(32 38 36 / 12%);
  --motion-immediate: 0ms;
  --motion-fade: 120ms;
}

body {
  font-family: var(--font-ui);
  font-size: var(--text-body);
  line-height: 1.5;
  color: var(--text);
  background: var(--paper);
}

.reading-column { max-width: var(--reading-width); }
.numeric { font-variant-numeric: tabular-nums; }
.text-link { color: var(--accent); text-decoration: underline; }

:focus-visible {
  outline: 3px solid var(--text);
  outline-offset: 2px;
  box-shadow: 0 0 0 2px var(--surface);
}

@media (prefers-reduced-motion: reduce) {
  :root { --motion-fade: 0ms; }
}
```

The white separation around the dark focus outline keeps it visible next to a filled control. Confirm rings are not clipped by overflow. Reduced-motion behavior depends on components using the token and removing any additional animation. Do not use fixed heights that clip enlarged labels. Keep the browser’s default root font size.

## 4. Eighteen generic-UI tells and their fixes

| Tell | Fix for this product | Sources |
|---|---|---|
| 1. Purple gradient, glow, or aurora behind routine work | Use the neutral page surface; spend accent color on action and selection. | [S01](#s01), [S23](#s23), [S30](#s30) |
| 2. A hero promising to “transform healthcare” above the queue | Lead with the dataset, review scope, and next task; move product explanation to onboarding. | [S01](#s01), [S12](#s12) |
| 3. Every number is a large rounded KPI card | Put related quantities in a compact sentence, table header, or aligned summary; remove metrics that do not inform a task. | [S01](#s01), [S26](#s26), [S40](#s40) |
| 4. Card inside card inside card | Use open sections, headings, and one enclosing surface only where a region needs it. | [S02](#s02), [S05](#s05) |
| 5. A new padding, radius, and gray for each component | Use semantic tokens and shared variants; remove local literals that duplicate existing decisions. | [S01](#s01), [S39](#s39) |
| 6. The stock component-library look with no task hierarchy | Keep useful accessible primitives; change the page composition, density, content, and token mapping. A shadcn or Tailwind implementation is not itself the defect. | [S37](#s37), [S39](#s39), [S40](#s40) |
| 7. Replacing Inter with an unusual font and calling it designed | Establish readable sizes, weights, line lengths, and alignment first. A font change is optional, not a diagnosis. | [S03](#s03), [S18](#s18), [S23](#s23) |
| 8. Emoji headings, sparkle badges, and an icon before every label | Use plain headings and text statuses. Keep icons only when they improve recognition or indicate an actual operation/state. | [S05](#s05), [S13](#s13); application P |
| 9. Tiny pale gray labels sold as “minimal” | Use the checked secondary-text token and the type floor; lower emphasis with weight and placement. | [S05](#s05), [S17](#s17) |
| 10. Every action is a saturated button | Keep one primary action per task region; demote alternatives and separate destructive actions. | [S05](#s05) |
| 11. Expert data spread across oversized cards | Return comparable fields to aligned rows and columns. Make deeper reading a dedicated view. | [S11](#s11), [S40](#s40) |
| 12. A dashboard repeats the same total in several places | Show one well-labeled total and put local subset counts only where scope changes. | [S01](#s01) |
| 13. A decorative sparkline, donut, or gauge without units | State the analytical question; remove the plot if a number suffices, or add period, units, and reference context. | [S26](#s26), [S28](#s28), [S29](#s29) |
| 14. Colored “safe” or “high confidence” badges with no basis | Identify whether the value is a human judgment, validated estimate, or model output; show unavailable evidence honestly. | [S20](#s20), [S21](#s21) |
| 15. Placeholder-only forms and errors appearing mid-entry | Add persistent labels, help before entry, and repair-oriented validation after an attempted progression. | [S14](#s14), [S15](#s15), [S17](#s17) |
| 16. A beautiful happy path but blank loading/error screens | Design each state using realistic fixtures and the next recoverable action; never show mock numbers as real data. | [S16](#s16), [S25](#s25), [S39](#s39) |
| 17. Bouncing panels and staggered rows on every action | Make repeated review immediate; use only a short optional fade for occasional transitions. | [S04](#s04) |
| 18. “Oops! Something went wrong” and generic AI filler | State what failed, what was saved, and what to do next, for example: “Grade not saved. Your draft is still here. Retry.” | [S13](#s13), [S14](#s14); example P |

## 5. Pre-merge screenshot checklist

Capture each page with **synthetic, clearly fictional conversations**, at proposed viewports **1440×900, 1024×768, and 390×844**. Also inspect a **320 CSS-pixel reflow** view. Include default, focused, selected, loading, empty, no-results, error, unsaved, and completed states where applicable. Include long names, long answers, missing fields, large counts, and mixed positive/negative values. These are proposed coverage requirements, not WCAG-prescribed screenshot sizes.

Mark each check **Yes / No / Not applicable**, with a reason for N/A. Do not mark something “Yes” merely because the default-state screenshot looks good.

| # | Yes/no check |
|---|---|
| 01 | Can the page’s job, current scope, and next action be identified in the first viewport? |
| 02 | Does the main content begin without a generic hero, redundant KPI row, or decorative illustration? |
| 03 | Are headings, body text, and metadata using the approved scale, with no clinically important text reduced to metadata size? |
| 04 | Are prose columns readable in width and free of clipping, including long answer text and enlarged text screenshots? |
| 05 | Do alignment, padding, and gaps follow the same system across neighboring regions? |
| 06 | Are boundaries and shadows limited to useful grouping, input identification, and overlay depth? |
| 07 | Do the actual rendered foreground/background pairs match the checked tokens in all captured states? |
| 08 | Does every colored status or selection also have a visible non-color cue? |
| 09 | Are tables aligned, units and missingness explicit, and precision consistent within each measure? |
| 10 | Are active filters, sorting, selection scope, and displayed-versus-total counts visible and unambiguous? |
| 11 | Can the reader identify the row and column context in screenshots taken halfway down or across a large table? |
| 12 | Are compared answers labeled consistently, aligned by the same sections, and free of asymmetric visual emphasis that could bias grading? |
| 13 | Do charts show units, period, cohort/denominator, scale information, and any necessary uncertainty or method note? |
| 14 | Do form labels remain visible, and do invalid states explain the repair both locally and in the summary? |
| 15 | Are loading, empty, no-results, and error states distinguishable, with a relevant next step? |
| 16 | Are save/review states and permitted provenance visible without making unsupported clinical or trust claims? |
| 17 | Is the focused control obvious and unobscured in keyboard-focus screenshots, including within sticky layouts and overlays? |
| 18 | At narrow widths, does content reflow without overlap or whole-page horizontal scrolling, while any genuinely two-dimensional table has usable contained overflow? |

**Screenshots cannot verify everything.** Before merging, separately test keyboard operation and focus return, accessible names/header associations/status announcements, target sizes, save-failure recovery, and preservation of queue context. Test 200% text resizing, 400% zoom/reflow as applicable, and WCAG text-spacing overrides without content loss. Check contrast from computed styles rather than visual estimation. Test reduced-motion behavior and streaming interruption in the running UI. A component’s accessibility badge is not a conformance assessment of the assembled application. [S17](#s17)

For clinical usability, run representative upload, locate, grade, compare, resume, and correction tasks with intended users. Observe omissions, navigation mistakes, loss of place, and uncertainty about saved work. This is proposed evaluation work; no such study was performed for this document. [S12](#s12), [S20](#s20)

## 6. Five references worth imitating

These are specific structural references. Their branding, exact contrast, and every interaction should not be imported without review.

| Reference | What to take | Application and limits |
|---|---|---|
| **[Carbon data table](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines)** | Aligned column structure, coherent density variants, toolbar/selection patterns, and explicit batch behavior. | Conversation queues and labeling tables. Borrow the mechanics; do not copy its AI decoration or assume its default demo fits clinical reading. Live example inspected. |
| **[GOV.UK Check answers example](https://design-system.service.gov.uk/patterns/check-answers/default/)** | Plain task title, grouped label/value rows, direct change links, and explicit “Not provided.” | Dataset submission and finalization review. Do not add this full step to every reversible grade. Example inspected. |
| **[Linear’s redesigned application](https://linear.app/now/how-we-redesigned-the-linear-ui)** | Quiet navigation, stable alignment, separation of list/detail/properties, and testing across multiple real views. | Queue plus review workspace. The public article’s before/after screens were inspected, not a signed-in product. Do not inherit tiny or low-contrast text. |
| **[Stripe development-environment documentation](https://docs.stripe.com/get-started/development-environment)** | Task-oriented headings, concise explanation, and examples/tabs beside the instruction they support. | Upload instructions, schema examples, rubric help, and troubleshooting. Borrow the documentation structure, not Stripe’s marketing presentation. Page inspected. |
| **[Tufte CSS](https://edwardtufte.github.io/tufte-css/)** | Integrated text, figures, and notes; economical hierarchy; readable editorial flow. | Research summaries and explanation panels. Borrow proximity and restraint, not wholesale serif styling, article widths for data grids, or hidden critical notes on mobile. Page inspected. |

## 7. Instructions and prompts for coding agents

### What the reported examples actually establish

| Evidence | Before → after reported or shown | Confidence and lesson |
|---|---|---|
| Anthropic’s frontend Skills article | Broad generation requests → reusable typography/theme/domain guidance, with visibly different example outputs. | Vendor demonstration. Supports steerability and reusable context, not clinical usability or a universal aesthetic recipe. Reject its atmospheric backgrounds and dramatic typography for this brief. [S23](#s23) |
| Dammyjay93’s HN report and published instruction file | Repeated generic output → explicit domain/task exploration and persistent interface decisions. | Firsthand anecdote with skeptical replies; commenters also see convergence on new defaults. Treat as a hypothesis to test. [S38](#s38), [S39](#s39) |
| A contributor in the Tailwind discussion | Unconstrained generation → a prescribed set of components and patterns reportedly reduces unwanted gradients and type choices. | Unverified community report; the referenced commercial material was not purchased or audited. It supports trying constraints, not choosing or rejecting Tailwind. [S37](#s37) |
| v0 documentation | Vague feature request → explicit audience, functionality, stack, visual constraints, and iterative state coverage. | Vendor guidance and prompt examples, not comparative outcome research. [S25](#s25) |

Kucharski supplies a useful failure case from a generic dashboard request, not evidence that changing a single prompt reliably fixes every issue. Linear supplies an actual human-led before/after redesign, not a coding-agent experiment. Keep those evidence types separate. [S01](#s01), [S18](#s18)

### Suggested project instruction file

**Proposed artifact, not a quotation or an instruction file installed by this research.** Use it in AGENTS.md for agents that read that file, or adapt it to the project’s CLAUDE.md. Keep the canonical detailed rulebook and tokens in one place; avoid several conflicting copies. Verify the selected agent’s current instruction-file support. The Cursor URL encountered during research redirected to another product’s documentation. [S22](#s22), [S24](#s24)

```markdown
# Interface design contract

This is a medical AI conversation research tool.
Researchers manage and label conversations. Physicians review evidence and
grade answers. Testers chat with the assistant. Follow the study protocol.

Read the design rulebook and existing tokens/components before editing UI.
Reuse established components and accessible behavior. Next.js, React,
TypeScript, and the existing Tailwind setup are the implementation context.

Lead with the task: queue, transcript, comparison, rubric, or chat.
Use open sections, aligned tables, quiet typography, and meaningful color.
No decorative gradients, glow, emoji headings, generic hero, nested card
grids, or large rounded containers. Do not invent statistics or trust claims.

Use the canonical semantic tokens. Body/transcripts are 16px/24px minimum
at the default root size. Prose max-width is 68ch. Use the defined type,
spacing, and radius scales. Default tables use 48px rows that can grow.
Only the approved compact queue variant may use 14px/40px.

Preserve source conversations verbatim. Keep annotations separate.
Respect blinding. Show provenance only where the protocol permits it.
Never turn self-reported model confidence into a calibrated probability.

For each changed screen, implement relevant loading, empty, no-results,
error, selected, focused, saving, saved, and save-failed states.
Never advance a review after a failed save. Preserve queue context.

Use persistent labels, keyboard-operable controls, visible focus, and
truthful status messages. Meet WCAG 2.2 AA. Check actual contrast pairs.
44px targets are the preferred default; approved dense controls use at
least 24px targets with appropriate spacing and no overlap.

Verify screenshots with realistic fictional data at desktop and mobile
sizes, including long content and errors. Run the relevant functional and
accessibility checks. Fix observed issues before calling the screen done.
State what was verified and what remains untested.

Change shared tokens/components when a design decision changes.
Document a reason for exceptions; do not silently add local design values.
```

### Before/after prompt for this product

**Before — underspecified:** “Make this dashboard modern, clean, minimal, and trustworthy.”

**After — proposed prompt, not an experimentally validated result:**

> Build the physician review screen for the existing medical AI evaluation app. The reviewer must read an unedited conversation, apply the supplied rubric, save a grade, and continue through an assigned queue. Follow the study’s blinding settings.
>
> Read the design rulebook, current tokens, and existing components first. Use the transcript as the main content and put the rubric beside it when both fit comfortably. Show the research record label, progress within the assignment, and actual save state. Keep the body at 16px/24px and reading width at most 68ch. Use the defined neutral surfaces and one teal accent. Use open sections and aligned rows; no hero, decorative KPI cards, gradients, glow, emoji headings, or entrance animations.
>
> Preserve the source text. Include fictional fixtures for a long conversation, an unanswered rubric item, no remaining work, a loading record, and a failed save. A failed save must retain the grade and keep the current record open. Returning to the queue must restore its filters and position.
>
> Before implementation, identify the existing components to reuse and any missing behavior that affects the task. After implementation, inspect desktop and mobile screenshots against the checklist, test keyboard navigation and focus, and verify error recovery. Report the completed checks and any remaining limitations. Do not claim WCAG conformance from screenshots alone.

Use a reference screenshot together with instructions about **what to borrow**—for example, Carbon’s table structure or GOV.UK’s review rows. A screenshot by itself leaves behavior, errors, semantics, and clinical meaning unspecified. A prompt is guidance; shared components, tests, and review are what make a design decision persist. [S22](#s22), [S25](#s25), [S39](#s39)


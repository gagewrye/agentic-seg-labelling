# prompts/

Task sheets for the Claude subagents, a guideline template, and the OpenEarthMap guidelines as a worked example. A
subagent gets a one-paragraph prompt that names a sheet and the files (forms in `PROMPTS.md`); the sheet holds the rules.

| File | Role | Tested |
|---|---|---|
| `LABELLER_TASK.md` | labeller in a development round: labels a batch, writes up to 4 notes on unsettled cases | public test, all D and S rounds |
| `LABELLER_TASK_NOFEEDBACK.md` | labeller who writes no notes: arm T rounds and every held-out pass | public test |
| `LABELLER_TASK_FEWSHOT.md` | labeller who is also shown the eight gold tiles as worked examples | public test, rerun of 2026-12-27 |
| `LABELLER_TASK_BLIND.md` | blind second labeller when hints include a model prior and auto pre-labels: both are hidden | private case study (calibration rounds) |
| `LABELLER_TASK_PRODUCTION.md` | production labeller: sees the model prior and the auto pre-labels and may override them | private case study (production run) |
| `EDITOR_TASK.md` | guideline editor; full feedback (arm D), table only (arm T) or one labeller's notes (arm S), by what the prompt names | public test |
| `EDITOR_TASK_GOLD.md` | editor that also sees a few tiles with reference labels (`python -m pipeline gold`) | public test, Sonnet, two runs |
| `EDITOR_TASK_NEW_SITE.md` | one cautious revision for a new site with hand-labelled gold; rules drawn from the public test | private case study, one run |
| `GUIDELINE_TEMPLATE.md` | structure of a guideline: task, code table, ordered rules with tie-breaks, output | |
| `PROMPTS.md` | the prompts that start each subagent | |
| `openearthmap/task_sheets/` | the public test's sheets exactly as run (only the absolute test folder removed) | |
| `openearthmap/guidelines/` | every guideline version of the public test | |

Differences between the generic sheets and the public test's: "aerial image tiles for a land-cover dataset you
have not seen before" became "image tiles for a segmentation dataset", "the same eight class codes" became "the same class codes as the input
guideline", "the published definitions table" became "the definitions table", and folder names became placeholders.
The sheets from the private case study had the private site's description and folder names removed.

## The OpenEarthMap guideline versions

All start from `GUIDE_v0.md`, the dataset's published class definitions and nothing else. Development tiles only.

| Guideline | Labellers | Editor | Evidence the editor read |
|---|---|---|---|
| `GUIDE_D1.md`, `GUIDE_D2.md` | Opus | Opus | both labellers' notes and the agreement table (rounds 1 and 2) |
| `GUIDE_S1.md`, `GUIDE_S2.md` | Opus | Opus | one labeller's notes |
| `GUIDE_T1.md`, `GUIDE_T2.md` | Opus | Opus | the agreement table only |
| `GUIDE_sD1.md`, `GUIDE_sS1.md`, `GUIDE_sT1.md` | Sonnet | Sonnet | as D, S, T (one round) |
| `GUIDE_sG1.md` | Sonnet | Sonnet | arm D evidence + a random gold set of 8 tiles |
| `GUIDE_sC1.md` | Sonnet | Sonnet | arm D evidence + a gold set of 8 tiles chosen for the labellers' joint mistakes |
| `GUIDE_hD1.md` | Haiku | Haiku | Haiku labellers' notes and table |
| `GUIDE_hoD1.md` | Haiku | Opus | the same Haiku notes and table |

Written for the rerun of 2026-12-27:

| Guideline | Labellers | Editor | Evidence the editor read |
|---|---|---|---|
| `GUIDE_hD1b.md` to `GUIDE_hD1e.md` | Haiku | Haiku | four repeats of the `hD1` edit |
| `GUIDE_hoD1b.md` to `GUIDE_hoD1e.md` | Haiku | Opus | four repeats of the `hoD1` edit |
| `GUIDE_hS1.md`, `GUIDE_hT1.md` | Haiku | Haiku | as S and T |
| `GUIDE_hoS1.md`, `GUIDE_hoT1.md` | Haiku | Opus | as S and T |
| `GUIDE_ohD1.md` | Opus | Haiku | Opus labellers' notes and table |
| `GUIDE_soD1.md` | Sonnet | Opus | Sonnet labellers' notes and table |
| `GUIDE_oG1.md` | Opus | Opus | arm D evidence + the random gold set of 8 tiles |
| `GUIDE_soG1.md` | Sonnet | Opus | arm D evidence + the same gold set |
| `GUIDE_hG1.md` | Haiku | Haiku | arm D evidence + the same gold set |
| `GUIDE_hoG1.md` | Haiku | Opus | arm D evidence + the same gold set |

Reading `GUIDE_v0.md` against `GUIDE_T1.md` and `GUIDE_T2.md` shows what a guideline gains in one round: a definitions
table becomes a table plus 70 to 90 lines of ordered tests (roof against paving, road against other paved ground, earth
in built-up land, tree against grass by crown size and shadow, water against shadow), the tests naming things
visible in the picture, most rules closing with a tie-break for when the picture cannot settle it.

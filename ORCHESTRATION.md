# Running the labelling with Claude Code subagents

This is the procedure that was used and tested: a coordinating Claude Code session (or a person at the keyboard of one)
starts one subagent per batch of tiles, each subagent reads its task sheet and writes label files, and the scripts in
`pipeline/` do everything else. No script in this repository calls a model. An API runner (a script that sends tiles
to the Messages API and writes label files) was not built or tested, so none is shipped. The task sheets and file
formats would carry over to one, but its accuracy and cost would have to be measured again.

## Roles

| Role | Who | Reads | Writes |
|---|---|---|---|
| Coordinator | the main Claude Code session, or a person | batch files, validator output, agreement tables, scores | prompts; decides when to stop |
| Labeller | one subagent per batch file | its task sheet, the guideline, its tiles' `<tile>.json` and three pictures | `<tile>_labels_<S>.json`, and in development rounds a notes file |
| Editor | one subagent per revision | its task sheet, the old guideline, the evidence named in its prompt, up to 12 tile pictures | the new guideline |

The coordinator never pastes tile content, labels or reference labels into a prompt. Prompts name files only (forms in
`prompts/PROMPTS.md`).

## Folder layout

```
work/<set>/tiles/        what labellers may open: <tile>.json, _rgb.png, _patches.png, _context.png, batches/, notes/,
                         and the label files and agreement tables as they are written
work/<set>/reference/    reference crops and key.csv (tile -> source image). Never named in any prompt.
work/<set>/scores/       scores against the reference. Never named in any prompt.
guides/                  GUIDE_v0.md, GUIDE_D1.md, ... one file per version, never edited in place
```

Use one config per set (development and held-out), as in `examples/openearthmap/`.

## Step by step

### 0. Build the tiles

```
python -m pipeline tiles   -c config_dev.yaml
python -m pipeline patches -c config_dev.yaml      # SAM 2.1 on a GPU; see README for the stand-in segmenters
python -m pipeline render  -c config_dev.yaml
python -m pipeline batches -c config_dev.yaml      # about 450 patches a batch
```

Then the same for the held-out set. Pick development tiles (20-60; the public test used 47) and held-out tiles (the
public test used 48) from different source images: in the public test 10 of the 48 held-out tiles shared an image with
a development tile, and on the 38 that did not, the gains from revision were smaller (see the write-up).

Look at a few `_patches.png` before any labelling. Patch quality limits label quality more than the guideline does: a
patch that holds two classes is wrong whatever code it gets. If patches mix classes, change the patch settings first.

### 1. Write the first guideline

Start from the dataset's published class definitions and nothing else (`prompts/openearthmap/guidelines/GUIDE_v0.md`
is an example; `prompts/GUIDELINE_TEMPLATE.md` gives the structure). Describe each hint honestly, including where it is
wrong, and say that the picture wins when a hint and the picture disagree.

### 2. Round 0: two blind labellers on the development tiles

Start one subagent per batch file for pass `r0a` and again for pass `r0b`, all with the same guideline and
`prompts/LABELLER_TASK.md` (or `LABELLER_TASK_NOFEEDBACK.md` if the editor will see the agreement table only). Give each
subagent its own scratch subfolder name in the prompt: Sonnet labellers that shared one scratch folder overwrote each
other's helper scripts.

Batch size: about 450 patches (3-4 tiles) in the public test, 13-14 subagents per pass; about 380
patches (about 6 tiles, with some patches pre-labelled) in the private production run. Batches are independent, so the
subagents of a pass, and of both passes, can run at the same time as far as your plan's rate limits allow.

Blindness is kept by instruction and by layout, not by file permissions: each pass has its own suffix, the sheet
forbids opening other `_labels_` files, csv files and anything outside the tiles folder, and reference crops live in a
folder no prompt names. If you need it enforced, give each pass its own copy of the tiles folder.

What a labeller is shown: the guideline, the tile's plain picture, its outlined and numbered picture, a wider context
picture, and per patch its centre, size and hints. What it is not shown: the reference, other labellers' codes, scores,
agreement tables, and (in blind and measurement passes) any model prediction. A labeller who sees a model's class agrees
with it more often (private case study: the largest gap was tree against low vegetation, 2.5% of area), so measure
with the prior hidden (`LABELLER_TASK_BLIND.md`) and produce with it shown (`LABELLER_TASK_PRODUCTION.md`).

### 3. Check files as they arrive

When a subagent replies, validate its batch at once:

```
python -m pipeline validate -c config_dev.yaml r0a --batch batches/B3.txt
```

- Valid JSON, own tile name, every patch exactly once, legal codes. Faults seen: three of 47 files in one Haiku pass had
  a stray bracket after the notes (`--fix` removes it and keeps the original in `malformed_<S>/`; labels untouched).
- Missing patches or illegal codes: start a fresh subagent on that batch with the same prompt. Do not edit codes by hand.
- Faults the validator cannot see: one Sonnet batch defaulted patches it had not listed to `TREE`, and many Haiku
  labellers reported coding small patches (under about 100-150 pixels) from the surrounding surface without looking at
  each one. Open one or two
  `_patches.png` per batch next to the label file, and compare the class shares of the two passes per batch.
- Check that the notes file of each batch exists (development rounds with notes only).

### 4. The disagreement table

```
python -m pipeline agree -c config_dev.yaml r0a r0b
```

`agree_r0a_r0b.csv` gives agreement per code and the most confused code pairs. On the public test, accuracy was
0.725-0.743 on patches where two Opus labellers agreed and 0.33-0.39 where they differed, so this table points at the
guideline's gaps. Codes below about 0.8 agreement are candidates for merging into a neighbour (when the class list is
yours to change) or for a new rule (when it is fixed, as in OpenEarthMap).

### 5. Revise the guideline

Start one editor subagent with `prompts/EDITOR_TASK.md` and the arm D prompt (both labellers' notes and the table) or
the arm T prompt (the table only). Use the strongest model available as the editor even when a cheaper one labels: with
Haiku labellers, an Opus edit raised held-out accuracy by 5 points and a Haiku edit by none. An edit costs well under a
dollar at list prices; labelling is nearly all of the cost.

Do not give the editor a single labeller's notes without the table (arm S): it was the weakest arm for both Opus and
Sonnet. If some reference labels exist, a random gold set of about 8 tiles (`python -m pipeline gold ... --mode random`,
`prompts/EDITOR_TASK_GOLD.md`) added about 1 point for Sonnet; choosing the gold tiles by the labellers' mistakes did
not do better.

### 6. Decide whether to revise again

Label the held-out tiles once with the new guideline (`LABELLER_TASK_NOFEEDBACK.md`, one pass) and, if a reference
exists, score both versions:

```
python -m pipeline score -c config_heldout.yaml bv0 bD1
```

Stop when the held-out score stops moving. In the public test one revision gave the whole gain and a second changed
nothing measurable (and in arm S undid a fix). Agreement between labellers is not a stopping rule on its own: it rose
from 0.856 to 0.898 by patch for Sonnet arm S while accuracy rose 1 point. Without any reference, run the new guideline's
blind pair on fresh tiles, stop when per-code agreement stops changing, and stop rewriting a code pair once revisions
start swapping one mistake for its opposite.

### 7. Production

One labeller per batch (`LABELLER_TASK_PRODUCTION.md` if there are hints and auto pre-labels, else
`LABELLER_TASK_NOFEEDBACK.md`). Double blind labelling cost three times the tokens and did not raise accuracy in the case
study; its value is the agreement figure and the list of disputed patches, so run a second blind pass on a sample
(the private run compared production with two blind passes on 48 of its 448 tiles). Then:

```
python -m pipeline validate   -c config.yaml P
python -m pipeline finalize   -c config.yaml P --guideline v4.2
python -m pipeline regularise -c config.yaml
python -m pipeline rasters    -c config.yaml --tag "guideline v4.2, Opus labellers, SAM 2.1 patches"
python -m pipeline cost       -c config.yaml --transcripts <session folder>/subagents
```

### 8. Re-qualify on every new site, sensor or resolution

Moved to drone imagery of another coast, the same guideline and agents agreed with hand labels on 66% of pixels in the
case study; a two-page local supplement written from one comparison raised that to 73%, and 77% on a second area it was
not tuned on. Run step 2 to 6 again before producing at scale; `prompts/EDITOR_TASK_NEW_SITE.md` is the editor sheet
used for that kind of revision.

## Which model for which role

| Role | Recommendation | Evidence (public test, held-out tiles, pixel accuracy) |
|---|---|---|
| Editor | Opus, shown a few gold examples when the first round was labelled by a weak model | Haiku labellers: 0.694 with an Opus editor and gold examples, 0.676 with a Haiku editor and gold examples, 0.628 with no editing. Without gold examples, five Opus edits of the same evidence gave 0.618-0.686 |
| Labeller, best accuracy | Opus with its own revised guideline | 0.743 (arm T, one revision), about $0.25 a tile |
| Labeller, half the price | Sonnet with an Opus-written guideline, or Sonnet with a gold set | 0.738 and 0.729, about $0.12 a tile |
| Labeller, lowest price | Haiku with an Opus-written guideline | 0.684-0.693 (Opus first draft: 0.709), about $0.03 a tile; check its files closely |

Opus and Sonnet are single runs. Two Haiku passes with one guideline differed by 0.2 to 1.7 points, so differences of about 1
point are within noise.

## Costs to plan for

Tokens per labelling pass over 47-48 tiles of 135-149 patches on average: 8.3-10.6 M for Opus, 8.0-10.0 M for Sonnet and 10.7-16.1 M
for Haiku, about 80% of them cache reads. At the list prices of 2026-12-24 a pass cost $10.47-12.91 with Opus, $5.03-6.35 with
Sonnet and $1.17-1.62 with Haiku; an edit $0.33-0.58 with Opus. About 60% of the cost is cache writes (loading the tile
pictures). `python -m pipeline cost` reads the subagent transcripts that Claude Code stores and prices them; set the
prices in the config from the current price list.

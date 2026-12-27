# Patch labelling by language-model agents with a guideline revised from blind disagreement

Gage Wrye, December 2026. Work directed by the author and carried out with Claude agents (Claude Code).

## Abstract

We describe and test a labelling process for semantic segmentation of aerial imagery in which language-model agents
assign class codes to pre-computed image patches and never draw boundaries. A segmentation model (SAM 2.1, with colour
superpixels and SAM 3 object masks) cuts each 512 px tile into numbered patches. Claude subagents label each patch from
a written guideline while looking at the plain tile, the outlined tile and a wider view. Two labellers work blind to
each other, and a table of where they disagree is given to an editor agent that rewrites the guideline as ordered
decision tests. On 48 held-out OpenEarthMap tiles, scored against the dataset's labels only after all labelling, one
revision raised Opus labellers' pixel accuracy from 0.709 to 0.730-0.743 and mean IoU from 0.543 to 0.590-0.617,
depending on the evidence the editor saw. A second revision changed nothing measurable. Sonnet labellers rose from 0.707
to 0.712-0.721 and Haiku labellers from 0.628 to 0.633-0.642, gains not clear of zero. The best score the patches allow is 0.831.

Most of the gain came from settling one convention that the class definitions leave open: bare ground between buildings
counts as developed space, not bare land. With those two classes scored as one, the gains of Opus and Sonnet fall to 0.4
points or less. Every edit made from Opus labellers' disagreements settled it without reference labels. Edits made
from Haiku labellers' disagreements mostly did not, and there it helped to show the editor eight tiles with reference
labels: Haiku reached 0.676 with a Haiku editor and 0.694 with an Opus editor. Once a guideline held the convention, showing
the same tiles to the labellers added nothing.

Accuracy was about halved on patches where two blind labellers disagreed. At API list prices a labelling pass cost about
$0.25 a tile with Opus, $0.12 with Sonnet and $0.03 with Haiku. Most cells of the experiment are single runs; repeated
Haiku passes with one guideline differed by about 1 point (section 4.9). Ten of the 48 held-out tiles share a source image
with a development tile (section 4.7). In a private case study on 0.3 m coastal aerial mosaics, the same process labelled 448
tiles. Two blind agents agreed on the parent class of 94.9-97.8% of the area in four tests, and a model trained with the
agent labels scored mean IoU 0.661 against 0.612 without them.

## 1. Background

Dense labels for aerial imagery are slow to draw by hand, and the people who draw them disagree. The OpenEarthMap
benchmark (Xia, Yokoya, Adriano and Broni-Bediako, WACV 2023) measured this for its own labels. "The accuracy of human
annotations is evaluated by having two different people labeling 200 images twice", and "the percentage of pixels that
were labeled as the same class in the two different annotations by different people is 78%". That figure is
agreement between two people, not accuracy, so scores here are not compared with it. It was measured on the authors' 200
images, not on the tiles of this test.

The process separates two jobs that hand labelling combines: drawing a boundary and naming what is inside it.
Class-agnostic segmentation models such as SAM 2.1 and SAM 3 (Meta) draw boundaries well but name nothing. Multimodal
language models can name what they see when given a closed list of codes and a written rule set, but they cannot place
pixels. Here the segmentation tools propose units and the agents name them. The agents' quality then rests on the
guideline, which a data-labelling company would revise between rounds from its labellers' feedback. The test asks
whether agents can do that revision themselves, and what evidence the editor needs.

No literature review was carried out for this write-up. The only external results it relies on are the OpenEarthMap
figures above and the tools named in the method.

## 2. Method

### 2.1 Patches

Each tile is 512 x 512 px. SAM 2.1 (large) automatic masks are computed on the tile enlarged 2x and taken back to tile
size. The masks are laid down largest first, dropping masks under 60 px or over 90% of the tile. Areas no mask covers,
and masks over 15% of the tile, are cut into colour superpixels: SLIC with 110 segments and compactness 12, joined by a
region-adjacency cut at 4.5 in Lab colour. Any joined region over 10% of the tile is cut again by a coarse SLIC (36
segments). Connected components become separate patches. Slivers no wider than 3 px join a neighbour. The smallest
patches are then merged until at most 120 remain. SAM 3 text-prompted masks for buildings and vehicles are laid on top as
their own patches, and SAM 3's water mask becomes a per-patch hint. In the public test this gave 53-245 patches a tile,
148.5 on average on the development tiles and 135.4 on the held-out tiles. The code is `pipeline/patches.py`.

Because a patch gets one code, a tile can score at best the share of its pixels that belong to the majority class of
their patch. This *patch ceiling* is 0.804 pixel accuracy (mean IoU 0.680) on the development tiles and 0.831 (0.725)
on the held-out tiles.

### 2.2 What a labeller sees

For each tile the labeller sees three pictures and a tile file (`pipeline/render.py`):
- the tile enlarged 3x;
- the same picture with patch outlines and white patch numbers;
- a context picture: the whole source image at 768 px with the tile boxed;
- a JSON file with each patch's number, centre, pixel count and hints.

Patches that a rule has already labelled are listed separately and drawn with cyan numbers. The public test used no
such rules. The labeller writes one JSON file per tile, `{"tile", "labels": {patch: code}, "notes"}`, and in
development rounds a notes file of at most four bullets on cases the guideline did not settle (`prompts/`).

### 2.3 Agents

Agents are Claude Code subagents started by a coordinating session (`ORCHESTRATION.md`). Each gets a one-paragraph
prompt that names a task sheet, a batch file, a guideline and an output suffix. Each labelling pass split the tiles
into 14 batches on the development set and 13 on the held-out set, of about 450 patches each (3-4 tiles). Labellers in
the same pass and in parallel passes did not see each other's files. Every label file was checked by a script: valid
JSON, the tile's own name, every patch exactly once, codes from the list (`pipeline/validate.py`).

### 2.4 Guideline revision

The first guideline (`GUIDE_v0.md`) holds the dataset's eight published class definitions and an `UNSURE` code, and
nothing else. Two labellers label the development tiles with it. `pipeline/agree.py` then writes the disagreement
table: agreement per code by patch and by area, and the most frequent disagreeing code pairs. An editor subagent
(`EDITOR_TASK.md`) reads the old guideline and the evidence its prompt names, and may look at up to 12 tile pictures.
It writes a complete new guideline. The new guideline keeps the codes and definitions and adds a section of ordered
tests ("take them in order, stop at the first that applies") on things visible in the picture. Editors never saw
reference labels, except in the gold-set arms.

## 3. Experiments

### 3.1 Data and split

Tiles come from the OpenEarthMap validation split, with eight classes: bare land, rangeland, developed space, road,
tree, water, agriculture and building. `examples/openearthmap/select_tiles.py` takes one random 512 px crop of one
random image per region. Seed 0 gave 47 development tiles (one region's image was smaller than 512 px and was skipped)
and seed 1 gave 48 held-out tiles. Development tiles were used for every labelling round and every revision. Held-out
tiles were labelled once per final guideline by labellers who wrote no notes (`TASK_NOFEEDBACK.md`). All scoring
against the reference labels was done after all labelling. Scores are pixel accuracy and mean IoU over the eight
classes. Pixels the reference leaves unlabelled are excluded, and the labeller's `UNSURE` counts as wrong
(`pipeline/score.py`).

### 3.2 Arms

All arms start from the same first-draft guideline.

| Arm | Labellers each round | Evidence the editor reads |
|---|---|---|
| D | two blind labellers, with notes | both labellers' notes and the disagreement table |
| S (control) | one labeller with notes, plus a second whose output only measures consistency | one labeller's notes |
| T | two blind labellers, no notes | the disagreement table only |

- **Opus** labelled and edited all three arms for two revision rounds. Held-out tiles were labelled with the first
  draft and with D2, S2 and T2.
- **Sonnet** labelled and edited all three arms for one round. It also labelled the held-out tiles with the Opus T2
  guideline.
- **Gold set (Sonnet).** The arm D editor also saw eight development tiles with their reference labels: the tile beside
  its reference, the code each patch should have, and both labellers' confusion tables (`EDITOR_TASK_GOLD.md`,
  `pipeline/gold.py`). There were two versions:
  - "random": a seeded draw;
  - "mistake-driven": the tiles holding the most area where both draft labellers gave the same wrong code. This set
    holds 35% of that area, against 14% for the random set, and choosing it needs reference labels for all 47 tiles.

  Each gold-set guideline was used for two held-out passes.
- **Haiku.** Arm D only. Two Haiku labellers used the first draft, and one revision was written twice from their notes
  and table: once by a Haiku editor and once by an Opus editor. Haiku also labelled the held-out tiles with the Opus T2
  guideline.

### 3.3 Cost

`pipeline/cost.py` reads the subagent transcripts that Claude Code stores and sums tokens per pass and per edit:
fresh input, cache writes, cache reads and output. It prices them at API list prices recorded on 2026-12-24
(`examples/openearthmap/config_dev.yaml`). The runs themselves were made on a subscription. Haiku replies whose
prompts exceed 100,000 tokens are priced at the long-prompt rate.

## 4. Results

### 4.1 Held-out accuracy

Pixel accuracy / mean IoU on the 48 held-out tiles. Values separated by commas are separate labelling passes with the same
guideline. Opus and Sonnet are from the rerun of 2026-12-27. Haiku combines that rerun with the original test's pass where
there was one (`setB_gt_scores_fill_in.csv`, `setB_gt_scores_haiku*.csv` and `setB_gt_scores_repeat_edits_fewshot.csv` in
`results/public_test/scores/`). The editor is the labelling model unless Opus is named, and guidelines were revised once
unless the row says twice. Gold examples are the eight tiles of the random gold set, shown with their reference labels:

| Guideline | Opus | Sonnet | Haiku |
|---|---|---|---|
| No editing: published class definitions | 0.709 / 0.543 | 0.707 / 0.541 | 0.632, 0.633, 0.623 / 0.473, 0.476, 0.463 |
| Arm S: one labeller's notes | 0.730 / 0.592 | 0.712 / 0.543 | 0.634, 0.632 / 0.471, 0.470 |
| Arm T: disagreement table only | 0.743 / 0.590 | 0.721 / 0.557 | 0.646, 0.639 / 0.481, 0.467 |
| Arm D: both labellers' notes + table | 0.740 / 0.617 | 0.721 / 0.564 | 0.636, 0.647 / 0.472, 0.475 |
| Opus's arm T guideline, revised twice | 0.746 / 0.600 | 0.738 / 0.594 | 0.693, 0.684 / 0.530, 0.532 |
| Gold examples: editor only | 0.745 / 0.627 | 0.729 / 0.570 | 0.670, 0.681 / 0.502, 0.511 |
| Gold examples: editor only (editor is Opus) | 0.745 / 0.627 | 0.728 / 0.588 | 0.696, 0.693 / 0.541, 0.539 |
| Gold examples: labellers only with no editing | 0.736 / 0.584 | 0.721 / 0.557 | 0.646, 0.660 / 0.485, 0.491 |
| Gold examples: editor and labellers (editor is Opus) | 0.737 / 0.609 | 0.727 / 0.586 | 0.684, 0.696 / 0.534, 0.536 |
| Patch ceiling | 0.831 / 0.725 | | |

![Held-out pixel accuracy and mean IoU per guideline and labeller](figures/heldout_scores.png)

One revision without gold examples raised Opus by 2.1 to 3.4 points and Sonnet by 0.5 to 1.5. Of these six gains, only that
of Opus arm T is clear of zero over tiles (+3.4, 95% interval 1.5 to 5.5). The three Haiku revisions gained 0.5 to 1.5
points, all within noise (section 4.9). Arm S was the weakest arm for all three labellers. Sonnet and Haiku did better with
Opus's twice-revised guideline than with any revision of their own that used no gold examples: +3.1 points over the first
draft for Sonnet (0.6 to 6.2) and +6.0 for Haiku (2.7 to 10.1).

Most of the Opus gain in mean IoU came from one class. Bare-land IoU went from 0.09 with the first draft to 0.41 with arm S,
0.31 with arm T and 0.52 with arm D. Developed space went from 0.33 to 0.44-0.46.

Gold examples helped Haiku most: +4.8 points when its own editor saw them (1.9 to 8.3) and +6.6 with an Opus editor (3.0 to
10.9). Once an Opus editor had seen them, showing them to the labellers too added nothing: -0.8 points for Opus (-2.8 to
0.5), -0.1 for Sonnet (-0.6 to 0.3) and -0.5 for Haiku (-1.7 to 0.7). Section 4.11 covers examples shown to the labellers
alone. Opus had the highest accuracy in every row. Intervals are from a paired bootstrap over tiles and do not cover
run-to-run spread; Opus and Sonnet have one pass per cell.

**Original test.** Sections 4.2 to 4.7 use the labelling runs of the original test. Its scores are below, one pass per cell
unless marked. The Opus guidelines had two rounds of revision here. The labellers were run in a different setup, so for
Opus and Sonnet these scores should not be compared with the table above:

| Guideline | Opus | Sonnet | Haiku |
|---|---|---|---|
| First draft | 0.698 / 0.528 | 0.682 / 0.522 | 0.632 / 0.473 |
| Arm D (Opus: round 2) | 0.714 / 0.578 | 0.708 / 0.543 | 0.636 / 0.472 (Haiku editor); 0.682 / 0.520 (Opus editor) |
| Arm S (Opus: round 2) | 0.712 / 0.542 | 0.692 / 0.524 | |
| Arm T (Opus: round 2) | 0.723 / 0.588 | 0.700 / 0.532 | |
| Opus arm T guideline | 0.723 / 0.588 | 0.706 / 0.547 | 0.693 / 0.530 |
| Arm D + random gold set (two passes) | | 0.717, 0.720 / 0.563, 0.566 | |
| Arm D + mistake-driven gold set (two passes) | | 0.712, 0.718 / 0.585, 0.556 | |
| Patch ceiling | 0.831 / 0.725 | | |

In these runs, every revised guideline scored above its first draft in accuracy. The Haiku-edited one was above by only 0.4 points,
with mean IoU unchanged. Almost all of the Opus gain came from
one class. Bare-land IoU went from 0.10 with the first draft to 0.46 with arm T and 0.44 with arm D2. Developed space
went from 0.32 to 0.46. Rangeland and agriculture fell slightly (0.45 to 0.41, 0.72 to 0.69).

![Opus, held-out tiles: IoU per class before and after revision](figures/class_iou_opus.png)

### 4.2 Development tiles: agreement, accuracy and drift

On the development tiles, the share of patches the two blind labellers coded the same
(`results/public_test/agreement_dev/`), with pixel accuracy of the two passes (`setA_gt_scores_*.csv`):

| Guideline | Opus: agree | Opus: accuracy | Sonnet: agree | Sonnet: accuracy | Haiku: agree | Haiku: accuracy |
|---|---|---|---|---|---|---|
| First draft | 0.901 | 0.700, 0.698 | 0.856 | 0.663, 0.664 | 0.830 | 0.616, 0.617 |
| Round 1, D | 0.920 | 0.720, 0.718 | 0.901 | 0.706, 0.703 | 0.820 (Haiku editor) | 0.630, 0.627 |
| Round 1, S | 0.915 | 0.721, 0.720 | 0.898 | 0.674, 0.675 | | |
| Round 1, T | 0.903 | 0.718, 0.722 | 0.906 | 0.700, 0.701 | | |
| Round 1, D, Opus editor | | | | | 0.848 | 0.675, 0.678 |
| Round 2, D | 0.917 | 0.716, 0.719 | | | | |
| Round 2, S | 0.909 | 0.709, 0.712 | | | | |
| Round 2, T | 0.911 | 0.723, 0.722 | | | | |

By area, two blind Opus labellers agreed on 0.930-0.950, two Sonnet labellers on 0.894-0.936 and two Haiku labellers on
0.868-0.899. When the same labeller slot was compared between the first draft and the final guideline, it kept its code
on 0.864-0.877 of patches for Opus, 0.841-0.868 for Sonnet and 0.792 for Haiku.

![Development tiles: agreement against accuracy per guideline](figures/dev_agreement_vs_accuracy.png)

Agreement and accuracy do not move together. Sonnet arm S raised agreement from 0.856 to 0.898 while accuracy rose by
about 1 point. Opus arm T kept agreement near the draft level (0.903) and gave the highest held-out accuracy.

### 4.3 Disagreement as an error flag

Pixel accuracy on the development tiles, split by whether the two blind labellers agreed on the patch:

| Labellers | Where they agree | Where they differ |
|---|---|---|
| Opus, all guidelines | 0.725-0.743 | 0.328-0.386 |
| Sonnet, all guidelines | 0.697-0.727 | 0.330-0.394 |
| Haiku, all guidelines | 0.656-0.713 | 0.324-0.339 |

![Accuracy where two blind labellers agree and where they differ](figures/agree_vs_differ.png)

### 4.4 What remains wrong

The share of labelled area in clear patches (at least 60% one reference class) that were given another code, for the
Sonnet held-out passes (`setB_residual_sonnet.csv`): 16.9% with the first draft, 14.5% with arm D, 13.6% with the random
gold set and 13.5% with the mistake-driven gold set.

![Sonnet, held-out tiles: area in clear patches given the wrong code](figures/residual_sonnet.png)

The largest groups changed from one guideline to the next. Developed space called bare land was the largest group with
the first draft (4.2%) and below 1% after arm D. Agriculture called rangeland grew from 1.15% to 2.9% with the random
gold set. With the mistake-driven set the largest group was the opposite error, rangeland called agriculture (2.9%).
Each gold-set editor wrote a convention from the reference: the random set's editor that small cultivated plots are
rangeland, the mistake-driven set's editor that field-like parcels are agriculture. One editor reported tree labelled as
rangeland on one gold tile and the reverse on three others. These observations are from the project log.

### 4.5 Who edits, who labels

This section reports the original test, with one edit per editor. Repeated edits did not reproduce the advantage of the
Opus editor (section 4.10).

With Haiku labelling, the two edits gave different results. The Haiku editor's revision left held-out accuracy where it was
(0.632 to 0.636) and lowered agreement between the two labellers from 0.830 to 0.820. The Opus editor, reading the same
notes and table, raised accuracy to 0.682 and agreement to 0.848. Held-out IoU for developed space went 0.19, 0.30,
0.37 (first draft, Haiku editor, Opus editor) and for bare land 0.05, 0.06, 0.18. A guideline also carried across
labellers: Sonnet with the Opus T2 guideline (0.706) matched Sonnet with its own best (0.708). Haiku with the Opus T2
guideline (0.693) came within 0.5 points of Opus with the first draft (0.698).

Under the same Opus T2 guideline, Opus was 1.7 points more accurate than Sonnet and 3.0 more than Haiku. Two Haiku
labellers agreed less often than two Sonnet or two Opus labellers under every guideline. Haiku also showed behaviour the
validator cannot catch. Many Haiku labellers reported coding small patches (under about 100-150 px) from the surrounding
surface without looking at each one, and several coded every vehicle patch as road before the guideline said how. Three
of 47 label files in one Haiku pass were not valid JSON because of a stray bracket. A script removed the bracket and left
the labels untouched (`pipeline/validate.py --fix` does the same).

### 4.6 Cost

List-price cost from `results/public_test/cost/cost_usd.csv`:

| | Opus | Sonnet | Haiku |
|---|---|---|---|
| Tokens per labelling pass (47-48 tiles) | 8.3-10.6 M | 8.0-10.0 M | 10.7-16.1 M |
| Cost per labelling pass | $10.47-12.91 | $5.03-6.35 | $1.17-1.62 |
| Cost per tile, labelling | about $0.25 | about $0.12 | about $0.03 |
| Cost per guideline edit | $0.33-0.51 (own labellers); $0.58 (Haiku evidence) | $0.12-0.16; $0.44-0.58 with a gold set | $0.02 |
| Whole test | $220.61 (18 passes, 6 edits) | $99.34 (17 passes, 5 edits) | $14.38 (10 passes, 2 edits, including the Opus edit; sum of the rounded rows, the source report gives $14.37) |

About 83% of tokens were cache reads. By cost, 58.5% was cache writes (mostly loading tile pictures), 28.1% output and
13.4% cache reads. Arm T passes were about 1 M tokens cheaper than D or S passes because labellers wrote no notes.

![Cost of one labelling pass](figures/cost_per_pass.png)

![Held-out accuracy against labelling cost per tile](figures/accuracy_vs_cost.png)

### 4.7 Sensitivity: held-out tiles that share a source image with a development tile

This check was made while preparing this repository and is not part of the original test. Tile selection drew images
per region with different seeds, but did not prevent both sets from drawing the same image. Ten of the 48 held-out tiles
were cut from an image that also gave a development tile, and overlap that tile by 13-87% of its area
(`examples/openearthmap/overlap.py`). On the 38 held-out tiles that share no image
(`results/public_test/scores/setB_scores_no_shared_image.csv`):

| Guideline | All 48 tiles | 38 tiles, no shared image |
|---|---|---|
| Opus, first draft / arm T | 0.698 / 0.723 | 0.705 / 0.724 |
| Sonnet, first draft / arm D | 0.682 / 0.708 | 0.699 / 0.705 |
| Sonnet, random gold set (two passes) | 0.717, 0.720 | 0.711, 0.716 |
| Sonnet, mistake-driven gold set (two passes) | 0.712, 0.718 | 0.714, 0.720 |
| Haiku, first draft / Opus editor / Opus T2 | 0.632 / 0.682 / 0.693 | 0.645 / 0.684 / 0.697 |
| Patch ceiling | 0.831 | 0.838 |

On the 38 tiles the first drafts score higher and the gains from revision are smaller: Opus arm T +1.9 points, Sonnet
arm D +0.6, Sonnet with a gold set +1.2 to +2.1, Haiku with the Opus editor +3.9. Opus with the T2 guideline stays the
most accurate labeller under each guideline. The guidelines were written from labelling rounds on development tiles that cover parts of the same images, which
is consistent with the larger gains on the shared tiles. The finding that one revision helps still holds for Opus and Haiku, but the Sonnet arm D gain on unseen
images is within the 0.35-0.58 point spread between repeated Sonnet passes.

### 4.8 One revision against two, on held-out tiles

In the original test the Opus round 1 guidelines were scored on development tiles only, so the comparison of one
revision with two had no held-out evidence. On 2026-12-27 the first draft and all six Opus guidelines (D1, S1, T1, D2,
S2, T2) were each used for one new pass over the 48 held-out tiles, with the Opus version current on that date
(`results/public_test/scores/setB_gt_scores_fill_in.csv`, `setB_fill_in_differences.csv`). Pixel accuracy / mean IoU;
the first draft scored 0.709 / 0.543:

| Arm | One revision | Two revisions | Accuracy change, points (95% interval) |
|---|---|---|---|
| D | 0.740 / 0.617 | 0.729 / 0.589 | -1.1 (-3.2 to 0.4) |
| S | 0.730 / 0.592 | 0.727 / 0.566 | -0.3 (-2.1 to 2.3) |
| T | 0.743 / 0.590 | 0.746 / 0.600 | +0.3 (-0.3 to 1.0) |

The first revision added 2.1 to 3.4 points. The second added nothing measurable in any arm. Most of the arm D drop comes
from one tile (T045); without it the change is -0.3 points. Intervals are from a paired bootstrap over tiles and do not
cover run-to-run spread, since each cell is one pass. These passes are compared with each other and not with the original
test, because the labellers were run in a different setup and the model version may differ.

This may depend on the dataset. OpenEarthMap has eight broad classes with short published definitions, and one round of
disagreement may be enough to settle most of what they leave open. A dataset with more or finer classes, or with a
more detailed first guideline, could need more rounds or fewer.

### 4.9 Run-to-run noise, Haiku labellers

On 2026-12-27 every guideline used by Haiku labellers on the held-out tiles was given two passes: the three revised
guidelines of the original test (one original pass and one new pass each), and the first draft and five further
guidelines (two new passes each). The five are arms S and T, each edited once by Haiku and once by Opus, and a Haiku edit
that also saw the random gold set. Second-pass labellers could not see the first pass. Pixel accuracy
(`results/public_test/scores/setB_haiku_noise_pairs.csv`); the gain is over the first draft, both averaged over two
passes (`setB_haiku_two_pass_gains.csv`):

| Guideline | Pass 1 | Pass 2 | Same code, by patch | Gain, points (95% interval) |
|---|---|---|---|---|
| First draft | 0.633 | 0.623 | 0.824 | |
| Arm D, Haiku editor (pass 1 original) | 0.636 | 0.647 | 0.826 | +1.3 (-1.5 to 4.5) |
| Arm D, Opus editor (pass 1 original) | 0.682 | 0.691 | 0.850 | +5.8 (2.1 to 10.0) |
| Arm S, Haiku editor | 0.634 | 0.632 | 0.841 | +0.5 (-1.8 to 3.7) |
| Arm S, Opus editor | 0.673 | 0.657 | 0.841 | +3.7 (0.3 to 7.7) |
| Arm T, Haiku editor | 0.646 | 0.639 | 0.822 | +1.5 (-2.2 to 5.5) |
| Arm T, Opus editor | 0.655 | 0.662 | 0.843 | +3.1 (0.3 to 6.4) |
| Random gold set, Haiku editor | 0.670 | 0.681 | 0.833 | +4.8 (1.9 to 8.3) |
| Opus T2 guideline (pass 1 original) | 0.693 | 0.684 | 0.849 | +6.0 (2.7 to 10.1) |

The two passes differed by 0.2 to 1.7 points. That gives a standard deviation of 0.70 points for one pass, and 1.0 for the
difference between two single passes, so a gap under about 2 points between single Haiku passes is within noise. The
intervals are from a paired bootstrap over tiles and do not include this noise.

Each of these guidelines written by Opus beat the first draft. Without a gold set, none written by Haiku clearly did. But
each row is one edit, and section 4.10 shows that the arm D result for the Opus editor does not repeat. With the gold
set, the Haiku editor came level with the original Opus edit of arm D (-1.0, -3.1 to 1.2).

This is the noise of Haiku labellers with the guideline held fixed. It was not measured for Opus, and Sonnet has only the
two gold-set pairs.

### 4.10 Repeated edits from the same evidence

The arm D edit for Haiku labellers was repeated four times with an Opus editor and four times with a Haiku editor. Each
editor had the same first draft, notes, table and task sheet as in the original test. Each new guideline was used for one
Haiku pass over the 48 held-out tiles (`results/public_test/scores/setB_gt_scores_repeat_edits_fewshot.csv`,
`setB_repeat_edits_fewshot_differences.csv`). "DEV as BARE" is the share of all scored area that the reference calls
developed space and the labels call bare land:

| Guideline | Held-out accuracy | Mean | DEV as BARE |
|---|---|---|---|
| First draft (two passes) | 0.633, 0.623 | 0.628 | 4.6% |
| Haiku editor, original edit (two passes) | 0.636, 0.647 | 0.641 | 3.4% |
| Haiku editor, four new edits | 0.657, 0.651, 0.620, 0.634 | 0.641 | 3.5% |
| Opus editor, original edit (two passes) | 0.682, 0.691 | 0.686 | 0.4% |
| Opus editor, four new edits | 0.640, 0.629, 0.629, 0.618 | 0.629 | 5.5% |
| Haiku editor with the gold set (two passes) | 0.670, 0.681 | 0.676 | 2.0% |
| Opus editor with the gold set (two passes) | 0.696, 0.693 | 0.694 | 0.1% |

![Haiku labelling: repeated edits and three uses of the gold set](figures/editor_repeats.png)

The new Opus edits did not beat the first draft (+0.1 points, 95% interval -2.3 to 2.8) or the new Haiku edits (-1.2, -2.7
to 0.4). The original Opus edit was 5.7 points above them (2.6 to 9.0). Most of that gap comes from one rule. The
reference counts bare, trodden earth inside a settlement as developed space. The original edit said so. All four new Opus
edits sent most of it to bare land, a fair reading of the published definitions but not the dataset's convention. If bare
land and developed space are scored as one class, the original edit leads the new ones by 0.6 points instead of 5.7.
The evidence shows that labellers disagree about such ground, but not which code the dataset uses.

The gold set shows it. With it, the Opus editor scored 6.5 points above its four new edits without it (3.3 to 10.1), and
the Haiku editor 3.5 above its own (2.1 to 5.1). With the gold set, the Opus editor was 1.9 points ahead of the Haiku
editor, which is not clear (-0.1 to 3.9). The Opus version may also differ between the original edit and the new ones, so
part of the change could be the model and not chance.

### 4.11 Gold tiles shown to the labellers

In every pass above, labellers saw only the guideline. Here the labellers themselves were shown the eight tiles of the
random gold set as worked examples, each with its reference picture, numbered patches and the true code of every patch
(`prompts/LABELLER_TASK_FEWSHOT.md`). The guideline was the first draft. Pixel accuracy on the 48 held-out tiles, all from
the rerun of 2026-12-27; Opus and Sonnet have one pass per cell, and Haiku is the mean of two:

| Labeller | First draft | First draft + examples | Gain, points (95% interval) | Own editor, arm D | Own editor + gold set |
|---|---|---|---|---|---|
| Opus | 0.709 | 0.736 | +2.7 (0.7 to 5.2) | 0.740 | 0.745 |
| Sonnet | 0.707 | 0.721 | +1.5 (-0.1 to 3.4) | 0.721 | 0.729 |
| Haiku | 0.628 | 0.653 | +2.5 (0.6 to 4.8) | 0.641 | 0.676 |

The Haiku arm D cell is the original edit; its four repeats have the same mean.

Examples helped Opus and Haiku, and the gain for Sonnet is not clear. For Opus and Sonnet the result is about that of one
ordinary revision. For no labeller did examples beat giving the same tiles to the editor: the difference was -0.9 points
for Opus and -0.8 for Sonnet, both within noise, and -2.3 for Haiku (-4.5 to -0.4). Added to the original Opus edit of
arm D, examples changed nothing for Haiku (0.686 with and without). An editor reads the gold set once, while labellers
read it again in every batch. Some Haiku labellers reported that they had not opened every example file.

### 4.12 One convention explains most of the gain

The dataset counts bare ground between buildings (yards, courtyards, empty lots) as developed space. Its published
definitions do not settle this: they list "compacted soil" under developed space and "earthen materials" under bare land.
With the first draft, labellers called developed space bare land on 3.2% of the area (Opus), 2.0% (Sonnet) and 4.6%
(Haiku). The opposite error was at most 0.13% in any pass. Scoring the two classes as one removes the question
(`scripts/convention_check.py`, `results/public_test/scores/setB_dev_bare_merged_gains.csv`). Gain over the first draft, in
points of pixel accuracy:

| Setup | 8 classes (95% interval) | Developed and bare merged (95% interval) |
|---|---|---|
| Opus, own editor, arm D | +3.1 (-0.5 to 6.8) | -0.1 (-2.9 to 2.6) |
| Opus, own editor + gold examples | +3.6 (-0.1 to 7.2) | +0.4 (-2.4 to 3.1) |
| Opus, examples to labellers | +2.7 (0.7 to 5.2) | -0.1 (-0.5 to 0.3) |
| Sonnet, own editor, arm D | +1.5 (-0.1 to 3.4) | -0.1 (-0.8 to 0.6) |
| Sonnet, own editor + gold examples | +2.3 (-0.1 to 5.1) | +0.3 (-0.8 to 1.5) |
| Sonnet, examples to labellers | +1.5 (-0.1 to 3.4) | +0.4 (-0.4 to 1.1) |
| Haiku, own editor + gold examples | +4.8 (1.9 to 8.3) | +2.2 (0.1 to 5.4) |
| Haiku, Opus editor + gold examples | +6.6 (3.0 to 10.9) | +2.2 (0.2 to 5.3) |
| Haiku, examples to labellers | +2.5 (0.6 to 4.8) | +1.1 (-0.3 to 2.9) |

For Opus and Sonnet almost nothing else changed. For Haiku about 2 points remain with gold examples, not traced further.

Whether an editor settled the convention without reference labels depended on whose disagreements it read. Share of the
area where developed space was called bare land, for edits without gold examples (`setB_dev_bare_error.csv`; two passes of
one guideline are averaged):

| Editor | Opus labellers' evidence | Sonnet labellers' evidence | Haiku labellers' evidence |
|---|---|---|---|
| None (first draft) | 3.2% | 2.0% | 4.6% |
| Opus | 0.0% (D), 0.2% (S), 0.5% (T) | 0.1% (D) | 0.4% (D), 5.2-6.1% (D, four repeats), 1.3% (S), 3.1% (T) |
| Sonnet | | 0.5% (D), 1.3% (S), 0.3% (T) | |
| Haiku | 0.2% (D) | | 3.4% (D), 2.0-5.3% (D, four repeats), 4.9% (S), 2.6% (T) |

All four edits of Opus evidence settled it, the Haiku editor's included. The labellers' notes suggest why. An Opus
labeller wrote "used DEV (compacted soil) in town cores, BARE for open plots at the settlement edge", while a Haiku labeller
wrote "Called BARE for sandy/earth yards". The notes were not analysed systematically, and arm T worked for Opus and Sonnet
without any. With gold examples, an Opus editor brought the error to about 0.1% or less for every labeller; the Haiku editor only to 2.0%.

Most of these are single edits, and only arm D from Haiku evidence was repeated. The original Opus edits may come from an
older Opus version than the later ones. The definitions held a hint of the answer here; a convention with no hint in them could
not be inferred this way.

## 5. Case study: private 0.3 m coastal aerial mosaics

The same process, at an earlier stage of development, produced training labels for a private partner dataset of 0.3 m
coastal aerial mosaics. Imagery, labels and site details are not public. Only aggregates appear here
(`results/case_study/`, and the project log where marked). Differences from the public test:
- the guideline had 12 fine codes under 8 parent classes;
- the hints included a segmentation model's class and confidence, canopy height, water history and building footprints;
- patches where the model was at least 0.9 confident and a second signal agreed were pre-labelled without an agent;
- tiles were drawn per class from where the model was least confident;
- all labellers and editors were Opus.

**Reproducibility.** Two blind Opus labellers given the same tiles and guideline (`blind_agreement_by_guideline.csv`):

| Guideline | Tiles | Same code, by patch / by area | Same parent, by patch / by area |
|---|---|---|---|
| 4.0 (reproducibility test) | 24 | 0.902 / 0.952 | 0.913 / 0.956 |
| 4.1 (reproducibility test) | 24 | 0.919 / 0.974 | 0.927 / 0.978 |
| 4.1 (calibration round) | 32 | 0.904 / 0.944 | 0.924 / 0.965 |
| 4.2 (validation, tiles not used before) | 24 | 0.910 / 0.945 | 0.916 / 0.949 |

The by-area measure differs between the reproducibility tests and the later rounds. Each row's file entry names its
measure. On guideline 4.2, the codes for things that differ in kind repeated at 0.91-1.00. These are tree, building,
water, car, floating structures, ponds, marsh and paved road. The codes that differ in degree repeated less often:
grass 0.86, unpaved track 0.84, bare 0.76 and other paved ground 0.64 (`code_agreement_v42.csv`). Grass against tree was
the largest confusion, on 2.8% of the area. In earlier versions the weakest fine codes (shrub 0.55, savanna 0.48, yard
0.56, mud 0.35) were merged into neighbours, and agreement rose from 0.886 / 0.957 (version 3.3) to 0.919 / 0.974
(version 4.1) on the same tiles (project log and `blind_agreement_by_guideline.csv`).

![Case study: per-code agreement of two blind labellers, guideline 4.2](figures/case_study_code_agreement.png)

**Production.** Guideline 4.2 labelled 448 tiles from 4 sites (`production_v42.csv`):
- 39,727 patches in all; 5,881 were pre-labelled automatically, and labellers overrode 29 of those;
- 33,846 patches were labelled by agents; 3 were left unlabelled and 21 were left as mixed or unsure;
- 10.53 km² was labelled.

The production labeller saw the model's class and the pre-labels. On the 48 tiles shared with two blind labellers it
matched each of them on 0.900 and 0.908 of the area by code, and on 0.941 and 0.947 by parent. The two blind labellers
matched each other on 0.941 and 0.955 (`production_vs_blind.csv`). Against an earlier production run with guideline 3.3
on the same patches, 91.4% of the 10.5 km² kept its class (`v42_vs_v33.csv`).

**Downstream effect (project log).** A segmentation model trained with the agent-labelled tiles scored mean IoU 0.661
on a consensus test set, against 0.612 without them (3 seeds). Mangrove IoU was 0.912 against 0.877. In a blind
relabel, agents confirmed 519 of 527 automatic pre-labels, and in a spot-check 252 of 256. The dataset's owner judged
the agent labels better than a 40-hour hand relabel of the same area. That is one person's judgement, not a measurement.

**Transfer to other imagery (project log).** The same guideline and agents were moved to private 0.1 m drone
orthomosaics of another coast, without a local revision. They agreed with hand labels on 66% of pixels (74% with the
tree classes merged; the segmentation model alone, 46%). The causes were conventions rather than perception. The
guideline counted bushes as tree where the hand labeller called them low vegetation, and there were no rules for sea bed
seen through water, tidal mud or leafless dry-season trees. A two-page local supplement written from that comparison
raised agreement to 73% on the same tiles. A further rule change gave 71% and was dropped. On a second area the
supplement was not tuned on, agreement was 77% (model alone, 64%). Two agent runs on the first area gave the same code
on 77% of patches, about the same as their agreement with the person.

## 6. Discussion

**Revision works once.** One revision from blind disagreement closed the gaps that the published definitions leave open
and that two labellers resolve differently. In this test those were bare earth inside built-up land, paved ground off
the carriageway, and water against shadow. A second Opus revision changed nothing measurable. In arm S it lost the
bare-land gain again: held-out bare-land IoU was 0.11 with S2. The gain is about 2 points of accuracy on all held-out
tiles and smaller on images the editors had not seen (section 4.7). A later rerun that scored both rounds on the held-out
tiles agrees: the second revision changed accuracy by -1.1 to +0.3 points, within noise in every arm (section 4.8). This
is one dataset, and the number of useful rounds may differ on others.

**The table carries most of the signal.** For both Opus and Sonnet, the editor reading one labeller's notes (arm S) did
worst. For Opus, the table alone (arm T) matched the table with notes (arm D). For Sonnet, arm D was ahead. These gaps
are about 1 point in single runs and do not rank D against T. The cheaper arm writes no notes and was about 1 M tokens a
pass cheaper.

**The guideline does the work, and mostly through one rule.** What revision added for Opus and Sonnet was the rule that bare
ground between buildings is developed space (section 4.12). Gold examples and disagreement are two ways for the editor to
find such a rule. Strong labellers' disagreements were enough. Haiku labellers' were not: five Opus edits of the same
evidence scored from 0.618 to 0.686, and only one found the rule. Eight tiles with reference labels made an Opus edit reach
0.694. Once the rule was written down, showing the examples to the labellers as well added nothing (section 4.1).

This suggests two routes to a cheap labeller. Either show the editor a few gold examples, or let a strong model label the first
round and hand its guideline down. Haiku scored 0.693-0.696 the first way with an Opus editor and 0.684-0.693 the second. The
size of these gains belongs to this dataset. Another would gain about as much as its own definitions leave open. The guideline
does not replace the labeller: with gold-informed Opus edits, Haiku reached 0.694, Sonnet 0.728 and Opus 0.745.

**Rules move boundaries.** After the first revision, the remaining error sat on boundaries between classes that look
alike at this resolution: agriculture and rangeland, developed space and road, rangeland and tree. Each new rule fixed
the cases it was written from and broke their mirror images. Area in clearly mislabelled patches stayed between 13.5%
and 14.5% across three revised guidelines. Part of this may be the reference itself. The editors who saw reference
labels found the same look-alike pair labelled both ways on different tiles, and the dataset's own two-annotator figure
is 78%. This was not tested.

**Agreement is the figure that is always available.** Accuracy roughly halves where two blind labellers differ, so
the disagreement table points at the guideline's weak spots and the disputed patches. Agreement can rise while accuracy
stays flat, as it did for Sonnet arm S, so it is not a stopping rule on its own. Two agent passes agree with each other
more often than the two human annotators did. The measures are not like for like, because agents share patches and a
guideline.

**Against the ceiling.** The best held-out accuracy (0.746, Opus with its twice-revised arm T guideline) is about 8 points below the
best score the patches allow, at about $0.03-0.25 a tile depending on the labeller and a few minutes a batch.

## 7. Limitations

- **Mostly single runs.** Most held-out cells are one labelling pass, and most guidelines are one editor run. With the
  guideline held fixed, two passes differed by 0.2 to 1.7 points for Haiku (section 4.9) and by 0.35 and 0.58 points for
  Sonnet (two guidelines). This was not measured for Opus labellers on the held-out tiles. Edits were repeated only for
  arm D with Haiku labellers, where the original Opus edit was far from its repeats (section 4.10). The other guidelines,
  including Opus T2 and both gold-set edits for Haiku, are single edits and could be as unrepresentative. Differences of
  about 1 point are not rankings.
- **Shared source images.** Ten held-out tiles overlap development tiles from the same image (section 4.7). On the
  other 38 the revision gains are smaller.
- **Small samples.** 47 development and 48 held-out tiles, one crop per region, from one dataset of 0.25-0.5 m imagery.
- **Patch ceiling.** The patches were fixed for the whole test. Better patches would raise the ceiling, but this was not
  tested here. In the case study at 0.1 m, a cap of 120 patches per tile mixed bushes and soil in one patch and cost
  about 6% of pixels (project log).
- **Reference quality.** One annotation per tile. The authors' per-class disagreement was not checked.
- **Model versions.** In the original test the labellers and editors were Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5. The
  rerun of 2026-12-27 (sections 4.1 and 4.8 to 4.12) used the versions current on that date in a different setup, and its exact
  versions, token counts and costs were not logged. Opus and Sonnet scored 1.1 and 2.5 points higher there with the same
  first draft, so scores of the two runs should not be compared for those models.
- **Not all combinations were run.** Sonnet and Haiku labellers ran one revision round. In the original test Haiku ran
  only arm D, and the Haiku and Sonnet editors did not look at tile pictures, except the Sonnet gold-set editors.
- **Prices.** Costs are token counts priced at list prices recorded on one date. The runs were made on a subscription.
- **Execution path.** Only labelling through Claude Code subagents was tested. No API runner was built.
- **Case study.** Its figures cannot be checked by readers. The downstream model result and the transfer results are
  from the project log, and the owner's preference over hand labels is one judgement.

## 8. Reproducibility

- **Tile selection.** `select_tiles.py` with seeds 0 and 1 reproduces both tile sets exactly.
- **Pipeline steps.** From the test's own label files, the commands below reproduce the published tables byte for byte:
  - `python -m pipeline agree` and `score` give all 29 agreement tables and all 8 score tables;
  - `residual` gives the residual table;
  - `gold` gives both gold-set tile draws;
  - `cost` gives both cost tables;
  - `render` rebuilt the labellers' pictures (`_rgb.png`, `_context.png`) for held-out tiles identical to those used.
  - `patches` (SAM 2.1, superpixels, SAM 3) rebuilt the patch maps of all 48 held-out tiles identical to those used, on
    the machine and library versions of the test. The development set was not rebuilt. SAM on other hardware or library
    versions may give slightly different patches.
- **Agent steps.** Repeated agent runs will differ.
- **Task sheets, guidelines and prompts.** Every guideline version and the exact task sheets are in
  `prompts/openearthmap/`, and the prompt forms in `prompts/PROMPTS.md`.
- **Smoke test.** `tests/test_smoke.py` runs every non-agent step on a synthetic image with mock labellers.

Sources of numbers: every table above cites its file in `results/`. Figures marked "project log" come from the project's
working log and source report, which are not public.

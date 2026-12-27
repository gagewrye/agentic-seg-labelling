# Agentic segmentation labelling

Label pixels in an image using SAM and LLM agents. 

Given a reference labelling guideline, agents can label data, flag potential mistakes or points of confusion, and refine the guideline.

On a public test (OpenEarthMap, 48 held-out tiles), agent labelers were found to reach 0.746 pixel accuracy to a hand labelled reference, from 0.709 with the published class definitions alone. The best score the image patches allow is 0.831.
Blind agreement between agent labelers (90%) was also much higher than agreement between human labelers (78%), indicating more consistent (though not necessarily correct) application of guidelines. 
Accuracy and agreement figures scaled with the strength of the labeler model.

Most of the gain came from the guideline settling one convention that the class definitions leave open: bare ground between buildings counts as developed space. Opus and Sonnet labelers' disagreements were enough for an editor to work that out. Haiku's mostly were not, unless the editor also saw a few gold examples.


## Examples

Held-out tiles, labelled by Claude Opus 5.6.
The agents saw the image, the numbered patches and a wider view. Eight tiles chosen to span the
range of scores.

![Four held-out tiles: image, SAM patches, agent labels, reference labels](docs/figures/examples_1.png)

![Four more held-out tiles, including two failures](docs/figures/examples_2.png)

What the failures show: Rangeland and Agriculture classes are highly confusable, and
revisions to correct this moved errors from one side to the other rather than removing them. Thin roads and small crowns inside a larger patch are also lost since the SAM pipeline doesn't pick up thin/small structures well.

## How it works

![The process: tiles, patches, labeller views, two blind labellers, disagreement table, editor; then held-out check, production labelling, validation, finalize, rasters](docs/figures/process.png)

1. **Tiles and patches.** `pipeline` cuts 512 px tiles and splits each into patches meant to hold one class each:
   SAM 2.1 masks, colour superpixels for what SAM leaves, small patches merged down to 120, then SAM 3 masks for
   buildings and vehicles laid on top (53-245 patches a tile in the public test, 135-149 on average).
2. **Labeller views.** Per tile: the plain picture enlarged 3x, the same picture with numbered patch outlines, a wider
   context picture, and a tile file with each patch's centre, size and hints.
3. **Two blind labellers.** Two Claude subagents label the same development tiles with the same guideline, without
   seeing each other's files or the reference. Each writes one JSON file per tile and, optionally, up to four notes on
   cases the guideline did not settle.
4. **Disagreement table.** Agreement per code and the most confused code pairs (`python -m pipeline agree`).
5. **Editor.** A subagent rewrites the guideline from the table (and notes), as ordered tests on things visible in the
   picture. Repeat 3-5; score each version on held-out tiles and stop when the score stops moving.
6. **Production.** One labeller per batch of a few tiles; files validated as they arrive; final labels painted,
   building and road outlines straightened, GeoTIFF label rasters written.

## Quick start on a new dataset

```
conda env create -f environment.yml && conda activate agentic-seg    # or: pip install -r requirements.txt
python -m pytest tests -q                                             # checks every non-agent step, no GPU needed
```

1. Copy `examples/openearthmap/config_dev.yaml` and edit: `imagery.folder` and `pattern` (GeoTIFFs, or PNG/JPG
   without georeferencing), `tiles` (`grid`, `random` or a `list` csv), `codes` (code, parent class, colour, and
   `reference_value` if a reference raster exists), `ignore_codes`, `output`, and the SAM checkpoints. Optional:
   raster `hints` (a canopy-height map, a model's prediction) and `auto_rules` that pre-label patches a hint is sure of.
   Make one config for development tiles and one for held-out tiles, from different source images.
2. Build the tiles:
   ```
   python -m pipeline tiles   -c my_config.yaml
   python -m pipeline patches -c my_config.yaml     # needs SAM 2.1 (and SAM 3 if enabled) on a CUDA GPU
   python -m pipeline render  -c my_config.yaml
   python -m pipeline batches -c my_config.yaml
   ```
   Without SAM, `patches.segmenter: felzenszwalb` runs on a CPU.
3. Write a first guideline from your class definitions with `prompts/GUIDELINE_TEMPLATE.md`.
4. Run the labelling rounds with Claude Code as described in [ORCHESTRATION.md](ORCHESTRATION.md), checking each batch
   with `python -m pipeline validate` and building the editor's evidence with `python -m pipeline agree`.
5. Finish with `finalize`, `regularise`, `rasters`; `score` and `residual` if a reference exists; `cost` for tokens and
   list-price cost from the subagent transcripts.

`python -m pipeline -h` lists the steps. Each step is one short module in `pipeline/` with its usage at the top.

## Choosing models

Held-out tiles, pixel accuracy / mean IoU (`results/public_test/scores/`). Opus and Sonnet have one labelling pass per
cell; Haiku shows the range over two or three. Gold examples are eight tiles shown to the editor with their reference labels.
Costs are the list price of a labelling pass per tile, measured on the original runs
(`results/public_test/cost/cost_usd.csv`, prices of 2026-12-24):

| Labeller | No editing | Own editor, best arm | Own editor + gold examples | With Opus's arm T guideline (revised twice) | Cost a tile |
|---|---|---|---|---|---|
| Opus | 0.709 / 0.543 | 0.743 / 0.590 (arm T) | 0.745 / 0.627 | 0.746 / 0.600 | about $0.25 |
| Sonnet | 0.707 / 0.541 | 0.721 / 0.564 (arm D) | 0.729 / 0.570 | 0.738 / 0.594 | about $0.12 |
| Haiku | 0.623-0.633 / 0.463-0.476 | 0.639-0.646 / 0.467-0.481 (arm T) | 0.670-0.681 / 0.502-0.511; 0.693-0.696 / 0.539-0.541 with an Opus editor | 0.684-0.693 / 0.530-0.532 | about $0.03 |
| *patch ceiling* | | | | *0.831 / 0.725* | |

![Held-out pixel accuracy and mean IoU for every guideline and labeller](docs/figures/heldout_scores.png)

![Held-out accuracy against labelling cost per tile](docs/figures/accuracy_vs_cost.png)

The cost chart shows the original test, where costs were logged. Its accuracies differ from the table, which uses a later rerun.

Recommendations:

- **Get the guideline right first.** Scored with developed space and bare land as one class, the gains for Opus and Sonnet
  nearly vanish. That one rule was most of the improvement, and once it was written down, showing gold examples to the labellers
  as well added nothing.
- **Let a strong model find the gaps, or give the editor gold examples.** All four edits of Opus labellers' disagreements
  found the rule without reference labels, even with a Haiku editor. From Haiku labellers' disagreements, only one of five
  repeated Opus edits did (0.69, the others 0.62-0.64). Eight gold examples shown to an Opus editor gave 0.69.
- **Stronger models make better labellers.** With the same guideline Opus scored 0.8 points above Sonnet, which is within noise,
  and 5 to 6 above Haiku. It was also the most consistent (agreement on 0.90-0.92 of patches, Sonnet 0.86-0.91, Haiku 0.82-0.85).
- **Use agreement between two blind passes as a quality figure.** Accuracy was roughly halved
  on patches where two labellers disagreed.
- **Give the editor the disagreement table of two blind labellers**, with or without their notes. One labeller's notes
  alone (arm S) was the weakest arm for all three labellers.
- **At half the cost, Sonnet with an Opus-written guideline** (0.738) comes within about 1 point of Opus.
- **At a tenth of the cost, Haiku with an Opus-written guideline** (0.684-0.693) comes within 2 to 3 points of Opus with no
  editing (0.709). Check its files closely: Haiku labellers reported coding small patches from their surroundings without
  looking at each, and 3 of 47 files in one pass were malformed JSON.
- **Revise once or twice, not more.** One revision gave the whole gain; a second changed nothing measurable. This is potentially dataset dependent though.

![Accuracy where two blind labellers agree and where they differ](docs/figures/agree_vs_differ.png)

## Limits

- **Most cells are one run.** Two Haiku passes with the same guideline differed by 0.2 to 1.7 points and two Sonnet passes
  by up to 0.58; Opus was not repeated. Repeated edits from the same evidence varied more. Differences of about 1 point
  (arm D against arm T, for example) are not a ranking.
- **10 of the 48 held-out tiles were cut from a source image that also gave a development tile**, overlapping it by
  13-87% of the tile. On the other 38 tiles the unedited scores are higher and most gains are smaller: Opus
  0.718 to 0.744 (arm T), Sonnet 0.710 to 0.718 (arm D) and 0.722 (gold examples), Haiku 0.634 to 0.694 (Opus
  editor with gold examples) (`setB_scores_fill_in_no_shared_image.csv` and `setB_gold_fewshot_overlap_check.csv` in
  `results/public_test/scores/`). The model rankings do not change.
- **The reference may have errors of its own.** Editors shown reference labels found the same look-alike classes labelled both ways
  on different tiles, so part of the remaining error may be the reference itself. This was not tested.
- **Rules move boundaries; they do not sharpen sight.** After the first revision, each new rule about two look-alike
  classes (agriculture and rangeland, developed land and road) removed the mistakes it was written from and added the
  opposite ones. Area in clearly mislabelled patches stayed at 13.5-14.5% over three revised guidelines.
- **Patches set the resolution of the labels.** Agents classify; they do not delineate. A patch that holds two classes is
  partly wrong whatever code it gets.
- **A guideline is local.** In a private case study the same agents and rules agreed with hand labels on 66% of pixels
  when moved from 0.3 m aerial mosaics to 0.1 m drone imagery of another coast, until a local supplement was written.
- **Only the Claude Code subagent path was tested.** No API runner is included.
- **Re-run check.** Tiles, pictures, patch maps (48 held-out tiles), agreement, scores, gold-set draws and costs were
  re-run with this repository's code on the test's files and matched exactly, on the machine and library versions of
  the test. SAM on other hardware or library versions may give slightly different patches.

## Repository

| Path | Contents |
|---|---|
| `pipeline/` | the steps: `tiles`, `patches`, `render`, `batches`, `validate`, `agree`, `gold`, `finalize`, `regularise`, `rasters`, `score`, `residual`, `cost` |
| `prompts/` | task sheets for labellers and editors, prompt forms, guideline template, the OpenEarthMap guidelines of every round |
| `ORCHESTRATION.md` | how to run the labelling with Claude Code subagents |
| `examples/openearthmap/` | configs, tile selection, and the commands to reproduce the public test; eight licensed example tiles |
| `results/` | aggregate result tables (public test; private case study, aggregates only) |
| `docs/writeup.md`, `docs/figures/` | the scientific write-up and its charts (`scripts/make_figures.py`, `scripts/make_examples.py`) |
| `tests/` | smoke test of every non-agent step on a synthetic image |

## Credits and licence

Example imagery and reference labels: OpenEarthMap (Xia, Yokoya, Adriano and Broni-Bediako, WACV 2023), CC BY 4.0 for
the eight tiles shown; providers per tile in [examples/ATTRIBUTION.md](examples/ATTRIBUTION.md). Patches: SAM 2.1 and
SAM 3 (Meta). Labellers and editors: Claude Opus 5.5, Sonnet 5.5 and Haiku 5.5, run as Claude Code subagents.

Copyright (c) 2026 Gage Wrye.

- **Code** (`pipeline/`, `scripts/`, `tests/`, `examples/openearthmap/*.py`): [PolyForm Noncommercial License 1.0.0](LICENSE.md).
  Research, teaching, personal and other noncommercial use is permitted, including by universities, public research
  organisations, charities and government bodies. Commercial use needs a separate licence from the author.
- **Text, prompts, result tables and charts** (`README.md`, `ORCHESTRATION.md`, `docs/`, `prompts/`, `results/`):
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
- **Example tiles** (`examples/openearthmap/tiles/` and the two example figures): CC BY 4.0 from their providers, as
  listed in [examples/ATTRIBUTION.md](examples/ATTRIBUTION.md).

# Agentic segmentation labelling

Label pixels in an image using SAM and LLM agents. 

Given a reference labelling guideline, agents can run in parallel, label data, flag potential mistakes or points of confusion, and refine the guideline.

On a public test with hidden reference
labels (OpenEarthMap, 48 held-out tiles), agent labelers were found to reach 0.723 pixel accuracy to a hand labelled reference.
Blind agreement between agent labelers (93%) was also much higher than agreement between human labelers (78%), indicating more consistent application of guidelines. 
Accuracy and agreement figures scaled with the strength of the reviewer and labeler models.


## Examples

Held-out tiles, labelled once by Opus subagents with the guideline that Opus wrote from the disagreement table.
The agents saw the image, the numbered patches and a wider view. Eight tiles chosen to span the
range of scores, including the two worst of the eight.

![Four held-out tiles: image, SAM patches, agent labels, reference labels](docs/figures/examples_1.png)

![Four more held-out tiles, including two failures](docs/figures/examples_2.png)

What the failures show. Rangeland and Agriculture classes are highly confusable, and
revisions moved errors from one side to the other rather than removing them. 
In the Christchurch tile the Opus labeller with the revised guideline called a large grass
field agriculture and had 33% of the tile right; its first-draft pass, and the Sonnet and Haiku passes with the same
revised guideline, had 92% right. One labeller's reading of one rule (the guideline counts mowing stripes as a sign
of farming) moved most of a tile. In the Kagera tile every pass called the cultivated plots agriculture where the
reference says rangeland. Patches also set the finest boundary a
label can hold: thin roads and small crowns inside a larger patch are lost since SAM doesn't pick them up.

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

Held-out tiles, one labelling pass per cell, pixel accuracy / mean IoU (`results/public_test/scores/`), and list-price
cost of the labelling pass per tile (`results/public_test/cost/cost_usd.csv`, prices of 2026-12-24):

| Labeller | First draft | Own best revision | With the Opus arm T guideline | Cost a tile |
|---|---|---|---|---|
| Opus | 0.698 / 0.528 | 0.723 / 0.588 (arm T) | 0.723 / 0.588 | about $0.25 |
| Sonnet | 0.682 / 0.522 | 0.708 / 0.543 (arm D); 0.717-0.720 / 0.563-0.566 with a random gold set | 0.706 / 0.547 | about $0.12 |
| Haiku | 0.632 / 0.473 | 0.636 / 0.472 (Haiku editor); 0.682 / 0.520 (Opus editor) | 0.693 / 0.530 | about $0.03 |
| *two people (dataset authors)* | | | *78% agreement* | |
| *patch ceiling* | | | *0.831 / 0.725* | |

![Held-out pixel accuracy and mean IoU for every guideline and labeller](docs/figures/heldout_scores.png)

![Held-out accuracy against labelling cost per tile](docs/figures/accuracy_vs_cost.png)

Recommendations:

- **Put the strongest model on the guideline.** The editor does one short job per round
  and decided more than the labeller did: with Haiku labelling, an Opus-written revision gained 5 points of accuracy and
  a Haiku-written one from the same evidence actually made accuracy worse.
- **Stronger models make better labellers** Opus scored 1.7 points above Sonnet and 3.0 above Haiku), and it was the most consistent (agreement on 0.90-0.92 of
  patches, Sonnet 0.86-0.91, Haiku 0.82-0.85).
- **Use agreement between two blind passes as a quality figure.** Accuracy was roughly halved
  on patches where two labellers disagreed.
- **Give the editor the disagreement table of two blind labellers**, with or without their notes. One labeller's notes
  alone (arm S) was the weakest arm for both Opus and Sonnet.
- **At half the cost, Sonnet with an Opus-written guideline** (0.706), or with a small random gold set shown to the
  editor (0.717-0.720), comes within about 1 point of Opus.
- **At a tenth of the cost, Haiku with an Opus-written guideline** reached Opus's first-draft score (0.693 against
  0.698). Check its files closely: Haiku labellers reported coding small patches from their surroundings without
  looking at each, and 3 of 47 files in one pass were malformed JSON.

- **Revise once or twice, not more.** One revision gave the whole gain; a second changed nothing measurable. This is potentially dataset dependent though.


![Accuracy where two blind labellers agree and where they differ](docs/figures/agree_vs_differ.png)

## Limits

- **Every cell is one run.** Run-to-run spread was not measured; two Sonnet passes with the same guideline differed by
  up to 0.58 points. Differences of about 1 point (arm D against arm T, for example) are not a ranking.
- **10 of the 48 held-out tiles were cut from a source image that also gave a development tile**, overlapping it by
  13-87% of the tile. On the other 38 tiles the first-draft scores are higher and the gains from revision smaller: Opus
  0.705 to 0.724 (arm T), Sonnet 0.699 to 0.705 (arm D) and 0.711-0.716 (gold set), Haiku 0.645 to 0.684 (Opus editor)
  (`results/public_test/scores/setB_scores_no_shared_image.csv`). The model rankings do not change.
- **Agents reached about, not above, the dataset's human figure.** The best held-out accuracy is about 6 points below the
  78% two-annotator agreement (measured by the dataset authors on 200 images, not on these tiles) and 11 points below the
  patch ceiling. Part of the remaining error may be the reference itself: editors shown reference labels found the same
  look-alike classes labelled both ways on different tiles. This was not tested.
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

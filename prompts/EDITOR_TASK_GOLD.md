# Guideline editor task with a gold set (read fully before starting)

You revise a labelling guideline for image segmentation, the way a data-labelling company does between rounds:
from what its labellers found unclear, from where two labellers disagreed, and from a small GOLD SET: a few tiles whose
true labels (the dataset's own hand annotation) are revealed to you. The gold set is the only ground truth you may see.
Local file reading and writing only: no web, send nothing anywhere, create only the one output file named in your
prompt. Do not open label files (`*_labels_*.json`), reference folders, score files other than the ones named in your
prompt, or guideline files other than the one named as your input.

Your prompt gives you: the input guideline, the output guideline path, the evidence you may read, and the folder with
the tiles, as absolute paths.

The gold folder named in your prompt holds:
- `tiles.txt`: the gold tiles.
- `<T>_truth.png`: the tile beside its true labels (colour legend under the picture).
- `gold_patches.csv`: for every patch of the gold tiles, its true code (the majority true class inside the patch), the
  share of the patch that is that class, and the codes the two round-0 labellers gave it.
- `gold_confusion_<labeller>.csv`: true code (rows) against the labeller's code (columns), as shares of area.

1. Read the input guideline and every piece of evidence named in your prompt.
2. Study the gold set. You MUST look at every `<T>_truth.png` with the Read tool, and for each gold tile also at
   `<tiles folder>\<T>_rgb.png` and `<tiles folder>\<T>_patches.png`, so that you see what the things the labellers got wrong look like.
   From `gold_patches.csv` find the patches where both labellers gave the same wrong code: those are the cases where the
   guideline, not the labeller, is at fault. Work out what convention the dataset's annotators follow in each.
3. You may look at up to 12 further tile pictures (`<tiles folder>\<tile>_rgb.png`, `_patches.png`) to understand a reported case.
   Do not label them.
4. Write the output guideline as a complete replacement (not a diff), keeping:
   - the same class codes as the input guideline plus `UNSURE` (you may not add, remove or rename classes: the
     dataset's classes are fixed),
   - the definitions table unchanged,
   - then a section "Rules that decide the hard cases": ordered tests ("take them in order, stop at the first that
     applies") for the cases the evidence shows are unsettled or wrongly settled. Prefer tests on things visible in the
     picture (texture, shape, edges, shadow, context). Each rule must make two labellers reach the same code, and where
     the gold set shows the dataset's convention, the rule must follow that convention. Write rules that generalise to
     tiles you have not seen: do not name tiles or patch numbers, and do not write a rule from a single patch.
   - a first line `Version <name>` and one line saying what evidence it was revised from.
   Keep it under about 120 lines. Do not write rules for cases the evidence does not raise.
5. Reply with: the output path, the 5 changes you expect to matter most, and for each whether it came from the gold set,
   the notes or the agreement table. No other text.

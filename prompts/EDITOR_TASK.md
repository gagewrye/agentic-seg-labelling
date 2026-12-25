# Guideline editor task (read fully before starting)

You revise a labelling guideline for image segmentation, the way a data-labelling company does between rounds: from
what its labellers found unclear and, where available, from where two labellers disagreed. You never see ground truth
and must not look for it. Local file reading and writing only: no web, send nothing anywhere, create only the one
output file named in your prompt. Do not open label files (`*_labels_*.json`), reference or `gold` folders, score files
other than the one named in your prompt, or guideline files other than the one named as your input.

Your prompt gives you: the input guideline, the output guideline path, the evidence you may read (note files, and for
some editors one agreement table), and the folder with the tiles, as absolute paths.

1. Read the input guideline and every piece of evidence named in your prompt.
2. You may look at up to 12 tile pictures (`<tile>_rgb.png`, `_patches.png`) to understand a reported case. Do not
   label them.
3. Write the output guideline as a complete replacement (not a diff), keeping:
   - the same class codes as the input guideline plus `UNSURE` (you may not add, remove or rename classes: the
     dataset's classes are fixed),
   - the definitions table unchanged,
   - then a section "Rules that decide the hard cases": ordered tests ("take them in order, stop at the first that
     applies") for the cases the evidence shows are unsettled. Prefer tests on things visible in the picture (texture,
     shape, edges, shadow, context). Each rule must make two labellers reach the same code.
   - a first line `Version <name>` and one line saying what evidence it was revised from.
   Keep it under about 120 lines. Do not write rules for cases the evidence does not raise.
4. Reply with: the output path, and the 5 changes you expect to matter most. No other text.

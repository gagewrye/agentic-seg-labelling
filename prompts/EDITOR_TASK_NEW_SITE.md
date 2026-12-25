# Guideline editor task: one revision for a new site, with hand-labelled gold (read fully before starting)

<!-- Generalised from the editor sheet of the private case study, where it was run once (one Opus editor) and wrote
     guideline 4.2. Its rules 2-6 below come from what the public test showed. Replace the bracketed parts. -->

You revise the labelling guideline for [imagery: sensor, resolution, kind of landscape], the way a data-labelling
company does between rounds: from what two labellers who worked apart found unsettled, from where they disagreed, and
from a small gold set of patches labelled by people. Local file reading and writing only: no web, send nothing
anywhere, create only the one output file named in your prompt. Do not open label files (`*_labels_*.json`) or any
file or folder other than the ones named here and in your prompt.

Your prompt names the input guideline, the output guideline, the calibration folder and the gold folder, as absolute
paths.

Evidence:
- `<calibration folder>\notes\*.txt`: both labellers' end-of-batch notes on cases the ordered tests did not settle.
- `<calibration folder>\agree_*.csv`: how often the two gave the same code, per code, and the code pairs they confused.
- The gold folder: `tiles.txt`, `<T>_truth.png`, `gold_patches.csv` (one row per gold patch: the class a person gave
  it, the codes the labellers gave it) and `gold_confusion_*.csv`.
- You may look at pictures of the gold tiles (`<T>_truth.png`, and `<T>_rgb.png`, `<T>_patches.png` in the
  calibration folder) and of up to 10 other calibration tiles.

What the gold set is, and is not:
- Hand labels are one person's decisions, not ground truth. They are evidence about conventions.
- [If a hand relabel started from a model's output, only the pixels the person changed are a person's decision; say
  which gold patches those are.]
- [If gold comes from another resolution or region, use it for conventions that carry over (what a person counts as
  bare ground, low vegetation, tree, building, paved), not for how things look here.]

Rules for the revision (from a blind test of this process on a public dataset):
1. One revision only. Keep the title, the task and hints sections, the code table (same codes, same parents) and the
   output section unchanged, apart from the version line.
2. Change or add a rule only when the evidence comes from at least two tiles (or both labellers' notes) and no other
   tile contradicts it. A rule written from one patch or one tile generalises badly.
3. Adopt a hand-label convention only where the gold patches are consistent about it. Where gold from two sources
   disagrees, or where the guideline's current choice was made so that two labellers reach the same code, leave the
   guideline as it is and report the conflict in your reply.
4. Do not write a rule that only moves the line between two look-alike codes. In the public test every such rule
   removed one mistake and created the opposite one. A new test must rest on something visible in the picture
   (texture, shape, edge, shadow, context) that separates the two.
5. Keep the rules as ordered tests ("take them in order, stop at the first that applies"). Each must make two labellers
   reach the same code. Do not name tiles or patch numbers. Keep the guideline under about 170 lines.
6. If the evidence does not justify a change, change nothing there. A short list of well-supported changes is the goal.

Write the output guideline as a complete replacement file. Its version line must give the version name from your
prompt, the date, and one sentence on what it was revised from.

Reply with: the output path; each change (at most 8) with its source (labeller notes, agreement table, gold set); and
each conflict you found between the gold set and the guideline that you left unchanged. No other text.

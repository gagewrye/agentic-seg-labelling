# Labelling guideline: [dataset name]

Version [name], [date]. [One line: what it was revised from, e.g. "Revised from v1 using the two labellers' notes and
the agreement table of the v1 calibration round."] Earlier versions: [file names].

<!-- How to use this template. Keep the four parts in this order: the task, the codes, the rules, the output. Start a
     new dataset with parts 1, 2 and 4 only (the published class definitions, no rules) and let the editor write part 3
     from two blind labellers' disagreements. Delete these comments. Structure taken from the guidelines that worked in
     the public test (prompts/openearthmap/guidelines/) and in the private case study. -->

## The task

You get one tile at a time. Outlines of numbered **patches** are drawn on it. A patch is a group of pixels that a
segmentation model or a colour grouping put together; most hold one class. You do not draw anything. For every patch
number you give **one code** from the table below. A script paints the pixels.

For each tile you are given:
- `<tile>_rgb.png`: the tile, [N x N px, about M m across], enlarged [k]x.
- `<tile>_patches.png`: the same picture with patch outlines and patch numbers.
- `<tile>_context.png`: a wider view with the tile marked by a white box. Use it to decide land use.
- `<tile>.json`: for each patch its number, its centre (x, y in the enlarged picture), its size and these hints:
  - `[hint name]`: [what it is, where it comes from, how often it is right, where it fails].
  <!-- Audit each hint against the picture on a sample before you describe it. Say plainly where it is wrong
       (the public canopy-height map read 0 m over closed forest in the case study). -->
  Patches listed under `auto` (cyan numbers) were labelled by a rule; they carry no hints.
  Hints support what you see; when a hint and the picture clearly disagree, the picture wins.

Always open `<tile>_rgb.png` as well as the outlined picture: outlines and numbers hide small objects.

Label what the patch **mostly** is (more than half its area). `MIX` is a last resort for a patch that is about half
one class and half another with no better code; the pixels then get no label.

## Codes

| Code | Class | What it looks like here | Parent class |
|---|---|---|---|
| `[CODE]` | [class, with the published definition if the dataset has one] | [texture, colour, shape, context at this resolution] | [parent] |
| `[IGNORE CODE]` | [cloud, no data, deep shadow, ...] | | ignore |
| `MIX` | Patch is about half one class and half another | | no label |
| `UNSURE` | You cannot tell | | no label |

<!-- Start with more codes than you need, then run two blind labellers on 20-60 tiles and merge every code that the two
     give the same answer on less than about 80% of the time into its neighbour or parent (pipeline: `agree`). Codes
     that differ in kind (roof, water, vehicle, tree canopy) repeated at 0.93 or better in the case study; codes that
     differ in degree (shrub against tree, yard against bare) about half the time. List removed codes here, with what
     they became, so old label files can still be read. -->

## Rules that decide the hard cases

Each rule is a list of tests. Take them **in order** and stop at the first one that applies. Two labellers who follow
the order must reach the same code; do not skip ahead because a later test "feels" right.

1. **[The look-alike pair, e.g. roof against paved ground].**
   a. [A test on something visible: texture, shape, edge, shadow, context] : `[CODE]`.
   b. [Next test] : `[CODE]`.
   c. If the picture cannot settle it: [a tie-break that two labellers will apply the same way, e.g. a hint
      threshold, or the code of the larger neighbouring patch].
2. **[Objects that are not the class of the ground they stand on, e.g. vehicles]**: [which code they take].
3. **Shadows.** Label a shadow as the surface it falls on if you can tell; if it is too dark to tell, `[SHADOW CODE]`.
4. **Tiny patches** (under about [size]) inside a uniform area take the class of the area unless they are clearly an
   object.
5. **When the tests run out**, choose the code of the larger neighbouring patch that this patch continues without a
   visible edge. Say `UNSURE` only when the surface cannot be seen at all.

<!-- Rules worth having are the ones the evidence raises: a code pair that two labellers confuse in the agreement
     table, or a case both labellers name in their notes. A rule that only moves the line between two look-alike codes
     tends to swap one mistake for its opposite (public test); a rule should rest on something visible that separates
     the two. Keep the guideline under about 120-170 lines. -->

## Output

For each tile write the file your task sheet names, in this form:

```json
{"tile": "<tile>", "labels": {"1": "[CODE]", "2": "[CODE]"}, "notes": "one line on anything odd"}
```

Every patch number in `<tile>.json` must appear exactly once. Use only the codes in the table.

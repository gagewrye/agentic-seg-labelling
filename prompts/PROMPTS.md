# Subagent prompts

The task sheets hold the instructions; the prompt only names the files. Below are prompts as used in the public test,
copied from the stored transcripts, with the absolute test folder written as `<test>`. Sheet names are the public
test's: `TASK.md` is `LABELLER_TASK.md` here, `TASK_NOFEEDBACK.md` is `LABELLER_TASK_NOFEEDBACK.md`; the editor sheets
keep their names. The table-only and full-feedback editor arms used the same sheet, `EDITOR_TASK.md`; only the
evidence named in the prompt differed.

## Labeller

```
Read `<test>\TASK.md` in full and do exactly what it says. F = `<test>\setA`, batch file = `F\batches\B11.txt`,
guideline G = `<test>\GUIDE_D1.md`, suffix S = `r1Da`.
```

Later passes added: ``Put any helper script you write in a new scratchpad subfolder named `h0b_B12`.`` (after Sonnet
labellers overwrote each other's helper scripts in a shared scratch folder). Arm T rounds and every held-out pass named
`TASK_NOFEEDBACK.md` (here `LABELLER_TASK_NOFEEDBACK.md`) instead.

## Editor, arm D: both labellers' notes and the agreement table

```
Read `<test>\EDITOR_TASK.md` in full and do exactly what it says. Input guideline: `<test>\GUIDE_D1.md`. Output
guideline: `<test>\GUIDE_D2.md` (version name D2). Evidence you may read: every note file `setA\notes\r1Da_*.txt` and
`setA\notes\r1Db_*.txt` (two labellers who worked blind to each other on the same tiles with the input guideline), and
the agreement table `setA\agree_r1Da_r1Db.csv` (how often the two gave the same code, per code, and the most frequent
disagreeing code pairs). Do not open any other note file or agreement table. Tiles folder: `setA`.
```

## Editor, arm T: the agreement table only (labellers wrote no notes)

```
Read `<test>\EDITOR_TASK.md` in full and do exactly what it says. Input guideline: `<test>\GUIDE_v0.md`. Output
guideline: `<test>\GUIDE_T1.md` (version name T1). Evidence you may read: the agreement table `setA\agree_r0a_r0b.csv`
only (how often two labellers who worked blind to each other gave the same code, per code, and the most frequent
disagreeing code pairs). There are no labeller notes for you: do not open anything in `setA\notes`. Tiles folder: `setA`.
```

## Editor, arm S (control): one labeller's notes

```
Read `<test>\EDITOR_TASK.md` in full and do exactly what it says. Input guideline: `<test>\GUIDE_v0.md`. Output
guideline: `<test>\GUIDE_S1.md` (version name S1). Evidence you may read: the note files `setA\notes\r0a_*.txt` only
(one labeller's notes; do not open `r0b_*` notes or any agreement table). Tiles folder: `setA`.
```

The second labeller of arm S (`r0b`, `r1Sb`, ...) labels the same tiles only so that consistency can be measured; the
editor never sees its notes or the table.

## Editor with a gold set

```
Read `<test>\EDITOR_TASK_GOLD.md` in full and do exactly what it says. Input guideline: `<test>\GUIDE_v0.md`. Output
guideline: `<test>\GUIDE_sG1.md` (version name sG1). Evidence you may read: every note file in `<test>\setA\notes` whose
name starts with `s0a_` or `s0b_`, the agreement table `<test>\setA\agree_s0a_s0b.csv`, and everything in the gold
folder `<test>\setA\gold` (labellers are `s0a` and `s0b`). Do not read any other note files. Tiles folder: `setA`. Put
any helper script you write in a new scratchpad subfolder named `edit_sG1`.
```

## Editor of a different model from the labellers

The Opus editor for the Haiku labellers got the arm D prompt with the Haiku labellers' notes and table (`h0a_`, `h0b_`,
`agree_h0a_h0b.csv`); the editor's model is set when the subagent is launched, not in the prompt.

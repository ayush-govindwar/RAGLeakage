# Afterimage: IEEE Access submission

> Superseded by `../research_paper_frontiers/` (Frontiers in Artificial Intelligence, Dec 2026),
> which also corrects several numbers in the text after a second check. See that folder's README.

`main.tex` with `sections/*.tex`, `references.bib`, `figures/` and the IEEE Access class.

## Build

- **Local preview:** `tectonic -X compile main.tex` in this folder. `ieeeaccess.cls` here is the
  GitHub copy of the IEEE Access template, with one patch: under XeTeX (tectonic) the class's
  `spotcolor` blue is replaced by the same blue in CMYK. pdfLaTeX builds are unchanged.
- **Submission build:** upload this folder to the official IEEE Access LaTeX template project on
  Overleaf, keep the template's own `ieeeaccess.cls`, `IEEEtran.cls`, `spotcolor.sty` and logo
  files, and compile with pdfLaTeX. `main.tex` defines `\xfigwd` and two biography helpers in
  its preamble so that plain `figure`/`figure*` environments and `IEEEbiographynophoto` work with
  both versions of the class.

## Before submitting

- **Biographies and photographs** (`sections/biographies.tex`): IEEE Access requires a biography
  and a photograph for each author. The current entries are minimal placeholders.
- `\history` and `\doi` are the template's placeholders; the journal fills them in.

## Figures

- `figures/overforgetting.pdf`, `figures/repair_cost.pdf`: `python scripts/make_figures.py`
  (from the repository root, with the project venv). Every plotted value is read from
  `results/*/analysis/*.csv`.
- `figures/pipeline.pdf`: `tectonic -X compile figures/pipeline.tex` (TikZ source; TikZ does not
  load inside the IEEE Access class under XeTeX, so the figure is built standalone).

## Where the numbers come from

- `evidence/new_runs.md`: every GPU run (p9_exactness, p9_exactness_enron, p9_exactness_models,
  p4_reclassify, p4_lossy_hooks, p5_long_session) and the stub checks, cell by cell, with
  source paths.
- `evidence/old_runs.md`: the older stub, existence, real-stack and Guard results, re-checked
  against the files on this machine. Only values marked confirmed are used in the paper; the
  old draft's Enron 4-bit tables, laundering and update experiments have no outputs here and are
  not used.
- `evidence/paper_check.md`: an independent check of every number in the paper against the
  result files.
- `scripts/check_determinism.py`: the serving-nondeterminism check of Section VII-D.

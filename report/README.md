# Final report

Single-column NeurIPS preprint style. Main text 8 pages (the course limit for single column),
then references and the appendix (19 pages in all). Results, checks and tables that the paper
does not use in its argument are in a separate supplement (6 pages).

Build:

    python report/make_figures.py      # figures and the numbers quoted in the text
    cd report
    pdflatex main.tex && pdflatex main.tex && pdflatex main.tex
    pdflatex supplement.tex && pdflatex supplement.tex      # after main.tex: it reads main.aux

The author block names the course. For a copy without that line (three passes as above):

    pdflatex -jobname=main_no_course "\def\nocourse{}\input{main}"

- `main.tex`: the paper in one file: main text, references (written out, no `.bib`) and appendix.
  It needs only `neurips_2025.sty` and the PDFs in `figures/`.
- `supplement.tex`: material cut from the appendix: the overlap bound, item-level reports, further
  remarks, numerical checks of the theory, the screen of motives, notes on each language model,
  the role-prompt experiment, every seed of the whole-model runs, the training curves, the
  REINFORCE diagnostics and the one-dimensional drift model. Numbers with the prefix S are its
  own; all other references point into `main.tex` and are read from `main.aux`.
- `make_figures.py`: all figures, drawn at paper scale; reuses the computations in
  `poster/make_figures.py`. It also prints the numbers quoted in Section 6 and Appendix D
  (REINFORCE noise, the floor of the charge and its minimum, the shortfall weight) and in the
  supplement (drift model).
- References to check by the author are listed in a comment above the reference list.

`paper/` holds the earlier LLM-written draft and is kept only as a source of material.

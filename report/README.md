# Final report (second draft)

Single-column NeurIPS preprint style. Main text 8 pages (the course limit for single column),
then references and the appendix.

Build:

    python report/make_figures.py      # figures and the numbers quoted in the text
    cd report && pdflatex main.tex && pdflatex main.tex

- `main.tex`: the whole document in one file: main text, references (written out, no `.bib`)
  and appendix. It needs only `neurips_2025.sty` and the PDFs in `figures/`.
- `make_figures.py`: all figures, drawn at paper scale; reuses the computations in
  `poster/make_figures.py`. It also prints the numbers quoted in Section 6 and Appendix E
  (REINFORCE noise, drift model).
- References to check by the author are listed in a comment above the reference list.

`paper/` holds the earlier LLM-written draft and is kept only as a source of material.

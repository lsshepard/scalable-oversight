# Final report (first full draft)

Single-column NeurIPS preprint style. Main text 8 pages (the course limit for single column),
then references and the appendix.

Build:

    python report/make_figures.py      # figures and the numbers quoted in the text
    cd report && latexmk -pdf main.tex

- `main.tex`: main text. `appendix.tex`: general model, proofs, experimental details.
- `make_figures.py`: all figures, drawn at paper scale; reuses the computations in
  `poster/make_figures.py`. It also prints the numbers quoted in Section 5.2.
- `references.bib`: entries marked TODO need a check by the author.

`paper/` holds the earlier LLM-written draft and is kept only as a source of material.

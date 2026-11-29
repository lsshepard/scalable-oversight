# Paper draft

`main.tex` (main text), `appendix.tex` (proofs, experiment details, full tables),
`references.bib`, `figures/` (generated), `neurips_2025.sty` (official NeurIPS 2025 style),
`WRITING.md` (the writing checklist the text follows, with its sources).

Build:

    python paper/make_figures.py          # from the repository root; reads results/, writes paper/figures/
    cd paper && latexmk -pdf main.tex

Needs TeX Live with `latexmk`, `natbib`, `booktabs`, `tikz`, `enumitem`, `microtype`
(`apt-get install texlive-latex-base texlive-latex-recommended texlive-latex-extra
texlive-fonts-recommended texlive-science latexmk`).

The draft uses `\usepackage[preprint]{neurips_2025}`: author shown, no line numbers. Remove
`preprint` for an anonymous submission with line numbers; `sglblindworkshop` or
`dblblindworkshop` (with `\workshoptitle{...}`) give the workshop variants. Every number in the
text comes from `REPORT_LLM.md` and the files under `results/`.

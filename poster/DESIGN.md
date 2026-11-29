# Poster: design notes

`poster.tex` builds `poster.pdf`: 48 x 36 in, landscape, three columns, one page.

    python poster/make_figures.py                      # poster-scale figures from results/
    cd poster && lualatex poster.tex && lualatex poster.tex

Needs LuaLaTeX with fontspec (`apt-get install texlive-luatex`) and the Inter typeface, which
is also the figure font. To change the size, edit the lengths marked `SIZE` in `poster.tex`;
text sizes are absolute, so recheck that the columns still fit.

## Rules followed, with their sources

Layout and text
- One finding in large type across the top, readable from a distance (Erren and Bourne,
  rules 2 and 8).
- Sections are numbered and read down each column, left to right (Erren and Bourne, rule 7).
- Headings state findings (Purrington; Wilke: a title says what point is made).
- About 650 words in total; Purrington's ceiling for a 36 x 48 in poster is 1,000.
- White background, dark text, lists of short sentences, no abstract, no logos at the top
  (Purrington). A QR code replaces the handout URL (Erren and Bourne, rule 10).
- Type at final size: title 74 pt, main finding 54 pt, headings 45 pt, body 31 pt, notes and
  figure text 25 to 28 pt. The floor in the sources is 24 pt (Erren and Bourne, rule 7).
- Sans-serif throughout, about 60 characters per line, no hyphenation, ragged right.

Figures
- Every figure was redrawn for the poster instead of reusing the paper figure: thicker lines,
  larger markers and type, fewer ticks (Rougier et al., rule 3).
- One message per figure, stated in the heading above it; each figure has one title only
  (Rougier, rule 2; Wilke, chapter 22).
- Values are printed on the bars; intervals are named in the note (Rougier, rule 4).
- Bars start at zero; light grid lines perpendicular to the quantity; no frames
  (Rougier, rule 7; Wilke, chapter 23).
- Three colours with fixed meaning, checked for colour-vision deficiency on all pairs
  (blue, aqua, orange); black for the exact equilibrium. No red against green.
- Direct labels on the training curves (Rougier, rule 8; Purrington).

Conceptual figures of the setup (drawn in TikZ in `poster.tex`)
1. Agreement pay on one ledger: both report zero, both are charged nothing.
2. The mechanism on the same ledger: secret insertions, two supervisors, adjusted reports,
   with the worked example and the charge formula.
3. Which charge catches which strategy.
4. How the language-model experiment is set up.
5. How a supervisor is trained on its payment.

## Checks done on the built file

- One page, 3456 x 2592 pt; no overfull boxes; all fonts embedded.
- Each column was rendered and read at 72 dpi for overlaps and clipping.
- The QR code decodes to the repository URL.
- Numbers match `REPORT_LLM.md` and the paper.

Not done: a printed proof. Print a letter-size miniature first; if the figure text is unreadable
there, it is too small (Purrington). Ask the printer about bleed and colour profile.

## Sources

- Colin Purrington, "Designing conference posters": https://colinpurrington.com/tips/poster-design/
- Erren and Bourne, "Ten Simple Rules for a Good Poster Presentation" (2007):
  https://pmc.ncbi.nlm.nih.gov/articles/PMC1876493/
- Rougier, Droettboom and Bourne, "Ten Simple Rules for Better Figures" (2014):
  https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295/
- Claus Wilke, "Fundamentals of Data Visualization", chapters 22 to 24:
  https://clauswilke.com/dataviz/
- K-Dense-AI/scientific-agent-skills, `latex-posters` (a community skill for coding assistants;
  read as reference only, not installed: it bundles scripts and an optional paid image
  generator): https://raw.githubusercontent.com/K-Dense-AI/scientific-agent-skills/main/skills/latex-posters/SKILL.md

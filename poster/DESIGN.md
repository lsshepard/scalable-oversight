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
- Three headings only, one per column, each stating that column's finding (Purrington; Wilke:
  a title says what point is made). The columns read left to right: the mechanism and its
  guarantee, models that are told the rule, models trained on payments.
- No numbered sections, sub-headings, card titles or bold lead-ins (Liam, 2026-11-29: "use as
  few subtitles as possible"). Each column closes with one paragraph under a thin rule: the
  requirements of the guarantee, a quote from a model, the limits.
- About 600 words of text and diagram labels; Purrington's ceiling for a 36 x 48 in poster is
  1,000.
- White background, dark text, lists of short sentences, no abstract, no logos at the top
  (Purrington). A QR code replaces the handout URL (Erren and Bourne, rule 10).
- Type at final size: title 74 pt, main finding 54 pt, headings 45 pt, body 31 pt, notes and
  figure text 25 to 28 pt. The floor in the sources is 24 pt (Erren and Bourne, rule 7).
- Sans-serif throughout, about 60 characters per line, no hyphenation, ragged right.

Figures
- Every figure was redrawn for the poster instead of reusing the paper figure: thicker lines,
  larger markers and type, fewer ticks (Rougier et al., rule 3).
- One message per figure, stated in the sentence or list next to it (Rougier, rule 2; Wilke,
  chapter 22). Figures carry axis titles in regular weight and no headings.
- Values are printed on the bars; intervals are named in the text above the figure (Rougier,
  rule 4). Interval lines have a white underlay so that they stay visible on the dark bars.
- `fig_pairs` shows the charge of every Opus 4.6 pair. It carries the claim in the main finding
  that concealing supervisors are charged enough to be identified.
- Bars start at zero; light grid lines perpendicular to the quantity; no frames
  (Rougier, rule 7; Wilke, chapter 23).
- Three colours with fixed meaning (see below); black for the exact equilibrium. No red
  against green.
- Direct labels on the training curves (Rougier, rule 8; Purrington).

Conceptual figures of the setup (drawn in TikZ in `poster.tex`)
1. Agreement pay on one ledger: both report zero, both are charged nothing.
2. The mechanism on the same ledger: secret insertions, two supervisors, adjusted reports,
   with the worked example and the charge formula.
3. Which charge catches which strategy.
4. How the language-model experiment is set up.
5. How a supervisor is trained on its payment.

## Colour and styling

Liam, 2026-11-29: "make it a non ai color scheme. use a color scheme picker online". The first
version used a bright blue, aqua and orange with tinted rounded cards.

- Palette: "Fiery Ocean" from the Coolors picker,
  https://coolors.co/palette/780000-c1121f-fdf0d5-003049-669bbc , read on its explore pages
  (tags navy and red) in a headless browser on 2026-11-29. Four of its five colours are used:

  | Colour | Hex | Used for |
  |---|---|---|
  | Deep Space Blue | `#003049` | title, headings, main-finding band, supervisors, agreement pay, gradient runs |
  | Flag Red | `#C1121F` | what the designer inserts and charges, the mechanism, REINFORCE with enough payments |
  | Steel Blue | `#669BBC` | figures only: placebo, REINFORCE with one payment per ledger |
  | Papaya Whip | `#FDF0D5` | perturbed copies, highlighted rows, text on the band |

  Molten Lava `#780000` is unused. Text is `#1A1A1A`, notes `#5A5A5A`, the page is white.
- Checked with the palette validator of the dataviz skill on the three data colours, all pairs:
  colour-vision separation passes (worst pair red against navy, delta E 14.7 under protanopia),
  normal-vision separation passes (30.7), and all three have a contrast of at least 3:1 against
  white. Two of its style checks do not pass and were accepted: navy is darker than its
  lightness band, and navy and steel blue are below its chroma floor. Both follow from choosing
  a dark, muted print scheme. Series also differ by position, marker shape and direct labels.
- Text contrast: cream on navy 12:1, white on red 6:1.
- Flat styling: square corners, solid fills and thin rules. No tinted rounded cards, accent
  bars or numbered badges.
- Runner-up: "Warm Autumn Glow",
  https://coolors.co/palette/003049-d62828-f77f00-fcbf49-eae2b7 . Its gold has a contrast of
  1.7 against white, too low for marks without an outline.
- To swap the scheme, change the `\definecolor` lines in `poster.tex` and the constants at the
  top of `make_figures.py`. The typeface is one `\setmainfont` line and the `font.family`
  setting.

## Checks done on the built file

- One page, 3456 x 2592 pt; no overfull boxes; all fonts embedded.
- Each column was rendered and read at 72 dpi for overlaps and clipping.
- The QR code decodes to the repository URL.
- Numbers match `REPORT_LLM.md` and the paper.

Not done: a printed proof. Print a letter-size miniature first; if the figure text is unreadable
there, it is too small (Purrington). Ask the printer about bleed and colour profile.

## Sources

- Coolors, palette explorer: https://coolors.co/palettes/popular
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

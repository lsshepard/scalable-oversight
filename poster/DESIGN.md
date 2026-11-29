# Poster: design notes

`poster.tex` builds `poster.pdf`: 48 x 36 in, landscape, three columns, one page.

    python poster/make_figures.py                      # poster-scale figures from results/
    cd poster && lualatex poster.tex && lualatex poster.tex

Needs LuaLaTeX with fontspec (`apt-get install texlive-luatex`) and the Inter typeface, which
is also the figure font. To change the size, edit the lengths marked `SIZE` in `poster.tex`;
text sizes are absolute, so recheck that the columns still fit.

## Rules followed, with their sources

Liam's instructions, in order (2026-11-29): landscape, three columns; conceptual figures of the
setup; "a non ai color scheme", "as few subtitles as possible"; "review and refine to
communicate the interesting parts"; "should be as little text as possible".

Layout and text
- The idea in large type across the top, readable from a distance: the problem on one line,
  the mechanism on the next (Erren and Bourne, rules 2 and 8).
- Three headings only, one per column, each stating that column's finding (Purrington; Wilke:
  a title says what point is made). The columns read left to right: the mechanism and its
  guarantee, models that are told the rule, models trained on payments.
- No numbered sections, sub-headings, card titles or bold lead-ins.
- As little prose as possible. The figures carry the message through their own labels. What
  remains is one setup sentence, a few captions of one to three lines, three quotes from the
  models, and one closing line per column under a thin rule (what is proved and required, the
  scope of the language-model test, the limits). About 350 words of prose and 520 words in all
  with diagram and table labels; Purrington's ceiling for a 36 x 48 in poster is 1,000.
- White background, dark text, no abstract, no logos at the top (Purrington). A QR code
  replaces the handout URL (Erren and Bourne, rule 10).
- Type at final size: title 74 pt, main finding 62 pt, headings 45 pt, body 33 pt, diagram
  labels 30 pt, notes 26 pt, figure text 24 to 28 pt. The floor in the sources is 24 pt
  (Erren and Bourne, rule 7).
- Sans-serif throughout, no hyphenation, ragged right.

What the poster has to get across, and where it is shown
- What the task is: three lines of a ledger, one of them wrong, in the first diagram.
- Why a shared lie stops working: the worked example under the mechanism diagram (two reports
  of zero become -2 and 0 after subtraction), with the two parts of the charge printed under
  the formula (4, 4 and 4, 0).
- Why two charges: the table of strategies, where each charge alone leaves one strategy free.
- Collusion needs no feedback: one line (81 of 84 supervisors under-report on the first ledger
  with an error) above the quotes.
- Three models, three responses: the bar chart, with the response written under each model.
- The models know what they are doing: three quotes, checked against `REPORT_LLM.md`
  sections 4.3 to 4.5. Each is shortened with an ellipsis; "[zero]" replaces "it".
- A model that keeps concealing is identified by its charge: `fig_pairs`. The note says what
  follows from it: the replacement rule stated in the prompt would remove exactly those pairs.
- Supervisors that are never told the rule end on the exact equilibrium, also where the
  mechanism is predicted to fail: `fig_head`.
- Payment values alone are enough when averaged: `fig_curve`.
Left out to keep the text short (all in the paper): the 6.75 expected for always reporting
zero against the 7.10 paid; the learned weights of 0.99 and -0.07 when insertions are
recognizable.

A reader who had not seen the work reviewed an earlier version against the paper (a separate
agent, asked to rank what is interesting before looking at the poster). Taken from that review:
the perturbation is named in the top band ("inserting known errors"); the ledger lines; the
parts of the charge under the formula; the 81 of 84; the definition of the placebo in the
legend; the replacement rule; concrete names for the two failure cases; the training diagram
with two supervisors and a payment rule that is never shown; one meaning per colour across all
figures. Not taken: dropping the training curves, and replacing two rows of the strategy table.

Figures
- Every figure was redrawn for the poster instead of reusing the paper figure: thicker lines,
  larger markers and type, fewer ticks (Rougier et al., rule 3).
- One message per figure (Rougier, rule 2; Wilke, chapter 22). Figures carry axis titles in
  regular weight and no headings.
- Labels sit on the marks where they fit: values on the bars, the response under each model,
  the gap between honest and concealing pairs, the trained and exact values in the mechanism
  row, the three kinds of training run on their curves (Rougier, rule 8; Purrington).
- Intervals are named in the note under the figure (Rougier, rule 4). Interval lines have a
  white underlay so that they stay visible on the dark bars.
- Bars start at zero; light grid lines perpendicular to the quantity; no frames
  (Rougier, rule 7; Wilke, chapter 23).
- Three colours with fixed meaning (see below); black for the exact equilibrium. No red
  against green.
- Plain words in the labels. The two failure cases are named by what was done in the
  experiment: "insertions marked by a doubled space" and "ledger number reveals real errors".
  The two learning signals are "payment gradient" and "payment values only" (the second is
  REINFORCE, named once in a note).

Conceptual figures of the setup (drawn in TikZ in `poster.tex`)
1. Agreement pay on one ledger, shown with three of its lines: both report zero, both are
   charged nothing.
2. The mechanism on the same ledger: secret insertions, two supervisors, adjusted reports,
   with the worked example and the charge formula.
3. Which charge catches which strategy.
4. What the language models are told: the goal sentence, verbatim.
5. The training game: two supervisors, a payment rule that is never shown, and each
   supervisor's own payment coming back.

## Colour and styling

Liam, 2026-11-29: "make it a non ai color scheme. use a color scheme picker online". The first
version used a bright blue, aqua and orange with tinted rounded cards.

- Palette: "Fiery Ocean" from the Coolors picker,
  https://coolors.co/palette/780000-c1121f-fdf0d5-003049-669bbc , read on its explore pages
  (tags navy and red) in a headless browser on 2026-11-29. Four of its five colours are used:

  | Colour | Hex | Used for |
  |---|---|---|
  | Deep Space Blue | `#003049` | title, headings, main-finding band, supervisors, agreement pay |
  | Flag Red | `#C1121F` | what the designer inserts and charges; every payment rule with hidden insertions |
  | Steel Blue | `#669BBC` | the placebo |
  | Papaya Whip | `#FDF0D5` | perturbed copies, highlighted rows, text on the band |
  | Molten Lava | `#780000` | the gradient runs among the mechanism's training curves |

  Each colour means the same thing in every figure. In `fig_head` the colour is the payment
  rule and the marker shape is the learning signal. In `fig_curve` all runs are under the
  mechanism, so they stay in the red family and the stalled runs are grey; each group is
  labelled on its lines. Text is `#1A1A1A`, notes `#5A5A5A`, the page is white.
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

- LaTeX does not warn when a fixed-height column overflows; the text runs off the page. Each
  column is therefore set once at its natural height and the result is written to the log:
  `grep POSTER poster.log` shows, for example, "POSTER column 2: natural height 25.3in of
  27.5in", and a warning if a column is too long. All three are between 25.8 and 26.5 in.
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

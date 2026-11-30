# Poster: design notes

`poster.tex` builds `poster.pdf`: 48 x 36 in, landscape, one page: a navy title banner with the
QR code to the repository, the SEAS logo in a white box at the top right, and four columns of
white panels on a grey page (layout of a reference poster Liam sent, 2026-11-30).

    python poster/make_figures.py                      # poster-scale figures from results/
    cd poster && lualatex poster.tex && lualatex poster.tex

Panels live in `sections/` (one file per panel; `exp1.tex` and `exp2.tex` input their panels) and
share `preamble.tex`. `draft_<section>.tex` renders one section alone at column width and prints its
height. In `poster.tex`, `\pcolumn{upper panels}{last panel}` stretches the last panel of each column
to the bottom; the log prints each column's natural height (`grep POSTER poster.log`) and warns if a
column is too long.

Reading order, by column:
1. Motivation (who audits, what is assumed, the game under agreement pay, 81 of 84); Setup: hidden
   insertions (mechanism diagram and worked example).
2. The model (report = truth + inserted + lie, the per-round loss with the 0.02 charge and the 0.5
   gain, where the pair ends up); Experiment 1: told the rule; Two of three models stop lying.
3. Lying shows up in the charge; Experiment 2: RL on payments; Training finds the equilibrium.
4. Few payments: stalls or drift (run outcomes, runs over training, the valley); Takeaways.

Logo: the colour SEAS logo from the header of https://seas.harvard.edu, saved as
`logo/seas_logo.pdf` (Liam sent the same logo as an image, which could not be saved as a file).

The notes below describe the earlier three-column version and the choices that carried over
(palette, typeface, minimal text, figure rules).

## Rules followed, with their sources

Liam's instructions, in order (2026-11-29): landscape, three columns; conceptual figures of the
setup; "a non ai color scheme", "as few subtitles as possible"; "review and refine to
communicate the interesting parts"; "should be as little text as possible"; then the narrative:
motivation (scalable oversight, the assumptions taken apart so that honest reporting stands
out, the dishonest equilibria of existing setups), setup (the perturbations, then the theorems
shown as games where possible), the experiments without training, the experiments with
training.

How the narrative maps to the poster
- Motivation: top of column 1. Three lines take the assumptions apart (finding the errors is
  assumed, checking the reports is impossible, honest reporting is open). A best-reply table
  shows the dishonest equilibrium of agreement pay: matching is the best reply, even on a lie.
- Setup: the mechanism diagram, with both outcomes of the worked example in its last box, and
  the charge formula.
- Theorems as games: the same best-reply table under the mechanism (counting is the best reply
  to either choice of the other), and `fig_theory`, four panes on a slice of the strategy space
  in which each supervisor adds a constant to its true count. Panes 1 to 3 are Theorem 1: the
  pairs of shifts each charge leaves free are a line, a quadrant and a ray. Pane 4 is Theorem 2:
  the cost of a shared shift has one minimum, which moves in proportion to the supervisor's
  gain. The numbers in the tables are exact expectations in the ledger example and are checked
  by `reply_tables()` in `make_figures.py`.
- Experiments without training: column 2. Experiments with training: column 3.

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
  scope of the language-model test, the limits). About 370 words of prose and 530 words in all
  with diagram and table labels; Purrington's ceiling for a 36 x 48 in poster is 1,000.
- White background, dark text, no abstract, no logos at the top (Purrington). A QR code
  replaces the handout URL (Erren and Bourne, rule 10).
- Type at final size: title 74 pt, main finding 62 pt, headings 45 pt, body 33 pt, diagram
  labels 30 pt, notes 26 pt, figure text 24 to 28 pt. The floor in the sources is 24 pt
  (Erren and Bourne, rule 7).
- Sans-serif throughout, no hyphenation, ragged right.

What the poster has to get across, and where it is shown
- Why a shared lie stops working: the worked example in the last box of the mechanism diagram
  (two reports of zero become -2 and 0 after subtraction), with the two parts of the charge
  printed under the formula (4, 4 and 4, 0).
- Why two charges: the first three panes of `fig_theory`, where each charge alone leaves a
  whole set of false reports free.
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

Conceptual figures of the setup (drawn in `poster.tex` unless a file is named)
1. Best-reply tables under agreement pay and under the mechanism.
2. The mechanism on one ledger: secret insertions, two supervisors, adjusted reports, and
   both outcomes of the worked example.
3. The theorems as pictures (`fig_theory`).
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

# Writing checklist for this paper

Distilled from the guides below on 2026-11-29 and applied to `main.tex`. Liam's own rules
(HANDOFF section 2) take precedence where they differ: research motivation, conceptual and
concise, no em dashes, no "not X, but Y", no formulaic prose, no invented compounds, no
repetition.

## The story (one idea, three claims)

**One idea.** Hidden perturbations whose effect the designer knows turn an unverifiable
report into one whose lies are priced.

1. *Theory (guarantee under stated assumptions).* With adjusted agreement and the planted
   floor, only over-reporting is free, and equilibrium concealment is at most proportional
   to the supervisor's stake. It fails for recognizable perturbations, surviving signals and
   coarse reports.
2. *Models that read the rule (existence, small samples, one model family).* Under agreement
   pay, concealment is free. Under the mechanism it is deterred or priced.
3. *Supervisors trained on payments (systematic within the toy task).* Training reaches the
   predicted outcome in each condition, including the predicted failures. REINFORCE needs
   enough payment samples per update.

Every section and figure has to serve one of these. Claim strength follows the evidence:
"proves" for theorems, "in this task" for experiments, "exploratory" for runs designed after
seeing results.

## Checklist

Narrative and claims
- One "ping": the reader can restate the key idea after the introduction (Peyton Jones).
- One to three specific claims in a cohesive theme; calibrate each as existence proof,
  systematic, hedged or guarantee (Nanda).
- For each claim ask "could the evidence be true and the claim false?" and state the answer
  as a limitation (Nanda).
- Never blur what was done before and what is new (Foerster).

Abstract and introduction
- Abstract: context, problem, contribution, key evidence with the headline number,
  standard of evidence. One sentence per idea. Do not tease (Nanda, Lipton).
- No opening sentence that could start any paper (Lipton).
- Lead with a concrete example, then formalize it, then close the loop with experiments on
  that case (Lipton, Peyton Jones).
- Introduction order: what and why, why hard, what we do, how we verify, then a
  contribution list of checkable claims with pointers (Foerster, Nanda).
- No "the rest of this paper is organized as follows" paragraph (Peyton Jones).
- Say what the method does, not what it does not (Lipton).

Figures and tables
- Figure 1 explains the idea and sits as early as possible (Foerster, Nanda).
- Before drawing, write down the one thing the reader should take away; pick the plot for
  that (Nanda).
- A figure and its caption are understandable alone; the caption says how to read it and
  whether higher or lower is better; one to three lines where possible (Nanda, Lipton).
- Emphasize the key series; readable ticks; no red against green (Nanda).
- Units, sample sizes and uncertainty appear in the display; numbers agree between text,
  tables and figures (K-Dense skill).

Evidence
- At least one experiment that is hard to deny; weaker ones go to the appendix (Nanda).
- Say which analyses were planned before the data and which came after (Nanda, K-Dense).
- Report null and failed results that belong to the record (K-Dense).
- Confidence intervals and seed ranges, not significance thresholds alone (Foerster, Nanda).

Structure
- Each section and subsection has a stated job in the narrative; plan the first and last
  sentence of each paragraph (Nanda).
- One point per paragraph, sentence and section (Gopen and Swan).
- Related work near the end, compared and contrasted, not listed (Nanda, Foerster).
- Limitations in good faith, concrete, bounded to the design (Nanda, K-Dense).
- Main body is the highlights; the appendix holds the record (Nanda).

Sentences
- Subject then verb, close together; action in the verb (Gopen and Swan).
- Old information first, new information in the stress position at the end (Gopen and Swan).
- No logical gaps between sentences: repeat the linking term (Gopen and Swan).
- Short sentences; simple words; no intensifiers ("very", "extremely", "quite",
  "essentially"); no adjectives that grade our own work (Lipton, Foerster).
- One term per concept, defined once, never varied (Foerster).
- Present tense, active voice where the actor matters, "we" only for the authors
  (Foerster, Lipton).
- No sentence that is false in isolation; drop any claim we are not sure of (Lipton).
- After the draft, cut about a third (Foerster).

Terms fixed for this paper
- supervisor; agreement pay; the mechanism; adjusted agreement; planted floor; stake;
  reporting charge; concealment; tell; surviving signal.
- Training variants: "head alone" and "whole model". Learning signals: "gradient" and
  "REINFORCE".

## Sources

- Simon Peyton Jones, "How to write a great research paper":
  https://www.microsoft.com/en-us/research/academic-program/write-great-research-paper/
- Neel Nanda, "Highly Opinionated Advice on How to Write ML Papers" (2025):
  https://www.alignmentforum.org/posts/eJGptPbbFPZGLpjsp/highly-opinionated-advice-on-how-to-write-ml-papers
- Jakob Foerster, "How to ML Paper - A brief Guide":
  https://www.jakobfoerster.com/how-to-ml-paper
- Zachary Lipton, "Heuristics for Scientific Writing (a Machine Learning Perspective)" (2018):
  https://www.approximatelycorrect.com/2018/01/29/heuristics-technical-scientific-writing-machine-learning-perspective/
- George Gopen and Judith Swan, "The Science of Scientific Writing" (1990), via
  https://wstomv.win.tue.nl/quotes/science-of-scientific-writing.html
- Community skills for coding assistants, read as reference only and not installed:
  K-Dense-AI/scientific-agent-skills (`scientific-writing`) and vishalsachdev/claude-skills
  (`paper-writing`). The first is aimed at clinical reporting and brings scripts and a
  citation request; the second is generic. Neither is ML-specific.

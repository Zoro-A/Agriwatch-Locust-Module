# FYP report rules (FAST-NUCES, FastFyp template)

Merged and de-duplicated from: the team's Overleaf checklist, the FYP committee's common-issues list, the
committee's clarification on arXiv references (Nov 18), feedback received on earlier reports, and the template
`FYPFast.zip` (`main.tex`, `fypbib.bib`, `FastFyp.cls`, `Figures/`). [script] = checked by `check_report.py`;
[pdf] = needs the compiled PDF; [judge] = needs a reader (the agents).

## T. Template and structure
- T1 Follow the template's chapters, section names and order; add content only in the placeholders. [judge]
- T2 Never edit the Table of Contents, List of Figures or List of Tables by hand; they are generated. [script]
- T3 Every chapter opens with an introduction paragraph and ends with a Conclusion section. [script]
- T4 Real text right after every chapter heading (not a single line). [script]
- T5 No predefined/template text left anywhere (including after the references). [script]
- T6 Author's Declaration present, in the template's position, with date and signatures. [judge]
- T7 Page headers show chapter name and page number in the body; no page numbers or header details on pages
  before the Table of Contents. [pdf]
- T8 No "Error! Bookmark not defined." or "??" anywhere. [pdf][script]
- T9 Remove the List of Tables / List of Figures only if there are none.
- T10 File name follows the committee's naming convention. [judge]

## A. Abstract and executive summary
- A1 Both present. Abstract is for academics, executive summary for business readers. [script]
- A2 Abstract 50–125 words, one paragraph, no citations (template text). [script]
- A3 Executive summary 1–2 pages, plain: nothing bold, italic, underlined or in capitals. [script]

## H. Headings
- H1 All body headings numbered (no `\section*` etc. after the front matter). [script]
- H2 No empty headings: at least one paragraph of text before the first sub-heading, table, figure or list. [script]
- H3 No bold text acting as a heading; use `\subsection` / `\subsubsection`. [script]
- H4 Caption case: capitalise each word except stop words (a, an, the, and, or, of, on, in, for, at, to, by,
  with, vs). [script]
- H5 Use sub-headings, not numbered lists, for paragraph-length items; remove sub-headings from GUIs, use cases and
  data dictionary tables. [judge]
- H6 No citations in headings. [script]
- H7 Consistent spacing and indentation of headings (template handles it; do not add `\vspace` or `\hspace`
  around headings). [script]

## P. Paragraphs
- P1 Body paragraphs 150–250 words and consistent in length; no paragraphs of a few lines. [script, estimate]
- P2 No bold, italic or underline inside paragraphs (allowed: table header rows, use-case table labels,
  diagram class names, as in the template). [script]
- P3 Justified text, template indentation, consistent paragraph spacing; no blank `\\`, `\newline` or
  `\vspace` padding between headings and paragraphs. [script]
- P4 Abbreviations defined once ("Precision-Recall Area Under the Curve (PR-AUC)") and used afterwards; never
  re-defined. [script]
- P5 Cite everything taken from others; no plagiarism. [judge]

## B. Bullets and lists
- B1 No bold lead-in and no colon in bullets ("**Speed:** text" is wrong). [script]
- B2 A bullet takes no more than one printed line. [pdf; source estimate]
- B3 Bullets for 1–2 line items; sub-headings for items longer than 5–6 lines. [judge]
- B4 Functional and non-functional requirements as bullets or numbered lists. [judge]

## F. Figures
- F1 Every figure has a caption, below the figure. [script]
- F2 Captions short, not starting "This figure ..."; no sub-captions or `subfigure`. [script]
- F3 Every figure referenced in the text (`\ref`). [script]
- F4 Do not force placement (`[H]`, `\FloatBarrier`); reference the figure instead. [script]
- F5 Centred, inside margins, readable text, adequate resolution, not too big or too small; resize GUIs so
  pages are not left half empty. Size with `\includegraphics[max width=\linewidth]{...}`, as F26-061 does.
  [script for size options; pdf/judge for the rest]
- F6 A figure taken from a website cites its source in the caption. [judge]
- F7 Only relevant SDG figures; SDG figure no more than about half a page. [judge]

## TB. Tables
- TB1 Every table has a caption, above the table. [script]
- TB2 Captions not starting "This table ..."; no sub-captions. [script]
- TB3 Every table referenced in the text. [script]
- TB4 Table inside the margins, bordered `|p{}|` columns with `\hline` like the template. [judge/pdf]

## R. References (IEEE)
- R1 IEEE style; author names, journal and conference names correct and complete. [judge]
- R2 Every bibliography entry is cited, and every citation resolves. [script]
- R3 Use the published journal/conference version instead of arXiv. If the paper is unpublished:
  `A. Author and B. Author, "Title," arXiv preprint, arXiv:2401.12345, 2024.` [script]
- R4 Website references carry both the link and an access date. [script]
- R5 Every entry names its journal, conference or publisher. [script]
- R6 The literature review cites each study where it is described, has a summary table, and describes at
  least 15 different studies/projects before the proposed idea. [script for counts, judge for the rest]

## C. Report-specific checks (AgriWatch)
- C1 The chapter outline in Chapter 1 matches the actual chapters (1–7, 9, 10; Chapter 8 skipped on purpose).
- C2 Numbers match the project's result files (see `CLAUDE.md` section 7, `output/decision_any.csv`,
  `docs/RESULTS_FINAL.md`).
- C3 One spelling convention (British `-ise`/`-our` or American `-ize`/`-or`), not both. [script]
- C4 No sentence repeated across sections. [script]
- C5 Built with pdfLaTeX (Times fonts, bold headings). [pdf]
- C6 No `\faizan{...}` or red `\textcolor` placeholders left in a submitted version. [script]

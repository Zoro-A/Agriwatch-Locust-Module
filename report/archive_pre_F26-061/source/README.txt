AgriWatch - Deliverable III FYP Report (R&D project) - LaTeX source (FAST-NUCES FastFyp template)

Chapters: 1 Introduction | 2 Project Vision | 3 Literature Review and Related Applications |
          4 Software Requirement Specifications | 5 Proposed Approach and Methodology |
          6 High-Level and Low-Level Design | 7 Implementation and Test Cases (ch7.tex) |
          9 Experimental Results and Discussion (ch9.tex) | 10 Conclusion and Future Work (ch10.tex)
          + Bibliography (not in the Table of Contents) + Appendices A-C
Chapter 8 of the template is not part of Deliverable III; main.tex sets the chapter counter so that the
results chapter is numbered 9, as the deliverable requires. Remove the \setcounter line if the supervisor
prefers consecutive numbering.

BUILD: pdflatex main.tex ; bibtex main ; pdflatex main.tex ; pdflatex main.tex   (Overleaf: Recompile)

FORMATTING RULES FROM THE SUPERVISOR'S FEEDBACK (keep them when editing):
  - no bold or italic text in the body (headings and captions are formatted by the template);
  - no unnumbered bold run-in headings: use \subsection / \subsubsection;
  - no empty headings: every heading is followed by at least one sentence before its first sub-heading,
    table or figure;
  - cite in the text, not in headings;
  - figures centred, never wider than the text (use \includegraphics[max width=\linewidth]{...}).

PLACEHOLDERS FOR THE CROP MODULE (Muhammad Faizan): search main.tex, ch7.tex, ch9.tex and ch10.tex for
\faizan{  . Each one prints as a red box saying what to add. Delete the \faizan{...} line once the text is
written. There are 9: literature review (more crop studies + rows in Table 3.1), Table 5.13 status (E6-E9),
Table 5.14 status (O4-O6), Section 7.8 crop implementation, crop test cases after Table 7.3, Section 9.8
crop results, Chapter 10 summary, crop conclusions, and the crop FYP-II plan (and its rows in the
schedule figure, figures_src/gantt2.tex).

GENERATED CONTENT:
  results/*.tex and Figures/ch9_*.pdf are produced by  python3 gen_ch9.py <path to locust project>
  from the locust project's output files. Do not edit those numbers by hand; rerun the script.
  testmacros.tex holds the results column of the test-case table (Table 7.3).
  Figures/tikz_*.pdf, sdg_agriwatch.pdf and gantt_fyp2.pdf are rendered from figures_src/*.tex
  (pdflatex each file and copy the PDF into Figures/).

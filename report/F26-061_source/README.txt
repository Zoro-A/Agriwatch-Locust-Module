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

UPDATE OF 6 DECEMBER 2026 (R* port into this version; locust text only, crop text unchanged):
  - Chapter 9: new Section "Locust Module: Pre-Registered Follow-Up" (Tables res_wavec, res_rule, res_rstar,
    Figure ch9_rule); the tables give mean +- sd for every model run with several seeds; R and R* are in the
    bars, the period table and the example maps (now five panels, ch9_maps_p1..p5.pdf); assessment, discussion,
    limitations and conclusion updated for the R* result.
  - Chapter 5: G, U and R in the model ladder, "Follow-Up Models", "Pre-Registered Follow-Up" (decision rule,
    Wave C grid), focal loss, training table, experiments, status, design changes and lessons.
  - Chapter 7: new files, pre-registered models, job runner and decision script, the React web prototype with
    R* (Figures/proto_webapp.png), test cases TC68-TC81 (81 test cases, 99 runs; locust tests run again on
    6 Dec 2026). Code of R in Appendix C.
  - Chapter 10, abstract, executive summary and the FYP-II schedule (figures_src/gantt2.tex) updated.
    New reference: lin2017focal.

GENERATED CONTENT:
  results/*.tex and Figures/ch9_*.pdf are produced by  python3 gen_ch9.py <path to locust project>
  from the locust project's output files (it also reads output/decision_any.csv, written by the project's
  compare_models.py, and output/tune/ for Wave C). Do not edit those numbers by hand; rerun the script.
  testmacros.tex holds the results column of the test-case table (Table 7.3).
  Figures/tikz_*.pdf, sdg_agriwatch.pdf and gantt_fyp2.pdf are rendered from figures_src/*.tex
  (pdflatex each file and copy the PDF into Figures/).

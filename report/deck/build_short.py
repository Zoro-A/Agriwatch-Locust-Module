"""Cut the full FYP deck down to a 7-10 minute talk for the FYP-I final presentation.

Brief: (1) the working prototype / experiments and results of FYP-I, (2) goals achieved and future goals of FYP-II.
Run from report/deck after build_deck.py:  python build_short.py  ->  AgriWatch_FYP1_presentation_10min.pptx
Goals wording follows report/F26-061_source/ch10.tex (Table goals_status, Section Plan for FYP-II, milestones M1-M7).
"""
import os
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))

# reuse the helpers of the full build (everything above its first slide) without re-running it
src = open(os.path.join(HERE, 'build_deck.py'), encoding='utf-8').read()
exec(src.split('# 1 Title')[0].replace("prs = Presentation(SRC)\nS = list(prs.slides)", ''))

# set after the exec, which defines its own SRC/OUT
SRC = os.path.join(HERE, 'AgriWatch_FYP_deck.pptx')
OUT = os.path.join(HERE, 'AgriWatch_FYP1_presentation_10min.pptx')

prs = Presentation(SRC)
S = list(prs.slides)

# Full-deck slide numbers (1-based) kept for the short talk, with speaker and time in seconds.
KEEP = {
    1: ('All', 15),
    4: ('Mahhee', 35),
    6: ('Mahhee', 30),
    9: ('Mahhee', 50),
    11: ('Mahhee', 35),
    13: ('Mahhee', 55),
    16: ('Mahhee', 90),
    19: ('Faizan', 40),
    20: ('Faizan', 40),
    21: ('Faizan', 40),
    22: ('Hamza', 45),
    24: ('Mahhee', 50),
    25: ('All', 60),
    27: ('All', 10),
}


def timed_notes(slide, n, text):
    who, sec = KEEP[n]
    slide.notes_slide.notes_text_frame.text = f'[{who} · about {sec} s] {text}'


# 13 Results: put the honest scope on the slide itself (the quote slide is cut) -------------------------
s = S[12]
note = next(sh for sh in s.shapes if sh.name == 'Table note')
note.text_frame.paragraphs[0].runs[0].text = (
    'Seed ensembles, any-stage target, rolling origin 2019–2020, tested once. Only R* beats persistence '
    '(Holm p < 0.001 at each horizon); the plain ConvLSTM does not.')

# 24 Takeaways -> FYP-I goals achieved (ch10 Table goals_status) -----------------------------------------
s = S[23]
set_text(shape(s, 1590), 'FYP-I: goals achieved')
for tid, did, title, desc in (
        (1591, 1592, 'Locust data', 'O1: dataset and three-valued labels, built and tested'),
        (1593, 1594, 'Locust models', 'O2–O3: baselines to R*, rolling-origin test; R* beats persistence'),
        (1595, 1596, 'Wheat', 'O4–O5: 19,919 fields scored; no verified labels yet'),
        (1597, 1598, 'Prototype', 'O7: locust web prototype running R*, shown live')):
    set_text(shape(s, tid), title)
    size_all(shape(s, tid), 18)
    set_text(shape(s, did), desc)

# 25 Next steps -> FYP-II goals (ch10 Plan for FYP-II + docs/NEXT_MODELS.md) --------------------------------
s = S[24]
set_text(shape(s, 1270), 'FYP-II goals')
for tid, did, title, desc in (
        (1271, 1272, 'Test R* wider', 'Other years and the breeding stage'),
        (1273, 1274, 'New models', 'PredRNN-v2, SimVP, LightGBM'),
        (1279, 1280, 'Ablations', 'Negative sampling, lead time, calibration'),
        (1275, 1276, 'Crop labels', 'Verified labels, then calibration'),
        (1277, 1278, 'One dashboard', 'Both modules, lead-time comparison'),
        (1281, 1282, 'Release', 'Dataset documented; final report, demo')):
    set_text(shape(s, tid), title)
    size_all(shape(s, tid), 17)
    set_text(shape(s, did), desc)

# Speaker notes with timings (total about 9 min 50 s) -----------------------------------------------------
N = {
    1: 'AgriWatch: two early-warning modules built only on free satellite and climate data. Locust module: Mahhee. '
       'Crop (wheat) module: Faizan. Then Hamza.',
    4: 'Two gaps: no open, Pakistan-specific locust risk model tested on the 2019-2020 invasion, and no public wheat '
       'health labels. Question: can free satellite and climate data flag trouble early, with no field equipment?',
    6: 'Seven objectives: O1-O3 locust, O4-O6 wheat, O7 one dashboard. We come back to these at the end to say '
       'which were achieved in FYP-I.',
    9: 'Study box: 28 x 24 cells of 0.25 degrees over Cholistan and Tharparkar. FAO records and survey absences give '
       'three-valued labels (unknown is never a negative). Inputs are MODIS and ERA5-Land anomalies in 16-day steps. '
       'Persistence (recent sightings, nothing fitted) is the bar to beat. Rolling origin: 45 forecast dates in '
       '2019-2020, each model refitted only on labels available at the time.',
    11: 'Everything was decided before the test. Mid-term: baselines and the plain ConvLSTM. 3 Nov: Waves A and B '
        'pre-registered (more seeds; ConvGRU, U-Net and R). 4 Nov: Wave C1 tunes R, M and G on 2015-2016 only. '
        '5 Nov: the frozen configs (commit 2f4c0a8) run once on 2019-2020 with 5 seeds. The decision rule (seed '
        'ensemble, paired block bootstrap against persistence, Holm over 21 comparisons) was written first, in '
        'docs/PREREGISTRATION.md, so no setting was picked by looking at test scores.',
    13: 'R* - a ConvLSTM that learns a correction on top of persistence - is the only model that passes the rule from '
        'the previous slide, at 28, 42 and 56 days (Holm p < 0.001). The plain ConvLSTM, ConvGRU and U-Net do not '
        'beat persistence. Scope: one outbreak period, any-stage target, tested once.',
    16: 'LIVE DEMO (have it open before the talk): python prototype/app.py, http://127.0.0.1:8000. Show the landing '
        'page in 15 s, then Open the forecast: pick an origin, switch 28/42/56 days, compare R* with persistence and '
        'what surveys recorded. Use replay for history: live maps before 2020-10-15 were seen in training. A research '
        'prototype, not a warning service. If the demo fails, talk over the screenshot on this slide.',
    19: 'PLACEHOLDER for Muhammad Faizan: crop method in four steps (cohort, Sentinel-2 features, peer groups, '
        'Isolation Forest). Report numbers: 19,919 wheat fields with an exclusion log.',
    20: 'PLACEHOLDER for Muhammad Faizan: crop results. Report (ch9): the ranking is stable and forms as the season '
        'goes on; peer normalisation finds injected anomalies far better than an NDVI-only rule; the Isolation Forest '
        'does not beat the simpler peer-median deviation. No claim about real stressed fields until labels are verified.',
    21: 'PLACEHOLDER for Muhammad Faizan: demo of the crop inspection tool (screenshot or live).',
    22: 'PLACEHOLDER for Hamza Hussain: his part of the project.',
    24: 'Against the objectives (goals table in report Chapter 10): O1-O3 achieved for the locust module, with R* beating '
        'persistence under the pre-registered rule; O4-O5 achieved for wheat without labels (tier 1 only); O6 '
        '(calibration) is not done because no verified labels exist yet; O7 is the locust prototype, the '
        'integrated dashboard is FYP-II.',
    25: 'FYP-II, 16 weeks, three strands. Locust: test R* outside 2019-2020 and on the breeding stage, run the N2/N3 '
        'negative-sampling ablations, lead time and calibration, and try stronger models pre-registered the same way '
        '(PredRNN-v2, SimVP/TAU, a LightGBM residual as the ablation; docs/NEXT_MODELS.md). Crop: fix peer groups, get '
        'verified labels, then calibration or Precision@k. Shared: one dashboard with both modules and a lead-time '
        'comparison, dataset documentation, final report and demo. Milestones M1 (week 4) to M7 (week 16).',
    27: 'Questions.',
}
for n, text in N.items():
    timed_notes(S[n - 1], n, text)

# Drop the slides not in KEEP --------------------------------------------------------------------------
lst = prs.slides._sldIdLst
for n, sld in enumerate(list(lst), 1):
    if n not in KEEP:
        prs.part.drop_rel(sld.rId)
        lst.remove(sld)

prs.save(OUT)
total = sum(sec for _, sec in KEEP.values())
print('wrote', OUT, f'{len(KEEP)} slides, about {total // 60} min {total % 60} s')

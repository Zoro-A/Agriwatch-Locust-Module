"""Fill the restructured Slidesgo template (structured.pptx) with the AgriWatch FYP deck.

Run from report/deck:  python build_deck.py  ->  AgriWatch_FYP_deck.pptx
Numbers come from docs/RESULTS_FINAL.md and output/decision_any.csv (Wave C, any-stage target).
Text in [square brackets] is a placeholder for Muhammad Faizan (crop module) or Hamza Hussain.
"""
import copy
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, 'img')
SHOT = os.path.join(HERE, '..', '..', '.impeccable', 'shots', 'forecast-1080.png')
SRC = os.path.join(HERE, 'structured.pptx')
OUT = os.path.join(HERE, 'AgriWatch_FYP_deck.pptx')

GREEN = RGBColor(0x5E, 0x8C, 0x6A)
INK = RGBColor(0x4A, 0x3F, 0x35)

prs = Presentation(SRC)
S = list(prs.slides)


def shape(slide, sid):
    for s in slide.shapes:
        if s.shape_id == sid:
            return s
    raise KeyError(sid)


def remove(slide, *ids):
    for sid in ids:
        el = shape(slide, sid)._element
        el.getparent().remove(el)


def _run_from(p):
    """First run of paragraph p, creating one from endParaRPr if the paragraph is empty."""
    r = p.find(qn('a:r'))
    if r is not None:
        return r
    r = p.makeelement(qn('a:r'), {})
    end = p.find(qn('a:endParaRPr'))
    rpr = copy.deepcopy(end) if end is not None else p.makeelement(qn('a:rPr'), {})
    rpr.tag = qn('a:rPr')
    r.append(rpr)
    t = r.makeelement(qn('a:t'), {})
    r.append(t)
    if end is not None:
        end.addprevious(r)
    else:
        p.append(r)
    return r


def set_text(obj, lines, tmpl_index=0):
    """Replace the text of a shape or text frame, one paragraph per line, keeping the template's run style.

    A line may be a string or a list of (text, opts) segments; opts may hold bold, color (RGBColor), size (pt).
    """
    tf = obj.text_frame if hasattr(obj, 'text_frame') else obj
    body = tf._txBody
    paras = body.findall(qn('a:p'))
    tmpl = copy.deepcopy(paras[min(tmpl_index, len(paras) - 1)])
    for p in paras:
        body.remove(p)
    if isinstance(lines, str):
        lines = [lines]
    for line in lines:
        p = copy.deepcopy(tmpl)
        base = copy.deepcopy(_run_from(p))
        for el in list(p):
            if el.tag in (qn('a:r'), qn('a:br'), qn('a:fld')):
                p.remove(el)
        segs = [(line, {})] if isinstance(line, str) else line
        anchor = p.find(qn('a:endParaRPr'))
        for text, opts in segs:
            r = copy.deepcopy(base)
            r.find(qn('a:t')).text = text
            rpr = r.find(qn('a:rPr'))
            if rpr is None:
                rpr = r.makeelement(qn('a:rPr'), {'lang': 'en'})
                r.insert(0, rpr)
            if opts.get('bold'):
                rpr.set('b', '1')
            if 'size' in opts:
                rpr.set('sz', str(int(opts['size'] * 100)))
            if 'color' in opts:
                for f in rpr.findall(qn('a:solidFill')):
                    rpr.remove(f)
                fill = rpr.makeelement(qn('a:solidFill'), {})
                clr = fill.makeelement(qn('a:srgbClr'), {'val': str(opts['color'])})
                fill.append(clr)
                rpr.insert(0, fill)
            if anchor is not None:
                anchor.addprevious(r)
            else:
                p.append(r)
        body.append(p)


def size_all(obj, pt):
    tf = obj.text_frame if hasattr(obj, 'text_frame') else obj
    for p in tf.paragraphs:
        for r in p.runs:
            r.font.size = Pt(pt)


def replace_picture(slide, sid, path, focus_x=0.5):
    """Swap the image of a picture shape, cropping it to the frame's aspect ratio."""
    pic = shape(slide, sid)
    _, rid = pic.part.get_or_add_image_part(path)
    pic._element.blipFill.find(qn('a:blip')).set(qn('r:embed'), rid)
    w, h = Image.open(path).size
    frame = pic.width / pic.height
    img = w / h
    pic.crop_left = pic.crop_right = pic.crop_top = pic.crop_bottom = 0
    if img > frame:
        cut = 1 - frame / img
        pic.crop_left, pic.crop_right = cut * focus_x, cut * (1 - focus_x)
    elif img < frame:
        cut = 1 - img / frame
        pic.crop_top, pic.crop_bottom = cut * 0.5, cut * 0.5


def add_picture_fit(slide, path, x, y, w, h, name):
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    pic = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
    pic.name = name
    return pic


def placeholder_box(slide, x, y, w, h, text, name):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.name = name
    box.adjustments[0] = 0.08
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    box.line.color.rgb = GREEN
    box.line.width = Pt(1.5)
    box.line.dash_style = MSO_LINE.DASH
    box.shadow.inherit = False
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.size = Pt(14)
    r.font.color.rgb = GREEN
    r.font.name = 'Open Sans'
    return box


def strip_table_slide(slide):
    """Template 'Table' slide -> title-only slide: drop table, dots, legend and row lines."""
    remove(slide, 1326, 1322, 1323, 1324, 1327, 1328, 1329, 1330, 1331, 1332, 1333, 1334,
           1335, 1336, 1337, 1340, 1343, 1346, 1349)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# 1 Title -----------------------------------------------------------------------------------------
s = S[0]
t = shape(s, 882)
t.top, t.height = Inches(0.62), Inches(1.45)
set_text(t, 'AgriWatch')
sub = shape(s, 883)
sub.left, sub.top, sub.width, sub.height = Inches(4.55), Inches(2.05), Inches(4.69), Inches(1.75)
set_text(sub, [
    'Early warning for desert locusts and wheat from free satellite data',
    [('Mahhee Ibn Ahmar Bukhari · Muhammad Faizan · Hamza Hussain', {'bold': True})],
    'Supervisor: Ms. Umm e Amarrah',
    'FYP F26-061 · FAST NUCES Lahore',
])
size_all(sub, 12)
notes(s, 'AgriWatch: two early-warning modules built only on free satellite and climate data. '
         'Locust module: Mahhee. Crop (wheat) module: Faizan. Hamza: see his slide.')

# 2 Contents --------------------------------------------------------------------------------------
s = S[1]
set_text(shape(s, 960), 'Contents')
for tid, did, title, desc in ((961, 959, 'Background', 'The problem, the framework and our objectives'),
                              (962, 963, 'Locusts', 'Data, models, pre-registered results, prototype'),
                              (964, 965, 'Wheat', 'Wheat field abnormality screening'),
                              (966, 967, 'Conclusions', 'What we found and the models we try next')):
    set_text(shape(s, tid), title)
    set_text(shape(s, did), desc)

# 3, 7, 17, 23 Section headers ----------------------------------------------------------------------
for idx, num, title, subtitle in ((2, '01', 'Background', 'The problem and the AgriWatch framework'),
                                  (6, '02', 'Locust module', 'Risk maps 28, 42 and 56 days ahead'),
                                  (16, '03', 'Crop module', '[Faizan: one-line subtitle for the wheat module]'),
                                  (22, '04', 'Conclusions', 'What we found and what comes next')):
    s = S[idx]
    for sid in (1039, 1041):
        shp = shape(s, sid)
        shp.left, shp.width = Inches(1.2), Inches(7.6)
    set_text(shape(s, 1040), num)
    set_text(shape(s, 1039), title)
    set_text(shape(s, 1041), subtitle)

# 4 Problem ---------------------------------------------------------------------------------------
s = S[3]
set_text(shape(s, 980), 'The problem')
set_text(shape(s, 981), [
    'Locust warning in Pakistan still rests on ground surveys and FAO bulletins; we found no open, '
    'Pakistan-specific risk model tested on the 2019–2020 invasion.',
    'Wheat health labels are not public.',
    'Can free satellite and climate data flag trouble early, with no field equipment?',
])
size_all(shape(s, 981), 13)
notes(s, 'Problem statement from Chapter 1 of the report. Keep it to the two gaps: no open Pakistan-specific '
         'locust risk model tested on 2019-2020, and no public wheat health labels.')

# 5 Framework figure --------------------------------------------------------------------------------
s = S[4]
strip_table_slide(s)
set_text(shape(s, 1325), 'AgriWatch at a glance')
add_picture_fit(s, os.path.join(IMG, 'tikz_06.png'), 1.6, 1.3, 6.8, 3.7, 'Framework figure')
notes(s, 'One shared principle: compare each cell or field with what is expected for its season. '
         'Left: locust module (supervised, rolling-origin evaluation). Right: crop module (unsupervised anomaly score).')

# 6 Objectives ------------------------------------------------------------------------------------
s = S[5]
set_text(shape(s, 1074), 'Objectives')
for tid, did, title, desc in (
        (1075, 1076, 'Locust risk', 'O1–O3: dataset, models, leakage-safe test on 2019–2020'),
        (1077, 1078, 'Wheat health', 'O4–O6: field cohort, anomaly scores, calibration'),
        (1079, 1080, 'One dashboard', 'O7: both modules together for one study region')):
    set_text(shape(s, tid), title)
    set_text(shape(s, did), desc)

# 8 Study area and data ------------------------------------------------------------------------------
s = S[7]
set_text(shape(s, 1474), 'Study area and data')
remove(s, 1475, 1499, 1507, 1515, 1520, 1525, 1530)
add_picture_fit(s, os.path.join(IMG, 'fao_study_box_map.png'), 0.7, 1.2, 4.9, 3.75, 'Study box map')
set_text(shape(s, 1482), 'Study box')
set_text(shape(s, 1483), '28 × 24 cells of 0.25° (24–31°N, 68–74°E): Cholistan, Tharparkar and part of Rajasthan')
set_text(shape(s, 1484), 'Data')
set_text(shape(s, 1485), 'FAO locust records and survey absences; MODIS NDVI and water index; ERA5-Land weather')
notes(s, 'FAO catalogue aggregated by cell and date: 10,364 positive cell-dates, 56,795 survey-confirmed absences. '
         'MODIS MOD13Q1 and ERA5-Land as anomalies against a 2001-2019 climatology.')

# 9 Pipeline ---------------------------------------------------------------------------------------
s = S[8]
set_text(shape(s, 1093), 'The locust pipeline')
for tid, did, title, desc in (
        (1096, 1095, 'Data', 'Satellite and climate anomalies, 16-day steps'),
        (1098, 1097, 'Labels', 'Positive, negative or unknown; unknown is never a negative'),
        (1100, 1099, 'Models', 'Baseline ladder, ConvLSTM family and R*'),
        (1102, 1101, 'Evaluation', 'Rolling origin: 45 forecast dates in 2019–2020, past labels only')):
    set_text(shape(s, tid), title)
    set_text(shape(s, did), desc)
notes(s, 'Three-valued labels: about 12% of cell-samples have a known label. Rolling origin: refit every 6 origins '
         'with labels whose target windows had ended by the cut-off; each origin scored once.')

# 10 Models ----------------------------------------------------------------------------------------
s = S[9]
set_text(shape(s, 1270), 'Models compared')
for tid, did, title, desc in (
        (1271, 1272, 'Prior, logistic', 'Environment-only baselines'),
        (1273, 1274, 'Tree ensembles', 'Random forest, LightGBM, with sightings'),
        (1279, 1280, 'Persistence', 'Recent sightings, decayed; nothing fitted'),
        (1275, 1276, 'Per-cell LSTM', 'Time only, no neighbouring cells'),
        (1277, 1278, 'ConvLSTM', 'Space and time together (Shi et al. 2015)'),
        (1281, 1282, 'R*', 'ConvLSTM that corrects persistence')):
    set_text(shape(s, tid), title)
    size_all(shape(s, tid), 17)
    set_text(shape(s, did), desc)
notes(s, 'Persistence is the bar to beat. R* = sigmoid(a * logit(persistence) + b + ConvLSTM correction): '
         'the network learns only what persistence gets wrong.')

# 11 Pre-registered timeline -----------------------------------------------------------------------------
s = S[10]
set_text(shape(s, 1189), 'Decided in advance')
tb = shape(s, 1188).table
for c, txt in enumerate(('Develop', 'Pre-register', 'Tune', 'Test')):
    set_text(tb.cell(0, c), txt)
    size_all(tb.cell(0, c), 13)
rows = (('Mid-term: baselines and plain ConvLSTM', 'Mid-term'),
        ('Waves A, B: more seeds; ConvGRU, U-Net, R', '3 Nov'),
        ('Wave C1: tune R, M, G on 2015–2016 only', '4 Nov'),
        ('Wave C2: frozen configs, 2019–2020, 5 seeds', '5 Nov'))
for r, (desc, lab) in enumerate(rows, 1):
    set_text(tb.cell(r, 0), desc)
    set_text(tb.cell(r, 4), lab)
    size_all(tb.cell(r, 4), 13)
x0 = tb_left = shape(s, 1188).left
colw = [c.width for c in tb.columns]
for k, bar in enumerate((1194, 1195, 1196, 1197)):
    b = shape(s, bar)
    right = x0 + sum(colw[:k + 1]) - Inches(0.15)
    b.left = Inches(0.86)
    b.width = right - b.left
notes(s, 'Decision rule written before any test run (docs/PREREGISTRATION.md): seed ensemble, paired block bootstrap '
         'against persistence, Holm correction over 21 comparisons. Configs frozen in commit 2f4c0a8 before the test.')

# 12 Big number -------------------------------------------------------------------------------------
s = S[11]
set_text(shape(s, 1369), '0.604')
set_text(shape(s, 1370), 'PR-AUC of R* at 28 days, against 0.526 for persistence (chance 0.371)')
notes(s, 'PR-AUC on known cells, pooled over the 45 rolling origins; chance equals prevalence. '
         'R* is the 5-seed ensemble of the tuned persistence-residual ConvLSTM.')

# 13 Results table ----------------------------------------------------------------------------------
s = S[12]
remove(s, 1322, 1323, 1324, 1327, 1328, 1329, 1330, 1331, 1332, 1333, 1334, 1335, 1336, 1337, 1340, 1343, 1346, 1349)
set_text(shape(s, 1325), 'R* against persistence')
tb = shape(s, 1326).table
for c, txt in enumerate(('PR-AUC', '28 d', '42 d', '56 d', 'Δ 56 d', 'Holm p')):
    set_text(tb.cell(0, c), txt)
    size_all(tb.cell(0, c), 15)
tb.rows[0].height = Inches(0.6)
data = (('R* (tuned, 5 seeds)', '0.604', '0.576', '0.551', '+0.121', '<0.001'),
        ('Persistence', '0.526', '0.470', '0.430', '—', '—'),
        ('G* ConvGRU', '0.493', '0.471', '0.476', '+0.047', '≥0.885'),
        ('M* ConvLSTM', '0.432', '0.453', '0.468', '+0.039', '1.000'))
for r, row in enumerate(data, 1):
    for c, txt in enumerate(row):
        set_text(tb.cell(r, c), [[(txt, {'bold': r == 1, 'size': 14,
                                         **({'color': GREEN} if r == 1 else {})})]])
        tb.rows[r].height = Inches(0.5)
note = s.shapes.add_textbox(Inches(0.99), Inches(4.3), Inches(8.2), Inches(0.35))
note.name = 'Table note'
note.text_frame.word_wrap = True
rr = note.text_frame.paragraphs[0].add_run()
rr.text = ('Seed ensembles, any-stage target, rolling origin 2019–2020. R* beats persistence at all three horizons '
           '(Holm p < 0.001 each); G* and M* do not.')
rr.font.size = Pt(10)
rr.font.color.rgb = INK
rr.font.name = 'Open Sans'
notes(s, 'Holm p is the most significant horizon for G* and M*; none passes. Delta shown is the ensemble difference '
         'at 56 days; at 28 and 42 days R* leads by +0.077 and +0.106.')

# 14 Every model vs persistence ------------------------------------------------------------------------
s = S[13]
strip_table_slide(s)
set_text(shape(s, 1325), 'Gain over persistence')
add_picture_fit(s, os.path.join(IMG, 'ch9_rule.png'), 0.75, 1.15, 8.5, 3.55, 'Rule figure')
cap = s.shapes.add_textbox(Inches(0.9), Inches(4.68), Inches(8.2), Inches(0.35))
cap.name = 'Figure note'
cap.text_frame.word_wrap = True
rr = cap.text_frame.paragraphs[0].add_run()
rr.text = 'Filled markers pass the pre-registered rule. Only R* passes, at every horizon.'
rr.font.size = Pt(10)
rr.font.color.rgb = INK
rr.font.name = 'Open Sans'
notes(s, 'Ensemble PR-AUC minus persistence with 95% block-bootstrap intervals. The plain ConvLSTM (M) does not beat '
         'persistence; R under default settings was promising but did not pass Holm.')

# 15 Honest limits (quote) ------------------------------------------------------------------------------
s = S[14]
set_text(shape(s, 1018), '“R* is a learned correction on top of persistence, tested once on one outbreak period, '
                         'for the any-stage target only.”')
set_text(shape(s, 1017), '—What we can claim')
notes(s, 'Not a claim about quiet years, the breeding stage, or operational use. The plain ConvLSTM did not beat '
         'persistence. Bootstrap intervals are wide because positives are few.')

# 16 Prototype ----------------------------------------------------------------------------------------
s = S[15]
shape(s, 1661).width = Inches(3.4)
shape(s, 1662).width = Inches(3.1)
set_text(shape(s, 1661), 'Prototype')
set_text(shape(s, 1662), 'R* risk maps beside persistence and what surveys recorded, plus inputs, what-if and '
                         'backtest views. A research prototype, not a warning service.')
replace_picture(s, 1668, SHOT, focus_x=0.35)
notes(s, 'Live demo: python prototype/app.py, then open http://127.0.0.1:8000. Use replay mode for honest history: '
         'live maps before 2020-10-15 were seen in training.')

# 18-21 Faizan placeholders ------------------------------------------------------------------------------
s = S[17]
set_text(shape(s, 980), '[Faizan: crop problem]')
set_text(shape(s, 981), '[Faizan: the wheat-health problem, the cohort and the Sentinel-2 data, in two or three '
                        'short sentences]')
notes(s, 'PLACEHOLDER for Muhammad Faizan (crop module).')

s = S[18]
set_text(shape(s, 1214), '[Faizan: crop method]')
for tid, did, k in ((1251, 1250, 1), (1255, 1254, 2), (1257, 1256, 3), (1253, 1252, 4)):
    set_text(shape(s, tid), f'[Step {k}]')
    set_text(shape(s, did), '[Faizan: one line]')
notes(s, 'PLACEHOLDER for Muhammad Faizan (crop module): four method steps.')

s = S[19]
strip_table_slide(s)
set_text(shape(s, 1325), '[Faizan: crop results]')
placeholder_box(s, 1.2, 1.3, 7.6, 3.4, '[Faizan: results figure or table for the crop module]', 'Faizan placeholder')
notes(s, 'PLACEHOLDER for Muhammad Faizan (crop module): results.')

s = S[20]
shape(s, 1661).width = Inches(3.4)
set_text(shape(s, 1661), '[Faizan: demo]')
size_all(shape(s, 1661), 26)
set_text(shape(s, 1662), '[Faizan: replace the picture with a screenshot of the crop tool and add one line on it]')
notes(s, 'PLACEHOLDER for Muhammad Faizan (crop module): demo screenshot.')

# 22 Hamza placeholder ------------------------------------------------------------------------------------
s = S[21]
set_text(shape(s, 1135), '[Hamza: slide title]')
set_text(shape(s, 1137), '[Point 1]')
set_text(shape(s, 1139), '[Hamza: two or three lines on his part of the project]')
set_text(shape(s, 1136), '[Point 2]')
set_text(shape(s, 1138), '[Hamza: two or three lines]')
notes(s, 'PLACEHOLDER for Hamza Hussain.')

# 24 Conclusions and future work -----------------------------------------------------------------------------
s = S[23]
set_text(shape(s, 1590), 'Takeaways')
for tid, did, title, desc in (
        (1591, 1592, 'R* wins', 'Only model to pass the pre-registered rule, at all three horizons'),
        (1593, 1594, 'Limits', 'One outbreak period, any stage; plain ConvLSTM did not win'),
        (1595, 1596, 'Wider tests', 'Other years and the breeding stage, in FYP-II'),
        (1597, 1598, 'Dashboard', 'Locust and crop modules together, with lead times')):
    set_text(shape(s, tid), title)
    size_all(shape(s, tid), 18)
    set_text(shape(s, did), desc)
notes(s, 'Contribution: the open dataset and pipeline, three-valued labels, leakage-safe rolling-origin evaluation, '
         'and a pre-registered test. [Faizan: add the crop-module conclusion if it should appear here.]')

# 25 Next steps (duplicate of the models layout; plan in docs/NEXT_MODELS.md) ---------------------------------
s = S[24]
set_text(shape(s, 1270), 'Next steps: models to try')
for tid, did, title, desc in (
        (1271, 1272, 'PredRNN-v2', 'ConvLSTM successor, same residual'),
        (1273, 1274, 'SimVP / TAU', 'Simple convolutional cores, quick to tune'),
        (1279, 1280, 'LightGBM', 'Ablation: the design or the network?'),
        (1275, 1276, 'Earthformer', 'Space-time transformer (stretch)'),
        (1277, 1278, '2021–2025 test', 'New inputs; years no model has seen'),
        (1281, 1282, 'Same rules', 'Pre-register, tune 2015–16, test once')):
    set_text(shape(s, tid), title)
    size_all(shape(s, tid), 17)
    set_text(shape(s, did), desc)
notes(s, 'Keep what made R* work (a learned correction on top of persistence) and try stronger cores: PredRNN-v2, '
         'SimVP/TAU and, as a stretch, Earthformer. A LightGBM residual shows whether the gain comes from the design '
         'or from the ConvLSTM. Inputs end in 2020; extracting 2021-2025 gives a test period no model has seen '
         '(FAO records run to July 2025). Every model is pre-registered, tuned on 2015-2016 only and tested once; '
         'a model that fails the rule is reported as failing. Prithvi fine-tuning is a further stretch goal. '
         'Details: docs/NEXT_MODELS.md.')

# 26 References -----------------------------------------------------------------------------------------
s = S[25]
set_text(shape(s, 1645), 'Key references')
set_text(shape(s, 1646), [
    'Shi et al. (2015). Convolutional LSTM network. NeurIPS',
    'Yusuf et al. (2024). Predicting desert locust breeding grounds in Africa. arXiv:2403.06860',
    'Kimathi et al. (2020). Breeding regions of the desert locust in East Africa. Scientific Reports',
    'Ellenburg et al. (2021). Detecting desert locust breeding grounds. Remote Sensing',
    'Khan et al. (2024). LocustLens. PeerJ Computer Science',
])
size_all(shape(s, 1646), 12)

# 27 Thanks (Slidesgo attribution stays) ---------------------------------------------------------------------
s = S[26]
remove(s, 1713, 1716, 1720, 1721)  # social-media icons
shape(s, 1693).top = Inches(1.5)
set_text(shape(s, 1693), [
    'Do you have any questions?',
    'AgriWatch · FYP F26-061',
    'FAST NUCES Lahore',
    'Supervisor: Ms. Umm e Amarrah',
], tmpl_index=1)

prs.save(OUT)
print('wrote', OUT)

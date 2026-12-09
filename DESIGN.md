---
name: AgriWatch Locust Risk Atlas
description: Desert-locust presence-risk forecasts read as matched scene plates on a light atlas board.
colors:
  atlas-board: "#e6e9ec"
  atlas-board-deep: "#dadee3"
  plate-white: "#ffffff"
  ink: "#0d1217"
  ink-soft: "#2f3943"
  ink-muted: "#505b66"
  keyline-faint: "#c3c9cf"
  keyline-mid: "#9aa3ac"
  band-ink: "#f2f4f6"
  band-dim: "#a7b1bb"
  rstar-ultramarine: "#2337c6"
  rstar-deep: "#1b2a9e"
  rstar-wash: "#dfe3fb"
  rstar-pale: "#a9b6ff"
  confirmed-green: "#116534"
  caution-wash: "#fff0c7"
  caution-ink: "#5f3c00"
  caution-rule: "#c99a2e"
  risk-low: "#fef0d9"
  risk-guarded: "#fdcc8a"
  risk-elevated: "#fc8d59"
  risk-high: "#e34a33"
  risk-very-high: "#b30000"
  outcome-unknown: "#e6e9ee"
  outcome-none: "#a8dcc2"
  outcome-locust: "#1f2937"
typography:
  display:
    fontFamily: "'Archivo Variable', 'Arial Narrow', system-ui, sans-serif"
    fontSize: "clamp(30px, 2.6vw, 44px)"
    fontWeight: 750
    lineHeight: 1.02
    letterSpacing: "-0.01em"
    fontVariation: "'wdth' 125"
  figure:
    fontFamily: "'Archivo Variable', 'Arial Narrow', system-ui, sans-serif"
    fontSize: "38px"
    fontWeight: 750
    lineHeight: 1.05
    fontFeature: "'tnum'"
    fontVariation: "'wdth' 112"
  headline:
    fontFamily: "'Archivo Variable', 'Arial Narrow', system-ui, sans-serif"
    fontSize: "27px"
    fontWeight: 700
    letterSpacing: "-0.01em"
    fontVariation: "'wdth' 112"
  title:
    fontFamily: "'Archivo Variable', 'Arial Narrow', system-ui, sans-serif"
    fontSize: "21px"
    fontWeight: 750
    lineHeight: 1.1
    fontVariation: "'wdth' 112"
  readout:
    fontFamily: "'Archivo Variable', system-ui, sans-serif"
    fontSize: "clamp(21px, 1.7vw, 27px)"
    fontWeight: 500
    lineHeight: 1.3
  body:
    fontFamily: "'Archivo Variable', system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.5
  body-small:
    fontFamily: "'Archivo Variable', system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "'JetBrains Mono Variable', ui-monospace, monospace"
    fontSize: "13px"
    fontWeight: 500
    letterSpacing: "0.08em"
  data:
    fontFamily: "'JetBrains Mono Variable', ui-monospace, monospace"
    fontSize: "15px"
    fontWeight: 600
    fontFeature: "'zero'"
rounded:
  none: "0px"
  keycap: "3px"
spacing:
  gutter: "clamp(18px, 2.4vw, 40px)"
  inline: "14px"
  panel-gap: "18px"
  plate-gap: "20px"
  scene-gap: "22px"
  section: "40px"
  band-height: "68px"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.plate-white}"
    rounded: "{rounded.none}"
    padding: "9px 16px"
    typography: "{typography.body-small}"
  button-primary-hover:
    backgroundColor: "#26303a"
  button-ghost:
    backgroundColor: "{colors.plate-white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "9px 16px"
  button-ghost-hover:
    backgroundColor: "{colors.atlas-board}"
  segment:
    backgroundColor: "{colors.plate-white}"
    textColor: "{colors.ink-soft}"
    rounded: "{rounded.none}"
    padding: "9px 16px"
  segment-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.plate-white}"
  nav-item:
    textColor: "{colors.band-dim}"
    rounded: "{rounded.none}"
    padding: "0 14px"
  nav-item-active:
    backgroundColor: "{colors.atlas-board}"
    textColor: "{colors.ink}"
  scene-plate:
    backgroundColor: "{colors.plate-white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "18px 18px 14px"
  panel:
    backgroundColor: "{colors.plate-white}"
    rounded: "{rounded.none}"
    padding: "18px 20px"
  pill:
    backgroundColor: "{colors.plate-white}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "4px 10px"
  pill-caution:
    backgroundColor: "{colors.caution-wash}"
    textColor: "{colors.caution-ink}"
  chip:
    backgroundColor: "{colors.plate-white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "6px 12px"
---

# Design System: AgriWatch Locust Risk Atlas

## Overview

**Creative North Star: "The Satellite Scene Atlas"**

Every forecast is an acquired scene filed in a remote-sensing atlas. The page is a cool grey atlas board under room light; on it sit white plates bounded by a single ink keyline, the scene plates carrying printer's crop marks at their corners. A black product-header band runs across the top like the masthead of an atlas sheet. Plates are lettered a, b, c and read side by side, never as a dashboard of cards: the model, the rule it must beat, and what was recorded.

The system is built for a projector with the lights on and a panel several metres back. Contrast is ink on white, type is large (17px body, 44px titles at desktop), and colour carries meaning, not decoration. Ultramarine marks R*. The warm OrRd risk classes are the only warm colour on a forecast plate. Everything else is ink, grey and white. Scene metadata (dates, horizons, grid, coordinates) is set in a monospace, so it reads like the header of a satellite product.

Depth is printed, not lit. Where something rises (a callout, a tooltip, the model card) it casts a hard, unblurred offset shadow, like a sheet laid over another sheet.

**Key Characteristics:**
- A light atlas board with white plates, a 1px ink keyline and square corners.
- Crop marks on scene plates; plates lettered a/b/c in a small ink-bordered box.
- A black header band; the active tool tab is cut out of it in the board colour.
- Archivo at expanded width for titles and figures, normal width for reading; JetBrains Mono for all metadata.
- One reserved accent (ultramarine for R*) and one warm scale (risk classes).
- One signature motion: a scan line sweeps each new scene.

## Colors

A cool, near-neutral board-and-ink palette with one reserved blue for the model and one warm sequential scale for risk.

### Primary
- **R\* Ultramarine** (rstar-ultramarine): R* and nothing else at full strength: the R* plate title and plate letter, R* numbers in the readout and study result, the R* line and dots in charts, the R* bar in the model comparison, the model cut-off tick on the scrubber, the scan line on the R* plate. It is also the 3px keyboard focus ring.
- **R\* Deep** (rstar-deep): R* text where the full ultramarine is too bright on white: pooled R* figures in the Backtest metrics, model-card emphasis, numbered findings.
- **R\* Wash** (rstar-wash): the selected or hovered row in index tables, and the hard offset shadow behind the dark (R*-statement) callout.
- **R\* Pale** (rstar-pale): ultramarine as it reads on the black band: the brand-mark cells, model-chip hover border, and coordinate lines in the ink tooltip.

### Secondary
- **Risk classes, OrRd 5-class** (risk-low → risk-very-high): the five labelled risk classes (< 0.10, 0.10–0.25, 0.25–0.50, 0.50–0.75, ≥ 0.75) on every risk plate, thumbnail and legend. The direction contract named this YlOrRd; the shipped values are the ColorBrewer OrRd 5-class set. Alternative map styles (smooth heat, blues, greyscale print) exist for the session only; the demo always opens on the classes.

### Tertiary
- **Outcome tones** (outcome-locust, outcome-none, outcome-unknown): the recorded-outcome plate and every outcome swatch. Locust recorded is near-black, survey found none is a pale sea green, unknown is board grey with a faint diagonal hatch and is never scored.
- **Confirmed Green** (confirmed-green): "passes the pre-registered rule" ticks and positive deltas only.
- **Caution** (caution-wash, caution-ink, caution-rule): training-overlap warnings, the "not a fair test" flag and error callouts. The one warm wash allowed in the interface chrome, because a caution must stay visible.

### Neutral
- **Atlas Board** (atlas-board): the page background and the active tab cut into the band.
- **Board Deep** (atlas-board-deep): empty tracks of bar meters, chart gridlines, the chance-level columns.
- **Plate White** (plate-white): every plate, panel, table background and ghost control.
- **Ink** (ink): text, keylines, the header band, the persistence rule in every chart, selected segments, primary buttons.
- **Ink Soft / Ink Muted** (ink-soft, ink-muted): body prose and secondary text; sub-captions, axis labels and eyebrows.
- **Keyline Faint / Mid** (keyline-faint, keyline-mid): table row rules and plate footers; scrubber ticks and finding dividers.
- **Band Ink / Band Dim** (band-ink, band-dim): text on the black band, active and resting.

### Named Rules
**The Reserved Ultramarine Rule.** Full-strength ultramarine belongs to R*. Other models, including the other neural networks, are drawn in greys; persistence is ink. If a new element is blue, it must be R* or the focus ring.

**The Persistence Is Ink Rule.** The rule to beat is always drawn in ink: the black bar, the solid vertical line, the thick black series. The viewer learns one pairing, blue against black.

**The Warm Means Risk Rule.** On a forecast plate and in the interface chrome, warm colour means locust risk (plus the caution wash for warnings). Input-anomaly fields are diverging scales with their own native warm ends (dry brown, warm temperature, risk increase) and are exempt; they are never placed in a risk legend.

## Typography

**Display Font:** Archivo Variable (with Arial Narrow, system-ui)
**Body Font:** Archivo Variable (with system-ui)
**Label/Mono Font:** JetBrains Mono Variable (with ui-monospace), slashed zero on

**Character:** One grotesque used at two widths. Expanded Archivo (125% for page titles and the brand, 112% for plate titles and figures) gives the atlas-sheet headline; normal-width Archivo carries reading text. The mono is the voice of the instrument: dates, coordinates, grid, column heads.

### Hierarchy
- **Display** (750, clamp(30px, 2.6vw, 44px), 1.02, 125% width): one per screen, the tool title ("Desert locust risk, 28 days ahead").
- **Figure** (700–750, 38–46px, 112% width, tabular): headline numbers in metric strips and stats; the study result uses 30px.
- **Headline** (700, 27px, 112% width): section titles and the model card title.
- **Title** (750, 21–23px, 112% width): plate titles (23px) and panel/card titles (21px).
- **Readout** (500, clamp(21px, 1.7vw, 27px), 1.3, balanced): the one-sentence readout under the scrubber; numbers in it are 750 and R* numbers are ultramarine.
- **Body** (400, 17px, 1.5): prose capped at 70–74ch; ledes 18px.
- **Body small** (400, 15–15.5px): sub-captions, legends, notes, table cells.
- **Label** (mono 500, 11.5–13px, 0.06–0.1em, uppercase): eyebrows, table heads, meta-strip keys.
- **Data** (mono 600, 15px): meta-strip values; 12.5px for plate footers, axis ticks and scrubber ends.

### Named Rules
**The Two Widths Rule.** Titles and figures are expanded; anything read as a sentence is normal width. Below 560px the title drops to normal width at 28px.

**The Metadata Is Mono Rule.** If it is a date, a coordinate, a grid size, a count of seeds or a column head, set it in the mono. Prose stays in Archivo.

## Layout

A full-width black band (68px, sticky) over a board with responsive side gutters (clamp(18px, 2.4vw, 40px)) and a 1680px content cap. Screens open with a title block ruled off in ink, then a sticky origin bar (the scrubber plate plus horizon segments and status pills), then the content. On the Forecast screen the first viewport is: title with the pooled test result on the same line, a mono metadata strip ruled top and bottom in ink, the scrubber, the readout sentence, then three equal plates (gap 22px). Plate height follows width (28 × 24 cells) and is capped so a whole plate fits one projector screen.

Rhythm: 40px between sections, 20px between plates in grids, 18px between panels, 14px between inline controls. The panels row below the plates is three columns (1.05 / 1.1 / 1.25), two at 1500px, one at 1100px. The plates stack to one column at 900px, where the model chip leaves the band. Nav labels shorten at 1400px and become numbers only at 760px. Tool switching is keyboard 1–6.

## Elevation & Depth

Flat by default: plates sit on the board with a keyline, not a shadow. Depth appears only as a hard, unblurred offset shadow, the look of one printed sheet laid on another.

### Shadow Vocabulary
- **Statement offset** (`box-shadow: 6px 6px 0 var(--accent-soft)`): the dark R* statement callout only.
- **Tooltip offset** (`box-shadow: 4px 4px 0 rgba(13, 18, 23, 0.18)`): the ink map tooltip.
- **Modal offset** (`box-shadow: 10px 10px 0 rgba(13, 18, 23, 0.35)`): the model card over a 60% ink scrim.

### Named Rules
**The Printed Depth Rule.** No blur radius, ever. If something must rise, offset a solid shadow down and right.

## Shapes

Square corners throughout (0px): plates, panels, buttons, segments, chips, pills, the slider thumb, map cells. The only rounding is a 3px keycap radius on the nav tool numbers and keyboard hints, which are drawn as keys. Borders are 1px ink keylines; table heads take a 1.5px ink rule and stat blocks a 2px ink top rule. Scene plates carry crop marks: four 9px L-shaped ink ticks set 9px outside each corner (5px on phones). Empty states use a 1px dashed ink-muted border.

## Components

### Buttons
Blunt and printed.
- **Shape:** square (0px).
- **Primary:** ink fill, white text, 600 weight, 9px 16px, 15.5px.
- **Hover / Focus:** fill lightens to #26303a; press nudges down 1px; focus is the 3px ultramarine ring offset 2px.
- **Ghost:** white fill, ink text and keyline; hover fills with the board grey. Used for Play/Pause and row actions.

### Segmented controls
The band-select strip for mode, horizon and target.
- **Style:** white strip, 1px ink border, ink dividers between options, 600 weight.
- **State:** selected option is filled ink with white text; hover fills board grey.

### Pills and chips
- **Pills:** mono uppercase status tags on white with an ink keyline (Out-of-sample forecast in a green variant, Seen in training in caution, Final model in solid ink).
- **Chips:** square, ink keyline, 6px 12px; hover board grey, press scales to 0.97. Used for what-if presets.

### Cards / Containers
- **Corner Style:** square.
- **Background:** plate white on the board.
- **Shadow Strategy:** none at rest (see Elevation).
- **Border:** 1px ink keyline.
- **Internal Padding:** panels 18px 20px; cards 22px 24px; scene plates 18px 18px 14px.

### Inputs / Fields
- **Range slider:** a 3px ink track with a square ink thumb (14 × 24) inside a white gap and an ink ring; the thumb widens on press. Ticks mark each origin; the model cut-off tick is ultramarine.
- **Select and checkbox:** square ink-bordered select on white; checkboxes take ink as accent colour.

### Navigation
Tabs in the black band: band-dim label with a mono number in a 3px keycap. Hover brightens to band ink over a 6% white wash. The active tab is cut out of the band in the board colour with ink text, so the band and the board read as one sheet. The R* model chip sits at the right of the band and opens the model card.

### Scene Plate (signature)
A white plate with crop marks, a lettered plate id (a/b/c) in a 24px ink-bordered square, an expanded title, a one-line sub-caption, the canvas map, and a mono footer ruled above in keyline-faint. The R* plate swaps the id box to ultramarine and the title to ultramarine. The map canvas: 1px ink frame, white cell gridlines, mono lat/long ticks, region names in bold Archivo with a white halo, alert cells outlined in ink, selected cell double-outlined white then ink. On each new scene a 3px ink line (ultramarine on the R* plate) sweeps top to bottom over 0.9s, plates staggered 0.08s. Under reduced motion it is removed.

### Metadata strip
A definition list ruled above and below in ink, divided by faint vertical keylines: mono uppercase keys, mono 600 values; the R* value in ultramarine. Six columns, three at 1500px, two at 900px.

## Do's and Don'ts

### Do:
- **Do** read R* against persistence everywhere: put the ink persistence mark next to every ultramarine R* mark.
- **Do** keep plates white with a 1px ink keyline and square corners; add crop marks only to scene plates (maps).
- **Do** set dates, coordinates, grid sizes and table heads in JetBrains Mono with the slashed zero.
- **Do** use expanded Archivo (125% titles, 112% plate titles and figures) and normal width for sentences.
- **Do** draw unknown cells as hatched board grey and keep them out of any score or legend of risk.
- **Do** give raised elements a hard offset shadow with no blur.
- **Do** keep motion to the scan line, the 0.5s settle-in of a new screen and the 280ms ease between successive risk maps, all removed under reduced motion.

### Don't:
- **Don't** use full-strength ultramarine for anything other than R* or the focus ring; other models are grey, persistence is ink.
- **Don't** introduce warm colour into the interface chrome other than the risk classes and the caution wash.
- **Don't** use blurred drop shadows, gradients on plates, or rounded card corners.
- **Don't** set prose in the mono or metadata in Archivo.
- **Don't** colour the recorded outcome with the risk scale; outcome has its own three tones.

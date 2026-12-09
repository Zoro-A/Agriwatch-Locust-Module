# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Primary: the FAST NUCES final-year-project evaluation panel and the supervisor (Ms. Umm e Amarrah), watching the
locust-module lead (Mahhee Ibn Ahmar Bukhari) drive the prototype live on a projector during the FYP demo. They have a
few minutes, sit several metres from the screen, and must understand what the model forecasts, how it is checked, and
whether it beats the simple baseline. Secondary: the team itself (Mahhee, Muhammad Faizan, Hamza Hussain) rehearsing
and exploring results. Not operational locust-control officers; the prototype is not an early-warning service.

## Product Purpose
AgriWatch's locust module forecasts desert-locust presence risk 28, 42 and 56 days ahead on a 28 x 24 grid of 0.25 degree
cells over Cholistan, Tharparkar and a margin of Indian Rajasthan (24-31 N, 68-74 E). The prototype lets a viewer pick a
forecast date, see the model's risk maps beside the persistence rule and what surveys actually recorded, inspect the
inputs, run what-if edits, and check the backtest and the model comparison. Success: the panel leaves understanding the
result and trusting how it was tested.

## Positioning
An honestly evaluated forecaster, not a claim of a novel model: open FAO locust records and satellite/climate inputs,
three-valued labels (positive / negative / unknown, unknown never treated as negative), a leakage-safe rolling-origin
evaluation, and a pre-registered decision rule. R*, the tuned persistence-residual ConvLSTM (5-seed ensemble), is the only
model that beat the persistence rule under that rule (pooled PR-AUC 0.604 / 0.576 / 0.551 vs 0.526 / 0.470 / 0.430,
Holm p < 0.001), tested once on one outbreak period (2019-2020), any-stage target only.

## Operating Context
Live demo on a classroom projector, often with room lights on; also laptops during rehearsal. Served locally by
`python prototype/app.py` (React build in `prototype/web/dist`), no internet needed. Data and results come from the
project's output files through `/api/*` endpoints.

## Capabilities and Constraints
- Six tools: Forecast (maps + alert planner + cell inspector), Inputs, What-if lab, Backtest, Model comparison,
  Labels & data. Live mode (runs the 5 networks) and Replay mode (stored rolling forecasts).
- Live maps for origins before 2020-10-15 were seen in training; replay is the honest history.
- Metrics are on known cells only; chance PR-AUC is the prevalence (~0.37).
- Treated area (`area_ha`) is not infested area.
- Terminology: R*, persistence rule, horizon (28/42/56 days ahead), origin (forecast date), known cells, PR-AUC.

## Brand Commitments
Name: AgriWatch (FYP F26-061, FAST NUCES Lahore). Voice: plain, exact, honest about limits; no hype, no
"first/novel" claims.

## Evidence on Hand
Real results in `docs/RESULTS_FINAL.md`, `output/decision_any.csv`, `output/rolling_*.csv`; model files in
`prototype/model/`; report `report/F26-061_Rstar.pdf`. No user testimonials, deployments or field trials exist; never
imply them.

## Product Principles
1. Show the comparison, not just the model: R* is always read against persistence and the recorded outcome.
2. Honesty is visible: limits, unknown cells and training-overlap warnings stay on screen where they matter.
3. Readable from the back of the room: one idea per view, large numbers, unambiguous labels.
4. Every number traces to a project output file.

## Accessibility & Inclusion
Projector legibility: high contrast, large type, colour scales that survive washed-out projection and colour-vision
deficiency; keyboard shortcuts (1-6) for driving the demo.

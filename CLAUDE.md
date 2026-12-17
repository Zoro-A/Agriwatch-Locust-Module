# AgriWatch locust module — project guide for Claude (run locally or in the cloud)

Read this file first. It tells you what the project is, how to run and test it, how the code and data fit
together, what the results are, and which mistakes to avoid. Last updated 6 Nov 2026.

## 1. What this is
- **AgriWatch** is a FAST NUCES Lahore final-year project (F26-061). Team: Mahhee Ibn Ahmar Bukhari (23L-0990, leads the
  **locust module**, i.e. this folder), Muhammad Faizan (23L-0567, wheat/crop module, not in this folder), Hamza Hussain
  (23L-0609). Supervisor: Ms. Umm e Amarrah.
- **This folder**: forecast desert-locust presence risk on a **28×24 grid of 0.25° cells** (24–31°N, 68–74°E: Cholistan,
  Tharparkar and a margin of Indian Rajasthan) at **28, 42 and 56 days ahead**, with a ConvLSTM, against a ladder of baselines.
- **Honesty rule (non-negotiable):** report results as they are. The plain ConvLSTM does **not** beat the simple persistence
  baseline; only the tuned persistence-residual ConvLSTM R* does, under the pre-registered rule (see section 7). Never tune on evaluation data, never cherry-pick a seed, never claim "first/novel model".
  The contribution is the open dataset/pipeline, the three-valued labels, and a leakage-safe rolling-origin evaluation.

## 2. Quick start
```
python3 -m venv .venv && source .venv/bin/activate        # Windows: python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt                           # numpy pandas pytest scikit-learn lightgbm torch matplotlib
python -m pytest -q tests                                 # expect 103 passed (~70 s)
python3 prototype/app.py                                  # interactive prototype at http://127.0.0.1:8000
```
Python 3.11/3.12. CPU only is fine (the ConvLSTM has 265,539 parameters; one multi-refit run takes ~25 min on 2 cores).
Run commands from this folder (`locust/`): scripts import each other by bare module name.

## 3. Repository map
| Path | Purpose |
|---|---|
| `config.py` | **Every setting** (grid, horizons 28/42/56, targets, split blocks, climatology years 2001–2019, SEQ_LEN=12). Change decisions here, not in logic. |
| `locust_labels.py` | Grid, 16-day MODIS-style calendar, three-valued labels, target windows, block assignment |
| `build_labels.py` | Reads `data/*.csv` sightings/absences → `output/labels.npz`, `label_summary.csv` |
| `features.py`, `build_features.py` | Anomaly tensors vs 2001–2019 climatology → `output/features.npz` (X: T×6×28×24) |
| `sightings.py` | Recent-sightings channels (any / breeding / surveyed per step) → `output/sightings.npz` |
| `dataset.py` | `Samples` class: (origin, horizon) samples, `window(k)`, `sight_window(k)`, Y/M arrays, block tags |
| `baselines.py` | B0 prior, B1 logistic, B2 random forest, B2b LightGBM+neighbours, `Persistence`, S2/S2b with sightings |
| `nn_models.py` | `ConvLSTMNet`, `CellLSTMNet`, and the pre-registered `ConvGRUNet` (G), `UNetSmall` (U), `ResidualConvLSTMNet` (R); Wave D cores `ResidualPredRNNNet` (P), `ResidualSimVPNet` (S); `KINDS`, `OriginData`, `masked_bce`, `NeuralRisk` (fit/predict, CPU or CUDA via `pick_device` / `$AGRI_DEVICE`), input variants |
| `metrics.py` | PR-AUC, recall@top-X% area, tolerant recall, Brier, block bootstrap, paired differences |
| `rolling.py` | Rolling-origin protocol helpers (`eval_indices`, `make_groups`, `train_indices`) |
| `run_baselines.py` | Baselines fitted on TRAIN, scored on VAL (development only) |
| `run_rolling.py` | Rolling-origin evaluation of all baselines → `output/rolling_{target}.csv` |
| `run_rolling_nn.py` | Rolling-origin run of any neural kind (convlstm, celllstm, convgru, unet, resconvlstm; checkpoint + resume) |
| `run_jobs.py` | Pre-registered jobs, waves A, B, C1 (dev tuning grid, 192 runs), C2 (frozen configs, 5 seeds, test), D1/D2 (Wave D, same pattern): `--list`, `--smoke`, runs locally or on every GPU in parallel |
| `tuning.py` | Wave C: development period 2015–2016, the 32-config grid (width, depth, schedule, lr, loss), run naming, `frozen()` |
| `select_configs.py` | Wave C (or `--wave D`) selection from the dev runs only → `output/tune/frozen.json`, `docs/WAVE_{C,D}_SELECTION.md` |
| `run_rolling_gbm.py` | Wave D ablation L (LightGBM residual), rolling origin on 2019–2020, seeds 0–4 |
| `compare_models.py` | Applies the pre-registered decision rule (seed ensemble, paired bootstrap, Holm) → `docs/RESULTS_FINAL.md` |
| `kaggle/` | `make_bundle.py` (dataset + kernel upload), `kaggle_entry.py` (runs the jobs on T4 x2), `README.md` (steps) |
| `run_queue.sh` | Resumable queue of the sight_month seed runs (skips finished CSVs) |
| `make_summary.py` | Builds `docs/RESULTS.md` from the CSVs |
| `prototype/` | `app.py` (web app), `forecast_demo.py` (static dashboard), `export_model.py`, `model/*.pt`, `dashboard.html`, README |
| `gee/extract_inputs.js` | Earth Engine extraction script (already run; outputs are in `data/inputs`) |
| `queries.txt` | The BigQuery SQL used to pull the FAO catalogue |
| `calibration.py` | Descriptive calibration of R* (reliability, ECE, Brier skill) from stored forecasts → `docs/CALIBRATION.md` |
| `tests/` | 103 pytest tests (labels, features, rolling protocol, metrics, sightings, neural models, calibration, prototype) |
| `docs/` | `PREREGISTRATION.md` (next models, fixed settings, decision rule), `RESULTS.md`, `RESULTS_FINAL.md`, the revised report PDF |
| `output/`, `logs/` | Generated arrays, result CSVs, per-run logs |

## 4. Data (what each file is)
- **FAO Desert Locust catalogue** (BigQuery view `vw_locust_master`, 2004–2026, pulled via API with a 50,000-row cap, so it was
  aggregated by cell and date in SQL; see `queries.txt`):
  - `data/positives_box_celldate.csv` (10,364 rows, 2007-08-05..2025-07-05): one row per cell-date with a locust record.
    `n` = COUNT(*) of records, `area_ha` = SUM(area_treated_in_ha) (**treated** area, not infested area). The model uses only that
    a row exists.
  - `data/absences_box_celldate.csv` (56,795 rows, 2007-07-20..2026-09-28): survey-confirmed **NO LOCUST** cell-dates.
  - `data/fao_region_raw.csv` (ends 2015-02-05), `fao_positives_region.csv` (ends 2019-12-29) and the year-split `fao_*` files are
    earlier/raw pulls, used only for audit. Do not build on them.
- **Satellite/climate inputs** in `data/inputs/` (four 5-year files each): `locust_modis_*.csv` (MOD13Q1 v061 NDVI, water index from
  NIR b02 / mid-IR b07, valid fraction) and `locust_era5land_*.csv` (ERA5-Land 2 m temperature, rain, soil moisture). Anomalies are
  taken against a climatology fitted on **2001–2019 only** (never 2020).
- **Grid:** rows = latitude (row 0 = northernmost), columns = longitude (col 0 = westernmost). 7° / 0.25 = 28 rows, 6° / 0.25 = 24
  columns, so the grid is taller than wide. A cell is about 27.8 km tall and 24.7 km wide (a degree of longitude is ~98 km at 27.5°N).

## 5. Labels and inputs
- **Three-valued labels** per (cell, 16-day target window): **positive** if any FAO record lies in the cell/window; **negative** only
  if a survey recorded NO LOCUST and there is no positive; otherwise **unknown** (mask = 0). Unknown cells are ignored by both the
  loss and the metrics. About 12% of origin-cell samples have a known label. Training, 28 d, any stage: 2,630 positive / 19,616
  negative.
- **Targets:** `any` (ADULT/HOPPER/BAND/SWARM; primary; prevalence ≈ 0.37 among known cells) and `breeding` (HOPPER/BAND; ≈ 0.17).
  Only ~63 hopper/band positive cell-steps exist in 2008–2018, almost all in 2010.
- **Sample:** origin date + horizon h; input = last 12 steps (~6 months); target window = 16 days starting h days after the origin.
- **Input variants** (`nn_models.VARIANTS`): `env` = 6 channels (NDVI, water index, temperature, rain, soil-moisture anomalies + MODIS
  observed mask); `sight` = 9 (+ any-stage, breeding, surveyed sightings channels); `sight_month` = 11 (+ sin/cos month).
- **Blocks** (by target-window dates, straddling windows embargoed per horizon): train 2008-01-01..2019-12-31, val 2020-01-01..
  2020-06-30, test 2020-07-01..2020-12-31. They are for development only; the reported evaluation is rolling-origin.

## 6. Models and evaluation protocol
- Baselines: **B0** climatological prior, **B1** logistic, **B2** random forest, **B2b** LightGBM + neighbour cells, **P** persistence
  (exponentially decayed recent-sightings history of the cell plus a 3×3 neighbourhood share; no fitting), **S2/S2b** random forest /
  LightGBM + sightings.
- Neural: **B3** per-cell LSTM (5,219 params, one LSTM shared by all cells, no neighbours) and **M** ConvLSTM (2 ConvLSTM layers of
  32 and 64 filters, 3×3, three 1×1 horizon heads, 265,539 params for 6 channels). Masked, positive-weighted BCE over known cells;
  AdamW, early stopping on the last 20% of training origins (with embargo), warm-started from the previous refit.
- **Rolling-origin evaluation (the reported result):** 45 forecast origins per horizon in 2019–2020, scored in time order. Models are
  refitted every 6 origins (8 refits) using **only labels whose target windows had ended by that cut-off**; each origin is scored once.
  A forecast at origin o uses the latest model with cut-off ≤ o. `tests/test_nn_models.py::test_fit_uses_no_future_labels` guards this.
- Metrics: **PR-AUC** on known cells (primary; read it against prevalence = chance, "lift" = PR-AUC / prevalence), recall at top
  5/10/20% alert area, spatially tolerant recall, Brier, 500-sample block bootstrap intervals, paired bootstrap difference vs persistence.
- A **seed** is the random initialisation/shuffle seed of the network; seeds change results a lot here because positives are few.

## 7. Current results (any-stage target, rolling origin, PR-AUC; chance 0.371 / 0.367 / 0.368)
| Model | 28 d | 42 d | 56 d |
|---|---|---|---|
| Persistence (sightings only) | 0.526 | 0.470 | 0.430 |
| ConvLSTM, sightings + month, **3 seeds** (mean ± sd) | 0.445 ± 0.053 | 0.432 ± 0.060 | 0.428 ± 0.063 |
| …single seeds at 28 d | 0.495 / 0.450 / 0.389 | | |
| Per-cell LSTM, env only | 0.413 | 0.404 | 0.410 |
| LightGBM + sightings (S2b) | 0.418 | 0.344 | 0.338 |
| ConvLSTM, env only | 0.352 | 0.371 | 0.388 |
| Best env-only baseline (B0 prior) | 0.317 | 0.317 | 0.317 |
Conclusion to state plainly: **the ConvLSTM does not beat persistence** (it ties at 56 d); bootstrap intervals are wide (~0.3–0.65) and
overlap. The only apparent neural win (per-cell LSTM, breeding target, 56 d) is not claimable. Full tables: `docs/RESULTS.md`,
`output/rolling_all_models.csv`, `output/rolling_nn_*.csv`.
**Pre-registered follow-up (3 Nov 2026, `docs/PREREGISTRATION.md`, run on Kaggle T4 x2, all 25 runs done).** Seed mean ± sd /
3-seed ensemble, any stage, PR-AUC at 28 / 42 / 56 d (persistence 0.526 / 0.470 / 0.430):
| Model | Seed mean ± sd | Seed ensemble |
|---|---|---|
| R persistence-residual ConvLSTM | 0.526 ± 0.040 / 0.489 ± 0.024 / 0.457 ± 0.013 | 0.571 / 0.540 / 0.506 |
| G ConvGRU | 0.452 / 0.453 / 0.447 | 0.492 / 0.480 / 0.470 |
| M ConvLSTM | 0.445 / 0.432 / 0.428 | 0.485 / 0.458 / 0.439 |
| U small U-Net | 0.454 / 0.448 / 0.412 | 0.423 / 0.415 / 0.399 |
| B3 per-cell LSTM [sight_month] | 0.440 / 0.413 / 0.402 | 0.449 / 0.418 / 0.406 |
**Under the pre-registered rule no model beats persistence** (Holm-corrected paired bootstrap, 12 comparisons). R is the best
model and the only one above persistence at every horizon (ensemble Δ +0.045 / +0.069 / +0.077; uncorrected 95% CIs exclude 0
at 42 and 56 d) with the best Brier and top-10% recall, but Holm p = 0.71 / 0.088 / 0.084, so it is reported as promising,
not as a win. Say exactly that. Breeding target (descriptive): R leads too. Full table: `docs/RESULTS_FINAL.md`.
Mid-term M seeds ran on CPU, the new runs on GPU (not bit-identical; noted in the pre-registration).
**Wave D (registered 16 Dec 2026 after the FYP-I defence, `docs/PREREGISTRATION.md` '# Wave D'):** L LightGBM residual (ablation, `run_rolling_gbm.py`, test only, seeds 0–4), P PredRNN-v2 residual and S SimVP residual (tuned on 2015–2016 with the Wave C grid: `run_jobs.py --wave D1`, 128 runs; then `select_configs.py --wave D`, commit, `--wave D2`). Holm family grows to 30; a second rule asks whether a model beats R*. D1 done (17 Dec 2026, 128 dev runs on Kaggle); frozen before the test: P* `s3-long-lo-bce`, S* `w2-short-hi-focal` (`docs/WAVE_D_SELECTION.md`). **D2 result (17 Dec 2026, 5 seeds, 30-comparison Holm):** P* PredRNN-v2 residual, ensemble 0.616 / 0.583 / 0.542, beats persistence at 42 and 56 d (Holm p 0.027 / 0.027; 28 d p = 0.050, not below 0.05), so **P* beats persistence overall**; it does **not** improve on R* (Δ vs R* +0.012 / +0.007 / −0.008, Holm p 1.000; seed sd 0.05–0.08). S* SimVP residual 0.505 / 0.462 / 0.442 and L fail. R* still passes at all three horizons; Wave B R stays a non-win (Holm p 1.000 / 0.184 / 0.168). Say it this way: two persistence-residual networks with spatio-temporal memory (R*, P*) beat persistence on 2019–2020; trees (L) and SimVP do not; nothing beats R*. Table: `docs/RESULTS_FINAL.md`. Calibration (descriptive, `docs/CALIBRATION.md`): R* ranks well but its risks are overconfident (ECE 0.14–0.16, Brier skill about 0 against the test-period rate), so read the maps as a ranking. 2021–2025 holds only ~84 positive cell-dates: a quiet-years false-alarm test, not a second outbreak test (`docs/NEXT_MODELS.md`).
**Wave C (pre-registered 4 Nov 2026, section C):** R, M and G are tuned on the 2015–2016 development period only
(32 configs × 2 seeds each; 2017–2018 has too few positives, breeding is not tuned), the best config per model is frozen
and committed, then run once on 2019–2020 with 5 seeds; the Holm family becomes 21. Never pick settings by test scores.
**Wave C result (5 Nov 2026, 192 dev runs + 15 test runs on Kaggle; choices committed in 2f4c0a8 before the test):**
| Model (tuned config) | Seed mean ± sd (5 seeds) | 5-seed ensemble | Δ ensemble vs persistence | Holm p |
|---|---|---|---|---|
| R* `w2-short-lo-bce` | 0.545 ± 0.043 / 0.515 ± 0.037 / 0.499 ± 0.037 | 0.604 / 0.576 / 0.551 | +0.077 / +0.106 / +0.121 | <0.001 at all three |
| G* `w2-short-lo-focal` | 0.461 / 0.442 / 0.447 | 0.493 / 0.471 / 0.476 | −0.033 / +0.001 / +0.047 | ≥0.885 |
| M* `w2-long-lo-focal` | 0.421 / 0.436 / 0.450 | 0.432 / 0.453 / 0.468 | −0.094 / −0.017 / +0.039 | 1.000 |
**R* beats persistence overall (3 of 3 horizons) under the pre-registered rule**; it is the only model that does. Checks
(descriptive): no bootstrap resample of 1,000 favoured persistence; all 10 three-seed subsets of R* also beat persistence, so the
win is not just the larger ensemble. M* and G* did not carry their dev gains to the test (selection noise: factor effects on dev
were ~0.01–0.03, seed sd ~0.03). Wave B R under the 21-comparison family: Holm p 1.000 / 0.136 / 0.126. Say it this way:
R* is a learned correction on top of persistence, tested once on one outbreak period (2019–2020), any-stage target only;
not a claim about quiet years, breeding, or operational use. Tables: `docs/RESULTS_FINAL.md`, `docs/WAVE_C_SELECTION.md`.

## 8. Prototype (`prototype/`)
- `python3 prototype/app.py [--port 8000]`: the model is **R\*** (tuned persistence-residual ConvLSTM, `w2-short-lo-bce`), the
  5-seed ensemble that passed the rule. **Live** runs `prototype/model/any_resconvlstm_sight_month_pers_w2-short-lo-bce.pt`
  (seeds 0–4, last refit, cut-off 2020-10-15) and averages the 5 risk maps; **replay** averages the stored rolling forecasts
  `output/rolling_nn_preds_any_resconvlstm_sight_month_pers_w2-short-lo-bce_s0..4.npz` (Backtest pooled PR-AUC 0.604 / 0.576 /
  0.551 = the decision table). The JSON key for the model's maps is `model` (was `convlstm`); `/api/results` carries
  `decision` from `output/decision_any.csv` (written by `compare_models.py`). The mid-term ConvLSTM still runs with
  `--model prototype/model/convlstm_any_sight_month.pt --replay output/rolling_nn_preds_any_convlstm_sight_month_s1.npz`.
- Live maps for origins **before 2020-10-15 were seen in training** and look better than they should; use replay for honest history.
- `python3 prototype/forecast_demo.py` rebuilds the static `prototype/dashboard.html`. After a new run, re-export with
  `python3 prototype/export_model.py output/ckpt_<tag>_s0.pkl ... _s4.pkl` (all seeds → one ensemble file). Checkpoints of Kaggle
  runs stay in the kernel output (`kaggle kernels output ... --file-pattern 'ckpt_.*'`); they are not committed.
- It is a research prototype, not an operational warning system.

## 9. Common tasks
```
python build_labels.py && python build_features.py && python sightings.py      # rebuild arrays from data/ (sightings.py writes output/sightings.npz when run as a script)
python run_rolling.py any                                                      # baselines, rolling origin (also: breeding)
python run_rolling_nn.py any convlstm sight_month 0                            # args: target kind variant seed
python run_jobs.py --list                                                      # pre-registered jobs; --wave A|B|all to run them
python compare_models.py                                                       # decision rule -> docs/RESULTS_FINAL.md
python make_summary.py                                                         # refresh docs/RESULTS.md
python -m pytest -q tests
```
Outputs: `output/rolling_nn_{target}_{kind}[_{variant}_s{seed}].csv|.log|_by_period.csv`, `rolling_nn_preds_*.npz`; checkpoint
`output/ckpt_{tag}.pkl` lets a killed run resume at the next refit.

## 10. Gotchas and rules for editing
- **Never leak the future.** Anything fitted (climatology, scalers, models, thresholds) may use only data/labels available at the cut-off.
  Keep the no-future-label tests green. Hyperparameters are fixed in advance; do not tune on rolling results.
- Keep `config.py` the single source of truth. Add new experiments as new variants/flags, not by editing old results.
- Add a variant or model → add a test in `tests/`; keep the suite green (103 tests). New models after 3 Nov 2026 must be
  added to `docs/PREREGISTRATION.md` (or its Deviations section) before they are run.
- Cloud/sandbox note: long runs can be killed by container restarts. Use the checkpoint/resume path and relaunch `run_queue.sh`.
  Do not use `pkill -f <script name>` from a tool call (it kills your own shell); use `pkill -x` or the PID.
- Metrics are on **known cells only**; "unknown" is not "negative". Do not add random negatives without making it an explicit,
  reported ablation (N2/N3 negative-sampling ablations are planned, not done).
- Do not describe `area_ha` as infested area (it is treated area). Do not call the 2020 blocks an untouched test set: the rolling
  period overlaps val/test, so the rolling results are the reported evaluation.
- Any "first of its kind" or "novel architecture" claim needs a proper literature sweep first; candidate extra models (ConvGRU, small
  U-Net, persistence-residual ConvLSTM) should be chosen **before** looking at results.

## 11. Context the user may ask about
- **Why ConvLSTM:** it processes a sequence of maps with convolutions inside the recurrent cell, so it learns space (neighbouring cells)
  and time (the last 6 months) together (Shi et al. 2015). The per-cell LSTM is the ablation that removes the spatial part.
- **Literature story (report Ch. 3):** drivers (Klein, Kimathi 2020) → soil-moisture thresholds (Ellenburg 2021) → pseudo-absences for
  presence-only data (Barbet-Massin; Yusuf 2021) → tabular ML (LocustLens 2024) → **base paper Yusuf et al. 2024** (FAO records +
  environment series + images; 3D CNN, recurrent conv nets, fine-tuned Prithvi; F1 81.53%, Africa) → ConvLSTM (Shi 2015).
- **Report/deck:** the current report is Deliverable 3, `report/F26-061.pdf`, with its LaTeX source in `report/F26-061_source/`
  (3 Dec 2026; the reference for formatting; the team's PDF and `report/F26-061_source.zip` are kept unchanged). On 6 Dec 2026
  the R* results were ported into `report/F26-061_source/` (build `report/F26-061_Rstar.pdf`, zip `report/F26-061_Rstar_source.zip`,
  Claude's lines listed in `report/F26-061_DRAFTED_PASSAGES.md`; the team has not reviewed them yet). Earlier versions are in
  `report/archive_pre_F26-061/`. The older revised PDF is `docs/F26-061_AgriWatch_Report_Revised.pdf`
  (submitted version is not to be resubmitted).
  The FAO-archive and NFR-03 seed wording that was stale in older versions is correct in F26-061. The 17-slide presentation is a Slides artifact in the user's Claude account.
- **Open flags:** crop-module feature-summary interpretation needs Faizan's confirmation; supervisor agreement on the target/split
  change is pending; report Ch. 5 needs a v4 update if the ConvLSTM results are to go in.

# AgriWatch locust prototype

A research prototype that forecasts desert-locust presence risk on the 28×24 grid (24–31°N, 68–74°E)
28, 42 and 56 days ahead with **R\***, the tuned persistence-residual ConvLSTM (5-seed ensemble, the only model that beat
the persistence rule under the pre-registered rule, `docs/RESULTS_FINAL.md`), and compares it with that rule.

## Try the model interactively (from the project root, `locust/`)
```
pip install -r requirements.txt
python3 prototype/app.py            # then open http://127.0.0.1:8000
```
Pick any forecast origin, choose *live* (runs the 5 trained networks now and averages their maps) or *replay* (the stored
rolling forecasts of the 5 seeds, averaged), and see
the 28/42/56-day risk maps beside persistence and the recorded outcome. JSON is at `/api/forecast?origin=2020-04-06`.

## Web workbench (React)
`python3 prototype/app.py` serves a React workbench from `prototype/web/dist` (the old single page stays at `/legacy`).
Tools in the left sidebar (keys 1-6):
1. **Forecast** - pick a date, see R* / persistence / recorded-outcome maps, an alert planner (survey only the top q% of cells, how many recorded locust cells are captured), ranked cells and a per-cell inspector.
2. **Inputs** - the 12-step input window per channel (anomalies, observed mask, sightings) that the network receives (R also gets the month and the persistence map: 12 channels).
3. **What-if lab** - shift the anomaly inputs or inject sightings, re-run the final networks (`POST /api/whatif`) and see the change in risk. Injected sightings also update R's persistence-map channel. Sensitivity of the trained model, not causal evidence.
4. **Backtest** - every rolling-origin forecast of R* (seed ensemble, pooled PR-AUC 0.604 / 0.576 / 0.551, as in the decision table) scored per date, pooled PR-AUC and a recall-vs-surveyed-area curve; click a date to open it.
5. **Model comparison** - all baselines and neural models on the same yardstick (from the result CSVs), with a ✔ where the pre-registered rule is passed (`output/decision_any.csv`, written by `compare_models.py`).
6. **Labels & data** - three-valued label map for the selected window, survey coverage maps, class balance.
```
cd prototype/web
npm install            # once
npm run build          # writes prototype/web/dist (rebuild after editing src/)
npm run dev            # optional hot-reload server on :5173, proxies /api to python app.py on :8000
```
JSON used by the workbench: `/api/meta`, `/api/results`, `/api/forecast`, `/api/inputs?origin=`, `/api/backtest`, and `POST /api/whatif`
(`{origin, shifts:{rain,sm,ndvi,wi,temp}, n_steps, box:{r0,r1,c0,c1}, sightings:[{r,c}]}`).

## Static dashboard and tests
```
python3 prototype/forecast_demo.py            # writes prototype/dashboard.html (open in any browser)
python3 prototype/forecast_demo.py --origins 2020-04-06 2020-06-09   # choose replay origins
```
`prototype/dashboard.html` is already built and opens without Python.
`python3 -m pytest -q tests/test_prototype.py` smoke-tests the model, forecast shapes and the web app.

## What it does
1. **Replay origins**: shows the forecast the rolling-origin protocol made at that date (made only from labels
   known then): the mean of `output/rolling_nn_preds_any_resconvlstm_sight_month_pers_w2-short-lo-bce_s0..4.npz`.
2. **Live origin**: loads `prototype/model/any_resconvlstm_sight_month_pers_w2-short-lo-bce.pt` (5 seeds, last refit,
   cut-off 2020-10-15), takes the latest 12 input steps (6 anomaly channels, 3 recent-sightings channels, month,
   persistence map) and averages the 5 networks' risk maps.
3. Draws R* maps, persistence maps and the recorded outcome (known cells only) for each horizon.
4. `--model prototype/model/convlstm_any_sight_month.pt --replay output/rolling_nn_preds_any_convlstm_sight_month_s1.npz`
   still runs the mid-term ConvLSTM (seed 1).

## Honest limits
- R* beat persistence at all three horizons in the 2019–2020 rolling test, but it is a learned correction on top of
  persistence, tested once on one outbreak period. Per date it wins 18 of 33 scorable 28-day forecasts; the rule is
  scored on the pooled PR-AUC. The plain ConvLSTM did not beat persistence.
- Live maps for origins before 2020-10-15 were seen in training; use replay for honest history.
- The newest input window has no recorded positives, so the live origin has nothing to compare with.
- Research prototype, not an operational warning system.

## Rebuild the model file after a new run
`python3 prototype/export_model.py output/ckpt_<tag>_s0.pkl ... output/ckpt_<tag>_s4.pkl` packs the last refit of every
given seed into `prototype/model/<tag>.pt` (an ensemble). The R* checkpoints came from the Kaggle Wave C2 output.

# Next models to try (proposal, 9 Dec 2026)

Status: a proposal for the instructors. Nothing here has been run. Under the project rules, any model added
after 3 Nov 2026 must be written into `docs/PREREGISTRATION.md` before it is run, then tuned on 2015–2016 only
and tested once.

## Where we stand

R*, the tuned persistence-residual ConvLSTM, is the only model that beat the persistence rule under the
pre-registered rule. Its pooled PR-AUC was 0.604 / 0.576 / 0.551 at 28 / 42 / 56 days, against
0.526 / 0.470 / 0.430 for persistence (Holm p < 0.001). Two things made it work:

1. It learns a correction on top of persistence instead of predicting from scratch.
2. It was tuned on a separate development period.

The plain ConvLSTM, ConvGRU and U-Net did not beat persistence. The obvious next step is therefore to keep the
residual-on-persistence design and swap in a stronger spatiotemporal core.

No model below is guaranteed to do better. Positives are few (about 12% of cell-windows have a known label,
and there are 2,630 training positives at 28 days), so larger models can overfit. The protocol is what keeps
any gain honest.

## Proposed models (in priority order)

| # | Model | What it changes | Why it might beat R* | Cost / risk |
|---|---|---|---|---|
| 1 | **PredRNN-v2 residual** (Wang et al., NeurIPS 2017; TPAMI 2022) | Swaps the ConvLSTM core for PredRNN's spatiotemporal memory, which flows across layers as well as through time | A direct successor to ConvLSTM, designed for the same task (forecasting a sequence of maps) | Low: same inputs and the same training loop. About 2–3× the parameters |
| 2 | **SimVP / TAU residual** (Gao et al., CVPR 2022; Tan et al., CVPR 2023) | A plain convolutional encoder, translator and decoder; TAU adds temporal attention. No recurrence | Matches or beats recurrent models on standard benchmarks, trains faster and is more stable with few samples | Low. Easy to tune within the 2015–2016 budget |
| 3 | **Earthformer residual** (Gao et al., NeurIPS 2022) | A space-time transformer with cuboid attention, built for Earth-system forecasting | The strongest published model for gridded weather and climate sequences | Medium to high: transformers need more data, so overfitting is likely on 672 cells × 12% labels |
| 4 | **LightGBM residual** (ablation, not a contender) | Gradient boosting that predicts the same correction to persistence from hand-made neighbour and lag features | Shows whether R*'s gain comes from the residual design or from the ConvLSTM itself. Examiners will ask this | Very low. Minutes on CPU |
| 5 | **Prithvi fine-tune** (Jakubik et al., 2023; used by our base paper, Yusuf et al. 2024) | A pretrained geospatial foundation model on satellite image patches | Pretraining on large amounts of imagery may make up for having few labels | High: needs HLS image patches re-extracted from Earth Engine instead of our 0.25° anomaly grids. A stretch goal |

Models 1, 2 and 4 are all available in, or easy to write with, the **OpenSTL** benchmark library
(Tan et al., NeurIPS 2023 Datasets & Benchmarks). We would only adapt the input (12 steps × 12 channels × 28 × 24)
and add the persistence-residual head from `nn_models.ResidualConvLSTMNet`.

## The improvement that matters more than any model: a fresh test period

All tuned models have now been tested on 2019–2020. Testing new models on the same years again makes that period
less clean each time. The FAO records run to July 2025, but our satellite and climate inputs end in 2020.
If we extract MODIS and ERA5-Land for 2021–2025 with the existing `gee/extract_inputs.js`, we get an
untouched test period. We can then run R* and the best new model once on it, which is a much stronger claim than
another comparison on 2019–2020.

**Correction (16 Dec 2026): 2021–2025 is a quiet period, not a second outbreak.** Counting the FAO cell-dates in our
box, as in `data/*_box_celldate.csv`:

| Year | Locust cell-dates | Survey "none found" cell-dates |
|---|---|---|
| 2019 | 5,525 | 1,527 |
| 2020 | 2,984 | 15,410 |
| 2021 | 0 | 2,778 |
| 2022 | 0 | 2,627 |
| 2023 | 55 | 2,514 |
| 2024 | 27 | 2,418 |
| 2025 | 2 | 2,219 |

That is about 84 positive cell-dates against about 12,500 negatives (under 1% positive). PR-AUC on so few positives
would be very noisy, so 2021–2025 cannot repeat the 2019–2020 comparison. It is still worth running, for a
different question that the current claim explicitly leaves open: **does R\* raise false alarms in quiet years?**
That test should be pre-registered as its own question, with metrics chosen for rare positives (for example the
share of known-negative cells flagged in the top 10%, and recall of the few positives), not as a second outbreak test.
It needs MODIS and ERA5-Land extracted for 2021–2025 with `gee/extract_inputs.js`, which runs in the team's Earth
Engine account.

## Protocol for all of the above (unchanged)

- Write the models, grids and decision rule into `docs/PREREGISTRATION.md` before running anything.
- Tune on 2015–2016 only, freeze the configuration and commit it before the test.
- Test once with 5 seeds, rolling origin, known cells only.
- Use a paired block bootstrap against persistence, Holm-corrected over the enlarged family, and report R* against
  each new model as well.
- Report a model that fails the rule as having failed, exactly as was done for M*, G* and U.

## Suggested wording for the instructors

> "R* beat the persistence baseline under our pre-registered rule. Next we will keep its residual-on-persistence
> design and test stronger spatiotemporal cores: PredRNN-v2, SimVP/TAU and, if time allows, Earthformer. We will
> add a LightGBM residual as an ablation, so we can show whether the gain comes from the design or from the network.
> Each model will be pre-registered, tuned on 2015–2016 and tested once. If we can extract inputs for 2021–2025,
> the comparison will run on a test period no model has seen."

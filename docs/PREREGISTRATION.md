# Pre-registration: next models for the locust module (Deliverable 3 / final evaluation)

Written 3 Nov 2026, **before** any of the models below has been implemented, trained or scored. Nothing here may be
changed after results are seen, except to fix a bug (a bug fix must be recorded in "Deviations" at the end, with the date,
and must not change a design choice listed here). Commit this file before the first run so the timestamp is on record.

## 1. Question
Does a different spatio-temporal architecture, or a model built on top of the persistence rule, beat the persistence
rule on the rolling-origin evaluation? Mid-term result: the ConvLSTM (sightings + month, 3 seeds) does not
(PR-AUC 0.445 ± 0.053 vs 0.526 at 28 d; 0.432 vs 0.470 at 42 d; 0.428 vs 0.430 at 56 d).

## 2. Runs
**Wave A, complete the existing design** (same code and settings as the mid-term runs):
per-cell LSTM `[sight_month]` any-stage seeds 1, 2; ConvLSTM `[sight_month]` breeding seeds 0, 1, 2;
per-cell LSTM `[sight_month]` breeding seeds 1, 2.

**Wave B, three new models**, each with seeds 0, 1, 2, on the **any-stage target (primary)** and the breeding target
(secondary, exploratory, no claims):

| Code | Model | Definition |
|---|---|---|
| G | ConvGRU | 2 ConvGRU layers (32, 64 hidden channels, 3×3 kernels), three 1×1 horizon heads. Same as M with the LSTM cell replaced by a GRU cell (update and reset gates, no separate cell state). |
| U | Small U-Net | The 12 input steps are stacked as channels (12 × 11 = 132). Encoder: two 3×3 conv + BatchNorm + ReLU blocks at 32, 64 and 128 channels with 2×2 max-pooling between them (28×24 → 14×12 → 7×6). Decoder: bilinear upsampling with skip connections back to full resolution, then three 1×1 horizon heads. No recurrence: time is handled by the first convolution. |
| R | Persistence-residual ConvLSTM | logit_h = a_h · logit(clip(P, 0.02, 0.98)) + b_h + Δ_h, where P is the persistence-rule map computed from the same 12-step sightings window (no extra information), a_h and b_h are two learned scalars per horizon (initialised 1 and 0), and Δ_h is the output of the ConvLSTM M (same architecture) whose head is initialised to zero. At initialisation R is exactly calibrated persistence, and it can only learn corrections to it. |

## 3. Fixed settings (identical for every new model, copied from M; no tuning)
Input variant `sight_month` (6 anomaly/mask channels + 3 sightings channels + sin/cos month = 11 channels, 12 steps).
R additionally computes P from the sightings channel of its target (any-stage channel for `any`, hopper/band for `breeding`).
Loss: masked, positive-weighted BCE over known cells (positive weight = min(10, neg/pos)). Optimiser AdamW, lr 2e-3,
weight decay 1e-4, batch 8, dropout 0.1, gradient clipping 1.0. Epochs 30 for the first refit and 12 for later refits,
early stopping with patience 6 on the last 20% of the training origins (with embargo). Warm start from the previous refit.
Rolling origin exactly as for M: 8 refits, 45 origins per horizon in 2019–2020, labels only if their window ended by the
cut-off. Seeds 0, 1, 2 for every model, all reported, none dropped.

Runs may use a GPU (Kaggle T4). GPU arithmetic is not bit-identical to CPU, so a seed's numbers can differ slightly from a
CPU run; this is reported, not corrected.

## 4. Metrics and decision rule (any-stage target)
Primary metric: PR-AUC on known cells, pooled over the 45 origins of each horizon. For each model we report the seed mean
± sd and the PR-AUC of the **seed ensemble** (the mean of the three seeds' risk maps).

A model is said to **beat persistence at horizon h** only if both hold:
1. the seed-mean PR-AUC is above persistence's, and
2. the seed ensemble beats persistence in a **paired block bootstrap** (1,000 resamples of forecast origins, the same
   resamples for both models, seed 0): one-sided p-value for "difference ≤ 0", Holm-corrected over the 12 comparisons
   (4 neural models M, G, U, R × 3 horizons), is below 0.05.

A model is said to **beat persistence overall** only if it beats it at 2 or more of the 3 horizons.
Anything else is reported as "not better than persistence", with the numbers. The breeding target is reported
descriptively only. Secondary metrics (recall in the top 10% alert area, Brier score) are reported, not used to decide.

## 5. What will not be done
No hyperparameter search, no change of architecture after seeing results, no dropping of seeds or horizons, no new
negative sampling (the N2/N3 ablations stay a separate, explicitly reported item), no claim of novelty.

## Deviations
(none yet)

---

# Wave C: hyperparameter tuning on a development period (added 4 Nov 2026, before any Wave C run)

**Context, disclosed:** Waves A and B are finished (results in `docs/RESULTS_FINAL.md`, they stand as reported). No model
beat persistence under the rule; R was the best. Wave C asks whether better settings help. R is included **because** it did
best in Wave B on the 2019–2020 test, so Wave C's test result for R is not fully independent of that test; the report says so.

## C.1 Development period (the 2019–2020 test is not used for any choice)
Rolling origin exactly as in section 3, but the forecast origins are those whose target windows lie in
**2015-01-01 .. 2016-12-31** (any-stage target only; 2015–2016 holds ~750 positive cells, 2017–2018 only 40). Refits every
6 origins, training labels from 2008 that had ended by each cut-off, so no 2017+ label is ever used. The breeding target has
almost no positives before 2019 and is not tuned.

## C.2 Search grid (32 configurations per model, every one run, 2 seeds: 0 and 1)
Models: R (persistence-residual ConvLSTM), M (ConvLSTM), G (ConvGRU). U is not tuned (worst in Wave B).
| Factor | Levels | Id |
|---|---|---|
| Width | hidden (32, 64) / (64, 128) | `s` / `w` |
| Depth | 2 layers / 3 layers (last width repeated: (32, 64, 64), (64, 128, 128)) | `2` / `3` |
| Training length | 30 epochs first refit, 12 later, patience 6 / 60, 24, patience 10 | `short` / `long` |
| Learning rate | 2e-3 / 5e-4 | `hi` / `lo` |
| Loss | masked positive-weighted BCE / the same with a focal factor (1 − p_t)^2 (Lin et al. 2017) | `bce` / `focal` |
Config id: `{width}{depth}-{length}-{lr}-{loss}`; `s2-short-hi-bce` is exactly the Wave B setting (an in-grid control).
Everything else as in section 3.

## C.3 Selection rule (fixed now)
Dev score of a configuration = PR-AUC pooled over the dev origins, averaged over the three horizons, then over the two seeds.
For each model the configuration with the highest dev score is chosen; if another is within 0.001 of it, the one with fewer
parameters wins. The choice is written to `output/tune/frozen.json` and `docs/WAVE_C_SELECTION.md` and committed **before**
the tuned models are run on 2019–2020.

## C.4 Final test (run once)
Each chosen configuration (R*, M*, G*) is trained with seeds 0–4 on the any-stage target with the section 3 rolling protocol
(2019–2020, 45 origins per horizon) and scored with the section 4 rule, using the 5-seed ensemble. The Holm family grows
to every model the rule is applied to: M, G, U, R, M*, G*, R* × 3 horizons = 21 comparisons. Wave C is reported next to
Wave B, never instead of it.

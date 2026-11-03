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

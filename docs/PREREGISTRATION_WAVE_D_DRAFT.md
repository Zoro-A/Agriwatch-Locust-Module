# DRAFT: Wave D pre-registration (not yet registered)

**Status: draft for the module lead and supervisor to approve, edit or reject (written 16 Dec 2026).** Nothing in
this file binds anything until its text is moved into `docs/PREREGISTRATION.md` and committed. No Wave D model has
been run on real data. `run_jobs.py` refuses to start Wave D jobs until `docs/PREREGISTRATION.md` contains a
"# Wave D" section, so the order cannot be reversed by accident.

**Context, disclosed:** Waves A–C are finished. R*, the tuned persistence-residual ConvLSTM, is the only model that
beat persistence (any stage, 2019–2020, Holm p < 0.001 at 28 / 42 / 56 d). Wave D was designed knowing that result,
so it keeps R*'s residual design on purpose. It still re-uses the 2019–2020 test, which now becomes less clean with
each comparison; the report must say so.

## D.1 Questions
1. **Is R*'s gain from the residual design or from the ConvLSTM?** (ablation L)
2. **Does a stronger spatio-temporal core on the same residual design beat persistence, and does it beat R\*?**
   (P and S)

## D.2 Models
All three use the persistence-residual head of R exactly (`logit_h = a_h · logit(clip(P, 0.02, 0.98)) + b_h + Δ_h`,
a_h = 1 and b_h = 0 at initialisation, the correction head initialised to zero, input variant `sight_month_pers`).
Only the network that produces Δ changes.

| Code | Model | Correction network Δ |
|---|---|---|
| **L** | LightGBM residual (ablation) | Gradient-boosted trees with the S2b features (`baselines._cell_features`, kind `sight`) plus logit(P) as a feature, trained with `init_score = logit(clip(P))`, so the trees learn only the correction. Settings fixed, copied from S2b: 300 trees, learning rate 0.05, 15 leaves, min 20 samples per leaf, row and column subsampling 0.8, no class weighting. Not tuned. |
| **P** | PredRNN-v2 residual (Wang et al. 2017; 2022) | Spatio-temporal LSTM (ST-LSTM) layers: each cell has the usual memory plus a spatio-temporal memory that flows up through the layers and then to the first layer of the next step (zigzag). 3×3 kernels, three 1×1 horizon heads. The memory-decoupling loss of PredRNN-v2 (mean absolute cosine similarity between the two memory increments, weight λ = 0.1) is added to the training loss. No scheduled sampling: the model reads observed inputs only and never feeds back its own predictions. |
| **S** | SimVP residual (Gao et al. 2022) | No recurrence. A per-step convolutional encoder (two 3×3 conv + GroupNorm + SiLU, the second with stride 2: 28×24 → 14×12), a translator that stacks the 12 encoded steps as channels and applies Inception-style blocks (parallel 3×3, 5×5 and 7×7 grouped convolutions), and a decoder (bilinear upsampling, a skip connection from the last step's full-resolution encoding) to three 1×1 horizon heads. |

## D.3 Tuning (P and S only; the protocol and grid of Wave C, section C.1–C.3, unchanged)
- Development period 2015–2016, any-stage target, refits every 6 origins, labels ended by each cut-off.
- The same 32-config grid (`tuning.GRID`: width s/w, depth 2/3, length short/long, lr hi/lo, loss bce/focal) and
  2 seeds (0, 1): 2 models × 32 × 2 = 128 runs. For P, width (32, 64) means ST-LSTM layers of 32 then 64 channels,
  depth 3 repeats the last width; a 1×1 convolution adapts the spatio-temporal memory between layers of different width.
  For S, the first width is the encoder width and each further entry adds one translator block of that width × 2.
- The same selection rule (C.3), written to `output/tune/frozen.json` and committed before any Wave D test run.
- L is not tuned.

## D.4 Final test (run once)
L, P* and S* are trained with seeds 0–4 on the any-stage target with the section 3 rolling protocol (2019–2020,
45 origins per horizon), scored with the 5-seed ensemble.

## D.5 Decision rules
1. **Against persistence (primary):** the section 4 rule. The Holm family grows from 21 to 30 comparisons (M, G, U, R,
   M*, G*, R*, L, P*, S* × 3 horizons). Earlier verdicts are recomputed with the larger family and both versions are
   reported.
2. **Against R\* (secondary):** a new model "improves on R*" at horizon h only if its seed-mean PR-AUC is above R*'s and
   its ensemble beats R*'s ensemble in the same paired block bootstrap, Holm-corrected over its own family of
   9 comparisons (L, P*, S* × 3 horizons), p < 0.05; "overall" means at 2 or more horizons.
3. **Reading of L:** if L beats persistence overall, the residual design carries most of the gain; if L fails and R*
   passes, the spatio-temporal network matters. Either outcome is reported.

## D.6 Descriptive only (no decision)
- Calibration of every Wave D model as in `docs/CALIBRATION.md` (reliability, ECE, Brier skill).
- A Platt-recalibrated R* (two parameters refitted at each refit on that refit's own early-stopping holdout, so past
  labels only), reported for Brier and ECE; PR-AUC is unchanged by construction.
- Breeding target for all Wave D models.

## D.7 Not in Wave D
- A 2021–2025 "quiet years" false-alarm test (needs new Earth Engine extraction; see `docs/NEXT_MODELS.md`). If done,
  it gets its own pre-registration with metrics chosen for rare positives.
- The N2/N3 negative-sampling ablations stay a separate, explicitly reported item.
- Earthformer and Prithvi (`docs/NEXT_MODELS.md` #3 and #5): not attempted in Wave D.

## Compute estimate
128 development runs plus 15 test runs for the neural models (Kaggle T4 x2, as Wave C: about 1–2 days of GPU time),
and 5 LightGBM runs on CPU (minutes).

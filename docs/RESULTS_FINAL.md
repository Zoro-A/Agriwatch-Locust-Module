# Final comparison against persistence (pre-registered rule)

Rolling-origin evaluation, 45 forecast origins per horizon in 2019–2020, PR-AUC on known cells. Rule and settings: docs/PREREGISTRATION.md. Δ = seed-ensemble PR-AUC minus persistence, paired block bootstrap over forecast origins (1000 resamples). ✔ = beats persistence at that horizon under the rule. Models marked * were tuned on 2015–2016 only (Wave C, docs/WAVE_C_SELECTION.md; Wave D, docs/WAVE_D_SELECTION.md) and run once here with 5 seeds. L is the untuned LightGBM-residual ablation (5 seeds). The Holm family is all 30 comparisons (Wave D, section D.5); the Wave B/C verdicts under the earlier 21-comparison family are shown below for comparison. A p shown as <0.001 means no resample favoured the second model. Wave D re-uses the 2019–2020 test, which is less clean with each comparison.

## Any life stage (primary, decision rule applied)

| Model | Horizon | Seeds | PR-AUC mean ± sd | Seed ensemble | Δ vs persistence [95% CI] | p (Holm) | Recall top 10% | Brier |
|---|---|---|---|---|---|---|---|---|
| **P** Persistence rule | 28 d | – | **0.526** | – | reference (chance 0.371) | – | 0.17 | 0.266 |
| B3 Per-cell LSTM | 28 d | 3 | 0.440 ± 0.040 | 0.449 | -0.078 [-0.129, -0.022] | – | 0.15 | 0.317 |
| G ConvGRU | 28 d | 3 | 0.452 ± 0.025 | 0.492 | -0.034 [-0.071, +0.009] | 1.000 | 0.16 | 0.276 |
| G* ConvGRU tuned `w2-short-lo-focal` | 28 d | 5 | 0.461 ± 0.024 | 0.493 | -0.033 [-0.085, +0.022] | 1.000 | 0.16 | 0.242 |
| L LightGBM residual (ablation) | 28 d | 5 | 0.460 ± 0.010 | 0.460 | -0.067 [-0.112, -0.019] | 1.000 | 0.13 | 0.281 |
| M ConvLSTM | 28 d | 3 | 0.445 ± 0.053 | 0.485 | -0.041 [-0.086, +0.005] | 1.000 | 0.17 | 0.270 |
| M* ConvLSTM tuned `w2-long-lo-focal` | 28 d | 5 | 0.421 ± 0.039 | 0.432 | -0.094 [-0.146, -0.039] | 1.000 | 0.11 | 0.265 |
| P* PredRNN-v2 residual tuned `s3-long-lo-bce` | 28 d | 5 | 0.543 ± 0.077 | 0.616 | +0.089 [+0.025, +0.147] | 0.050 | 0.20 | 0.215 |
| R Persistence-residual ConvLSTM | 28 d | 3 | 0.526 ± 0.040 | 0.571 | +0.045 [-0.013, +0.098] | 1.000 | 0.21 | 0.244 |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 28 d | 5 | 0.545 ± 0.043 | 0.604 | +0.077 [+0.029, +0.122] | <0.001 ✔ | 0.21 | 0.233 |
| S* SimVP residual tuned `w2-short-hi-focal` | 28 d | 5 | 0.500 ± 0.045 | 0.505 | -0.021 [-0.076, +0.032] | 1.000 | 0.16 | 0.272 |
| U Small U-Net | 28 d | 3 | 0.454 ± 0.035 | 0.423 | -0.104 [-0.166, -0.028] | 1.000 | 0.12 | 0.357 |
| **P** Persistence rule | 42 d | – | **0.470** | – | reference (chance 0.367) | – | 0.16 | 0.289 |
| B3 Per-cell LSTM | 42 d | 3 | 0.413 ± 0.037 | 0.418 | -0.052 [-0.089, -0.005] | – | 0.13 | 0.327 |
| G ConvGRU | 42 d | 3 | 0.453 ± 0.050 | 0.480 | +0.010 [-0.032, +0.057] | 1.000 | 0.17 | 0.286 |
| G* ConvGRU tuned `w2-short-lo-focal` | 42 d | 5 | 0.442 ± 0.021 | 0.471 | +0.001 [-0.053, +0.056] | 1.000 | 0.15 | 0.251 |
| L LightGBM residual (ablation) | 42 d | 5 | 0.374 ± 0.009 | 0.373 | -0.097 [-0.145, -0.038] | 1.000 | 0.10 | 0.313 |
| M ConvLSTM | 42 d | 3 | 0.432 ± 0.060 | 0.458 | -0.012 [-0.050, +0.027] | 1.000 | 0.15 | 0.280 |
| M* ConvLSTM tuned `w2-long-lo-focal` | 42 d | 5 | 0.436 ± 0.041 | 0.453 | -0.017 [-0.068, +0.037] | 1.000 | 0.13 | 0.263 |
| P* PredRNN-v2 residual tuned `s3-long-lo-bce` | 42 d | 5 | 0.509 ± 0.067 | 0.583 | +0.113 [+0.049, +0.174] | 0.027 ✔ | 0.20 | 0.225 |
| R Persistence-residual ConvLSTM | 42 d | 3 | 0.489 ± 0.024 | 0.540 | +0.069 [+0.010, +0.123] | 0.184 | 0.20 | 0.250 |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 42 d | 5 | 0.515 ± 0.037 | 0.576 | +0.106 [+0.050, +0.158] | <0.001 ✔ | 0.21 | 0.240 |
| S* SimVP residual tuned `w2-short-hi-focal` | 42 d | 5 | 0.456 ± 0.040 | 0.462 | -0.008 [-0.065, +0.046] | 1.000 | 0.14 | 0.278 |
| U Small U-Net | 42 d | 3 | 0.448 ± 0.035 | 0.415 | -0.056 [-0.112, +0.018] | 1.000 | 0.13 | 0.368 |
| **P** Persistence rule | 56 d | – | **0.430** | – | reference (chance 0.368) | – | 0.14 | 0.307 |
| B3 Per-cell LSTM | 56 d | 3 | 0.402 ± 0.028 | 0.406 | -0.024 [-0.061, +0.020] | – | 0.12 | 0.326 |
| G ConvGRU | 56 d | 3 | 0.447 ± 0.049 | 0.470 | +0.040 [-0.003, +0.087] | 0.726 | 0.16 | 0.289 |
| G* ConvGRU tuned `w2-short-lo-focal` | 56 d | 5 | 0.447 ± 0.025 | 0.476 | +0.047 [-0.008, +0.102] | 1.000 | 0.15 | 0.255 |
| L LightGBM residual (ablation) | 56 d | 5 | 0.341 ± 0.006 | 0.340 | -0.090 [-0.145, -0.037] | 1.000 | 0.07 | 0.331 |
| M ConvLSTM | 56 d | 3 | 0.428 ± 0.063 | 0.439 | +0.010 [-0.027, +0.053] | 1.000 | 0.14 | 0.287 |
| M* ConvLSTM tuned `w2-long-lo-focal` | 56 d | 5 | 0.450 ± 0.036 | 0.468 | +0.039 [-0.013, +0.089] | 1.000 | 0.15 | 0.257 |
| P* PredRNN-v2 residual tuned `s3-long-lo-bce` | 56 d | 5 | 0.480 ± 0.054 | 0.542 | +0.112 [+0.050, +0.168] | 0.027 ✔ | 0.19 | 0.241 |
| R Persistence-residual ConvLSTM | 56 d | 3 | 0.457 ± 0.013 | 0.506 | +0.077 [+0.012, +0.131] | 0.168 | 0.19 | 0.263 |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 56 d | 5 | 0.499 ± 0.037 | 0.551 | +0.121 [+0.062, +0.171] | <0.001 ✔ | 0.20 | 0.249 |
| S* SimVP residual tuned `w2-short-hi-focal` | 56 d | 5 | 0.436 ± 0.023 | 0.442 | +0.013 [-0.032, +0.058] | 1.000 | 0.13 | 0.284 |
| U Small U-Net | 56 d | 3 | 0.412 ± 0.019 | 0.399 | -0.031 [-0.087, +0.039] | 1.000 | 0.12 | 0.378 |

Verdict:

- **M ConvLSTM:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **G ConvGRU:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **U Small U-Net:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **R Persistence-residual ConvLSTM:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce`:** beats persistence at 3 of 3 horizons, so **beats persistence overall**.
- **M* ConvLSTM tuned `w2-long-lo-focal`:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **G* ConvGRU tuned `w2-short-lo-focal`:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **L LightGBM residual (ablation):** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **P* PredRNN-v2 residual tuned `s3-long-lo-bce`:** beats persistence at 2 of 3 horizons, so **beats persistence overall**.
- **S* SimVP residual tuned `w2-short-hi-focal`:** beats persistence at 0 of 3 horizons, so **not better than persistence**.

### Waves B and C under the 21- and the 30-comparison Holm family

| Model | Horizon | p (Holm, 21) | Beats (21) | p (Holm, 30) | Beats (30) |
|---|---|---|---|---|---|
| G ConvGRU | 28 d | 1.000 | – | 1.000 | – |
| G ConvGRU | 42 d | 1.000 | – | 1.000 | – |
| G ConvGRU | 56 d | 0.528 | – | 0.726 | – |
| G* ConvGRU tuned `w2-short-lo-focal` | 28 d | 1.000 | – | 1.000 | – |
| G* ConvGRU tuned `w2-short-lo-focal` | 42 d | 1.000 | – | 1.000 | – |
| G* ConvGRU tuned `w2-short-lo-focal` | 56 d | 0.885 | – | 1.000 | – |
| M ConvLSTM | 28 d | 1.000 | – | 1.000 | – |
| M ConvLSTM | 42 d | 1.000 | – | 1.000 | – |
| M ConvLSTM | 56 d | 1.000 | – | 1.000 | – |
| M* ConvLSTM tuned `w2-long-lo-focal` | 28 d | 1.000 | – | 1.000 | – |
| M* ConvLSTM tuned `w2-long-lo-focal` | 42 d | 1.000 | – | 1.000 | – |
| M* ConvLSTM tuned `w2-long-lo-focal` | 56 d | 1.000 | – | 1.000 | – |
| R Persistence-residual ConvLSTM | 28 d | 1.000 | – | 1.000 | – |
| R Persistence-residual ConvLSTM | 42 d | 0.136 | – | 0.184 | – |
| R Persistence-residual ConvLSTM | 56 d | 0.126 | – | 0.168 | – |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 28 d | <0.001 | ✔ | <0.001 | ✔ |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 42 d | <0.001 | ✔ | <0.001 | ✔ |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 56 d | <0.001 | ✔ | <0.001 | ✔ |
| U Small U-Net | 28 d | 1.000 | – | 1.000 | – |
| U Small U-Net | 42 d | 1.000 | – | 1.000 | – |
| U Small U-Net | 56 d | 1.000 | – | 1.000 | – |

### Against R* (Wave D, secondary rule D.5.2)

A model improves on R* at a horizon only if its seed mean is above R*'s and its ensemble beats R*'s ensemble in the same paired bootstrap, Holm-corrected over these 9 comparisons, p < 0.05; overall = 2 or more horizons.

| Model | Horizon | Seed mean (R* seed mean) | Ensemble Δ vs R* [95% CI] | p (Holm, 9) | Improves on R*? |
|---|---|---|---|---|---|
| L LightGBM residual (ablation) | 28 d | 0.460 (0.545) | -0.144 [-0.214, -0.069] | 1.000 | – |
| L LightGBM residual (ablation) | 42 d | 0.374 (0.515) | -0.202 [-0.269, -0.116] | 1.000 | – |
| L LightGBM residual (ablation) | 56 d | 0.341 (0.499) | -0.211 [-0.279, -0.123] | 1.000 | – |
| P* PredRNN-v2 residual tuned `s3-long-lo-bce` | 28 d | 0.543 (0.545) | +0.012 [-0.042, +0.058] | 1.000 | – |
| P* PredRNN-v2 residual tuned `s3-long-lo-bce` | 42 d | 0.509 (0.515) | +0.007 [-0.045, +0.056] | 1.000 | – |
| P* PredRNN-v2 residual tuned `s3-long-lo-bce` | 56 d | 0.480 (0.499) | -0.008 [-0.070, +0.047] | 1.000 | – |
| S* SimVP residual tuned `w2-short-hi-focal` | 28 d | 0.500 (0.545) | -0.099 [-0.157, -0.037] | 1.000 | – |
| S* SimVP residual tuned `w2-short-hi-focal` | 42 d | 0.456 (0.515) | -0.113 [-0.174, -0.044] | 1.000 | – |
| S* SimVP residual tuned `w2-short-hi-focal` | 56 d | 0.436 (0.499) | -0.108 [-0.168, -0.036] | 1.000 | – |

- **L LightGBM residual (ablation):** improves on R* at 0 of 3 horizons, so **does not improve on R***.
- **P* PredRNN-v2 residual tuned `s3-long-lo-bce`:** improves on R* at 0 of 3 horizons, so **does not improve on R***.
- **S* SimVP residual tuned `w2-short-hi-focal`:** improves on R* at 0 of 3 horizons, so **does not improve on R***.

## Breeding (hopper/band), descriptive only

| Model | Horizon | Seeds | PR-AUC mean ± sd | Seed ensemble | Δ vs persistence [95% CI] | p (one-sided) | Recall top 10% | Brier |
|---|---|---|---|---|---|---|---|---|
| **P** Persistence rule | 28 d | – | **0.368** | – | reference (chance 0.174) | – | 0.29 | 0.140 |
| B3 Per-cell LSTM | 28 d | 3 | 0.246 ± 0.013 | 0.231 | -0.137 [-0.245, -0.038] | 0.999 | 0.10 | 0.170 |
| G ConvGRU | 28 d | 3 | 0.319 ± 0.030 | 0.328 | -0.040 [-0.182, +0.069] | 0.731 | 0.11 | 0.163 |
| M ConvLSTM | 28 d | 3 | 0.278 ± 0.060 | 0.283 | -0.085 [-0.222, +0.029] | 0.930 | 0.12 | 0.167 |
| R Persistence-residual ConvLSTM | 28 d | 3 | 0.430 ± 0.053 | 0.410 | +0.042 [-0.025, +0.096] | 0.125 | 0.31 | 0.157 |
| U Small U-Net | 28 d | 3 | 0.244 ± 0.008 | 0.241 | -0.127 [-0.238, -0.019] | 0.988 | 0.15 | 0.170 |
| **P** Persistence rule | 42 d | – | **0.290** | – | reference (chance 0.173) | – | 0.24 | 0.152 |
| B3 Per-cell LSTM | 42 d | 3 | 0.219 ± 0.025 | 0.214 | -0.076 [-0.182, +0.004] | 0.961 | 0.07 | 0.173 |
| G ConvGRU | 42 d | 3 | 0.326 ± 0.021 | 0.323 | +0.033 [-0.094, +0.135] | 0.287 | 0.12 | 0.164 |
| M ConvLSTM | 42 d | 3 | 0.261 ± 0.070 | 0.283 | -0.007 [-0.134, +0.084] | 0.538 | 0.12 | 0.166 |
| R Persistence-residual ConvLSTM | 42 d | 3 | 0.362 ± 0.035 | 0.348 | +0.058 [-0.004, +0.123] | 0.037 | 0.28 | 0.161 |
| U Small U-Net | 42 d | 3 | 0.243 ± 0.014 | 0.234 | -0.056 [-0.163, +0.023] | 0.900 | 0.13 | 0.172 |
| **P** Persistence rule | 56 d | – | **0.240** | – | reference (chance 0.172) | – | 0.20 | 0.161 |
| B3 Per-cell LSTM | 56 d | 3 | 0.212 ± 0.017 | 0.201 | -0.040 [-0.134, +0.019] | 0.865 | 0.06 | 0.175 |
| G ConvGRU | 56 d | 3 | 0.308 ± 0.023 | 0.302 | +0.062 [-0.055, +0.149] | 0.133 | 0.09 | 0.166 |
| M ConvLSTM | 56 d | 3 | 0.263 ± 0.108 | 0.283 | +0.042 [-0.055, +0.123] | 0.194 | 0.10 | 0.166 |
| R Persistence-residual ConvLSTM | 56 d | 3 | 0.324 ± 0.052 | 0.296 | +0.056 [-0.002, +0.113] | 0.029 | 0.25 | 0.164 |
| U Small U-Net | 56 d | 3 | 0.235 ± 0.018 | 0.226 | -0.014 [-0.101, +0.045] | 0.648 | 0.12 | 0.172 |

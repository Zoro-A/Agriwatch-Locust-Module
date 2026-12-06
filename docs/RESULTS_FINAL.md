# Final comparison against persistence (pre-registered rule)

Rolling-origin evaluation, 45 forecast origins per horizon in 2019–2020, PR-AUC on known cells. Rule and settings: docs/PREREGISTRATION.md. Δ = seed-ensemble PR-AUC minus persistence, paired block bootstrap over forecast origins (1000 resamples). ✔ = beats persistence at that horizon under the rule. Models marked * were tuned on 2015–2016 only (Wave C, docs/WAVE_C_SELECTION.md) and run once here with 5 seeds; the Holm family is all 21 comparisons. A p shown as <0.001 means no resample favoured persistence.

## Any life stage (primary, decision rule applied)

| Model | Horizon | Seeds | PR-AUC mean ± sd | Seed ensemble | Δ vs persistence [95% CI] | p (Holm) | Recall top 10% | Brier |
|---|---|---|---|---|---|---|---|---|
| **P** Persistence rule | 28 d | – | **0.526** | – | reference (chance 0.371) | – | 0.17 | 0.266 |
| B3 Per-cell LSTM | 28 d | 3 | 0.440 ± 0.040 | 0.449 | -0.078 [-0.129, -0.022] | – | 0.15 | 0.317 |
| G ConvGRU | 28 d | 3 | 0.452 ± 0.025 | 0.492 | -0.034 [-0.071, +0.009] | 1.000 | 0.16 | 0.276 |
| G* ConvGRU tuned `w2-short-lo-focal` | 28 d | 5 | 0.461 ± 0.024 | 0.493 | -0.033 [-0.085, +0.022] | 1.000 | 0.16 | 0.242 |
| M ConvLSTM | 28 d | 3 | 0.445 ± 0.053 | 0.485 | -0.041 [-0.086, +0.005] | 1.000 | 0.17 | 0.270 |
| M* ConvLSTM tuned `w2-long-lo-focal` | 28 d | 5 | 0.421 ± 0.039 | 0.432 | -0.094 [-0.146, -0.039] | 1.000 | 0.11 | 0.265 |
| R Persistence-residual ConvLSTM | 28 d | 3 | 0.526 ± 0.040 | 0.571 | +0.045 [-0.013, +0.098] | 1.000 | 0.21 | 0.244 |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 28 d | 5 | 0.545 ± 0.043 | 0.604 | +0.077 [+0.029, +0.122] | <0.001 ✔ | 0.21 | 0.233 |
| U Small U-Net | 28 d | 3 | 0.454 ± 0.035 | 0.423 | -0.104 [-0.166, -0.028] | 1.000 | 0.12 | 0.357 |
| **P** Persistence rule | 42 d | – | **0.470** | – | reference (chance 0.367) | – | 0.16 | 0.289 |
| B3 Per-cell LSTM | 42 d | 3 | 0.413 ± 0.037 | 0.418 | -0.052 [-0.089, -0.005] | – | 0.13 | 0.327 |
| G ConvGRU | 42 d | 3 | 0.453 ± 0.050 | 0.480 | +0.010 [-0.032, +0.057] | 1.000 | 0.17 | 0.286 |
| G* ConvGRU tuned `w2-short-lo-focal` | 42 d | 5 | 0.442 ± 0.021 | 0.471 | +0.001 [-0.053, +0.056] | 1.000 | 0.15 | 0.251 |
| M ConvLSTM | 42 d | 3 | 0.432 ± 0.060 | 0.458 | -0.012 [-0.050, +0.027] | 1.000 | 0.15 | 0.280 |
| M* ConvLSTM tuned `w2-long-lo-focal` | 42 d | 5 | 0.436 ± 0.041 | 0.453 | -0.017 [-0.068, +0.037] | 1.000 | 0.13 | 0.263 |
| R Persistence-residual ConvLSTM | 42 d | 3 | 0.489 ± 0.024 | 0.540 | +0.069 [+0.010, +0.123] | 0.136 | 0.20 | 0.250 |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 42 d | 5 | 0.515 ± 0.037 | 0.576 | +0.106 [+0.050, +0.158] | <0.001 ✔ | 0.21 | 0.240 |
| U Small U-Net | 42 d | 3 | 0.448 ± 0.035 | 0.415 | -0.056 [-0.112, +0.018] | 1.000 | 0.13 | 0.368 |
| **P** Persistence rule | 56 d | – | **0.430** | – | reference (chance 0.368) | – | 0.14 | 0.307 |
| B3 Per-cell LSTM | 56 d | 3 | 0.402 ± 0.028 | 0.406 | -0.024 [-0.061, +0.020] | – | 0.12 | 0.326 |
| G ConvGRU | 56 d | 3 | 0.447 ± 0.049 | 0.470 | +0.040 [-0.003, +0.087] | 0.528 | 0.16 | 0.289 |
| G* ConvGRU tuned `w2-short-lo-focal` | 56 d | 5 | 0.447 ± 0.025 | 0.476 | +0.047 [-0.008, +0.102] | 0.885 | 0.15 | 0.255 |
| M ConvLSTM | 56 d | 3 | 0.428 ± 0.063 | 0.439 | +0.010 [-0.027, +0.053] | 1.000 | 0.14 | 0.287 |
| M* ConvLSTM tuned `w2-long-lo-focal` | 56 d | 5 | 0.450 ± 0.036 | 0.468 | +0.039 [-0.013, +0.089] | 1.000 | 0.15 | 0.257 |
| R Persistence-residual ConvLSTM | 56 d | 3 | 0.457 ± 0.013 | 0.506 | +0.077 [+0.012, +0.131] | 0.126 | 0.19 | 0.263 |
| R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce` | 56 d | 5 | 0.499 ± 0.037 | 0.551 | +0.121 [+0.062, +0.171] | <0.001 ✔ | 0.20 | 0.249 |
| U Small U-Net | 56 d | 3 | 0.412 ± 0.019 | 0.399 | -0.031 [-0.087, +0.039] | 1.000 | 0.12 | 0.378 |

Verdict:

- **M ConvLSTM:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **G ConvGRU:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **U Small U-Net:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **R Persistence-residual ConvLSTM:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **R* Persistence-residual ConvLSTM tuned `w2-short-lo-bce`:** beats persistence at 3 of 3 horizons, so **beats persistence overall**.
- **M* ConvLSTM tuned `w2-long-lo-focal`:** beats persistence at 0 of 3 horizons, so **not better than persistence**.
- **G* ConvGRU tuned `w2-short-lo-focal`:** beats persistence at 0 of 3 horizons, so **not better than persistence**.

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

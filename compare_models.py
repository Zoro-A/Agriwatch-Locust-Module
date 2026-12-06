"""Pre-registered comparison against persistence (docs/PREREGISTRATION.md, section 4) -> docs/RESULTS_FINAL.md

python compare_models.py

For every neural model with stored rolling-origin forecasts: PR-AUC per seed (mean, sd), the seed ensemble (mean of the
seeds' risk maps), and a paired block bootstrap of the ensemble against persistence (1,000 resamples of forecast
origins, seed 0). On the any-stage target, p-values are Holm-corrected over the decision family and the decision rule
is applied: M, G, U, R x 3 horizons (Wave B), plus the Wave C tuned models M*, G*, R* once their 5-seed test runs exist
(21 comparisons). The breeding target is descriptive only. The any-stage decision table is also written to
output/decision_any.csv for the prototype.
"""
import glob, os, re, sys
import numpy as np
import pandas as pd
import config as C, metrics as Mx, rolling as R
from dataset import Samples
from baselines import Persistence
import tuning as T

MODELS = [  # code, label, kind, variant, config (None = Wave B settings)
    ("M", "ConvLSTM", "convlstm", "sight_month", None),
    ("G", "ConvGRU", "convgru", "sight_month", None),
    ("U", "Small U-Net", "unet", "sight_month", None),
    ("R", "Persistence-residual ConvLSTM", "resconvlstm", "sight_month_pers", None),
    ("B3", "Per-cell LSTM", "celllstm", "sight_month", None),
] + [(code + "*", f"{label} tuned `{T.frozen()[kind]}`", kind, T.variant_of(kind), T.frozen()[kind])
     for code, label, kind in (("R", "Persistence-residual ConvLSTM", "resconvlstm"), ("M", "ConvLSTM", "convlstm"),
                               ("G", "ConvGRU", "convgru")) if kind in T.frozen()]
FAMILY = {"M", "G", "U", "R", "M*", "G*", "R*"}
N_BOOT = 1000


def load_seeds(target, kind, variant, cfg=None):
    out = {}
    mid = f"{variant}_{cfg}" if cfg else variant
    for f in sorted(glob.glob(f"output/rolling_nn_preds_{target}_{kind}_{mid}_s[0-9].npz")):
        d = np.load(f)
        out[int(re.search(r"_s(\d+)\.npz$", f).group(1))] = {h: d[next(k for k in d.files if k.endswith(f"|{h}"))]
                                                            for h in C.HORIZONS}
    return out


def evaluate(target):
    S = Samples(target, include_all=True)
    rows = []
    for j, h in enumerate(C.HORIZONS):
        ev = R.eval_indices(S, j)
        Y, M = S.Y[ev], S.M[ev]
        pers = Persistence(0 if target == "any" else 1).predict(S, list(ev))
        rows.append(dict(code="P", label="Persistence rule", h=h, n=1, mean=Mx.pr_auc(pers, Y, M), sd=0.0,
                         ens=Mx.pr_auc(pers, Y, M), prev=Mx.prevalence(Y, M),
                         rec10=Mx.recall_at_alert_area(pers, Y, M, 10), brier=Mx.brier(pers, Y, M)))
        for code, label, kind, variant, cfg in MODELS:
            seeds = load_seeds(target, kind, variant, cfg)
            if not seeds:
                continue
            vals = [Mx.pr_auc(p[h], Y, M) for p in seeds.values()]
            ens = np.mean([p[h] for p in seeds.values()], 0)
            pb = Mx.paired_bootstrap(Mx.pr_auc, ens, pers, Y, M, n_boot=N_BOOT, seed=0)
            rows.append(dict(code=code, label=label, h=h, n=len(vals), seeds=sorted(seeds), mean=float(np.mean(vals)),
                             sd=float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan"), ens=Mx.pr_auc(ens, Y, M),
                             diff=pb["diff"], lo=pb["lo"], hi=pb["hi"], p=pb["p"], prev=Mx.prevalence(Y, M),
                             rec10=Mx.recall_at_alert_area(ens, Y, M, 10), brier=Mx.brier(ens, Y, M)))
    return rows


def decide(rows):
    fam = [r for r in rows if r["code"] in FAMILY and r["n"] >= 3]
    for r, adj in zip(fam, Mx.holm([r["p"] for r in fam]) if fam else []):
        r["p_holm"] = float(adj)
    pers = {r["h"]: r["mean"] for r in rows if r["code"] == "P"}
    for r in fam:
        r["beats"] = r["mean"] > pers[r["h"]] and r["p_holm"] < 0.05
    return len(fam)


def fmt(v, d=3):
    return "–" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.{d}f}"


def table(rows, decided):
    L = ["| Model | Horizon | Seeds | PR-AUC mean ± sd | Seed ensemble | Δ vs persistence [95% CI] | p (Holm) | Recall top 10% | Brier |" if decided else
         "| Model | Horizon | Seeds | PR-AUC mean ± sd | Seed ensemble | Δ vs persistence [95% CI] | p (one-sided) | Recall top 10% | Brier |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["h"], r["code"] != "P", r["code"])):
        sd = f" ± {r['sd']:.3f}" if r["n"] > 1 and not np.isnan(r["sd"]) else ""
        if r["code"] == "P":
            L.append(f"| **P** Persistence rule | {r['h']} d | – | **{r['mean']:.3f}** | – | reference (chance {r['prev']:.3f}) | – | {fmt(r['rec10'], 2)} | {fmt(r['brier'])} |")
            continue
        p = r.get("p_holm") if decided else r["p"]
        flag = " ✔" if r.get("beats") else ""
        ps = f"<{1 / N_BOOT:.3f}" if p == 0 else fmt(p)   # no resample at or below 0: p is below the bootstrap's resolution
        L.append(f"| {r['code']} {r['label']} | {r['h']} d | {r['n']} | {r['mean']:.3f}{sd} | {r['ens']:.3f} | "
                 f"{r['diff']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}] | {ps}{flag} | {fmt(r['rec10'], 2)} | {fmt(r['brier'])} |")
    return L


def main():
    L = ["# Final comparison against persistence (pre-registered rule)", "",
         "Rolling-origin evaluation, 45 forecast origins per horizon in 2019–2020, PR-AUC on known cells. "
         "Rule and settings: docs/PREREGISTRATION.md. Δ = seed-ensemble PR-AUC minus persistence, paired block bootstrap "
         f"over forecast origins ({N_BOOT} resamples). ✔ = beats persistence at that horizon under the rule. "
         "Models marked * were tuned on 2015–2016 only (Wave C, docs/WAVE_C_SELECTION.md) and run once here with "
         "5 seeds; the Holm family is all 21 comparisons. A p shown as <0.001 means no resample favoured persistence.", ""]
    for target in ("any", "breeding"):
        rows = evaluate(target)
        if target == "any":
            n = decide(rows)
            pd.DataFrame([{k: r.get(k) for k in ("code", "label", "h", "n", "mean", "sd", "ens", "diff", "lo", "hi", "p",
                                                 "p_holm", "beats", "prev", "rec10", "brier")} for r in rows]
                         ).to_csv("output/decision_any.csv", index=False)       # read by the prototype
            missing = [c for c, *_ in MODELS if c in FAMILY and not any(r["code"] == c and r["n"] >= 3 for r in rows)]
            L += ["## Any life stage (primary, decision rule applied)", ""]
            if missing:
                L += [f"**Provisional:** models without 3 seeds yet: {', '.join(missing)}. Holm is applied over the "
                      f"{n} complete comparisons available now.", ""]
            L += table(rows, True) + [""]
            verdict = []
            for c, label, *_ in MODELS:
                if c not in FAMILY:
                    continue
                rs = [r for r in rows if r["code"] == c and r["n"] >= 3]
                if rs:
                    k = sum(r.get("beats", False) for r in rs)
                    verdict.append(f"- **{c} {label}:** beats persistence at {k} of 3 horizons, so "
                                   + ("**beats persistence overall**." if k >= 2 else "**not better than persistence**."))
            L += ["Verdict:", ""] + (verdict or ["- no model with 3 seeds yet"]) + [""]
        else:
            L += ["## Breeding (hopper/band), descriptive only", ""] + table(rows, False) + [""]
    os.makedirs("docs", exist_ok=True)
    open("docs/RESULTS_FINAL.md", "w", encoding="utf-8").write("\n".join(L))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # Windows consoles default to cp1252
    print("\n".join(L))


if __name__ == "__main__":
    main()

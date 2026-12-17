"""Pre-registered comparison against persistence (docs/PREREGISTRATION.md, section 4) -> docs/RESULTS_FINAL.md

python compare_models.py

For every neural model with stored rolling-origin forecasts: PR-AUC per seed (mean, sd), the seed ensemble (mean of the
seeds' risk maps), and a paired block bootstrap of the ensemble against persistence (1,000 resamples of forecast
origins, seed 0). On the any-stage target, p-values are Holm-corrected over the decision family and the decision rule
is applied: M, G, U, R x 3 horizons (Wave B), the Wave C tuned models M*, G*, R*, and the Wave D models L, P*, S*
(section D.5: 30 comparisons; the earlier 21-comparison verdicts are recomputed and reported next to them). Wave D's
secondary rule compares L, P* and S* with R* (Holm over their own 9 comparisons). The breeding target is descriptive
only. The any-stage decision table is also written to output/decision_any.csv for the prototype.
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
                               ("G", "ConvGRU", "convgru")) if kind in T.frozen()] + [
    ("L", "LightGBM residual (ablation)", "resgbm", "sight_month_pers", None),     # Wave D, not tuned
] + [(code + "*", f"{label} tuned `{T.frozen()[kind]}`", kind, T.variant_of(kind), T.frozen()[kind])
     for code, label, kind in (("P", "PredRNN-v2 residual", "respredrnn"), ("S", "SimVP residual", "ressimvp"))
     if kind in T.frozen()]
FAMILY_C = {"M", "G", "U", "R", "M*", "G*", "R*"}              # Waves B + C: 21 comparisons
FAMILY = FAMILY_C | {"L", "P*", "S*"}                          # Wave D (D.5 rule 1): 30 comparisons
VS_RSTAR = ("L", "P*", "S*")                                   # Wave D (D.5 rule 2): against R*, 9 comparisons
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
        ens_of = {}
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
            row = dict(code=code, label=label, h=h, n=len(vals), seeds=sorted(seeds), mean=float(np.mean(vals)),
                       sd=float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan"), ens=Mx.pr_auc(ens, Y, M),
                       diff=pb["diff"], lo=pb["lo"], hi=pb["hi"], p=pb["p"], prev=Mx.prevalence(Y, M),
                       rec10=Mx.recall_at_alert_area(ens, Y, M, 10), brier=Mx.brier(ens, Y, M))
            ens_of[code] = (ens, row["mean"])
            if code in VS_RSTAR and "R*" in ens_of:              # same bootstrap, against R*'s ensemble
                rb = Mx.paired_bootstrap(Mx.pr_auc, ens, ens_of["R*"][0], Y, M, n_boot=N_BOOT, seed=0)
                row.update(r_mean=ens_of["R*"][1], r_diff=rb["diff"], r_lo=rb["lo"], r_hi=rb["hi"], r_p=rb["p"])
            rows.append(row)
    return rows


def decide(rows):
    """D.5 rule 1 (30-comparison family; the 21-comparison Wave C family is kept as p_holm21/beats21) and rule 2."""
    pers = {r["h"]: r["mean"] for r in rows if r["code"] == "P"}
    for family, key, beats in ((FAMILY_C, "p_holm21", "beats21"), (FAMILY, "p_holm", "beats")):
        fam = [r for r in rows if r["code"] in family and r["n"] >= 3]
        for r, adj in zip(fam, Mx.holm([r["p"] for r in fam]) if fam else []):
            r[key] = float(adj)
            r[beats] = r["mean"] > pers[r["h"]] and r[key] < 0.05
    vs = [r for r in rows if r["code"] in VS_RSTAR and r["n"] >= 3 and "r_p" in r]
    for r, adj in zip(vs, Mx.holm([r["r_p"] for r in vs]) if vs else []):
        r["r_p_holm"] = float(adj)
        r["improves"] = r["mean"] > r["r_mean"] and r["r_p_holm"] < 0.05
    return len([r for r in rows if r["code"] in FAMILY and r["n"] >= 3])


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


def ps_of(p):
    return f"<{1 / N_BOOT:.3f}" if p == 0 else fmt(p)


def family_table(rows):
    """Waves B + C verdicts under the old (21) and the new (30) Holm family, as D.5 asks."""
    L = ["| Model | Horizon | p (Holm, 21) | Beats (21) | p (Holm, 30) | Beats (30) |", "|---|---|---|---|---|---|"]
    for r in sorted((r for r in rows if r["code"] in FAMILY_C and "p_holm21" in r), key=lambda r: (r["code"], r["h"])):
        L.append(f"| {r['code']} {r['label']} | {r['h']} d | {ps_of(r['p_holm21'])} | {'✔' if r['beats21'] else '–'} | "
                 f"{ps_of(r['p_holm'])} | {'✔' if r['beats'] else '–'} |")
    return L


def rstar_table(rows):
    L = ["| Model | Horizon | Seed mean (R* seed mean) | Ensemble Δ vs R* [95% CI] | p (Holm, 9) | Improves on R*? |",
         "|---|---|---|---|---|---|"]
    for r in sorted((r for r in rows if "r_p_holm" in r), key=lambda r: (r["code"], r["h"])):
        L.append(f"| {r['code']} {r['label']} | {r['h']} d | {r['mean']:.3f} ({r['r_mean']:.3f}) | "
                 f"{r['r_diff']:+.3f} [{r['r_lo']:+.3f}, {r['r_hi']:+.3f}] | {ps_of(r['r_p_holm'])} | "
                 f"{'✔' if r['improves'] else '–'} |")
    return L


def main():
    L = ["# Final comparison against persistence (pre-registered rule)", "",
         "Rolling-origin evaluation, 45 forecast origins per horizon in 2019–2020, PR-AUC on known cells. "
         "Rule and settings: docs/PREREGISTRATION.md. Δ = seed-ensemble PR-AUC minus persistence, paired block bootstrap "
         f"over forecast origins ({N_BOOT} resamples). ✔ = beats persistence at that horizon under the rule. "
         "Models marked * were tuned on 2015–2016 only (Wave C, docs/WAVE_C_SELECTION.md; Wave D, "
         "docs/WAVE_D_SELECTION.md) and run once here with 5 seeds. L is the untuned LightGBM-residual ablation "
         "(5 seeds). The Holm family is all 30 comparisons (Wave D, section D.5); the Wave B/C verdicts under the "
         "earlier 21-comparison family are shown below for comparison. A p shown as <0.001 means no resample "
         "favoured the second model. Wave D re-uses the 2019–2020 test, which is less clean with each comparison.", ""]
    for target in ("any", "breeding"):
        rows = evaluate(target)
        if target == "any":
            n = decide(rows)
            pd.DataFrame([{k: r.get(k) for k in ("code", "label", "h", "n", "mean", "sd", "ens", "diff", "lo", "hi", "p",
                                                 "p_holm", "beats", "p_holm21", "beats21", "r_diff", "r_p_holm",
                                                 "improves", "prev", "rec10", "brier")} for r in rows]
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
            L += ["### Waves B and C under the 21- and the 30-comparison Holm family", ""] + family_table(rows) + [""]
            if any("r_p_holm" in r for r in rows):
                L += ["### Against R* (Wave D, secondary rule D.5.2)", "",
                      "A model improves on R* at a horizon only if its seed mean is above R*'s and its ensemble beats "
                      "R*'s ensemble in the same paired bootstrap, Holm-corrected over these 9 comparisons, p < 0.05; "
                      "overall = 2 or more horizons.", ""] + rstar_table(rows) + [""]
                for c in VS_RSTAR:
                    rs = [r for r in rows if r["code"] == c and "improves" in r]
                    if rs:
                        k = sum(r["improves"] for r in rs)
                        L.append(f"- **{c} {rs[0]['label']}:** improves on R* at {k} of 3 horizons, so "
                                 + ("**improves on R* overall**." if k >= 2 else "**does not improve on R***."))
                L.append("")
        else:
            L += ["## Breeding (hopper/band), descriptive only", ""] + table(rows, False) + [""]
    os.makedirs("docs", exist_ok=True)
    open("docs/RESULTS_FINAL.md", "w", encoding="utf-8").write("\n".join(L))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # Windows consoles default to cp1252
    print("\n".join(L))


if __name__ == "__main__":
    main()

"""Wave D ablation L (docs/PREREGISTRATION.md, Wave D): the LightGBM persistence-residual model, rolling origin.

python run_rolling_gbm.py [target] [seed ...]      # default: any, seeds 0-4; finished seeds are skipped

The protocol of the tabular baselines (rolling.rolling_predictions): one model per horizon, refitted every 6 origins of
that horizon on labels whose windows had ended by the cut-off. L has no tunable choice, so it is run only on the
2019-2020 test. Files use the neural runs' names (output/rolling_nn_{tag}.csv, _by_period.csv, rolling_nn_preds_{tag}.npz,
tag "{target}_resgbm_sight_month_pers_s{seed}") so compare_models.load_seeds reads them like any other seed.
"""
import os, sys, time
import numpy as np, pandas as pd
import config as C
from dataset import Samples
import metrics as Mx, rolling as R, tuning as T
from baselines import PersistenceResidualGBM

KIND, VARIANT, NAME = "resgbm", "sight_month_pers", "L persistence-residual LightGBM"


def run(S, target, seed):
    tag = T.run_tag(target, KIND, VARIANT, seed)
    if os.path.exists(f"output/rolling_nn_{tag}.csv"):
        print(f"{tag}: already done", flush=True)
        return
    t0, rows, per, allp = time.time(), [], [], {}
    for j, h in enumerate(C.HORIZONS):
        ev, preds = R.rolling_predictions(S, j, {NAME: lambda: PersistenceResidualGBM(target, seed)}, group=6)
        P, Y, M = preds[NAME].astype(np.float32), S.Y[ev], S.M[ev]
        allp[f"{NAME}|{h}"] = P
        r = Mx.summary(P, Y, M, n_boot=500)
        r.update(model=NAME, horizon=h, target=target, n_origins=len(ev), period="test", cfg="")
        r["lift"] = r["pr_auc"] / r["prevalence"]
        rows.append(r)
        half = np.array([f"{S.origin_date[k].year}{'H1' if S.origin_date[k].month <= 6 else 'H2'}" for k in ev])
        for hp in sorted(set(half)):
            s = half == hp
            per.append(dict(model=NAME, horizon=h, period=hp, origins=int(s.sum()),
                            prevalence=Mx.prevalence(Y[s], M[s]), pr_auc=Mx.pr_auc(P[s], Y[s], M[s])))
        print(f"[{target} h={h} seed {seed}] {NAME} PR-AUC {r['pr_auc']:.3f} [{r['pr_auc_lo']:.3f},{r['pr_auc_hi']:.3f}] "
              f"prev {r['prevalence']:.3f} rec@10% {r['recall@10%']:.3f} brier {r['brier']:.3f} "
              f"({time.time() - t0:.0f}s)", flush=True)
    np.savez_compressed(f"output/rolling_nn_preds_{tag}.npz", **allp)
    pd.DataFrame(per).to_csv(f"output/rolling_nn_{tag}_by_period.csv", index=False)
    pd.DataFrame(rows).to_csv(f"output/rolling_nn_{tag}.csv", index=False)      # last: marks the seed as finished


def main():
    if not T.wave_d_registered():
        sys.exit("Wave D is not in docs/PREREGISTRATION.md: it must be registered and committed before any run")
    target = sys.argv[1] if len(sys.argv) > 1 else "any"
    seeds = [int(s) for s in sys.argv[2:]] or list(T.SEEDS_FINAL)
    S = Samples(target, include_all=True)
    for seed in seeds:
        run(S, target, seed)
    print("done", flush=True)


if __name__ == "__main__":
    main()

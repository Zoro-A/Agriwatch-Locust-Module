"""Wave C / Wave D selection (docs/PREREGISTRATION.md, sections C.3 and D.3), from the 2015-2016 development runs only.

python select_configs.py            # Wave C: R, M, G
python select_configs.py --wave D   # Wave D: P, S (added to frozen.json; the Wave C entries are never changed)

Dev score = pooled PR-AUC averaged over the 3 horizons, then over the 2 dev seeds. Per model the best configuration
wins; one within 0.001 of it with fewer parameters is preferred. Writes output/tune/frozen.json and
docs/WAVE_{C,D}_SELECTION.md. Refuses to choose while any grid run of the wave is missing.
"""
import argparse, glob, json, os, re, sys
import pandas as pd
import nn_models as N
import tuning as T

TIE = 0.001


def n_params(kind, cfg):
    st = T.settings(cfg)
    return N.n_params(N.NeuralRisk(kind, variant=T.variant_of(kind), hidden=st["hidden"], device="cpu")._new())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", default="C", choices=["C", "D"])
    wave = ap.parse_args().wave
    kinds = T.KINDS if wave == "C" else T.KINDS_D
    rows = []
    for f in glob.glob("output/tune/rolling_nn_dev_*_s[0-9].csv"):
        m = re.search(r"rolling_nn_dev_any_(\w+?)_(sight_month(?:_pers)?)_(\w\d-\w+-\w+-\w+)_s(\d)\.csv$", f)
        if m[1] not in kinds:
            continue
        d = pd.read_csv(f)
        rows.append(dict(kind=m[1], cfg=m[3], seed=int(m[4]), score=d.pr_auc.mean(),
                         **{f"h{int(h)}": v for h, v in zip(d.horizon, d.pr_auc)}))
    R = pd.DataFrame(rows)
    need = len(kinds) * len(T.GRID) * len(T.SEEDS_DEV)
    if len(R) < need:
        sys.exit(f"only {len(R)} of {need} development runs are finished; selection waits for all of them")
    g = R.groupby(["kind", "cfg"]).agg(score=("score", "mean"), sd=("score", "std"), h28=("h28", "mean"),
                                       h42=("h42", "mean"), h56=("h56", "mean"), seeds=("seed", "count")).reset_index()
    g["params"] = [n_params(k, c) for k, c in zip(g.kind, g.cfg)]
    chosen, L = {}, [f"# Wave {wave} selection (development period 2015–2016, any stage)", "",
                     f"Rule: docs/PREREGISTRATION.md section {wave}.3 (C.3 for both waves). Score = pooled PR-AUC averaged "
                     "over the 3 horizons and the 2 seeds. The 2019–2020 test was not used. `s2-short-hi-bce` is the "
                     "Wave B setting.", ""]
    for kind in kinds:
        k = g[g.kind == kind].sort_values("score", ascending=False).reset_index(drop=True)
        best = k.score.iloc[0]
        near = k[k.score >= best - TIE].sort_values(["params", "score"], ascending=[True, False])
        chosen[kind] = near.cfg.iloc[0]
        ctrl = k[k.cfg == T.DEFAULT].iloc[0]
        L += [f"## {kind}: chosen `{chosen[kind]}` (dev score {k[k.cfg == chosen[kind]].score.iloc[0]:.3f}; "
              f"Wave B setting {ctrl.score:.3f}, rank {int(k.index[k.cfg == T.DEFAULT][0]) + 1} of {len(k)})", "",
              "| Rank | Config | Dev score | sd (seeds) | 28 d | 42 d | 56 d | Params |", "|---|---|---|---|---|---|---|---|"]
        for i, r in k.iterrows():
            mark = " ◀ chosen" if r.cfg == chosen[kind] else (" (Wave B)" if r.cfg == T.DEFAULT else "")
            L.append(f"| {i + 1} | `{r.cfg}`{mark} | {r.score:.3f} | {r.sd:.3f} | {r.h28:.3f} | {r.h42:.3f} | {r.h56:.3f} | {r.params:,} |")
        L.append("")
    os.makedirs("output/tune", exist_ok=True)
    frozen = T.frozen()
    clash = {k: v for k, v in chosen.items() if k in frozen and frozen[k] != v}
    if clash:
        sys.exit(f"refusing to change committed choices {clash}: a frozen configuration is never re-selected")
    json.dump({**frozen, **chosen}, open(T.FROZEN, "w"), indent=2)
    open(f"docs/WAVE_{wave}_SELECTION.md", "w", encoding="utf-8").write("\n".join(L))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("\n".join(L))
    print("frozen:", chosen)


if __name__ == "__main__":
    main()

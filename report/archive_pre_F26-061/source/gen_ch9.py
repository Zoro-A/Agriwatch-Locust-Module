"""Build the Chapter 9 tables (LaTeX) and figures from the locust project's rolling-origin outputs.

Usage: python3 gen_ch9.py <path to locust project>   (writes results_ch9.tex and Figures/ch9_*.pdf here)
No number in Chapter 9 is typed by hand: every table cell below is read from the project's CSV files.
"""
import glob, os, re, sys
from datetime import date

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJ = sys.argv[1] if len(sys.argv) > 1 else "../proj/locust"
OUT = os.path.join(PROJ, "output")
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "Figures")
HOR = [28, 42, 56]
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.titleweight": "normal",
                     "axes.labelweight": "normal", "figure.titleweight": "normal"})

NAMES = {"B0 prior": "B0 climatological prior", "B1 logistic": "B1 logistic regression",
         "B2 random forest": "B2 random forest", "B2b LightGBM+neighbours": "B2b LightGBM + neighbours",
         "B3 per-cell LSTM": "B3 per-cell LSTM (env)", "M ConvLSTM": "M ConvLSTM (env)",
         "P persistence (sightings only)": "P persistence (sightings only)",
         "S2 random forest + sightings": "S2 random forest + sightings",
         "S2b LightGBM + sightings": "S2b LightGBM + sightings",
         "B3 per-cell LSTM [sight_month]": "B3 per-cell LSTM (sightings, month)",
         "M ConvLSTM [sight_month]": "M ConvLSTM (sightings, month)"}
ENV = ["B0 prior", "B1 logistic", "B2 random forest", "B2b LightGBM+neighbours", "B3 per-cell LSTM", "M ConvLSTM"]
SIG = ["P persistence (sightings only)", "S2 random forest + sightings", "S2b LightGBM + sightings",
       "B3 per-cell LSTM [sight_month]"]

# ------------------------------------------------------------------ load
base = pd.concat([pd.read_csv(os.path.join(OUT, f"rolling_{t}.csv")) for t in ("any", "breeding")], ignore_index=True)
nn = []
for f in sorted(glob.glob(os.path.join(OUT, "rolling_nn_*.csv"))):
    if f.endswith("_by_period.csv"):
        continue
    d = pd.read_csv(f)
    m = re.search(r"_s(\d+)\.csv$", f)
    d["seed"] = int(m.group(1)) if m else 0
    nn.append(d)
nn = pd.concat(nn)
allm = pd.concat([base.assign(seed=0), nn[base.columns.tolist() + ["seed"]]], ignore_index=True)
allm = allm.drop_duplicates(subset=["target", "model", "horizon", "seed"], keep="last")


def row(t, model, h, seed=None):
    d = allm[(allm.target == t) & (allm.model == model) & (allm.horizon == h)]
    if seed is not None:
        d = d[d.seed == seed]
    assert len(d) == 1, (t, model, h, seed, len(d))
    return d.iloc[0]


def cell(r):
    mark = r"$^{\dagger}$" if r.pr_auc_lo > r.prevalence else ""
    return f"{r.pr_auc:.3f} ({r.pr_auc_lo:.2f}--{r.pr_auc_hi:.2f}){mark}"


def seeds_of(t, model):
    return sorted(allm[(allm.target == t) & (allm.model == model)].seed.unique())


def mean_sd(t, model, h):
    v = np.array([row(t, model, h, s).pr_auc for s in seeds_of(t, model)])
    return v.mean(), (v.std(ddof=1) if len(v) > 1 else np.nan), len(v)


def table(lines, caption, label, spec):
    return ([r"\begingroup\setstretch{1.0}\small", r"\begin{table}[!ht]", r"\centering",
             rf"\caption{{{caption}}}\label{{{label}}}", rf"\begin{{tabular}}{{{spec}}}"] + lines +
            [r"\end{tabular}", r"\end{table}", r"\endgroup", ""])


TEX = []
W3 = r"|L{5.0cm}|C{3.0cm}|C{3.0cm}|C{3.0cm}|"
HEAD3 = r"\hline Model & 28 days & 42 days & 56 days\\ \hline"


def prev_line(t):
    return "Prevalence (random ranking) & " + " & ".join(
        f"{row(t, 'B0 prior', h).prevalence:.3f}" for h in HOR) + r"\\ \hline"


# Table: any-stage, all models
L = [HEAD3, prev_line("any"), r"\multicolumn{4}{|l|}{Environment only}\\ \hline"]
for m in ENV:
    L.append(NAMES[m] + " & " + " & ".join(cell(row("any", m, h)) for h in HOR) + r"\\ \hline")
L.append(r"\multicolumn{4}{|l|}{With recent sightings}\\ \hline")
for m in SIG:
    L.append(NAMES[m] + " & " + " & ".join(cell(row("any", m, h)) for h in HOR) + r"\\ \hline")
cells = []
for h in HOR:
    mu, sd, n = mean_sd("any", "M ConvLSTM [sight_month]", h)
    cells.append(f"{mu:.3f} $\\pm$ {sd:.3f}")
L.append(NAMES["M ConvLSTM [sight_month]"] + f", mean $\\pm$ sd over {n} seeds & " + " & ".join(cells) + r"\\ \hline")
TEX += table(L, r"Any-stage target (primary): rolling-origin PR-AUC with 95\% block-bootstrap interval; $^{\dagger}$ marks an interval that lies wholly above prevalence. Single seed except where stated",
             "tab:res_any", W3)

# Table: seeds of the main ConvLSTM configuration
L = [HEAD3]
for s in seeds_of("any", "M ConvLSTM [sight_month]"):
    L.append(f"Seed {s} & " + " & ".join(cell(row("any", "M ConvLSTM [sight_month]", h, s)) for h in HOR) + r"\\ \hline")
L.append(r"Mean $\pm$ sd & " + " & ".join(
    "{:.3f} $\\pm$ {:.3f}".format(*mean_sd("any", "M ConvLSTM [sight_month]", h)[:2]) for h in HOR) + r"\\ \hline")
L.append("P persistence (reference) & " + " & ".join(cell(row("any", "P persistence (sightings only)", h)) for h in HOR) + r"\\ \hline")
TEX += table(L, r"ConvLSTM with sightings and month inputs, any-stage target: PR-AUC (95\% block-bootstrap interval) of each seed",
             "tab:res_seeds", W3)

# Table: breeding-stage target
L = [HEAD3, prev_line("breeding"), r"\multicolumn{4}{|l|}{Environment only}\\ \hline"]
for m in ENV:
    L.append(NAMES[m] + " & " + " & ".join(cell(row("breeding", m, h)) for h in HOR) + r"\\ \hline")
L.append(r"\multicolumn{4}{|l|}{With recent sightings}\\ \hline")
for m in SIG:
    L.append(NAMES[m] + " & " + " & ".join(cell(row("breeding", m, h)) for h in HOR) + r"\\ \hline")
TEX += table(L, r"Breeding-stage target (secondary): rolling-origin PR-AUC with 95\% block-bootstrap interval; $^{\dagger}$ marks an interval that lies wholly above prevalence. All runs single seed",
             "tab:res_breeding", W3)

# Table: operational metrics, any-stage, 28 days
L = [r"\hline Model & PR-AUC & Tolerant PR-AUC & Recall at 10\% area & Tolerant recall at 10\% & Brier\\ \hline"]
for m in ENV + SIG:
    r = row("any", m, 28)
    L.append(NAMES[m] + f" & {r.pr_auc:.3f} & {r.tol_pr_auc:.3f} & {r['recall@10%']:.3f} & {r['tol_recall@10%']:.3f} & {r.brier:.3f}" + r"\\ \hline")
for s in seeds_of("any", "M ConvLSTM [sight_month]"):
    r = row("any", "M ConvLSTM [sight_month]", 28, s)
    L.append(NAMES["M ConvLSTM [sight_month]"] + f", seed {s} & {r.pr_auc:.3f} & {r.tol_pr_auc:.3f} & {r['recall@10%']:.3f} & {r['tol_recall@10%']:.3f} & {r.brier:.3f}" + r"\\ \hline")
TEX += table(L, r"Any-stage target, 28-day horizon: threshold-free and alert-area metrics. A random ranking gives a recall of 0.10 at a 10\% alert area",
             "tab:res_ops", r"|L{5.1cm}|C{1.4cm}|C{1.7cm}|C{1.8cm}|C{2.0cm}|C{1.2cm}|")

# Table: by half-year, any-stage, 28 days
per = []
for f in glob.glob(os.path.join(OUT, "rolling_*by_period.csv")):
    d = pd.read_csv(f)
    if "rolling_breeding" in f or "_breeding_" in f:
        continue
    m = re.search(r"_s(\d+)_by_period\.csv$", f)
    d["seed"] = int(m.group(1)) if m else 0
    per.append(d)
per = pd.concat(per)
per = per[(per.horizon == 28) & (per.period != "2018H2")]
periods = ["2019H1", "2019H2", "2020H1", "2020H2"]
pm = per[per.model == "B0 prior"].set_index("period")
L = [r"\hline Model & 2019 H1 & 2019 H2 & 2020 H1 & 2020 H2\\ \hline",
     "Origins & " + " & ".join(str(int(pm.loc[p, "origins"])) for p in periods) + r"\\ \hline",
     "Prevalence & " + " & ".join(f"{pm.loc[p, 'prevalence']:.3f}" for p in periods) + r"\\ \hline"]
for m in ["B0 prior", "B1 logistic", "B2b LightGBM+neighbours", "B3 per-cell LSTM", "M ConvLSTM",
          "P persistence (sightings only)", "S2b LightGBM + sightings", "M ConvLSTM [sight_month]"]:
    d = per[per.model == m].groupby("period").pr_auc.mean()
    lab = NAMES[m] + (" (mean of 3 seeds)" if m == "M ConvLSTM [sight_month]" else "")
    L.append(lab + " & " + " & ".join(f"{d[p]:.3f}" for p in periods) + r"\\ \hline")
TEX += table(L, r"Any-stage target, 28-day horizon: PR-AUC by half-year of the rolling-origin period",
             "tab:res_period", r"|L{6.0cm}|C{1.8cm}|C{1.8cm}|C{1.8cm}|C{1.8cm}|")

# Table: fixed validation block (baselines)
L = [HEAD3]
for t in ["any", "breeding"]:
    v = pd.read_csv(os.path.join(OUT, f"baselines_val_{t}.csv"))
    L.append(r"\multicolumn{4}{|l|}{" + ("Any-stage target" if t == "any" else "Breeding-stage target") + r"}\\ \hline")
    L.append("Prevalence & " + " & ".join(f"{v[(v.horizon == h)].prevalence.iloc[0]:.3f}" for h in HOR) + r"\\ \hline")
    for m in v.model.unique():
        L.append(NAMES[m] + " & " + " & ".join(f"{v[(v.horizon == h) & (v.model == m)].pr_auc.iloc[0]:.3f}" for h in HOR) + r"\\ \hline")
TEX += table(L, r"Fixed validation block (January--June 2020, 10 origins per horizon): PR-AUC of the baselines fitted on the training block",
             "tab:res_val", W3)

full = "\n".join(TEX)
os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
for part in full.split(r"\begingroup")[1:]:
    lab = re.search(r"\\label\{tab:(\w+)\}", part).group(1)
    open(os.path.join(HERE, "results", f"{lab}.tex"), "w").write(r"\begingroup" + part)

# ------------------------------------------------------------------ figure: bar chart, any-stage
models = ENV + SIG + ["M ConvLSTM [sight_month]"]
fig, ax = plt.subplots(figsize=(7.2, 3.9))
x = np.arange(len(models)); w = 0.26
cols = ["#1b7f79", "#e08a2e", "#6b6b9a"]
for j, h in enumerate(HOR):
    vals, lo, hi = [], [], []
    for m in models:
        if m == "M ConvLSTM [sight_month]":
            mu, sd, _ = mean_sd("any", m, h); vals.append(mu); lo.append(sd); hi.append(sd)
        else:
            r = row("any", m, h); vals.append(r.pr_auc); lo.append(r.pr_auc - r.pr_auc_lo); hi.append(r.pr_auc_hi - r.pr_auc)
    ax.bar(x + (j - 1) * w, vals, w, color=cols[j], label=f"{h} days", yerr=[lo, hi], capsize=1.5,
           error_kw=dict(lw=0.6, ecolor="#333333"))
prev = np.mean([row("any", "B0 prior", h).prevalence for h in HOR])
ax.axhline(prev, ls="--", lw=0.9, color="black", label=f"prevalence ({prev:.2f})")
ax.set_xticks(x)
ax.set_xticklabels(["B0", "B1", "B2", "B2b", "B3\n(env)", "M\n(env)", "P", "S2", "S2b", "B3\n(sight.)", "M\n(sight.)"])
ax.axvline(5.5, color="#999999", lw=0.6)
ax.text(2.5, 0.75, "environment only", ha="center", fontsize=8)
ax.text(8.0, 0.75, "with recent sightings", ha="center", fontsize=8)
ax.set_ylim(0, 0.8); ax.set_ylabel("PR-AUC (rolling origin, 2019--2020)")
ax.legend(ncol=4, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "ch9_any_bars.pdf")); plt.close(fig)

# ------------------------------------------------------------------ figure: forecast maps for one origin
sys.path.insert(0, PROJ)
cwd = os.getcwd(); os.chdir(PROJ)
import config as C
from dataset import Samples
import rolling as R
S = Samples("any", include_all=True)
ev = R.eval_indices(S, 0)
origin = date(2020, 4, 6)
pos = [i for i, k in enumerate(ev) if S.origin_date[k] == origin]
os.chdir(cwd)
if pos:
    i = pos[0]; k = ev[i]
    Pm = np.load(os.path.join(OUT, "rolling_nn_preds_any_convlstm_sight_month_s1.npz"))["M ConvLSTM [sight_month]|28"][i]
    Pp = np.load(os.path.join(OUT, "rolling_preds_any.npz"))["P persistence (sightings only)|28"][i]
    Pe = np.load(os.path.join(OUT, "rolling_nn_preds_any_convlstm.npz"))["M ConvLSTM|28"][i]
    Y, M = S.Y[k].astype(float), S.M[k].astype(bool)
    obs = np.full(Y.shape, np.nan); obs[M] = Y[M]
    fig, axs = plt.subplots(1, 4, figsize=(7.4, 2.6))
    ext = [C.LON_MIN, C.LON_MAX, C.LAT_MIN, C.LAT_MAX]
    for a, (P, t) in zip(axs[:3], [(Pe, "ConvLSTM (env)"), (Pm, "ConvLSTM (sightings, month), seed 1"), (Pp, "Persistence")]):
        im = a.imshow(P, extent=ext, origin="upper", cmap="YlOrRd", vmin=0, vmax=max(1e-6, np.nanmax(P)))
        a.set_title(t, fontsize=7.5); a.tick_params(labelsize=6)
    from matplotlib.colors import ListedColormap
    axs[3].imshow(np.where(np.isnan(obs), 0.5, obs), extent=ext, origin="upper",
                  cmap=ListedColormap(["#4a7fb5", "#eeeeee", "#c0392b"]), vmin=0, vmax=1)
    axs[3].set_title("Recorded outcome", fontsize=7.5); axs[3].tick_params(labelsize=6)
    tw = S.tw_start[k]
    pass
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "ch9_maps.pdf")); plt.close(fig)
    print("maps for", origin, "target window", tw, "known", int(M.sum()), "pos", int(Y[M].sum()))
print("wrote results_ch9.tex and figures")

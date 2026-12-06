"""Build the Chapter 9 tables (LaTeX) and figures from the locust project's rolling-origin outputs.

Usage: python3 gen_ch9.py <path to locust project>   (writes results/*.tex and Figures/ch9_*.pdf here)
Tables use the report's style (normal size, a short caption for the List of Tables); the example maps are written
both as one figure (ch9_maps.pdf) and as one file per panel (ch9_maps_p1.pdf to ch9_maps_p5.pdf), which the report uses.
No number in Chapter 9 is typed by hand: every table cell below is read from the project's CSV files.
The decision-rule table is read from output/decision_any.csv, which the project's compare_models.py writes
(pre-registered rule: seed-ensemble paired block bootstrap against persistence, Holm over 21 comparisons).
"""
import glob, json, os, re, sys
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

FROZEN = json.load(open(os.path.join(OUT, "tune", "frozen.json")))
RS, MS, GS = (f"R persistence-residual ConvLSTM [sight_month_pers] {{{FROZEN['resconvlstm']}}}",
              f"M ConvLSTM [sight_month] {{{FROZEN['convlstm']}}}", f"G ConvGRU [sight_month] {{{FROZEN['convgru']}}}")
NAMES = {"B0 prior": "B0 climatological prior", "B1 logistic": "B1 logistic regression",
         "B2 random forest": "B2 random forest", "B2b LightGBM+neighbours": "B2b LightGBM + neighbours",
         "B3 per-cell LSTM": "B3 per-cell LSTM (env)", "M ConvLSTM": "M ConvLSTM (env)",
         "P persistence (sightings only)": "P persistence (sightings only)",
         "S2 random forest + sightings": "S2 random forest + sightings",
         "S2b LightGBM + sightings": "S2b LightGBM + sightings",
         "B3 per-cell LSTM [sight_month]": "B3 per-cell LSTM (sightings, month)",
         "M ConvLSTM [sight_month]": "M ConvLSTM (sightings, month)",
         "G ConvGRU [sight_month]": "G ConvGRU (sightings, month)",
         "U small U-Net [sight_month]": "U small U-Net (sightings, month)",
         "R persistence-residual ConvLSTM [sight_month_pers]": "R persistence-residual ConvLSTM",
         MS: "M* ConvLSTM, tuned", GS: "G* ConvGRU, tuned", RS: "R* persistence-residual ConvLSTM, tuned"}
ENV = ["B0 prior", "B1 logistic", "B2 random forest", "B2b LightGBM+neighbours", "B3 per-cell LSTM", "M ConvLSTM"]
SIG = ["P persistence (sightings only)", "S2 random forest + sightings", "S2b LightGBM + sightings",
       "B3 per-cell LSTM [sight_month]", "M ConvLSTM [sight_month]"]
WAVEB = ["G ConvGRU [sight_month]", "U small U-Net [sight_month]", "R persistence-residual ConvLSTM [sight_month_pers]"]
WAVEC = [MS, GS, RS]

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
dec = pd.read_csv(os.path.join(OUT, "decision_any.csv"))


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


def auto(t, model, h):
    """Single run: value with its bootstrap interval. Several seeds: mean +- sd over the seeds."""
    if len(seeds_of(t, model)) > 1:
        mu, sd, n = mean_sd(t, model, h)
        return f"{mu:.3f} $\\pm$ {sd:.3f}"
    return cell(row(t, model, h))


def label(t, model):
    n = len(seeds_of(t, model))
    return NAMES[model] + (f", {n} seeds" if n > 1 else "")


def table(lines, caption, label_, spec, short=None, colsep=None):
    cap = rf"\caption[{short}]{{{caption}}}" if short else rf"\caption{{{caption}}}"
    sep = [rf"\setlength{{\tabcolsep}}{{{colsep}}}"] if colsep else []
    return ([r"\begingroup\setstretch{1.0}\normalsize", r"\begin{table}[!ht]", r"\centering"] + sep + [
             rf"{cap}\label{{{label_}}}", rf"\begin{{tabular}}{{{spec}}}"] + lines +
            [r"\end{tabular}", r"\end{table}", r"\endgroup", ""])


TEX = []
W3 = r"|L{5.0cm}|C{3.0cm}|C{3.0cm}|C{3.0cm}|"
HEAD3 = r"\hline Model & 28 days & 42 days & 56 days\\ \hline"


def prev_line(t):
    return "Prevalence (random ranking) & " + " & ".join(
        f"{row(t, 'B0 prior', h).prevalence:.3f}" for h in HOR) + r"\\ \hline"


def block(t, models):
    return [label(t, m) + " & " + " & ".join(auto(t, m, h) for h in HOR) + r"\\ \hline"
            for m in models if seeds_of(t, m)]


# Table: any-stage, all models
L = [HEAD3, prev_line("any"), r"\multicolumn{4}{|l|}{Environment only}\\ \hline"] + block("any", ENV)
L += [r"\multicolumn{4}{|l|}{With recent sightings}\\ \hline"] + block("any", SIG)
L += [r"\multicolumn{4}{|l|}{Pre-registered models, default settings (Wave B)}\\ \hline"] + block("any", WAVEB)
L += [r"\multicolumn{4}{|l|}{Pre-registered models, settings tuned on 2015--2016 (Wave C)}\\ \hline"] + block("any", WAVEC)
TEX += table(L, r"Any-stage target (primary): rolling-origin PR-AUC with 95\% block-bootstrap interval, or mean $\pm$ sd over seeds",
             "tab:res_any", W3, short=r"Any-stage target: rolling-origin PR-AUC")

# Table: seeds of the main ConvLSTM configuration
L = [HEAD3]
for s in seeds_of("any", "M ConvLSTM [sight_month]"):
    L.append(f"Seed {s} & " + " & ".join(cell(row("any", "M ConvLSTM [sight_month]", h, s)) for h in HOR) + r"\\ \hline")
L.append(r"Mean $\pm$ sd & " + " & ".join(
    "{:.3f} $\\pm$ {:.3f}".format(*mean_sd("any", "M ConvLSTM [sight_month]", h)[:2]) for h in HOR) + r"\\ \hline")
L.append("P persistence (reference) & " + " & ".join(cell(row("any", "P persistence (sightings only)", h)) for h in HOR) + r"\\ \hline")
TEX += table(L, r"ConvLSTM with sightings and month inputs, any-stage target: PR-AUC (95\% block-bootstrap interval) of each seed",
             "tab:res_seeds", W3, short=r"ConvLSTM with sightings and month inputs: PR-AUC by seed")

# Table: seeds of R*, and its seed ensemble
L = [HEAD3]
for s in seeds_of("any", RS):
    L.append(f"Seed {s} & " + " & ".join(cell(row("any", RS, h, s)) for h in HOR) + r"\\ \hline")
L.append(r"Mean $\pm$ sd & " + " & ".join("{:.3f} $\\pm$ {:.3f}".format(*mean_sd("any", RS, h)[:2]) for h in HOR) + r"\\ \hline")
L.append(f"Seed ensemble (mean of the {len(seeds_of('any', RS))} risk maps) & " + " & ".join(
    f"{dec[(dec.code == 'R*') & (dec.h == h)].ens.iloc[0]:.3f}" for h in HOR) + r"\\ \hline")
L.append("P persistence (reference) & " + " & ".join(cell(row("any", "P persistence (sightings only)", h)) for h in HOR) + r"\\ \hline")
TEX += table(L, r"R$^*$, the tuned persistence-residual ConvLSTM, any-stage target: PR-AUC (95\% block-bootstrap interval) of each seed and of the seed ensemble",
             "tab:res_rstar", W3, short=r"R$^*$: PR-AUC by seed and of the seed ensemble")

# Table: the pre-registered decision rule
CODE = {"M": "M", "G": "G", "U": "U", "R": "R", "M*": "M$^*$", "G*": "G$^*$", "R*": "R$^*$"}


def fmt_p(p):
    return "$<$0.001" if p == 0 else f"{p:.3f}"


L = [r"\hline Model & Seeds & Mean $\pm$ sd & Ensemble & $\Delta$ vs P & 95\% interval of $\Delta$ & Holm $p$ & Passes\\ \hline"]
for h in HOR:
    p = dec[(dec.code == "P") & (dec.h == h)].iloc[0]
    L.append(rf"\multicolumn{{8}}{{|l|}}{{{h} days: persistence {p['mean']:.3f}, prevalence {p.prev:.3f}}}\\ \hline")
    for c in ["M", "G", "U", "R", "M*", "G*", "R*"]:
        r = dec[(dec.code == c) & (dec.h == h)].iloc[0]
        ok = str(r.beats) == "True"
        L.append(f"{CODE[c]} & {int(r.n)} & {r['mean']:.3f} $\\pm$ {r.sd:.3f} & {r.ens:.3f} & "
                 f"${r['diff']:+.3f}$ & ${r.lo:+.3f}$ to ${r.hi:+.3f}$ & {fmt_p(r.p_holm)} & {'yes' if ok else 'no'}" + r"\\ \hline")
TEX += table(L, r"Pre-registered decision rule applied to the any-stage target (21 comparisons, Holm-corrected). "
             r"M is the ConvLSTM, G the ConvGRU, U the small U-Net and R the persistence-residual ConvLSTM; "
             r"an asterisk marks settings tuned on 2015--2016. $\Delta$ is the seed-ensemble PR-AUC minus that of persistence (P)",
             "tab:res_rule", r"|L{1.2cm}|C{1.1cm}|C{2.5cm}|C{1.7cm}|C{1.5cm}|C{3.3cm}|C{1.4cm}|C{1.3cm}|",
             short=r"Pre-registered decision rule, any-stage target", colsep="3pt")

# Table: Wave C selection on the development period
rows = []
for f in glob.glob(os.path.join(OUT, "tune", "rolling_nn_dev_*_s[0-9].csv")):
    m = re.search(r"rolling_nn_dev_any_(\w+?)_(sight_month(?:_pers)?)_(\w\d-\w+-\w+-\w+)_s(\d)\.csv$", f)
    rows.append(dict(kind=m[1], cfg=m[3], seed=int(m[4]), score=pd.read_csv(f).pr_auc.mean(),
                     prev=pd.read_csv(f).prevalence.mean()))
dev = pd.DataFrame(rows)
g = dev.groupby(["kind", "cfg"]).score.mean().reset_index()
L = [r"\hline Model & Configurations $\times$ seeds & Chosen setting & Dev score & Default setting (rank) & Seed sd (median)\\ \hline"]
for kind, code in [("resconvlstm", "R"), ("convlstm", "M"), ("convgru", "G")]:
    k = g[g.kind == kind].sort_values("score", ascending=False).reset_index(drop=True)
    ch = FROZEN[kind]
    rank = int(k.index[k.cfg == "s2-short-hi-bce"][0]) + 1
    sd = dev[dev.kind == kind].groupby("cfg").score.std().median()
    L.append(f"{code} & {k.shape[0]} $\\times$ {dev[dev.kind == kind].seed.nunique()} & \\texttt{{{ch}}} & "
             f"{k[k.cfg == ch].score.iloc[0]:.3f} & {k[k.cfg == 's2-short-hi-bce'].score.iloc[0]:.3f} ({rank} of {k.shape[0]}) & {sd:.3f}" + r"\\ \hline")
TEX += table(L, r"Wave C: selection of the settings on the 2015--2016 development period",
             "tab:res_wavec", r"|L{1.2cm}|C{2.4cm}|C{3.5cm}|C{1.6cm}|C{2.7cm}|C{1.9cm}|")

# Table: breeding-stage target
L = [HEAD3, prev_line("breeding"), r"\multicolumn{4}{|l|}{Environment only}\\ \hline"] + block("breeding", ENV)
L += [r"\multicolumn{4}{|l|}{With recent sightings}\\ \hline"] + block("breeding", SIG)
L += [r"\multicolumn{4}{|l|}{Pre-registered models, default settings (Wave B)}\\ \hline"] + block("breeding", WAVEB)
TEX += table(L, r"Breeding-stage target (secondary, descriptive only): rolling-origin PR-AUC with 95\% block-bootstrap interval, or mean $\pm$ sd over seeds",
             "tab:res_breeding", W3, short=r"Breeding-stage target: rolling-origin PR-AUC")

# Table: operational metrics, any-stage, 28 days
L = [r"\hline Model & PR-AUC & Tolerant PR-AUC & Recall at 10\% area & Tolerant recall at 10\% & Brier\\ \hline"]
for m in ENV + SIG + WAVEB + WAVEC:
    ss = seeds_of("any", m)
    rs = [row("any", m, 28, s) for s in ss] if len(ss) > 1 else [row("any", m, 28)]
    av = lambda k: np.mean([r[k] for r in rs])
    lab = NAMES[m] + (f", mean of {len(ss)} seeds" if len(ss) > 1 else "")
    L.append(lab + f" & {av('pr_auc'):.3f} & {av('tol_pr_auc'):.3f} & {av('recall@10%'):.3f} & {av('tol_recall@10%'):.3f} & {av('brier'):.3f}" + r"\\ \hline")
TEX += table(L, r"Any-stage target, 28-day horizon: threshold-free and alert-area metrics",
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
          "P persistence (sightings only)", "S2b LightGBM + sightings", "M ConvLSTM [sight_month]",
          "R persistence-residual ConvLSTM [sight_month_pers]", RS]:
    d = per[per.model == m].groupby("period").pr_auc.mean()
    n = per[per.model == m].seed.nunique()
    lab = NAMES[m] + (f" (mean of {n} seeds)" if n > 1 else "")
    L.append(lab + " & " + " & ".join(f"{d[p]:.3f}" for p in periods) + r"\\ \hline")
TEX += table(L, r"Any-stage target, 28-day horizon: PR-AUC by half-year of the rolling-origin period",
             "tab:res_period", r"|L{6.0cm}|C{1.8cm}|C{1.8cm}|C{1.8cm}|C{1.8cm}|", short=r"Any-stage target, 28-day horizon: PR-AUC by half-year")

# Table: fixed validation block (baselines)
L = [HEAD3]
for t in ["any", "breeding"]:
    v = pd.read_csv(os.path.join(OUT, f"baselines_val_{t}.csv"))
    L.append(r"\multicolumn{4}{|l|}{" + ("Any-stage target" if t == "any" else "Breeding-stage target") + r"}\\ \hline")
    L.append("Prevalence & " + " & ".join(f"{v[(v.horizon == h)].prevalence.iloc[0]:.3f}" for h in HOR) + r"\\ \hline")
    for m in v.model.unique():
        L.append(NAMES[m] + " & " + " & ".join(f"{v[(v.horizon == h) & (v.model == m)].pr_auc.iloc[0]:.3f}" for h in HOR) + r"\\ \hline")
TEX += table(L, r"Fixed validation block (January--June 2020, 10 origins per horizon): PR-AUC of the baselines fitted on the training block",
             "tab:res_val", W3, short=r"Fixed validation block: PR-AUC of the baselines")

full = "\n".join(TEX)
os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
for part in full.split(r"\begingroup")[1:]:
    lab = re.search(r"\\label\{tab:(\w+)\}", part).group(1)
    open(os.path.join(HERE, "results", f"{lab}.tex"), "w", encoding="utf-8").write(r"\begingroup" + part)

# ------------------------------------------------------------------ figure: bar chart, any-stage
models = ENV + SIG + ["R persistence-residual ConvLSTM [sight_month_pers]", RS]
ticks = ["B0", "B1", "B2", "B2b", "B3\n(env)", "M\n(env)", "P", "S2", "S2b", "B3\n(sight.)", "M\n(sight.)", "R", "R*"]
fig, ax = plt.subplots(figsize=(7.4, 3.9))
x = np.arange(len(models)); w = 0.26
cols = ["#1b7f79", "#e08a2e", "#6b6b9a"]
for j, h in enumerate(HOR):
    vals, lo, hi = [], [], []
    for m in models:
        if len(seeds_of("any", m)) > 1:
            mu, sd, _ = mean_sd("any", m, h); vals.append(mu); lo.append(sd); hi.append(sd)
        else:
            r = row("any", m, h); vals.append(r.pr_auc); lo.append(r.pr_auc - r.pr_auc_lo); hi.append(r.pr_auc_hi - r.pr_auc)
    ax.bar(x + (j - 1) * w, vals, w, color=cols[j], label=f"{h} days", yerr=[lo, hi], capsize=1.5,
           error_kw=dict(lw=0.6, ecolor="#333333"))
prev = np.mean([row("any", "B0 prior", h).prevalence for h in HOR])
ax.axhline(prev, ls="--", lw=0.9, color="black", label=f"prevalence ({prev:.2f})")
ax.set_xticks(x); ax.set_xticklabels(ticks)
ax.axvline(5.5, color="#999999", lw=0.6); ax.axvline(10.5, color="#999999", lw=0.6)
ax.text(2.5, 0.75, "environment only", ha="center", fontsize=8)
ax.text(8.0, 0.75, "with recent sightings", ha="center", fontsize=8)
ax.text(11.5, 0.75, "residual on P", ha="center", fontsize=8)
ax.set_ylim(0, 0.8); ax.set_ylabel("PR-AUC (rolling origin, 2019--2020)")
ax.legend(ncol=4, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "ch9_any_bars.pdf")); plt.close(fig)

# ------------------------------------------------------------------ figure: decision rule, difference to persistence
codes = ["M", "G", "U", "R", "M*", "G*", "R*"]
fig, ax = plt.subplots(figsize=(7.2, 3.0))
for j, h in enumerate(HOR):
    for i, c in enumerate(codes):
        r = dec[(dec.code == c) & (dec.h == h)].iloc[0]
        xx = i + (j - 1) * 0.24
        ok = str(r.beats) == "True"
        ax.errorbar(xx, r["diff"], yerr=[[r["diff"] - r.lo], [r.hi - r["diff"]]], fmt="o" if ok else "o",
                    color=cols[j], mfc=cols[j] if ok else "white", ms=4.5, lw=1.0, capsize=2,
                    label=f"{h} days" if i == 0 else None)
ax.axhline(0, color="black", lw=0.9)
ax.set_xticks(range(len(codes))); ax.set_xticklabels(codes)
ax.axvline(3.5, color="#999999", lw=0.6)
ax.text(1.5, 0.19, "default settings (Wave B)", ha="center", fontsize=8)
ax.text(5.0, 0.19, "tuned on 2015--2016 (Wave C)", ha="center", fontsize=8)
ax.set_ylim(-0.2, 0.22)
ax.set_ylabel("PR-AUC of the seed ensemble\nminus persistence")
ax.legend(ncol=3, fontsize=7.5, loc="lower right", frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "ch9_rule.pdf")); plt.close(fig)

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
    rs = sorted(glob.glob(os.path.join(OUT, f"rolling_nn_preds_any_resconvlstm_sight_month_pers_{FROZEN['resconvlstm']}_s[0-9].npz")))
    Pr = np.mean([np.load(f)[f"{RS}|28"][i] for f in rs], 0)
    Y, M = S.Y[k].astype(float), S.M[k].astype(bool)
    obs = np.full(Y.shape, np.nan); obs[M] = Y[M]
    ext = [C.LON_MIN, C.LON_MAX, C.LAT_MIN, C.LAT_MAX]
    from matplotlib.colors import ListedColormap
    panels = [(Pe, "ConvLSTM (env)", "ConvLSTM (env)"),
              (Pm, "ConvLSTM (sight.,\nmonth), seed 1", "ConvLSTM (sightings, month), seed 1"),
              (Pp, "Persistence", "Persistence"),
              (Pr, f"R*, ensemble\nof {len(rs)} seeds", f"R*, ensemble of {len(rs)} seeds"),
              (None, "Recorded outcome", "Recorded outcome")]

    def draw(a, P, t):
        if P is None:   # outcome: blue confirmed absence, grey unknown, red positive
            a.imshow(np.where(np.isnan(obs), 0.5, obs), extent=ext, origin="upper",
                     cmap=ListedColormap(["#4a7fb5", "#eeeeee", "#c0392b"]), vmin=0, vmax=1)
        else:
            a.imshow(P, extent=ext, origin="upper", cmap="YlOrRd", vmin=0, vmax=max(1e-6, np.nanmax(P)))
        a.set_title(t, fontsize=7.5); a.tick_params(labelsize=6)

    fig, axs = plt.subplots(1, 5, figsize=(7.6, 2.4))
    for a, (P, t, _) in zip(axs, panels):
        draw(a, P, t)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "ch9_maps.pdf")); plt.close(fig)
    for j, (P, _, t) in enumerate(panels, 1):
        fig, a = plt.subplots(figsize=(1.9, 2.6))
        draw(a, P, t)
        fig.tight_layout(); fig.savefig(os.path.join(FIG, f"ch9_maps_p{j}.pdf"), bbox_inches="tight"); plt.close(fig)
    print("maps for", origin, "target window", S.tw_start[k], "known", int(M.sum()), "pos", int(Y[M].sum()))
print("wrote results/*.tex and figures")

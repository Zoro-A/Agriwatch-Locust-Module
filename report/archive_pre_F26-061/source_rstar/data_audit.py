"""
data_audit.py -- first-pass audit of the FAO Desert Locust observation files.

Reads the four life-stage extracts (adults/hoppers/bands/swarms, 2020 snapshot)
and the rolling 3-month "Global" download, and produces:
  * Figures/fao_study_box_map.pdf   : records over the study box and 0.25-degree grid
  * Figures/fao_monthly_counts.pdf  : monthly record counts per life stage in the box
  * audit_stats.json                : every number quoted in the report

Run:  python data_audit.py <folder-with-csvs>
"""
import json, sys, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = os.path.dirname(os.path.abspath(__file__))

# Study box fixed in the project plan (Cholistan + Tharparkar desert margin)
LAT0, LAT1, LON0, LON1 = 24.0, 31.0, 68.0, 74.0
CELL = 0.25
STAGES = ["adults", "hoppers", "bands", "swarms"]
COL = {"adults": "#E69F00", "hoppers": "#0072B2", "bands": "#009E73", "swarms": "#D55E00"}

plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix",
                     "font.size": 9, "axes.linewidth": 0.6})

def in_box(d):
    return d["Lat"].between(LAT0, LAT1) & d["Lon"].between(LON0, LON1)

frames, stats = {}, {}
for s in STAGES:
    d = pd.read_csv(os.path.join(SRC, f"{s}_2020.csv"), low_memory=False)
    ncols = int(d.shape[1])                      # columns in the file as delivered by FAO
    d = d.assign(stage=s, date=pd.to_datetime(d["Observation Date"], errors="coerce"))
    frames[s] = d
    pk = d[d["Country ISO2 Code"] == "PA"]          # FAO legacy code: PA = Pakistan
    stats[s] = {
        "rows_all_countries": int(len(d)),
        "columns": ncols,
        "date_min": str(d["date"].min().date()), "date_max": str(d["date"].max().date()),
        "pakistan_rows": int(len(pk)),
        "pakistan_in_box": int(in_box(pk).sum()),
        "locpresent_absent_rows": int((d["LOCPRESENT"] == 2).sum()),
        "pk_iso_rows": int((d["Country ISO2 Code"] == "PK").sum()),
    }

allf = pd.concat(frames.values(), ignore_index=True)
pk = allf[allf["Country ISO2 Code"] == "PA"].copy()
box = pk[in_box(pk)].copy()
stats["pakistan_lat_range"] = [float(pk["Lat"].min()), float(pk["Lat"].max())]
stats["pakistan_lon_range"] = [float(pk["Lon"].min()), float(pk["Lon"].max())]
stats["box_total"] = int(len(box))
stats["box_unique_coords"] = int(box[["Lat", "Lon"]].drop_duplicates().shape[0])
stats["box_reliability"] = {str(k): int(v) for k, v in box["Location Reliability"].value_counts().items()}
stats["box_report_ids"] = int(box["Report ID"].nunique())
named_prov = box["Location Name"].isin(["Punjab", "Sindh", "Balochistan"])
stats["box_province_label_rows"] = int(named_prov.sum())
stats["box_punjab_label_rows"] = int((box["Location Name"] == "Punjab").sum())
stats["box_punjab_label_unique_coords"] = int(
    box[box["Location Name"] == "Punjab"][["Lat", "Lon"]].drop_duplicates().shape[0])

# monthly counts inside the box
box["month"] = box["date"].dt.to_period("M").astype(str)
mt = box.groupby(["month", "stage"]).size().unstack(fill_value=0).reindex(columns=STAGES, fill_value=0)
stats["box_monthly"] = {m: {s: int(mt.loc[m, s]) for s in STAGES} for m in mt.index}

# rolling-window "Global" download
r = pd.read_csv(os.path.join(SRC, "result.csv"))
r["start_date"] = pd.to_datetime(r["start_date"])
rp = r[r["country_name"] == "Pakistan"]
stats["rolling"] = {
    "rows": int(len(r)), "date_min": str(r["start_date"].min().date()),
    "date_max": str(r["start_date"].max().date()),
    "categories": {k: int(v) for k, v in r["category"].value_counts().items()},
    "pakistan_rows": int(len(rp)),
    "pakistan_categories": {k: int(v) for k, v in rp["category"].value_counts().items()},
    "pakistan_in_box": int((rp["lat"].between(LAT0, LAT1) & rp["lon"].between(LON0, LON1)).sum()),
}
with open(os.path.join(OUT, "audit_stats.json"), "w") as f:
    json.dump(stats, f, indent=2)

# ---------------- Figure 1: map of records over study box + grid ----------------
fig, ax = plt.subplots(figsize=(6.2, 4.9))
for lon in np.arange(LON0, LON1 + 1e-9, CELL):
    ax.plot([lon, lon], [LAT0, LAT1], color="#d9d9d9", lw=0.25, zorder=0)
for lat in np.arange(LAT0, LAT1 + 1e-9, CELL):
    ax.plot([LON0, LON1], [lat, lat], color="#d9d9d9", lw=0.25, zorder=0)
ax.add_patch(Rectangle((LON0, LAT0), LON1 - LON0, LAT1 - LAT0, fill=False, ec="black", lw=1.2, zorder=3))
outside = pk[~in_box(pk)]
ax.scatter(outside["Lon"], outside["Lat"], s=5, c="#9e9e9e", alpha=0.55, lw=0, zorder=2,
           label="Pakistan, outside study box")
for s in STAGES:
    d = box[box["stage"] == s]
    if len(d):
        ax.scatter(d["Lon"], d["Lat"], s=11, c=COL[s], alpha=0.85, lw=0, zorder=4,
                   label=f"{s.capitalize()} (n={len(d)})")
ax.set_xlim(61, 75); ax.set_ylim(23.2, 33.2)
ax.set_xlabel("Longitude (degrees E)"); ax.set_ylabel("Latitude (degrees N)")
ax.set_aspect("equal")
ax.legend(loc="upper left", fontsize=7.5, frameon=True, framealpha=0.95, markerscale=1.4)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "Figures", "fao_study_box_map.pdf")); plt.close(fig)

# ---------------- Figure 2: monthly counts per stage in the box ----------------
months = list(mt.index)
labels = [pd.Period(m).strftime("%b %Y") for m in months]
x = np.arange(len(months)); w = 0.2
fig, ax = plt.subplots(figsize=(6.2, 3.1))
for i, s in enumerate(STAGES):
    ax.bar(x + (i - 1.5) * w, mt[s].values, width=w, color=COL[s], label=s.capitalize(), lw=0)
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylabel("Records inside study box")
ax.set_ylim(0, 420)
ax.legend(fontsize=7.5, ncol=4, loc="upper left", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "Figures", "fao_monthly_counts.pdf")); plt.close(fig)

print(json.dumps({k: stats[k] for k in ["box_total", "box_unique_coords", "box_monthly", "rolling"]}, indent=1))

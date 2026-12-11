#!/usr/bin/env python3
"""Draw Figures 4-10 and Figure S1 of the paper from a finished run (03_run_main.py, 04_compare_models.py).

Figure 4 pooled weights; 5 standardized criteria; 6 classes and continuous score; 7 aggregation models;
8 sensitivity (share of cells that change class); 9 class stability and score SD; 10 documented locations;
S1 classes under the land-cover recodings and the 1 km and 3 km neighbourhood land cover. Maps are drawn at 40 m.
Usage: python scripts/05_make_figures.py  (defaults: results/main, results/model_comparison, results/figures)"""
import argparse, csv, json, os
import numpy as np, rasterio, matplotlib
from rasterio.enums import Resampling
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#52514e",
                     "axes.labelcolor": "#0b0b0b", "xtick.color": "#52514e", "ytick.color": "#52514e"})
ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
ap.add_argument("--std", default="data/standardised"); ap.add_argument("--run", default="results/main")
ap.add_argument("--models", default="results/model_comparison"); ap.add_argument("--config", default="config/weights_main.json")
ap.add_argument("--pooled", default="results/pooled_weights.json"); ap.add_argument("--out", default="results/figures")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
STD, R, MOD, O = a.std, a.run, a.models, a.out
F = 4
SEQ5 = ["#b02e2e", "#e66767", "#e2e1dc", "#6da7ec", "#184f95"]
CLS = ["Very Low", "Low", "Moderate", "High", "Very High"]
BLUES = ListedColormap(plt.get_cmap("Blues")(np.linspace(0.15, 1, 256)))
pts = list(csv.DictReader(open(R + "/points.csv")))
man = json.load(open(R + "/manifest.json"))
LAB = {"LULC": "Land use/land cover", "AIRT": "Air temperature", "TEMP": "Air temperature", "PREC": "Precipitation",
       "WATER": "Distance to stream", "ELEV": "Elevation", "ROAD": "Distance to road", "ASPECT": "Aspect", "SLOPE": "Slope"}


def rd(path, res=Resampling.nearest):
    with rasterio.open(path) as r:
        x = r.read(1, out_shape=(r.height // F, r.width // F), resampling=res, masked=True); b = r.bounds
    return x, [b.left / 1000, b.right / 1000, b.bottom / 1000, b.top / 1000]


mask, ext = rd(R + "/class.tif"); valid = ~np.ma.getmaskarray(np.ma.masked_equal(mask, 0))


def frame(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)


def scalebar(ax):
    x0, y0 = ext[1] - 14, ext[2] + 2
    ax.plot([x0, x0 + 10], [y0, y0], color="#0b0b0b", lw=2); ax.text(x0 + 5, y0 + 0.8, "10 km", ha="center", fontsize=7)
    ax.annotate("N", xy=(ext[1] - 3, ext[3] - 2), xytext=(ext[1] - 3, ext[3] - 7), ha="center", fontsize=9,
                arrowprops=dict(arrowstyle="-|>", color="#0b0b0b", lw=1.2))


def points(ax, labels=True):
    for p in pts:
        x, y = float(p["x"]) / 1000, float(p["y"]) / 1000
        ax.plot(x, y, marker="^", ms=8, color="#eb6834", mec="white", mew=1.2, ls="")
        if labels: ax.annotate(p["id"].split("_")[0], (x, y), xytext=(5, 3), textcoords="offset points", fontsize=8, weight="bold")


def classmap(ax, path, title):
    c, _ = rd(path); c = np.ma.masked_equal(c, 0)
    ax.imshow(c, extent=ext, cmap=ListedColormap(SEQ5), norm=BoundaryNorm(np.arange(0.5, 6.5), 5), interpolation="nearest")
    ax.set_title(title, fontsize=10); frame(ax)


def bars(ax):
    ax.grid(axis="x", color="#e6e5e1", lw=0.6); ax.set_axisbelow(True)
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)


# ---- Figure 4: pooled weights
pw = json.load(open(a.pooled)); eight = sorted(pw["pooled"], key=lambda k: -pw["pooled"][k])
fig, ax = plt.subplots(figsize=(8.5, 5.0)); y = np.arange(len(eight))
w = np.array([pw["pooled"][k] for k in eight]); lo = np.array([pw["pooled_lo"][k] for k in eight]); hi = np.array([pw["pooled_hi"][k] for k in eight])
ax.errorbar(w, y - 0.17, xerr=[w - lo, hi - w], fmt="o", color="#86b6ef", ms=8, capsize=3, lw=1.5, label="Pooled weight, eight criteria (90% bootstrap interval)")
six = [k for k in eight if k in pw["landscape"]]; ys = [eight.index(k) + 0.17 for k in six]
ws = np.array([pw["landscape"][k] for k in six]); los = np.array([pw["landscape_lo"][k] for k in six]); his = np.array([pw["landscape_hi"][k] for k in six])
ax.errorbar(ws, ys, xerr=[ws - los, his - ws], fmt="s", color="#184f95", ms=8, capsize=3, lw=1.5, label="Primary model: six criteria renormalized (90% interval)")
ax.set_yticks(y); ax.set_yticklabels([LAB[k] + (" (scenarios only)" if k in ("TEMP", "PREC") else "") for k in eight]); ax.invert_yaxis()
ax.set_xlabel("Weight"); bars(ax); ax.legend(frameon=False, fontsize=8, loc="lower right")
fig.tight_layout(); fig.savefig(O + "/Figure4_weights.png", dpi=300); plt.close(fig)

# ---- Figure 5: standardized criterion maps (primary six)
cfg = json.load(open(a.config)); root = os.path.dirname(os.path.abspath(a.config))
order = list(cfg["criteria"]); keys = ["LULC", "WATER", "ELEV", "ROAD", "ASPECT", "SLOPE"]
fig, axs = plt.subplots(2, 3, figsize=(12, 7.2), gridspec_kw=dict(wspace=0.02, hspace=0.1))
cm9 = ListedColormap(plt.get_cmap("Blues")(np.linspace(0.12, 1, 9)))
for i, (ax, k) in enumerate(zip(axs.ravel(), keys)):
    x, _ = rd(os.path.join(root, cfg["criteria"][k]["file"])); x = np.ma.masked_where(~valid, x)
    im = ax.imshow(x, extent=ext, cmap=cm9, norm=BoundaryNorm(np.arange(0.5, 10.5), 9), interpolation="nearest")
    ax.set_title(f"({'abcdef'[i]}) {LAB[k]}", fontsize=10); frame(ax)
cb = fig.colorbar(im, ax=axs.ravel().tolist(), shrink=0.6, ticks=range(1, 10)); cb.set_label("Standardized score (1 = least, 9 = most suitable)")
fig.savefig(O + "/Figure5_criteria.png", dpi=300, bbox_inches="tight"); plt.close(fig)

# ---- Figure 6: classes and continuous score
fig, axs = plt.subplots(1, 2, figsize=(11, 5.6))
classmap(axs[0], R + "/class.tif", "(a) Suitability class (fixed 1–9 equal intervals)")
axs[0].legend(handles=[Patch(color=SEQ5[i], label=CLS[i]) for i in range(5)], loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=5, fontsize=8, frameon=False)
scalebar(axs[0])
s, _ = rd(R + "/score.tif", Resampling.average); s = np.ma.masked_less(s, 0)
im = axs[1].imshow(s, extent=ext, cmap=BLUES, vmin=2, vmax=9)
axs[1].set_title("(b) Continuous suitability score (WLC)", fontsize=10); frame(axs[1])
plt.colorbar(im, ax=axs[1], shrink=0.7, label="Score (1 = least, 9 = most suitable)")
fig.tight_layout(); fig.savefig(O + "/Figure6_suitability.png", dpi=300, bbox_inches="tight"); plt.close(fig)

# ---- Figure 7: aggregation models
fig, axs = plt.subplots(1, 3, figsize=(14, 5.2))
classmap(axs[0], R + "/class.tif", "(a) WLC (primary model)")
classmap(axs[1], MOD + "/class_WPM.tif", "(b) Weighted product (WPM)")
classmap(axs[2], MOD + "/class_TOPSIS.tif", "(c) TOPSIS")
for a_ in axs: points(a_, labels=False)
fig.legend(handles=[Patch(color=SEQ5[i], label=CLS[i]) for i in range(5)] +
           [plt.Line2D([], [], marker="^", color="#eb6834", ls="", mec="white", ms=8, label="Documented beekeeping location")],
           loc="lower center", ncol=6, frameon=False, fontsize=8.5)
fig.tight_layout(rect=[0, 0.06, 1, 1]); fig.savefig(O + "/Figure7_model_comparison.png", dpi=300); plt.close(fig)

# ---- Figure 8: sensitivity
sc = {r_["scenario"]: r_ for r_ in csv.DictReader(open(R + "/scenarios.csv", encoding="utf-8"))}
fig, axs = plt.subplots(2, 1, figsize=(10, 7.4), gridspec_kw=dict(height_ratios=[1.25, 1], hspace=0.35))
ax = axs[0]; y = np.arange(len(keys)); h = 0.26
m30 = [float(sc[f"{LAB[k]} −30%"]["changed_pct"]) for k in keys]; p30 = [float(sc[f"{LAB[k]} +30%"]["changed_pct"]) for k in keys]
rem = [float(sc[f"Remove {LAB[k][0].lower() + LAB[k][1:]}"]["changed_pct"]) for k in keys]
ax.barh(y - h, m30, h - 0.03, color="#86b6ef", label="Weight −30%"); ax.barh(y, p30, h - 0.03, color="#2a78d6", label="Weight +30%")
ax.barh(y + h, rem, h - 0.03, color="#eb6834", label="Criterion removed")
for yy, v in zip(y + h, rem): ax.text(v + 0.8, yy, f"{v:.1f}", va="center", fontsize=7.5, color="#52514e")
ax.set_yticks(y); ax.set_yticklabels([LAB[k] for k in keys]); ax.invert_yaxis(); ax.set_xlim(0, 78)
ax.set_xlabel("Cells that change class (%)"); ax.set_title("(a) Criterion weights", fontsize=10, loc="left"); bars(ax)
ax.legend(frameon=False, loc="lower right", fontsize=8)
ax = axs[1]
items = [("Land-cover scores L1 (equal vegetation)", "Land-cover scores L1: equal vegetation (Trees 7, Rangeland 7, Crops 7)"),
         ("Land-cover scores L2 (reversed vegetation)", "Land-cover scores L2: reversed vegetation (Trees 5, Rangeland 7, Crops 9)"),
         ("Neighborhood land cover, 1 km", "Neighborhood land cover: 1 km radius"), ("Neighborhood land cover, 3 km", "Neighborhood land cover: 3 km radius"),
         ("Climate added (1991–2020 normals)", "Climate-inclusive: 1991–2020 normals (eight pooled weights)"), ("Equal weights", "Equal weights")]
v = [float(sc[k]["changed_pct"]) for _, k in items]; yy = np.arange(len(items))
ax.barh(yy, v, 0.55, color="#52514e")
for j, x in enumerate(v): ax.text(x + 0.8, j, f"{x:.1f}", va="center", fontsize=7.5, color="#52514e")
ax.set_yticks(yy); ax.set_yticklabels([l for l, _ in items]); ax.invert_yaxis(); ax.set_xlim(0, 78)
ax.set_xlabel("Cells that change class (%)"); ax.set_title("(b) Land-cover scores, foraging scale, climate and equal weights", fontsize=10, loc="left"); bars(ax)
fig.savefig(O + "/Figure8_sensitivity.png", dpi=300, bbox_inches="tight"); plt.close(fig)

# ---- Figure 9: stability and score SD
fig, axs = plt.subplots(1, 2, figsize=(11, 5.4))
st, _ = rd(R + "/stability_pct.tif", Resampling.average); st = np.ma.masked_less(st, 0)
im = axs[0].imshow(st, extent=ext, cmap="Blues", vmin=0, vmax=100); frame(axs[0]); scalebar(axs[0])
axs[0].set_title("(a) Scenarios keeping the baseline class (%)", fontsize=10); plt.colorbar(im, ax=axs[0], shrink=0.7, label="%")
sd, _ = rd(R + "/score_sd.tif", Resampling.average); sd = np.ma.masked_less(sd, 0)
im = axs[1].imshow(sd, extent=ext, cmap="Blues", vmin=0, vmax=float(np.percentile(sd.compressed(), 99))); frame(axs[1])
axs[1].set_title(f"(b) Standard deviation of the score across {man['scenario_count']} scenarios", fontsize=10)
plt.colorbar(im, ax=axs[1], shrink=0.7, label="Score SD")
fig.tight_layout(); fig.savefig(O + "/Figure9_stability.png", dpi=300); plt.close(fig)

# ---- Figure 10: documented locations
P = {(r_["scenario"], r_["id"]): float(r_["landscape_percentile"]) for r_ in csv.DictReader(open(R + "/points_scenarios.csv", encoding="utf-8"))}
REF = "Primary index (reference): six criteria, renormalized pooled weights"
fig = plt.figure(figsize=(11, 5.4)); ax = fig.add_axes([0.0, 0.05, 0.55, 0.9])
ax.imshow(s, extent=ext, cmap="Greys", vmin=2, vmax=9.5); points(ax); frame(ax); scalebar(ax)
ax.set_title("(a) Documented beekeeping locations on the suitability score", fontsize=10)
ax2 = fig.add_axes([0.71, 0.22, 0.27, 0.68])
SHORT = {"Shree_Bhagwati_Beekeeping_Farmers_Group": "Shree Bhagwati group", "Sitaram_Furniture_and_Bee_Industry": "Sitaram Bee Industry"}
ids = [p["id"] for p in pts]; pc = [P[(REF, i)] for i in ids]; order = np.argsort(pc)
HVH = man["high_plus_very_high_pct"]
ax2.axvspan(100 - HVH, 100, color="#cde2fb", lw=0, label=f"Share of district in High or Very High ({HVH:.2f}%)")
ax2.scatter([pc[i] for i in order], range(7), s=60, color="#eb6834", edgecolor="white", zorder=3, label="Primary index (10 m land cover)")
for nm, mk, lab in (("Neighborhood land cover: 1 km radius", "o", "Neighborhood land cover, 1 km"), ("Neighborhood land cover: 3 km radius", "s", "Neighborhood land cover, 3 km")):
    ax2.scatter([P[(nm, ids[i])] for i in order], range(7), s=50, marker=mk, facecolor="white", edgecolor="#eb6834", lw=1.4, zorder=3, label=lab)
for j, i in enumerate(order): ax2.text(pc[i] + 1.5, j + 0.25, f"{pc[i]:.1f}", fontsize=8)
ax2.set_yticks(range(7)); ax2.set_yticklabels([f"{ids[i].split('_')[0]}  " + SHORT.get(ids[i].split('_', 1)[1], ids[i].split('_', 1)[1].replace('_', ' ')) for i in order], fontsize=8)
ax2.set_xlim(0, 100); ax2.set_xlabel("Landscape percentile"); bars(ax2)
ax2.set_title("(b) Where each location ranks within the district", fontsize=10)
ax2.legend(loc="upper left", fontsize=7.5, frameon=False, bbox_to_anchor=(-0.05, -0.12))
fig.savefig(O + "/Figure10_locations.png", dpi=300, bbox_inches="tight"); plt.close(fig)

# ---- Figure S1: land-cover recodings and neighbourhoods
fig, axs = plt.subplots(2, 2, figsize=(10, 9))
for ax, (tag, t) in zip(axs.ravel(), [("LULC_L1", "(a) L1: equal vegetation scores"), ("LULC_L2", "(b) L2: reversed vegetation scores"),
                                      ("LULC_N1KM", "(c) Neighborhood land cover, 1 km"), ("LULC_N3KM", "(d) Neighborhood land cover, 3 km")]):
    classmap(ax, f"{R}/class_{tag}.tif", t)
fig.legend(handles=[Patch(color=SEQ5[i], label=CLS[i]) for i in range(5)], loc="lower center", ncol=5, frameon=False, fontsize=9)
fig.tight_layout(rect=[0, 0.04, 1, 1]); fig.savefig(O + "/FigureS1_landcover_scenarios.png", dpi=300); plt.close(fig)
print("figures written to", O)

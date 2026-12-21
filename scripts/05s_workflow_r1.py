#!/usr/bin/env python3
"""Figure 3 (revision 1): workflow in the layout of the submitted figure, updated for 15 pooled studies, the pooling
formula, the classification-method comparison and the additional robustness tests.
Usage: python scripts/05s_workflow_r1.py results/figures_r1/Figure3_workflow.png"""
import json, sys, os
import numpy as np, rasterio
from rasterio.enums import Resampling
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle as fs
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
from matplotlib.colors import ListedColormap, BoundaryNorm

fs.set_style(10)
out = sys.argv[1] if len(sys.argv) > 1 else "results/figures_r1/Figure3_workflow.png"
W, H = 8.5, 11.0
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
NAVY, PANEL, EDGE = "#0f2e5c", "#eeeeee", "#555555"
ax.add_patch(FancyBboxPatch((0.08, 0.08), W - 0.16, H - 0.16, boxstyle="square,pad=0", fc="white", ec="#888", lw=0.8))


def panel(y, h, letter, title):
    ax.add_patch(FancyBboxPatch((0.3, y), W - 0.6, h, boxstyle="round,pad=0,rounding_size=0.12", fc=PANEL, ec=EDGE, lw=1.0))
    ax.add_patch(Circle((0.68, y + h - 0.33), 0.17, fc=NAVY, ec="none"))
    ax.text(0.68, y + h - 0.335, letter, color="white", ha="center", va="center", fontsize=11, fontweight="bold")
    ax.text(0.98, y + h - 0.33, title, ha="left", va="center", fontsize=13, fontweight="bold")


def box(x, y, w, h, text, fsz=10.5, dashed=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08", fc="white", ec=EDGE,
                                lw=1.0, ls=(0, (4, 3)) if dashed else "-"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fsz, linespacing=1.25)


def arrow(y0, y1):
    ax.annotate("", xy=(W / 2, y1), xytext=(W / 2, y0), arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.2))


def thumb(path, x, y, w, h, cmap, norm=None, vmin=None, vmax=None):
    with rasterio.open(path) as r:
        a = r.read(1, out_shape=(r.height // 16, r.width // 16), resampling=Resampling.nearest).astype(float)
    a[a <= 0] = np.nan
    iax = fig.add_axes([x / W, y / H, w / W, h / H]); iax.axis("off")
    iax.imshow(a, cmap=cmap, norm=norm, vmin=vmin, vmax=vmax, interpolation="nearest")


# A
yA, hA = 8.55, 2.2
panel(yA, hA, "A", "Six open-data criteria on one 10 m grid")
cm9 = ListedColormap(plt.get_cmap("YlGnBu")(np.linspace(0.08, 1, 9))); nm9 = BoundaryNorm(np.arange(0.5, 10.5), 9)
for i, (f, lab) in enumerate((("LULC", "Land cover"), ("WATER_MERIT", "Streams"), ("ELEV", "Elevation"), ("ROAD", "Roads"),
                              ("ASPECT", "Aspect"), ("SLOPE", "Slope"))):
    x = 0.45 + i * 1.05
    thumb(f"data/standardised/{f}.tif", x, yA + 0.45, 1.0, 1.2, cm9, nm9)
    ax.text(x + 0.5, yA + 0.25, lab, ha="center", fontsize=10.5)
box(6.85, yA + 0.4, 1.3, 1.3, "Climate\n(scenarios\nonly)", dashed=True)
arrow(yA - 0.02, yA - 0.28)

# B
pw = json.load(open("results/pooled_weights.json"))["landscape"]
yB, hB = 6.05, 2.2
panel(yB, hB, "B", "Criterion weights pooled from 15 published studies")
order = sorted(pw, key=lambda k: -pw[k]); lab = {"LULC": "Land cover", "WATER": "Streams", "ELEV": "Elevation", "ROAD": "Roads",
                                                  "ASPECT": "Aspect", "SLOPE": "Slope"}
bax = fig.add_axes([1.75 / W, (yB + 0.22) / H, 2.6 / W, 1.35 / H])
yy = np.arange(len(order))[::-1]
bax.barh(yy, [pw[k] for k in order], 0.7, color="#2c7bb6")
for i, k in enumerate(order):
    bax.text(pw[k] + 0.008, yy[i], f"{pw[k]:.3f}", va="center", fontsize=9.5)
bax.set_yticks(yy); bax.set_yticklabels([lab[k] for k in order], fontsize=9.5); bax.set_xlim(0, 0.6); bax.set_xticks([])
for s in ("top", "right", "bottom"):
    bax.spines[s].set_visible(False)
bax.set_facecolor(PANEL)
box(4.95, yB + 0.3, 3.2, 1.25, "", fsz=9.6)
for dy, t in ((0.92, "Log-linear pooling [34]"), (0.63, r"$\ln w_{sk}=\alpha_s+\beta_k+\varepsilon_{sk}$"),
              (0.38, r"$W_k=\exp(\beta_k)\,/\,\Sigma_j\exp(\beta_j)$"), (0.12, "+ bootstrap 90% intervals")):
    ax.text(4.95 + 1.6, yB + 0.3 + dy + 0.03, t, ha="center", va="center", fontsize=10)
arrow(yB - 0.02, yB - 0.28)

# C
yC, hC = 3.55, 2.2
panel(yC, hC, "C", "Aggregation and relative suitability classes")
box(0.5, yC + 0.45, 1.2, 1.05, "WLC\n(primary)"); box(1.85, yC + 0.45, 1.0, 1.05, "WPM"); box(3.0, yC + 0.45, 1.1, 1.05, "TOPSIS")
ax.annotate("", xy=(4.55, yC + 0.97), xytext=(4.2, yC + 0.97), arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.2))
CLS = ListedColormap(["#7b3294", "#c2a5cf", "#f7f7f7", "#a6dba0", "#008837"])
thumb("results/main/class.tif", 4.6, yC + 0.3, 1.2, 1.35, CLS, BoundaryNorm(np.arange(0.5, 6.5), 5))
box(5.95, yC + 0.45, 2.2, 1.05, "Five classes: fixed 1–9\nintervals (primary);\nobserved-range and\nquintile breaks compared", fsz=9.3)
arrow(yC - 0.02, yC - 0.28)

# D
yD, hD = 1.05, 2.2
panel(yD, hD, "D", "Sensitivity analysis: 66 scenarios + robustness tests")
for i, t in enumerate(("Weights ±10–30%,\nbounds, removal,\nequal, ROC", "Land-cover\nscores", "1 km and 3 km\nneighborhoods", "Climate added;\nNDVI split",
                       "Further tests:\njoint bootstrap,\nrules, 30/90 m")):
    box(0.45 + i * 1.56, yD + 0.35, 1.45, 1.2, t, fsz=9.2, dashed=(i == 4))
arrow(yD - 0.02, yD - 0.26)

# E
yE, hE = 0.2, 0.6
ax.add_patch(FancyBboxPatch((0.3, yE), W - 0.6, hE, boxstyle="round,pad=0,rounding_size=0.12", fc=PANEL, ec=EDGE, lw=1.0))
ax.add_patch(Circle((0.68, yE + hE / 2), 0.17, fc=NAVY, ec="none"))
ax.text(0.68, yE + hE / 2 - 0.005, "E", color="white", ha="center", va="center", fontsize=11, fontweight="bold")
ax.text(0.98, yE + hE / 2, "Descriptive overlay of 7 documented locations (not validation); planning layer by percentile",
        ha="left", va="center", fontsize=11.2, fontweight="bold")
fig.savefig(out, dpi=400, facecolor="white"); print("written", out)

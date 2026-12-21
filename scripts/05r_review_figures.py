#!/usr/bin/env python3
"""Figures of revision 1 in the style of the submitted figures (TeX Gyre Pagella, framed panels, '(a)' labels,
latitude/longitude ticks, north arrow and scale bar on every map; maps displayed at 40 m, analysis at 10 m).

Main text: Figure 2 (location, elevation tint), 4 (weights), 5 (criteria), 6 (classes, score, histogram),
7 (three models + agreement), 8 (sensitivity), 9 (stability, SD, high-and-stable), 10 (locations), 11 (planning layer).
Supplement: S1 (land-cover scenarios), S2 (classification methods), S4 (joint-bootstrap stability), S5 (positional test).
Usage: python scripts/05r_review_figures.py --out results/figures_r1
"""
import argparse, csv, json, os, sys, warnings
import numpy as np, pandas as pd, rasterio, geopandas as gpd
from rasterio.enums import Resampling
from shapely.ops import unary_union
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle as fs
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
warnings.filterwarnings("ignore")

ap = argparse.ArgumentParser(); ap.add_argument("--out", default="results/figures_r1"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); fs.set_style(9)
INK, MUTED, LINE = fs.INK, fs.MUTED, fs.LINE
CLS = ["#7b3294", "#c2a5cf", "#f7f7f7", "#a6dba0", "#008837"]          # class colours of the submitted figures
CLN = ["Very Low", "Low", "Moderate", "High", "Very High"]
SCORE = plt.get_cmap("YlGnBu")
F = 4
T = Transformer.from_crs(32645, 4326, always_xy=True)
from rasterio.features import shapes as _shapes
from shapely.geometry import shape as _shape
with rasterio.open("results/main/class.tif") as _r:
    _m = (_r.read(1) > 0).astype("uint8"); _tr = _r.transform
kav = gpd.GeoDataFrame(geometry=[unary_union([_shape(g) for g, v in _shapes(_m, mask=_m == 1, transform=_tr) if v == 1]).simplify(15)],
                       crs=32645)                                         # outline of the analysis mask
import kavre_outline
K4326 = gpd.GeoSeries([kavre_outline.outline()], crs=32645).to_crs(4326).iloc[0]
ll = kavre_outline.local_levels()
pts = pd.read_csv("results/main/points.csv")


def rd(path, res=Resampling.nearest, band=1):
    with rasterio.open(path) as r:
        x = r.read(band, out_shape=(r.height // F, r.width // F), resampling=res, masked=True); b = r.bounds
    return x, [b.left, b.right, b.bottom, b.top]


_c, IMEXT = rd("results/main/class.tif"); VALID = np.asarray(_c.filled(0)) > 0
pad = 1500; EXT = [IMEXT[0] - pad, IMEXT[1] + pad, IMEXT[2] - pad, IMEXT[3] + pad]


def frame(ax, label, arrow=True, bar=True, ticks=True):
    fs.graticule(ax, EXT, labels=ticks, fs=7)
    kav.boundary.plot(ax=ax, color=INK, lw=0.8, zorder=5)
    if arrow:
        fs.north_arrow(ax, x=0.08, y=0.93, length=14, fs=8)
    if bar:
        fs.scalebar(ax, EXT, km=10, fs=7, frac_x=0.95, frac_y=0.05)
    ax.set_xlabel(""); ax.set_ylabel("")
    ax.text(0.01, 1.01, label, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom", ha="left")


def show(ax, arr, **kw):
    ax.imshow(np.ma.masked_where(~VALID, arr), extent=IMEXT, interpolation="nearest", zorder=2, **kw)


def classmap(ax, path_or_arr, label, **kw):
    c = rd(path_or_arr)[0].filled(0) if isinstance(path_or_arr, str) else path_or_arr
    c = c.astype(float); c[c == 0] = np.nan
    show(ax, c, cmap=ListedColormap(CLS), norm=BoundaryNorm(np.arange(0.5, 6.5), 5))
    frame(ax, label, **kw)


def put_points(ax, labels=True, ms=6.5, color="#d7301f"):
    for _, p in pts.iterrows():
        ax.plot(p.x, p.y, marker="^", ms=ms, color=color, mec="white", mew=0.8, ls="", zorder=7)
        if labels:
            ax.annotate(p.id.split("_")[0], (p.x, p.y), xytext=(4, 2), textcoords="offset points", fontsize=7.5,
                        weight="bold", zorder=8)


CL_H = [Patch(facecolor=CLS[i], edgecolor="#777", lw=0.4, label=CLN[i]) for i in range(5)]
save = lambda fig, name: (fig.savefig(f"{a.out}/{name}.png", dpi=400, bbox_inches="tight"), plt.close(fig))

# ---------------- Figure 2: location with elevation tint and international boundaries ----------------
ne = gpd.read_file("data/boundaries/ne_50m_admin_0_countries.geojson").to_crs(4326)
npl = gpd.read_file("data/boundaries/NPL_ADM0.geojson").to_crs(4326); prov = gpd.read_file("data/boundaries/NPL_ADM1.geojson").to_crs(4326)
bag = prov[prov.shapeName == "Bagmati"].geometry.iloc[0]
ll4 = gpd.read_file("data/boundaries/NPL_ADM3.geojson").to_crs(4326)
dist = gpd.read_file("data/boundaries/NPL_ADM2.geojson").to_crs(4326)
llb = ll4[ll4.representative_point().within(bag)].copy()
llb["district"] = [next((d.shapeName for d in dist.itertuples() if d.geometry.contains(pt)), None) for pt in llb.representative_point()]
fig = plt.figure(figsize=(7.2, 4.9))
axA = fig.add_axes([0.00, 0.53, 0.37, 0.42]); axB = fig.add_axes([0.02, 0.06, 0.33, 0.42]); axC = fig.add_axes([0.40, 0.06, 0.58, 0.90])
for ax, lat in ((axA, 28.3), (axB, 27.7)):
    ax.set_aspect(1 / np.cos(np.deg2rad(lat)))
nbr = ne[ne.ADMIN.isin(["China", "India", "Bhutan", "Bangladesh"])]
nbr.plot(ax=axA, color="#f4f3ef", edgecolor=LINE, lw=0.5)
prov.plot(ax=axA, color="#e8e7e2", edgecolor="white", lw=0.4)
gpd.GeoSeries([bag]).plot(ax=axA, color="#c9ddf0", edgecolor=MUTED, lw=0.5)
gpd.GeoSeries([K4326]).plot(ax=axA, color="#2166ac", edgecolor="#2166ac", lw=0.3)
npl.boundary.plot(ax=axA, color=INK, lw=0.8)
axA.set_xlim(79.6, 88.6); axA.set_ylim(26.0, 30.9)
for nm, x, y in (("CHINA", 84.4, 30.35), ("INDIA", 82.6, 26.45), ("NEPAL", 81.6, 29.05)):
    axA.text(x, y, nm, fontsize=7, color=MUTED, ha="center", style="italic")
axA.annotate("Bagmati Province", xy=(85.0, 27.5), xytext=(86.6, 26.35), fontsize=7, color=MUTED, ha="center",
             arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5))
axA.set_xticks([]); axA.set_yticks([]); axA.set_xlabel(""); axA.set_ylabel("")
axA.text(0.01, 1.01, "(a) Nepal and neighboring countries", transform=axA.transAxes, fontsize=9, fontweight="bold", va="bottom")
gpd.GeoSeries([bag]).plot(ax=axB, color="#c9ddf0", edgecolor="none")
llb.dissolve("district").boundary.plot(ax=axB, color="white", lw=0.6)
gpd.GeoSeries([K4326]).plot(ax=axB, color="#2166ac", edgecolor="white", lw=0.6)
gpd.GeoSeries([bag]).boundary.plot(ax=axB, color=MUTED, lw=0.7)
kc = K4326.representative_point()
axB.annotate("Kavrepalanchowk", xy=(kc.x - 0.05, kc.y - 0.12), xytext=(85.3, 26.95), fontsize=7, ha="center",
             arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5))
axB.set_ylim(26.85, 28.45); axB.set_xticks([]); axB.set_yticks([]); axB.set_xlabel(""); axB.set_ylabel("")
axB.text(0.01, 1.01, "(b) Bagmati Province", transform=axB.transAxes, fontsize=9, fontweight="bold", va="bottom")
# (c) elevation bands from the elevation criterion (score -> band, ordered by elevation)
E, _ = rd("data/standardised/ELEV.tif"); E = E.filled(0)
band_of = {1: 0, 2: 1, 3: 2, 5: 3, 7: 4, 9: 5, 8: 6, 6: 7, 4: 8}
eb = np.full(E.shape, np.nan)
for s, b in band_of.items():
    eb[E == s] = b
elev_cm = ListedColormap(plt.get_cmap("terrain")(np.linspace(0.22, 0.95, 9)))
axC.imshow(np.ma.masked_invalid(eb), extent=IMEXT, cmap=elev_cm, norm=BoundaryNorm(np.arange(-0.5, 9.5), 9), zorder=1,
           interpolation="nearest")
ll.boundary.plot(ax=axC, color="#5f5e5a", lw=0.45, zorder=3)
kav.boundary.plot(ax=axC, color=INK, lw=1.0, zorder=4)
fs.graticule(axC, EXT, fs=7); axC.set_xlabel(""); axC.set_ylabel(""); fs.north_arrow(axC, x=0.07, y=0.93, length=14); fs.scalebar(axC, EXT, km=10, fs=7)
NAME = {"Bethanchowk": "Bethanchok"}
for _, r in ll.iterrows():
    p = r.geometry.representative_point()
    axC.text(p.x, p.y - 1800, NAME.get(r.shapeName, r.shapeName), fontsize=6.3, color="#222", ha="center", va="center", zorder=5,
             bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.55))
SRC = {1: "L", 2: "L", 3: "L", 4: "S", 5: "O", 6: "O", 7: "S"}
MK = {"L": "^", "S": "o", "O": "s"}
for _, p in pts.iterrows():
    n = int(p.id.split("_")[0]); m = MK[SRC[n]]
    axC.plot(p.x, p.y, marker=m, ms=7, color="#d7301f", mec="white", mew=0.9, ls="", zorder=7)
    axC.annotate(str(n), (p.x, p.y), xytext=(5, 2), textcoords="offset points", fontsize=8, weight="bold", zorder=8)
hx, hy = Transformer.from_crs(4326, 32645, always_xy=True).transform(85.5461, 27.6195)
axC.plot(hx, hy, marker="*", ms=10, color=INK, mec="white", mew=0.6, ls="", zorder=7)
axC.text(0.01, 1.01, "(c) Kavrepalanchowk District", transform=axC.transAxes, fontsize=9, fontweight="bold", va="bottom")
elab = ["<200", "200–400", "400–600", "600–800", "800–1000", "1000–1500", "1500–2000", "2000–2500", ">2500"]
eh = [Patch(facecolor=elev_cm(i / 8), label=elab[i]) for i in range(9)]
leg1 = axC.legend(handles=eh, title="Elevation (m)", loc="lower left", fontsize=6.3, title_fontsize=6.8, frameon=True,
                  framealpha=0.9, edgecolor=LINE, ncol=1, handlelength=1.2, borderpad=0.4, labelspacing=0.25)
axC.add_artist(leg1)
fig.legend(handles=[Line2D([], [], marker="^", color="#d7301f", mec="white", ls="", ms=7, label="Locality from published survey (1–3)"),
                    Line2D([], [], marker="o", color="#d7301f", mec="white", ls="", ms=7, label="Site in a surveyed local unit, located by authors (4, 7)"),
                    Line2D([], [], marker="s", color="#d7301f", mec="white", ls="", ms=7, label="Organizational record, located by authors (5, 6)"),
                    Line2D([], [], marker="*", color=INK, mec="white", ls="", ms=9, label="Dhulikhel (district headquarters)"),
                    Line2D([], [], color="#5f5e5a", lw=0.8, label="Local-level boundary")],
           loc="lower center", bbox_to_anchor=(0.5, -0.07), ncol=2, frameon=False, fontsize=7)
save(fig, "Figure2_study_area")

# ---------------- Figure 4: pooled weights ----------------
pw = json.load(open("results/pooled_weights.json"))
order8 = sorted(pw["pooled"], key=lambda k: -pw["pooled"][k])
LAB = {"LULC": "Land use/land cover", "TEMP": "Air temperature", "PREC": "Precipitation", "WATER": "Distance to stream",
       "ELEV": "Elevation", "ROAD": "Distance to road", "ASPECT": "Aspect", "SLOPE": "Slope"}
fig, ax = plt.subplots(figsize=(6.6, 3.5)); y = np.arange(len(order8))[::-1]
for i, k in enumerate(order8):
    w, lo, hi = pw["pooled"][k], pw["pooled_lo"][k], pw["pooled_hi"][k]
    ax.plot([lo, hi], [y[i] + 0.15] * 2, color="#4d4d4d", lw=1.4); ax.plot(w, y[i] + 0.15, "o", color="#2166ac", ms=6)
    if k in pw["landscape"]:
        w, lo, hi = pw["landscape"][k], pw["landscape_lo"][k], pw["landscape_hi"][k]
        ax.plot([lo, hi], [y[i] - 0.15] * 2, color="#9e9e9e", lw=1.4); ax.plot(w, y[i] - 0.15, "s", color="#1a9850", ms=5.5)
ax.set_yticks(y); ax.set_yticklabels([LAB[k] for k in order8]); ax.set_xlabel("Weight (90% bootstrap interval)")
ax.set_xlim(0, 0.6); ax.grid(axis="x", color="#e6e5e1", lw=0.5)
ax.legend(handles=[Line2D([], [], marker="o", color="#2166ac", ls="", label="Pooled weight, eight criteria (15 studies)"),
                   Line2D([], [], marker="s", color="#1a9850", ls="", label="Primary weight, six criteria renormalized")],
          loc="lower right", frameon=False, fontsize=8)
save(fig, "Figure4_weights")

# ---------------- Figure 5: criteria ----------------
crit = [("LULC", "Land use/land cover"), ("WATER_MERIT", "Distance to stream"), ("ELEV", "Elevation"),
        ("ROAD", "Distance to road"), ("ASPECT", "Aspect"), ("SLOPE", "Slope")]
fig, axs = plt.subplots(2, 3, figsize=(7.4, 5.6))
cm9 = ListedColormap(plt.get_cmap("YlGnBu")(np.linspace(0.08, 1, 9)))
for i, (ax, (f, t)) in enumerate(zip(axs.flat, crit)):
    x, _ = rd(f"data/standardised/{f}.tif"); x = x.astype(float).filled(np.nan); x[x <= 0] = np.nan
    show(ax, x, cmap=cm9, norm=BoundaryNorm(np.arange(0.5, 10.5), 9))
    frame(ax, f"({'abcdef'[i]}) {t}", ticks=(i in (0, 3)) or True)
    ax.tick_params(labelsize=6)
sm = plt.cm.ScalarMappable(cmap=cm9, norm=BoundaryNorm(np.arange(0.5, 10.5), 9))
cb = fig.colorbar(sm, ax=axs, orientation="horizontal", fraction=0.04, pad=0.06, ticks=range(1, 10))
cb.set_label("Standardized score (1 = least suitable, 9 = most suitable)", fontsize=9)
save(fig, "Figure5_criteria")

# ---------------- Figure 6: classes, score, histogram ----------------
S, _ = rd("results/main/score.tif", Resampling.average); S = S.astype(float).filled(np.nan); S[~VALID] = np.nan
fig = plt.figure(figsize=(7.4, 7.6))
ax1 = fig.add_axes([0.03, 0.43, 0.45, 0.53]); ax2 = fig.add_axes([0.52, 0.43, 0.45, 0.53]); ax3 = fig.add_axes([0.10, 0.06, 0.84, 0.25])
classmap(ax1, "results/main/class.tif", "(a)")
show(ax2, S, cmap=SCORE, vmin=2, vmax=9); frame(ax2, "(b)")
ax1.legend(handles=CL_H, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3, frameon=False, fontsize=7.5,
           title="Relative suitability class", title_fontsize=8)
cb = fig.colorbar(plt.cm.ScalarMappable(cmap=SCORE, norm=plt.Normalize(2, 9)), ax=ax2, orientation="horizontal",
                  fraction=0.045, pad=0.09); cb.set_label("Relative suitability score (1–9)", fontsize=8)
with rasterio.open("results/main/score.tif") as r:
    full = r.read(1); full = full[full > 0]
h, e = np.histogram(full, bins=np.arange(1, 9.0001, 0.05))
cent = (e[:-1] + e[1:]) / 2; colr = [CLS[int(np.digitize(c, [2.6, 4.2, 5.8, 7.4], right=True))] for c in cent]
ax3.bar(cent, 100 * h / full.size, width=0.05, color=colr, edgecolor="#555", lw=0.15)
for b in (2.6, 4.2, 5.8, 7.4):
    ax3.axvline(b, color=INK, lw=0.8, ls="--")
ax3.set_xlim(1, 9); ax3.set_xlabel("Primary WLC score"); ax3.set_ylabel("Share of cells (%)")
for i, (lo, hi) in enumerate(zip([1, 2.6, 4.2, 5.8, 7.4], [2.6, 4.2, 5.8, 7.4, 9])):
    ax3.text((lo + hi) / 2, ax3.get_ylim()[1] * 0.93, CLN[i], ha="center", fontsize=7.5, color=MUTED)
ax3.text(0.0, 1.03, "(c)", transform=ax3.transAxes, fontsize=10, fontweight="bold")
save(fig, "Figure6_suitability")

# ---------------- Figure 7: models + agreement ----------------
fig, axs = plt.subplots(2, 2, figsize=(7.2, 7.4))
for ax, (pth, lab) in zip(axs.flat[:3], (("results/main/class.tif", "(a) WLC (primary)"), ("results/model_comparison/class_WPM.tif", "(b) WPM"),
                                          ("results/model_comparison/class_TOPSIS.tif", "(c) TOPSIS"))):
    classmap(ax, pth, lab); put_points(ax, labels=False, ms=5)
cW, cP, cT = [rd(p)[0].filled(0) for p in ("results/main/class.tif", "results/model_comparison/class_WPM.tif", "results/model_comparison/class_TOPSIS.tif")]
ag = np.where(VALID, 1 + (cP == cW).astype(int) + (cT == cW).astype(int), 0).astype(float)
ag[(cP == cT) & (cP != cW) & VALID] = 1.5           # the two alternatives agree with each other but not with WLC
ag[~VALID] = np.nan
ACM = ListedColormap(["#d73027", "#fdae61", "#abd9e9", "#2c7bb6"])
code = np.full(ag.shape, np.nan); code[ag == 1] = 0; code[ag == 1.5] = 1; code[ag == 2] = 2; code[ag == 3] = 3
show(axs[1, 1], code, cmap=ACM, norm=BoundaryNorm(np.arange(-0.5, 4.5), 4)); frame(axs[1, 1], "(d) Agreement")
fig.legend(handles=CL_H, loc="lower left", bbox_to_anchor=(0.04, -0.01), ncol=3, frameon=False, fontsize=7.5)
axs[1, 1].legend(handles=[Patch(color=ACM(i), label=l) for i, l in enumerate(
    ["All three differ", "WPM = TOPSIS ≠ WLC", "One model agrees with WLC", "All three agree"])],
    loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=2, frameon=False, fontsize=6.8)
fig.tight_layout(rect=[0, 0.05, 1, 1]); save(fig, "Figure7_model_comparison")

# ---------------- Figure 8: sensitivity bars ----------------
sc = pd.read_csv("results/main/scenarios.csv")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.6), gridspec_kw=dict(width_ratios=[1.25, 1]))
crit6 = ["Land use/land cover", "Distance to stream", "Aspect", "Distance to road", "Elevation", "Slope"]
yy = np.arange(len(crit6))[::-1]
for j, (sfx, col, off) in enumerate((("−30%", "#2166ac", 0.27), ("+30%", "#67a9cf", 0.0))):
    v = [float(sc[sc.scenario == f"{c} {sfx}"].changed_pct.iloc[0]) for c in crit6]
    a1.barh(yy + off, v, 0.25, color=col, label=f"Weight {sfx}")
rem = [float(sc[sc.scenario == f"Remove {c[0].lower() + c[1:]}"].changed_pct.iloc[0]) for c in crit6]
a1.barh(yy - 0.27, rem, 0.25, color="#bdbdbd", label="Criterion removed")
a1.set_yticks(yy); a1.set_yticklabels(crit6, fontsize=8); a1.set_xlabel("Cells that change class (%)")
a1.legend(frameon=False, fontsize=7.5, loc="lower right"); a1.text(0, 1.02, "(a)", transform=a1.transAxes, fontsize=10, fontweight="bold")
sel = [("Land-cover scores L1: equal vegetation (Trees 7, Rangeland 7, Crops 7)", "Land cover L1 (7/7/7)"),
       ("Land-cover scores L2: reversed vegetation (Trees 5, Rangeland 7, Crops 9)", "Land cover L2 (5/7/9)"),
       ("Neighborhood land cover: 1 km radius", "Neighborhood 1 km"), ("Neighborhood land cover: 3 km radius", "Neighborhood 3 km"),
       ("Climate-inclusive: 1991–2020 normals (eight pooled weights)", "Climate-inclusive 1991–2020"), ("Equal weights", "Equal weights")]
v = [float(sc[sc.scenario == s].changed_pct.iloc[0]) for s, _ in sel]; y2 = np.arange(len(sel))[::-1]
mag = pd.read_csv("results/review/scenario_change_magnitude.csv")
v2 = [float(mag[mag.scenario == s].changed_2plus_pct.iloc[0]) for s, _ in sel]
a2.barh(y2, v, 0.6, color="#2166ac", label="Changed one class"); a2.barh(y2, v2, 0.6, color="#08306b", label="Changed two or more classes")
a2.set_yticks(y2); a2.set_yticklabels([l for _, l in sel], fontsize=8); a2.set_xlabel("Cells that change class (%)")
a2.legend(frameon=False, fontsize=7.2, loc="lower right"); a2.text(0, 1.02, "(b)", transform=a2.transAxes, fontsize=10, fontweight="bold")
for ax in (a1, a2):
    ax.grid(axis="x", color="#e6e5e1", lw=0.5); ax.set_axisbelow(True)
fig.tight_layout(); save(fig, "Figure8_sensitivity")

# ---------------- Figure 9: stability, SD, high and stable ----------------
st, _ = rd("results/main/stability_pct.tif"); st = st.astype(float).filled(np.nan); st[~VALID] = np.nan
sd, _ = rd("results/main/score_sd.tif", Resampling.average); sd = sd.astype(float).filled(np.nan); sd[~VALID] = np.nan
cP = rd("results/main/class.tif")[0].filled(0)
hs = np.full(st.shape, np.nan)
hs[(cP == 4) & (st >= 90)] = 1; hs[(cP == 5) & (st >= 90)] = 2; hs[(cP >= 4) & (st < 90)] = 0
fig, axs = plt.subplots(1, 3, figsize=(7.6, 3.3))
show(axs[0], st, cmap="RdYlBu", vmin=0, vmax=100); frame(axs[0], "(a)")
c = fig.colorbar(plt.cm.ScalarMappable(cmap="RdYlBu", norm=plt.Normalize(0, 100)), ax=axs[0], orientation="horizontal", fraction=0.05, pad=0.12)
c.set_label("Scenarios keeping the primary class (%)", fontsize=7)
p99 = float(np.nanpercentile(sd, 99)); show(axs[1], sd, cmap="magma_r", vmin=0, vmax=p99); frame(axs[1], "(b)")
c = fig.colorbar(plt.cm.ScalarMappable(cmap="magma_r", norm=plt.Normalize(0, p99)), ax=axs[1], orientation="horizontal", fraction=0.05, pad=0.12)
c.set_label("Score SD across scenarios", fontsize=7)
HS = ListedColormap(["#d9d9d9", "#a6dba0", "#008837"])
show(axs[2], hs, cmap=HS, norm=BoundaryNorm([-0.5, 0.5, 1.5, 2.5], 3)); frame(axs[2], "(c)")
axs[2].legend(handles=[Patch(color=HS(0), label="High/Very High, unstable"), Patch(color=HS(1), label="High, stable (≥90%)"),
                       Patch(color=HS(2), label="Very High, stable (≥90%)")], loc="upper center", bbox_to_anchor=(0.5, -0.06),
              frameon=False, fontsize=6.6, ncol=1)
for ax in axs:
    ax.tick_params(labelsize=5.5)
fig.tight_layout(); save(fig, "Figure9_stability")

# ---------------- Figure 10: documented locations ----------------
ps = pd.read_csv("results/main/points_scenarios.csv")
fig = plt.figure(figsize=(7.4, 4.0)); ax1 = fig.add_axes([0.02, 0.08, 0.46, 0.86]); ax2 = fig.add_axes([0.58, 0.16, 0.40, 0.76])
show(ax1, S, cmap=SCORE, vmin=2, vmax=9); frame(ax1, "(a)"); put_points(ax1)
c = fig.colorbar(plt.cm.ScalarMappable(cmap=SCORE, norm=plt.Normalize(2, 9)), ax=ax1, orientation="horizontal", fraction=0.045, pad=0.08)
c.set_label("Primary WLC score", fontsize=8)
names = [i.split("_")[0] for i in pts.id]
lab = {"Primary index (reference): six criteria, renormalized pooled weights": ("o", "#2166ac", "Primary (pixel)", "full"),
       "Neighborhood land cover: 1 km radius": ("o", "#2166ac", "1 km neighborhood", "none"),
       "Neighborhood land cover: 3 km radius": ("s", "#2166ac", "3 km neighborhood", "none")}
q = float(100 - man_h) if (man_h := json.load(open("results/main/manifest.json"))["high_plus_very_high_pct"]) else 0
ax2.axvspan(100 - man_h, 100, color="#e5f5e0", zorder=0)
for s_, (m, col, l, fill) in lab.items():
    d = ps[ps.scenario == s_]
    ax2.plot(d.landscape_percentile, np.arange(7)[::-1], m, color=col, mfc=col if fill == "full" else "white", ms=6, ls="", label=l)
ax2.set_yticks(np.arange(7)[::-1]); ax2.set_yticklabels([f"{n}" for n in names]); ax2.set_ylabel("Location")
ax2.set_xlim(0, 100); ax2.set_xlabel("Landscape percentile of the location"); ax2.legend(frameon=False, fontsize=7, loc="lower right")
ax2.text(0, 1.02, "(b)", transform=ax2.transAxes, fontsize=10, fontweight="bold"); ax2.grid(axis="x", color="#e6e5e1", lw=0.5)
save(fig, "Figure10_locations")

# ---------------- Figure 11: planning layer ----------------
pl, _ = rd("results/planning/planning_classes_standard.tif"); pl = pl.filled(255).astype(float)
pc = np.full(pl.shape, np.nan); pc[pl == 0] = 0; pc[pl == 4] = 1; pc[pl == 3] = 2; pc[pl == 2] = 3; pc[pl == 1] = 4; pc[~VALID] = np.nan
PCM = ListedColormap(["#bdbdbd", "#f7f7f7", "#d9f0d3", "#7fbf7b", "#1b7837"])
fig, ax = plt.subplots(figsize=(5.6, 5.4))
show(ax, pc, cmap=PCM, norm=BoundaryNorm(np.arange(-0.5, 5.5), 5)); frame(ax, "")
ll.boundary.plot(ax=ax, color="#5f5e5a", lw=0.45, zorder=4); ax.set_xlabel(""); ax.set_ylabel("")
for _, r in ll.iterrows():
    p = r.geometry.representative_point()
    ax.text(p.x, p.y, NAME.get(r.shapeName, r.shapeName), fontsize=6.3, ha="center", zorder=6,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.6))
put_points(ax, ms=5.5)
ax.legend(handles=[Patch(color=PCM(4), label="Top 10%"), Patch(color=PCM(3), label="Top 10–20%"), Patch(color=PCM(2), label="Top 20–50%"),
                   Patch(facecolor=PCM(1), edgecolor="#999", lw=0.4, label="Lower 50%"),
                   Patch(color=PCM(0), label="Excluded (built/bare, water, slope >40°)")],
          loc="upper center", bbox_to_anchor=(0.5, -0.05), ncol=3, frameon=False, fontsize=7.2)
save(fig, "Figure11_planning")

# ---------------- Supplement S1: land-cover scenarios ----------------
fig, axs = plt.subplots(2, 2, figsize=(7.2, 7.2))
for ax, (pth, lab) in zip(axs.flat, (("results/main/class_LULC_L1.tif", "(a) Land cover L1 (7/7/7)"), ("results/main/class_LULC_L2.tif", "(b) Land cover L2 (5/7/9)"),
                                      ("results/main/class_LULC_N1KM.tif", "(c) 1 km neighborhood"), ("results/main/class_LULC_N3KM.tif", "(d) 3 km neighborhood"))):
    classmap(ax, pth, lab)
fig.legend(handles=CL_H, loc="lower center", ncol=5, frameon=False, fontsize=8); fig.tight_layout(rect=[0, 0.04, 1, 1])
save(fig, "FigureS1_landcover_scenarios")

# ---------------- Supplement S2: classification methods ----------------
with rasterio.open("results/main/score.tif") as r:
    Sf = r.read(1, out_shape=(r.height // F, r.width // F), resampling=Resampling.nearest)
cm = [l.split(",") for l in open("results/main/classification_methods.csv").read().splitlines()[1:]]
fig, axs = plt.subplots(1, 3, figsize=(7.6, 3.3))
for ax, row, lab in zip(axs, cm, ("(a) Fixed 1–9 intervals (primary)", "(b) Observed-range intervals", "(c) Quintiles")):
    br = [float(x) for x in row[1].split("/")]
    c = (np.digitize(Sf, br[1:-1], right=True) + 1).astype(float); c[~VALID] = np.nan
    show(ax, c, cmap=ListedColormap(CLS), norm=BoundaryNorm(np.arange(0.5, 6.5), 5)); frame(ax, lab); ax.tick_params(labelsize=5.5)
fig.legend(handles=CL_H, loc="lower center", ncol=5, frameon=False, fontsize=7.5); fig.tight_layout(rect=[0, 0.07, 1, 1])
save(fig, "FigureS2_classification_methods")

# ---------------- Supplement S4: joint-bootstrap stability ----------------
jb, _ = rd("results/review/stability_joint_bootstrap_pct.tif"); jb = jb.astype(float).filled(np.nan); jb[~VALID] = np.nan
fig, ax = plt.subplots(figsize=(5.0, 4.8)); show(ax, jb, cmap="RdYlBu", vmin=50, vmax=100); frame(ax, "")
c = fig.colorbar(plt.cm.ScalarMappable(cmap="RdYlBu", norm=plt.Normalize(50, 100)), ax=ax, fraction=0.04, pad=0.03)
c.set_label("Joint bootstrap weight sets keeping the primary class (%)", fontsize=8)
save(fig, "FigureS4_joint_bootstrap_stability")
print("written", sorted(os.listdir(a.out)))

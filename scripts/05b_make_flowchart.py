"""Figure 3 (workflow), black and white. Usage: python scripts/05b_make_flowchart.py results/figures/Figure3_workflow"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})
OUT = sys.argv[1]
W, H = 7.0, 8.3                      # inches
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-0.12, 10.12); ax.set_ylim(-0.1, H / W * 10.24 - 0.1); ax.axis("off")
K = "black"
TS, BS = 8.2, 7.1                    # title / body font sizes (pt)


def box(x, y, w, h, title, body, dashed=False, lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc="white", ec=K, lw=lw,
                                ls=(0, (4, 2.5)) if dashed else "-"))
    ax.text(x + w / 2, y + h - 0.17, title, ha="center", va="top", fontsize=TS, weight="bold", color=K)
    ax.text(x + w / 2, y + h - 0.47, body, ha="center", va="top", fontsize=BS, color=K, linespacing=1.32)


def arrow(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=K, lw=0.9, mutation_scale=9, shrinkA=0, shrinkB=0))


top = H / W * 10.24 - 0.1
# ---- Stage 1
ax.text(5, top - 0.22, "Stage 1  Open data (Google Earth Engine and vector layers)", ha="center", va="top",
        fontsize=TS + 0.6, weight="bold")
y1, h1, w1, g = top - 2.25, 1.78, 2.38, 0.16
xs = [0, w1 + g, 2 * (w1 + g), 3 * (w1 + g)]
box(xs[0], y1, w1, h1, "Land cover", "Esri LULC 10 m (2024);\nsame layer exported\nwith a 5 km buffer for\nthe neighborhood\nscenarios")
box(xs[1], y1, w1, h1, "Terrain and water", "Copernicus GLO-30 DEM:\nelevation, slope, aspect;\nMERIT Hydro streams\n(upstream area ≥ 1 km²)")
box(xs[2], y1, w1, h1, "Access and boundary", "OpenStreetMap roads\n(Geofabrik, vehicular\nclasses); GADM 4.1\ndistrict boundary")
box(xs[3], y1, w1, h1, "Scenario layers", "1991–2020 climate\nnormals (~1 km);\nWorldClim 1960–1990;\nTerraClimate; MODIS LST;\nSentinel-2 NDVI", dashed=True)

# ---- Stage 2 and 3
y2, h2 = y1 - 1.25, 0.88
box(0.3, y2, 9.4, h2, "Stage 2  One analysis grid",
    "EPSG:32645, 10 m cells; bilinear (continuous) or nearest (categorical) resampling;\n"
    "common mask = cells valid in every layer: 13,926,106 cells (1,392.61 km²)")
for x in xs:
    arrow(x + w1 / 2, y1, x + w1 / 2, y2 + h2)
y3, h3 = y2 - 1.22, 0.88
box(0.3, y3, 9.4, h3, "Stage 3  Standardize to 1–9",
    "Fixed rules: LULC class scores, elevation and slope bands, aspect classes, 100 m distance bands.\n"
    "Scenario layers: land-cover scores L1, L2; 1 km and 3 km circular means of the LULC score; climate")
arrow(5, y2, 5, y3 + h3)

# ---- Stage 4, 5, verification
y4, h4 = y3 - 2.62, 2.22
wl, wc = 3.15, 3.15
box(0, y4, wl, h4, "Stage 4  Pooled weights",
    "13 published weight sets;\nlog-linear pooling; bootstrap\n90% intervals; leave-one-out;\nsix non-climate weights\nrenormalized: LULC 0.491,\nWATER 0.134, ELEV 0.103,\nROAD 0.101, ASPECT 0.096,\nSLOPE 0.075")
box(3.425, y4, wc, h4, "Stage 5  Aggregation",
    "WLC (primary model):\n$S = \\Sigma\\, w_i\\, x_i$ over six criteria\n\nWPM: $S = \\Pi\\, x_i^{\\,w_i}$\n\nTOPSIS: relative closeness to\nan ideal (9) and anti-ideal (1)")
box(6.85, y4, 3.15, h4, "Computational verification",
    "Separately written WLC\nrecomputation, compared\ncell by cell; unit tests;\nscript checks the principal\nreported results\n\n(computational reproducibility,\nnot ecological validation)")
arrow(5, y3, 5, y4 + h4)
arrow(wl, y4 + h4 / 2, 3.425, y4 + h4 / 2)
arrow(3.425 + wc, y4 + h4 / 2, 6.85, y4 + h4 / 2)

# ---- Stage 6, 7
y6, h6 = y4 - 1.27, 0.88
box(1.6, y6, 6.8, h6, "Stage 6  Classification",
    "Five relative classes on fixed breaks 1.0/2.6/4.2/5.8/7.4/9.0;\nobserved-range intervals and quintiles compared")
arrow(5, y4, 5, y6 + h6)
y7, h7 = y6 - 1.42, 1.08
box(0.3, y7, 9.4, h7, "Stage 7  Sensitivity analysis (66 scenarios)",
    "Weights: ±10/20/30% one at a time, removal, 90% interval bounds, equal and ROC weights;\n"
    "land-cover scores L1 and L2; 1 km and 3 km neighborhood land cover;\n"
    "four climate-inclusive scenarios; LULC weight split with NDVI")
arrow(5, y6, 5, y7 + h7)

# ---- Stage 8 and outputs
y8, h8 = y7 - 1.55, 1.15
box(0.3, y8, 4.55, h8, "Stage 8  Documented locations",
    "Seven locations: score, class and percentile\nunder the primary index and scenarios;\nland cover within 1 km and 3 km (descriptive)")
box(5.15, y8, 4.55, h8, "Outputs",
    "Score, class, stability and SD maps;\nscenario tables; run manifest with\ninput SHA-256 hashes")
arrow(2.575, y7, 2.575, y8 + h8)
arrow(7.425, y7, 7.425, y8 + h8)

# ---- key
ky = y8 - 0.42
ax.add_patch(FancyBboxPatch((0.3, ky - 0.11), 0.5, 0.22, boxstyle="round,pad=0,rounding_size=0.05", fc="white", ec=K,
                            lw=0.9, ls=(0, (4, 2.5))))
ax.text(0.95, ky, "Used only in sensitivity scenarios", va="center", fontsize=BS)
fig.savefig(OUT + ".png", dpi=600)
fig.savefig(OUT + ".pdf")
fig.savefig(OUT + ".tif", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
print("min y used:", ky - 0.11)

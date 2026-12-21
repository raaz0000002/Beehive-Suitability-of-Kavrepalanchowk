"""Shared figure style: Palatino (TeX Gyre Pagella), same-size panel labels, and map furniture
(latitude/longitude labels, north arrow, km scale bar) for maps drawn in UTM 45N metres."""
import glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from pyproj import Transformer

INK, MUTED, LINE, GRID = "#0b0b0b", "#52514e", "#9b9a96", "#d9d8d4"
SEQ5 = ["#b02e2e", "#e66767", "#e2e1dc", "#6da7ec", "#184f95"]   # class colours used since v1 (ArcMap .clr files match)
CLASSES = ["Very Low", "Low", "Moderate", "High", "Very High"]
ACCENT = "#eb6834"
LABEL_SIZE = 10


def set_style(base=8):
    for f in glob.glob("/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyrepagella-*.otf"):
        font_manager.fontManager.addfont(f)
    plt.rcParams.update({"font.family": "TeX Gyre Pagella", "font.size": base, "axes.edgecolor": MUTED,
                         "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": base,
                         "legend.fontsize": base, "mathtext.fontset": "custom", "mathtext.rm": "TeX Gyre Pagella",
                         "mathtext.it": "TeX Gyre Pagella:italic", "savefig.facecolor": "white"})


def panel_label(ax, s, x=0.0, y=1.0, inside=False):
    """Same-size bold label 'a)' at the upper left of a panel."""
    ax.text(x if not inside else 0.02, y if not inside else 0.98, s, transform=ax.transAxes, fontsize=LABEL_SIZE,
            fontweight="bold", va="top" if inside else "bottom", ha="left", color=INK)


_T = Transformer.from_crs(4326, 32645, always_xy=True)


def graticule(ax, ext, lons=(85.5, 85.6, 85.7, 85.8, 85.9), lats=(27.4, 27.5, 27.6, 27.7, 27.8), labels=True,
              fs=6.5, every=1):
    """Draw lat/lon lines on a UTM map (ext = [xmin, xmax, ymin, ymax] in m) and label them at the left/bottom edges."""
    x0, x1, y0, y1 = ext
    xt, xl, yt, yl = [], [], [], []
    la = np.linspace(26.9, 28.3, 200); lo = np.linspace(84.9, 86.5, 200)
    for v in lons:
        x, y = _T.transform(np.full_like(la, v), la)
        ax.plot(x, y, color=GRID, lw=0.4, ls=(0, (2, 2)), zorder=1.5)
        xb = np.interp(y0, y, x)
        if x0 < xb < x1:
            xt.append(xb); xl.append(f"{v:.1f}°E")
    for v in lats:
        x, y = _T.transform(lo, np.full_like(lo, v))
        ax.plot(x, y, color=GRID, lw=0.4, ls=(0, (2, 2)), zorder=1.5)
        yb = np.interp(x0, x, y)
        if y0 < yb < y1:
            yt.append(yb); yl.append(f"{v:.1f}°N")
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_xlabel(""); ax.set_ylabel("")
    if labels:
        ax.set_xticks(xt[::every]); ax.set_xticklabels(xl[::every], fontsize=fs)
        ax.set_yticks(yt[::every]); ax.set_yticklabels(yl[::every], fontsize=fs, rotation=90, va="center")
        ax.tick_params(length=2, color=LINE, pad=1.5)
    else:
        ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(LINE); s.set_linewidth(0.6)


def north_arrow(ax, x=0.93, y=0.86, length=16, fs=8):
    """Arrow of fixed length (points) pointing to grid north, with 'N' above its head."""
    ax.annotate("", xy=(x, y), xycoords="axes fraction", xytext=(0, -length), textcoords="offset points",
                arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.5", color=INK, lw=1.1), zorder=10)
    ax.annotate("N", xy=(x, y), xycoords="axes fraction", xytext=(0, 2), textcoords="offset points", ha="center",
                va="bottom", fontsize=fs, color=INK, zorder=10)


def scalebar(ax, ext, km=10, fs=6.8, frac_x=0.95, frac_y=0.05):
    x0, x1, y0, y1 = ext
    xe = x0 + frac_x * (x1 - x0); xs = xe - km * 1000; y = y0 + frac_y * (y1 - y0)
    ax.plot([xs, xs + km * 500], [y, y], color=INK, lw=2.2, solid_capstyle="butt", zorder=10)
    ax.plot([xs + km * 500, xe], [y, y], color="white", lw=2.2, solid_capstyle="butt", zorder=10)
    ax.plot([xs, xe], [y, y], color=INK, lw=0.5, zorder=11)
    w_in = ax.get_position().width * ax.figure.get_figwidth()
    labs = ((xs, "0"), (xs + km * 500, f"{km // 2}"), (xe, f"{km} km")) if w_in > 2.6 else ((xs, "0"), (xe, f"{km} km"))
    for xx, t in labs:
        ax.text(xx, y + 0.012 * (y1 - y0), t, ha="center", va="bottom", fontsize=fs, color=INK, zorder=11)


def map_furniture(ax, ext, labels=True, arrow=True, bar=True, every=1):
    graticule(ax, ext, labels=labels, every=every)
    if arrow:
        north_arrow(ax)
    if bar:
        scalebar(ax, ext)

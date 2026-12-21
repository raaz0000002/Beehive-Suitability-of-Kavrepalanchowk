#!/usr/bin/env python3
"""Figure 4: PRISMA 2020 flow diagram (updated-review form), black and white.
Counts come from data/literature/search_2026-12-08/screening_full.py (OpenAlex search, 8 December 2026) and the October
2026 screening log (Table S5: 64 records, 45 assessed, 13 pooled).
Usage: python scripts/05d_prisma.py out_basename"""
import collections, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "data", "literature", "search_2026-12-08"))
import figstyle as fs
import screening_full as sfull
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fs.set_style(8.5)
recs, uniq, out = sfull.screen()
c = collections.Counter(v[0] for v in out.values())
ft = collections.Counter(v[1] for v in out.values() if v[0] == "FT")
n_id, n_dup = len(recs), len(recs) - len(uniq)
n_oct, n_scr = c["OCT"], len(uniq) - c["OCT"]
n_ta, n_nr = c["TA"], c["NR"]; n_sought = c["NR"] + c["FT"]; n_ass = c["FT"]
n_inc = sum(v for k, v in ft.items() if k.startswith("Pooled")); excl = {k: v for k, v in ft.items() if not k.startswith("Pooled")}
OUT = sys.argv[1]
fig = plt.figure(figsize=(7.0, 6.0)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 10); ax.set_ylim(0.45, 9.02); ax.axis("off")


def box(x, y, w, h, t, bold=False, fsz=8.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc="white", ec="black", lw=0.8))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fsz, weight="bold" if bold else "normal", linespacing=1.25)


def arrow(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color="black", lw=0.8, mutation_scale=9))


def side(t, y):
    ax.text(0.18, y, t, rotation=90, ha="center", va="center", fontsize=8.5, weight="bold")


box(0.45, 7.55, 2.3, 1.35, "Previous search\n(October 2026; Table S5)\n64 records; 45 assessed;\nstudies included\n(n = 13)")
box(3.05, 7.75, 3.3, 1.15, f"Records identified from\nOpenAlex, 8 December 2026,\nfive recorded queries\n(n = {n_id})")
box(6.75, 7.55, 3.15, 1.35, f"Records removed before\nscreening:\nduplicates (n = {n_dup})\nalready screened in the\nOctober search (n = {n_oct})")
arrow(6.35, 8.32, 6.75, 8.32)
box(3.05, 6.25, 3.3, 0.8, f"Records screened\n(n = {n_scr})")
box(6.75, 6.05, 3.15, 1.2, f"Records excluded at title/\nabstract (n = {n_ta}): not apiary\nsite suitability; no criterion\nweights; data sets")
arrow(4.7, 7.75, 4.7, 7.05); arrow(6.35, 6.65, 6.75, 6.65)
box(3.05, 4.95, 3.3, 0.8, f"Reports sought for retrieval\n(n = {n_sought})")
box(6.75, 4.95, 3.15, 0.8, f"Reports not retrieved\n(n = {n_nr})")
arrow(4.7, 6.25, 4.7, 5.75); arrow(6.35, 5.35, 6.75, 5.35)
box(3.05, 3.65, 3.3, 0.8, f"Reports assessed for\neligibility (n = {n_ass})")
ex = "\n".join(f"{k.replace('Excluded: ', '').replace('criterion weights printed', 'criterion\nweights printed')} (n = {v})"
               for k, v in sorted(excl.items(), key=lambda kv: -kv[1]))
box(6.75, 3.25, 3.15, 1.6, "Reports excluded:\n" + ex, fsz=8)
arrow(4.7, 4.95, 4.7, 4.45); arrow(6.35, 4.05, 6.75, 4.05)
box(3.05, 2.2, 3.3, 0.8, f"New studies included\n(n = {n_inc})")
arrow(4.7, 3.65, 4.7, 3.0)
box(3.05, 0.55, 3.3, 0.95, f"Total studies whose weights\nwere pooled (n = {13 + n_inc})", bold=True)
arrow(4.7, 2.2, 4.7, 1.5); arrow(1.6, 7.55, 1.6, 1.02); arrow(1.6, 1.02, 3.05, 1.02)
side("Identification", 8.3); side("Screening", 5.4); side("Included", 1.6)
for yy in (7.4, 1.95):
    ax.plot([0.35, 9.9], [yy, yy], color="#8d8c88", lw=0.5, ls=(0, (3, 3)))
fig.savefig(OUT + ".png", dpi=600, bbox_inches="tight", pad_inches=0.05)
fig.savefig(OUT + ".tif", dpi=600, bbox_inches="tight", pad_inches=0.05, pil_kwargs={"compression": "tiff_lzw"})
print(dict(identified=n_id, duplicates=n_dup, already=n_oct, screened=n_scr, excluded_ta=n_ta, sought=n_sought,
           not_retrieved=n_nr, assessed=n_ass, excluded=excl, included_new=n_inc))

#!/usr/bin/env python3
"""Land-cover context of the documented beekeeping locations (Section 2.9; Table S3). Descriptive only.

For each location: the Esri 2024 class of its 10 m cell, and, within 1 km and 3 km of that cell, the mean land-cover score
and the shares of Trees (score 9), Rangeland (7), Crops (5) and Built Area/Bare Ground/Snow-Ice (1) among valid cells.
The circle holds every cell whose centre lies within the radius of the location cell's centre, as for the neighbourhood
layers, and is read from the 5 km-buffered land-cover score layer so it is complete near the district edge.
Usage: python scripts/07_point_context.py --lulc-buffer raw/LULC_score_buffer5km.tif --points data/points/apiaries_utm45n.csv \
          --out results/main/points_context.csv"""
import argparse, csv
import numpy as np, rasterio

ap = argparse.ArgumentParser()
ap.add_argument("--lulc-buffer", required=True); ap.add_argument("--points", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--radii", default="1000,3000")
a = ap.parse_args()
NAME = {9: "Trees", 7: "Rangeland", 5: "Crops", 2: "Water/flooded vegetation", 1: "Built/bare", 0: "NoData"}
with rasterio.open(a.lulc_buffer) as r:
    z = r.read(1); tr = r.transform; res = r.res[0]
rows = []
for p in csv.DictReader(open(a.points)):
    rr, cc = rasterio.transform.rowcol(tr, float(p["x"]), float(p["y"]))
    d = {"id": p["id"], "cell_land_cover": NAME[int(z[rr, cc])]}
    for rad in [float(x) for x in a.radii.split(",")]:
        n = int(np.floor(rad / res)); yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
        k = (xx * res) ** 2 + (yy * res) ** 2 <= rad ** 2
        win = z[rr - n:rr + n + 1, cc - n:cc + n + 1]
        v = win[k & (win > 0)]; km = int(rad // 1000)
        d[f"mean_score_{km}km"] = round(float(v.mean()), 3)
        for code, lab in ((9, "trees"), (7, "rangeland"), (5, "crops"), (1, "builtbare")):
            d[f"{lab}_{km}km_pct"] = round(100 * float((v == code).mean()), 1)
    rows.append(d)
with open(a.out, "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
for r_ in rows: print(r_)

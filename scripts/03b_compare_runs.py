#!/usr/bin/env python3
"""Compare a robustness run (e.g. OpenStreetMap waterways) with the main run on the common mask: High + Very High share,
class agreement, Spearman rho of the scores, and the class of each documented location in both runs.
Usage: python scripts/03b_compare_runs.py --main results/main --other results/osm_water --out results/osm_water/comparison.json"""
import argparse, csv, json
import numpy as np, rasterio
from scipy.stats import spearmanr
ap = argparse.ArgumentParser(); ap.add_argument("--main", required=True); ap.add_argument("--other", required=True)
ap.add_argument("--out", required=True); a = ap.parse_args()
rd = lambda p: rasterio.open(p).read(1)
c0, c1 = rd(f"{a.main}/class.tif"), rd(f"{a.other}/class.tif"); m = (c0 > 0) & (c1 > 0)
s0, s1 = rd(f"{a.main}/score.tif")[m], rd(f"{a.other}/score.tif")[m]
smp = np.random.default_rng(42).choice(s0.size, min(200000, s0.size), replace=False)
p0 = {r["id"]: r for r in csv.DictReader(open(f"{a.main}/points.csv"))}; p1 = {r["id"]: r for r in csv.DictReader(open(f"{a.other}/points.csv"))}
out = dict(cells=int(m.sum()), cells_main=int((c0 > 0).sum()), cells_other=int((c1 > 0).sum()),
           hvh_main_pct=round(100 * float(np.isin(c0[m], [4, 5]).mean()), 2), hvh_other_pct=round(100 * float(np.isin(c1[m], [4, 5]).mean()), 2),
           same_class_pct=round(100 * float((c0[m] == c1[m]).mean()), 2), spearman_r=round(float(spearmanr(s0[smp], s1[smp])[0]), 4),
           points={k: dict(main=p0[k]["cls"], other=p1[k]["cls"]) for k in p0},
           points_changed=[k for k in p0 if p0[k]["cls"] != p1[k]["cls"]])
json.dump(out, open(a.out, "w"), indent=1); print(json.dumps(out, indent=1))

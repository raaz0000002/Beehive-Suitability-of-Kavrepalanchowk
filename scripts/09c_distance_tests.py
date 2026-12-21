#!/usr/bin/env python3
"""Review tests that need raw distances, plus local-level and correlation summaries.
Inputs: raw/review_distances_aligned.tif (Earth Engine script gee/08_review_distances.js, aligned to the model grid;
bands: stream distance at 0.5, 1, 2, 5 km2 upstream area, road distance from the asset available at revision time).
  D1 stream network thresholds 0.5, 2, 5 km2 (same 100 m rule)
  D2 stream rule with an optimum band at 50-200 m (0-50 m = 6, 50-200 = 9, then -1 per 100 m, >=900 m = 1)
  D3 road rule with a disturbance penalty: 0-100 m = 5, 100-300 = 9, then -1 per 100 m (>=1,100 m = 1); distance to
     roads reconstructed from the model's road layer (Euclidean distance to the 0-100 m band + 100 m)
  D4 distance to road in metres (reconstructed) summary
  L  local levels: class shares and mean score of the primary index
  C  Spearman correlation matrix of the six primary criteria (500,000 cells, seed 7)
Writes results/review/distance_tests.json and results/review/local_levels.csv"""
import csv, json, os, sys
import numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
from apiary_mcda import CLASSES, classify, weighted_kappa, load_stack
CFG = os.path.join(ROOT, "config/weights_main.json"); OUT = os.path.join(ROOT, "results/review")
X, base, mask, prof, files = load_stack(CFG, include_scenario_layers=False)
n = int(mask.sum()); smp = np.random.default_rng(42).choice(n, 200000, replace=False)
S0 = sum(base[k] * X[k].astype("float64") for k in base); C0 = classify(S0)
with rasterio.open(os.path.join(ROOT, "raw/review_distances_aligned.tif")) as r:
    D = r.read()
R = {"tests": []}
def comp(S, name):
    C = classify(S); d = C.astype(np.int16) - C0; cnt = np.bincount(C, minlength=5)
    row = dict(test=name, spearman_r=round(float(spearmanr(S0[smp], S[smp])[0]), 4), changed_pct=round(100 * float((d != 0).mean()), 2),
               changed_2plus_pct=round(100 * float((np.abs(d) >= 2).mean()), 2), up_pct=round(100 * float((d > 0).mean()), 2),
               down_pct=round(100 * float((d < 0).mean()), 2), weighted_kappa=round(float(weighted_kappa(C0, C)), 3),
               high_plus_very_high_pct=round(100 * float(cnt[3] + cnt[4]) / n, 2))
    R["tests"].append(row); print(row)
band = lambda x: np.clip(9 - np.floor(x / 100), 1, 9)
st1 = D[1][mask].astype("float64"); miss = st1 == 65535
R["stream_missing_edge_cells"] = int(miss.sum())
R["stream_1km2_score_agreement_with_model_pct"] = round(100 * float((band(st1[~miss]) == X["WATER"][~miss]).mean()), 2)
for b, t in ((0, "0.5"), (2, "2"), (3, "5")):
    x = D[b][mask].astype("float64"); sc = np.where(x == 65535, X["WATER"], band(x))
    R[f"stream_{t}km2_ge800_pct"] = round(100 * float((x[x != 65535] >= 800).mean()), 2)
    comp(S0 - base["WATER"] * X["WATER"] + base["WATER"] * sc, f"D1 Stream network: upstream area >= {t} km2")
x = st1
opt = np.where(x < 50, 6, np.where(x < 200, 9, np.clip(9 - np.ceil((x - 200) / 100 + 1e-9), 1, 8)))
opt = np.where(miss, X["WATER"], opt)
comp(S0 - base["WATER"] * X["WATER"] + base["WATER"] * opt, "D2 Stream optimum at 50-200 m (0-50 m scored 6)")
R["stream_lt50_pct"] = round(100 * float((x[~miss] < 50).mean()), 2)
# roads: reconstruct distance from the model layer
with rasterio.open(files["ROAD"]) as r:
    road = r.read(1)
near = road == 9
dd = distance_transform_edt(~near, sampling=10.0)
rd = np.where(near, np.nan, dd + 100.0)[mask]                         # metres; nan = within 100 m
inside = np.isnan(rd)
pen = np.where(inside, 5, np.where(rd < 300, 9, np.clip(9 - np.ceil((rd - 300) / 100 + 1e-9), 1, 8)))
comp(S0 - base["ROAD"] * X["ROAD"] + base["ROAD"] * pen, "D3 Road disturbance: 0-100 m scored 5, optimum 100-300 m")
R["road_rebuild_score_agreement_pct"] = round(100 * float((band(np.where(inside, 0, rd)) == X["ROAD"]).mean()), 2)
q = np.nanpercentile(np.where(inside, 50.0, rd), [25, 50, 75])
R["road_distance_m"] = dict(within_100m_pct=round(100 * float(inside.mean()), 2), q25=round(float(q[0])), median=round(float(q[1])),
                            q75=round(float(q[2])), max=round(float(np.nanmax(rd))), ge800_pct=round(100 * float((rd >= 800).mean()), 2),
                            ge1500_pct=round(100 * float((rd >= 1500).mean()), 2))
new_road = D[4][mask].astype("float64")
R["road_asset_at_revision"] = dict(ge800_pct=round(100 * float((new_road[new_road != 65535] >= 800).mean()), 2),
                                   score_agreement_with_model_pct=round(100 * float((band(new_road) == X["ROAD"])[new_road != 65535].mean()), 2))
# correlation matrix
k7 = np.random.default_rng(7).choice(n, 500000, replace=False); keys = list(base)
R["corr"] = {a: {b: round(float(spearmanr(X[a][k7], X[b][k7])[0]), 3) for b in keys} for a in keys}
# local levels
sys.path.insert(0, HERE); import kavre_outline
ll = kavre_outline.local_levels(os.path.join(ROOT, "data/boundaries/NPL_ADM3.geojson"))
lid = rasterize([(g, i + 1) for i, g in enumerate(ll.geometry)], out_shape=mask.shape, transform=prof["transform"], fill=0, dtype="int16")[mask]
with rasterio.open(os.path.join(ROOT, "results/planning/planning_classes_standard.tif")) as r:
    pl = r.read(1)[mask]
rows = []
for i, nm in enumerate(ll.shapeName, 1):
    s = lid == i
    if not s.any():
        continue
    cnt = np.bincount(C0[s], minlength=5)
    rows.append(dict(local_level=nm, area_km2=round(s.sum() * 1e-4, 2), mean_score=round(float(S0[s].mean()), 2),
                     **{f"{CLASSES[j]}_pct": round(100 * cnt[j] / s.sum(), 2) for j in range(5)},
                     hvh_pct=round(100 * (cnt[3] + cnt[4]) / s.sum(), 2), top20_km2=round(float((pl[s] <= 2).sum() * 1e-4 * ((pl[s] > 0).any())), 2),
                     top20_pct=round(100 * float(((pl[s] == 1) | (pl[s] == 2)).mean()), 2)))
R["unassigned_cells"] = int((lid == 0).sum())
rows.sort(key=lambda r: -r["mean_score"])
with open(os.path.join(OUT, "local_levels.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
for r_ in rows: print(r_)
json.dump(R, open(os.path.join(OUT, "distance_tests.json"), "w"), indent=1)
print({k: v for k, v in R.items() if k not in ("tests", "corr")}); print(R["corr"])

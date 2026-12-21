#!/usr/bin/env python3
"""Planning layer: constraint masks and within-district percentile of the primary score.

Constraints (cells removed before ranking), all from layers already in the model:
  built   Esri 2024 Built Area, Bare Ground or Snow/Ice (pixel land-cover score 1)
  water   Esri 2024 Water or Flooded Vegetation (pixel land-cover score 2)
  steep   slope > 40 degrees (slope score 1 or 2)
  road    variant only: within 100 m of a mapped road (road score 9)
For each constraint set the script writes the percentile of the primary score among the remaining cells (0-100), and
planning classes: 1 = top 10 %, 2 = next 10 % (top 10-20 %), 3 = top 20-50 %, 4 = lower 50 %, 0 = excluded.
It also summarises the top 10 % and 20 % by local level (geoBoundaries ADM3) and reports, for the documented
locations, whether the cell is excluded and the percentile rank of its score among the remaining cells.
Usage: python scripts/08_planning_layer.py --score results/main/score.tif --std data/standardised \
          --adm3 data/boundaries/NPL_ADM3.geojson --district <Kavrepalanchowk.shp> --points data/points/apiaries_utm45n.csv \
          --out results/planning
"""
import argparse, csv, json, os, sys
import numpy as np, rasterio, geopandas as gpd
from rasterio.features import rasterize

ap = argparse.ArgumentParser()
ap.add_argument("--score", required=True); ap.add_argument("--std", required=True); ap.add_argument("--adm3", required=True)
ap.add_argument("--district", default=None); ap.add_argument("--points"); ap.add_argument("--out", required=True)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)

with rasterio.open(a.score) as r:
    S = r.read(1); prof = r.profile; tr = r.transform; nd = r.nodata
valid = S != nd
rd = lambda f: rasterio.open(os.path.join(a.std, f)).read(1)
lulc, slope, road = rd("LULC.tif"), rd("SLOPE.tif"), rd("ROAD.tif")
cons = {"built": valid & (lulc == 1), "water": valid & (lulc == 2), "steep": valid & (slope <= 2) & (slope > 0),
        "road": valid & (road == 9)}
cell = abs(tr.a * tr.e) / 1e6; n = int(valid.sum())
sets = {"standard": ["built", "water", "steep"], "with_road_buffer": ["built", "water", "steep", "road"]}

# local levels on the grid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kavre_outline
llu = kavre_outline.local_levels(a.adm3); ll = llu
lid = rasterize([(g, i + 1) for i, g in enumerate(llu.geometry)], out_shape=S.shape, transform=tr, fill=0, dtype="int16")
lid[~valid] = 0
names = list(ll.shapeName)

summary = dict(cells=n, area_km2=n * cell,
               constraint_km2={k: float(v.sum() * cell) for k, v in cons.items()},
               constraint_pct={k: float(100 * v.sum() / n) for k, v in cons.items()}, sets={})
pts = list(csv.DictReader(open(a.points))) if a.points else []
prow, llrows = [], []
for sname, keys in sets.items():
    excl = np.zeros_like(valid)
    for k in keys:
        excl |= cons[k]
    keep = valid & ~excl
    v = S[keep].astype("float64"); srt = np.sort(v); m = v.size
    pct = np.full(S.shape, -9999, "float32")
    # percentile = share of remaining cells with a lower score (ties share the lower rank)
    pct[keep] = (100.0 * np.searchsorted(srt, S[keep], side="left") / m).astype("float32")
    q90, q80, q50 = np.quantile(v, [0.9, 0.8, 0.5])
    cls = np.zeros(S.shape, "uint8")
    cls[keep] = 4
    cls[keep & (S >= q50)] = 3
    cls[keep & (S >= q80)] = 2
    cls[keep & (S >= q90)] = 1
    P = prof.copy(); P.update(dtype="float32", nodata=-9999, compress="deflate", count=1)
    with rasterio.open(os.path.join(a.out, f"percentile_{sname}.tif"), "w", **P) as o: o.write(pct, 1)
    P.update(dtype="uint8", nodata=255)
    out = cls.copy(); out[~valid] = 255
    with rasterio.open(os.path.join(a.out, f"planning_classes_{sname}.tif"), "w", **P) as o: o.write(out, 1)
    top10, top20 = keep & (S >= q90), keep & (S >= q80)
    summary["sets"][sname] = dict(constraints=keys, excluded_km2=float(excl[valid].sum() * cell),
                                  excluded_pct=float(100 * excl[valid].mean()), remaining_km2=float(m * cell),
                                  score_threshold_top10=float(q90), score_threshold_top20=float(q80), score_median=float(q50),
                                  top10_km2=float(top10.sum() * cell), top20_km2=float(top20.sum() * cell),
                                  top10_pct_of_district=float(100 * top10.sum() / n), top20_pct_of_district=float(100 * top20.sum() / n))
    # local levels
    for i, nm in enumerate(names, 1):
        inl = lid == i
        if not inl.any():
            continue
        llrows.append(dict(set=sname, local_level=nm, area_km2=round(inl.sum() * cell, 2),
                           excluded_pct=round(100 * (excl & inl).sum() / inl.sum(), 1),
                           mean_primary_score=round(float(S[inl].mean()), 3),
                           top10_km2=round((top10 & inl).sum() * cell, 2), top20_km2=round((top20 & inl).sum() * cell, 2),
                           top20_pct_of_local_level=round(100 * (top20 & inl).sum() / inl.sum(), 1),
                           share_of_district_top20_pct=round(100 * (top20 & inl).sum() / top20.sum(), 1)))
    for p in pts:
        rr, cc = rasterio.transform.rowcol(tr, float(p["x"]), float(p["y"]))
        s = float(S[rr, cc]); exc = [k for k in keys if cons[k][rr, cc]]
        r0, r1 = max(rr - 50, 0), rr + 51; c0, c1 = max(cc - 50, 0), cc + 51          # 500 m square window
        win = keep[r0:r1, c0:c1] & top20[r0:r1, c0:c1]
        prow.append(dict(set=sname, id=p["id"], score=round(s, 3), excluded_by=";".join(exc) or "-",
                         percentile_among_remaining=round(100 * np.searchsorted(srt, s, side="left") / m, 1),
                         in_top20=bool(s >= q80) and not exc, top20_share_within_500m_pct=round(100 * win.sum() / keep[r0:r1, c0:c1].sum(), 1)))
    print(sname, {k: round(v, 3) if isinstance(v, float) else v for k, v in summary["sets"][sname].items()})

json.dump(summary, open(os.path.join(a.out, "planning_summary.json"), "w"), indent=1)
for fn, rows in (("planning_local_levels.csv", llrows), ("planning_points.csv", prow)):
    if rows:
        with open(os.path.join(a.out, fn), "w", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
print("constraints %", {k: round(v, 2) for k, v in summary["constraint_pct"].items()})

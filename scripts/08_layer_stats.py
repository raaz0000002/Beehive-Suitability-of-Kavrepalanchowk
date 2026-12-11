#!/usr/bin/env python3
"""Statistics of the criteria and scenario layers within the common mask (Table 5) and Spearman correlations (Section 3.1).

Statistics are computed for every standardized layer in the configuration and, when --raw-dir holds them, for the raw
continuous layers (raw_*.tif written by scripts/02_prep_layers.py and the Earth Engine exports). Correlations use the
standardized scores on 500,000 randomly sampled mask cells (seed 42).
Usage: python scripts/08_layer_stats.py --config config/weights_main.json --raw-dir raw --out results/main"""
import argparse, glob, json, os, sys
import numpy as np, rasterio
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apiary_mcda import load_stack

ap = argparse.ArgumentParser(); ap.add_argument("--config", required=True); ap.add_argument("--raw-dir", default="raw")
ap.add_argument("--out", required=True); a = ap.parse_args()
X, w, mask, prof, files = load_stack(a.config, include_scenario_layers=True)
stats = {}
for k, v in X.items():
    stats[k] = dict(kind="standardized", min=float(v.min()), max=float(v.max()), mean=float(v.mean()), sd=float(v.std()), median=float(np.median(v)))
for f in sorted(glob.glob(os.path.join(a.raw_dir, "raw_*.tif"))):
    with rasterio.open(f) as r:
        if r.shape != mask.shape:
            continue
        v = r.read(1)[mask].astype("float64"); v = v[np.isfinite(v) & (v != r.nodata)] if r.nodata is not None else v
    stats[os.path.basename(f)[:-4]] = dict(kind="raw", min=float(v.min()), max=float(v.max()), mean=float(v.mean()), sd=float(v.std()), median=float(np.median(v)))
smp = np.random.default_rng(42).choice(int(mask.sum()), 500000, replace=False)
prim = list(w)
R = spearmanr(np.array([X[k][smp] for k in prim]).T).correlation
pairs = {f"{prim[i]}~{prim[j]}": float(R[i, j]) for i in range(len(prim)) for j in range(i + 1, len(prim))}
extra = [("LULC", "LULC_N1KM"), ("LULC", "LULC_N3KM"), ("AIRT", "PREC"), ("LULC", "NDVI"), ("AIRT", "LST"),
         ("AIRT", "AIRT_WC"), ("PREC", "PREC_WC"), ("AIRT", "AIRT_TC"), ("PREC", "PREC_TC")]
for x, y in extra:
    if x in X and y in X:
        pairs[f"{x}~{y}"] = float(spearmanr(X[x][smp], X[y][smp])[0])
out = dict(stats=stats, spearman=pairs, max_abs_rho_primary=float(max(abs(pairs[f"{prim[i]}~{prim[j]}"]) for i in range(len(prim)) for j in range(i + 1, len(prim)))))
json.dump(out, open(os.path.join(a.out, "layer_stats.json"), "w"), indent=1)
print(json.dumps({k: round(v, 3) for k, v in pairs.items()}, indent=0)); print("max |rho| primary", round(out["max_abs_rho_primary"], 3))

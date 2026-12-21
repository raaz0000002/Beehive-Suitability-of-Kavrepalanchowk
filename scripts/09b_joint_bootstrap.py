#!/usr/bin/env python3
"""T4 of the review tests: 1,000 six-criterion weight sets drawn jointly from the study-level bootstrap (seed 1 for the
bootstrap, seed 2 for the draw). Writes results/review/stability_joint_bootstrap_pct.tif and updates review_tests.json."""
import importlib.util, json, os, sys
import numpy as np, rasterio
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
from apiary_mcda import classify, load_stack
spec = importlib.util.spec_from_file_location("pool", os.path.join(HERE, "01_pool_weights.py"))
pool = importlib.util.module_from_spec(spec); spec.loader.exec_module(pool)
CFG = os.path.join(ROOT, "config/weights_main.json"); OUT = os.path.join(ROOT, "results/review")
X, base, mask, prof, files = load_stack(CFG, include_scenario_layers=False)
n = int(mask.sum()); keys = ["LULC", "WATER", "ASPECT", "ROAD", "ELEV", "SLOPE"]
Xm = np.stack([X[k] for k in keys], 1)                                  # n x 6 float32
S0 = Xm.astype("float64") @ np.array([base[k] for k in keys]); C0 = classify(S0)
smp = np.random.default_rng(42).choice(n, 200000, replace=False)
studies = pool.load(os.path.join(ROOT, "data/literature/evidence_weights.csv"))
rb = np.random.default_rng(1); B = []
for _ in range(5000):
    sub = [studies[i] for i in rb.integers(0, len(studies), len(studies))]
    if all(any(c in s["w"] for s in sub) for c in pool.C):
        B.append(pool.lls(sub))
B = np.array(B); six = [pool.C.index(c) for c in ("VEG", "WATER", "ASPECT", "ROAD", "ELEV", "SLOPE")]
Bs = B[:, six] / B[:, six].sum(1, keepdims=True)
pick = np.random.default_rng(2).choice(len(Bs), 1000, replace=False)
same = np.zeros(n, "int32"); hv, rho, agr = [], [], []
for i in pick:
    S = Xm @ Bs[i].astype("float32"); C = classify(S)
    same += (C == C0); hv.append(100 * float((C >= 3).mean())); agr.append(100 * float((C == C0).mean()))
    rho.append(float(spearmanr(S0[smp], S[smp])[0]))
stab = 100.0 * same / len(pick)
R = json.load(open(os.path.join(OUT, "review_tests.json")))
R["joint_bootstrap"] = dict(bootstrap_draws=int(len(Bs)), draws=len(pick), hvh_pct_p5=round(float(np.percentile(hv, 5)), 2),
    hvh_pct_median=round(float(np.median(hv)), 2), hvh_pct_p95=round(float(np.percentile(hv, 95)), 2),
    agreement_pct_median=round(float(np.median(agr)), 2), agreement_pct_p5=round(float(np.percentile(agr, 5)), 2),
    rho_min=round(min(rho), 4), rho_p5=round(float(np.percentile(rho, 5)), 4), rho_median=round(float(np.median(rho)), 4),
    cells_same_class_ge90pct=round(100 * float((stab >= 90).mean()), 2), mean_cell_stability_pct=round(float(stab.mean()), 2))
json.dump(R, open(os.path.join(OUT, "review_tests.json"), "w"), indent=1)
P = prof.copy(); P.update(count=1, dtype="float32", nodata=-1, compress="deflate")
o = np.full(mask.shape, -1, "float32"); o[mask] = stab
with rasterio.open(os.path.join(OUT, "stability_joint_bootstrap_pct.tif"), "w", **P) as d:
    d.write(o, 1)
print(R["joint_bootstrap"])

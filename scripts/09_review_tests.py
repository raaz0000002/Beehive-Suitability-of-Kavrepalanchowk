#!/usr/bin/env python3
"""Additional robustness tests requested in peer review (revision 1). Not part of the 66-scenario ensemble.

Writes results/review/review_tests.json and results/review/*.csv / *.tif:
  T1  aspect rescaled from 4-9 to 1-9 (linear: 4->1, 9->9)
  T2  precipitation scored inverse (10 - s) and peaked (9 at mid-range) in the 1991-2020 climate-inclusive scenario
  T3  neighbourhood land cover: 2 km uniform circle; 1 km linearly distance-weighted (weight 1 at centre, 0 at 1 km)
  T4  joint weight uncertainty: 1,000 six-criterion weight sets drawn from the study-level bootstrap
  T5  pooling without author-judgment weight sets; without the Turkiye studies
  T6  analysis grid of 30 m and 90 m (land cover: block majority; other criteria: block-centre cell)
  T7  stability by scenario group; magnitude and direction of class changes for every ensemble scenario
  T8  climate scenarios compared with each other
  T9  positional sensitivity of the documented locations (all cells within 50, 100, 250 m)
  T10 Monte Carlo error of the bootstrap interval bounds (20 bootstrap repetitions with different seeds)
  T11 analysed-area accounting (polygon -> cells with centre inside -> common mask)
Usage: python scripts/09_review_tests.py
"""
import csv, importlib.util, json, os, sys
import numpy as np, rasterio
from scipy.stats import spearmanr
from scipy.signal import oaconvolve

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from apiary_mcda import CLASSES, BREAKS, classify, weighted_kappa, load_stack


def mod(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


run = mod("run", "03_run_main.py"); pool = mod("pool", "01_pool_weights.py")
OUT = os.path.join(ROOT, "results/review"); os.makedirs(OUT, exist_ok=True)
CFG = os.path.join(ROOT, "config/weights_main.json"); cfg = json.load(open(CFG))
X, base, mask, prof, files = load_stack(CFG, include_scenario_layers=True)
n = int(mask.sum()); shape = mask.shape; tr = prof["transform"]; cell_km2 = 1e-4
rng = np.random.default_rng(42); smp = rng.choice(n, 200000, replace=False)   # same sample as 03_run_main.py
R = {}


def score(w, layers=None):
    L = X if layers is None else {**X, **layers}
    s = np.zeros(n, "float64")
    for k, v in w.items():
        s += float(v) * L[k].astype("float64")
    return s


S0 = score(base); C0 = classify(S0)


def compare(S, name, C=None):
    C = classify(S) if C is None else C
    d = C.astype(np.int16) - C0
    cnt = np.bincount(C, minlength=5)
    return dict(test=name, spearman_r=round(float(spearmanr(S0[smp], S[smp])[0]), 4),
                changed_pct=round(100 * float((d != 0).mean()), 2), changed_1_pct=round(100 * float((np.abs(d) == 1).mean()), 2),
                changed_2plus_pct=round(100 * float((np.abs(d) >= 2).mean()), 2), up_pct=round(100 * float((d > 0).mean()), 2),
                down_pct=round(100 * float((d < 0).mean()), 2), weighted_kappa=round(float(weighted_kappa(C0, C)), 3),
                high_plus_very_high_pct=round(100 * float(cnt[3] + cnt[4]) / n, 2),
                **{f"{CLASSES[i]}_pct": round(100 * cnt[i] / n, 2) for i in range(5)})


rows = []
# ---------------- T1 aspect 1-9 ----------------
asp = X["ASPECT"].astype("float64"); a19 = 1 + (asp - 4) * 8 / 5
rows.append(compare(score(base, {"ASPECT": a19}), "T1 Aspect rescaled to 1-9"))
R["aspect_values"] = {str(v): round(100 * float((asp == v).mean()), 3) for v in np.unique(asp)}

# ---------------- T2 precipitation direction (climate-inclusive, 1991-2020) ----------------
wc = {k: cfg["climate_weights"][k] for k in base}; wc["AIRT"] = cfg["climate_weights"]["AIRT"]; wc["PREC"] = cfg["climate_weights"]["PREC"]
wc = run.norm(wc)
Sc = score(wc); Cc = classify(Sc)
p = X["PREC"].astype("float64")
for lab, pv in (("inverse", 10 - p), ("peaked", 9 - 2 * np.abs(p - 5))):
    S = score(wc, {"PREC": pv}); r = compare(S, f"T2 Climate-inclusive, precipitation {lab}")
    r["changed_vs_climate_increasing_pct"] = round(100 * float((classify(S) != Cc).mean()), 2)
    r["spearman_vs_climate_increasing"] = round(float(spearmanr(Sc[smp], S[smp])[0]), 4)
    rows.append(r)

# ---------------- T3 neighbourhoods ----------------
with rasterio.open(os.path.join(ROOT, "raw/LULC_score_buffer5km.tif")) as s:
    z = s.read(1); st = s.transform; res = s.res[0]
r0, c0 = int(round((st.f - tr.f) / res)), int(round((tr.c - st.c) / res))
valid = z > 0; zf = np.where(valid, z, 0).astype("float64"); vf = valid.astype("float64")


def nb(kernel):
    num = oaconvolve(zf, kernel, mode="same"); den = oaconvolve(vf, kernel, mode="same")
    with np.errstate(invalid="ignore", divide="ignore"):
        m = (num / den)[r0:r0 + shape[0], c0:c0 + shape[1]]
    return np.clip(m[mask], 1, 9)


def disk(radius, linear=False):
    k = int(radius // res); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; d = np.hypot(xx, yy) * res
    return np.where(d <= radius, (1 - d / radius) if linear else 1.0, 0.0)


N = {"2 km uniform": nb(disk(2000)), "1 km distance-weighted": nb(disk(1000, True)),
     "1 km uniform (check)": nb(disk(1000))}
R["n1km_check_max_abs_diff_vs_LULC_N1KM"] = float(np.abs(N["1 km uniform (check)"] - X["LULC_N1KM"]).max())
for lab in ("2 km uniform", "1 km distance-weighted"):
    rows.append(compare(score(base, {"LULC": N[lab]}), f"T3 Neighborhood land cover, {lab}"))
Snb = {lab: score(base, {"LULC": N[lab]}) for lab in N}
Snb["1 km uniform (ensemble)"] = score(base, {"LULC": X["LULC_N1KM"]}); Snb["3 km uniform (ensemble)"] = score(base, {"LULC": X["LULC_N3KM"]})
R["neighbourhood_rho_between"] = {
    "1km_vs_2km": round(float(spearmanr(Snb["1 km uniform (ensemble)"][smp], Snb["2 km uniform"][smp])[0]), 4),
    "2km_vs_3km": round(float(spearmanr(Snb["2 km uniform"][smp], Snb["3 km uniform (ensemble)"][smp])[0]), 4),
    "1km_weighted_vs_1km_uniform": round(float(spearmanr(Snb["1 km distance-weighted"][smp], Snb["1 km uniform (ensemble)"][smp])[0]), 4)}
del Snb, N

# ---------------- T4 joint bootstrap weights ----------------
studies = pool.load(os.path.join(ROOT, "data/literature/evidence_weights.csv"))
rb = np.random.default_rng(1); B = []
for _ in range(5000):
    sub = [studies[i] for i in rb.integers(0, len(studies), len(studies))]
    if all(any(c in s["w"] for s in sub) for c in pool.C):
        B.append(pool.lls(sub))
B = np.array(B); six = [pool.C.index(c) for c in ("VEG", "WATER", "ASPECT", "ROAD", "ELEV", "SLOPE")]
Bs = B[:, six] / B[:, six].sum(1, keepdims=True); keys = ["LULC", "WATER", "ASPECT", "ROAD", "ELEV", "SLOPE"]
pick = np.random.default_rng(2).choice(len(Bs), 1000, replace=False)
same = np.zeros(n, "int16"); hv, rho, agr = [], [], []
for i in pick:
    w = dict(zip(keys, Bs[i])); S = score(w); C = classify(S)
    same += (C == C0); hv.append(100 * float((C >= 3).mean())); agr.append(100 * float((C == C0).mean()))
    rho.append(float(spearmanr(S0[smp], S[smp])[0]))
stab = 100 * same.astype("float64") / len(pick)
R["joint_bootstrap"] = dict(draws=len(pick), hvh_pct_p5=round(np.percentile(hv, 5), 2), hvh_pct_median=round(np.median(hv), 2),
                            hvh_pct_p95=round(np.percentile(hv, 95), 2), agreement_pct_median=round(np.median(agr), 2),
                            agreement_pct_p5=round(np.percentile(agr, 5), 2), rho_min=round(min(rho), 4),
                            rho_p5=round(np.percentile(rho, 5), 4), rho_median=round(np.median(rho), 4),
                            cells_same_class_ge90pct=round(100 * float((stab >= 90).mean()), 2),
                            mean_cell_stability_pct=round(float(stab.mean()), 2))
P = prof.copy(); P.update(count=1, dtype="float32", nodata=-1, compress="deflate")
o = np.full(shape, -1, "float32"); o[mask] = stab
with rasterio.open(os.path.join(OUT, "stability_joint_bootstrap_pct.tif"), "w", **P) as d:
    d.write(o, 1)

# ---------------- T5 pooling subsets ----------------
meta = {}
for r in csv.DictReader(open(os.path.join(ROOT, "data/literature/evidence_weights.csv"), encoding="utf-8")):
    meta[r["study_id"]] = (r["country"], r["method"])
subsets = {"without author-judgment weight sets (Abou-Shaara, Elmastas, Mengistu)":
           [s for s in studies if s["id"] not in ("AbouShaara2013", "Elmastas2022", "Mengistu2025")],
           "without the five Turkiye studies": [s for s in studies if "rkiye" not in meta[s["id"]][0]]}
R["pooling_subsets"] = {}
for lab, sub in subsets.items():
    W = pool.lls(sub); Ws = W[six] / W[six].sum(); w = dict(zip(keys, Ws))
    r = compare(score(w), f"T5 Pooled weights {lab}"); rows.append(r)
    R["pooling_subsets"][lab] = dict(n_studies=len(sub), weights={k: round(float(v), 4) for k, v in w.items()},
                                     eight={pool.MODEL_NAME[c]: round(float(W[i]), 4) for i, c in enumerate(pool.C)})

# ---------------- T7 stability by group, magnitude of every ensemble scenario ----------------
groups = {}; mag = []
for grp, name, w in run.scenarios(cfg, base):
    if grp == "Reference":
        continue
    S = score(w); C = classify(S); d = C.astype(np.int16) - C0
    g = groups.setdefault(grp, dict(n=0, same=np.zeros(n, "int16")))
    g["n"] += 1; g["same"] += (C == C0)
    mag.append(dict(group=grp, scenario=name, changed_pct=round(100 * float((d != 0).mean()), 2),
                    changed_1_pct=round(100 * float((np.abs(d) == 1).mean()), 2),
                    changed_2plus_pct=round(100 * float((np.abs(d) >= 2).mean()), 2),
                    up_pct=round(100 * float((d > 0).mean()), 2), down_pct=round(100 * float((d < 0).mean()), 2)))
    if grp == "Climate-inclusive":
        groups.setdefault("_clim", {})[name] = S
clim = groups.pop("_clim")
R["stability_by_group"] = {g: dict(n=v["n"], mean_same_class_pct=round(float(100 * (v["same"] / v["n"]).mean()), 2),
                                   cells_same_in_all_pct=round(100 * float((v["same"] == v["n"]).mean()), 2))
                           for g, v in groups.items()}
with open(os.path.join(OUT, "scenario_change_magnitude.csv"), "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, mag[0].keys()); wr.writeheader(); wr.writerows(mag)

# ---------------- T8 climate scenarios against each other ----------------
names = list(clim); R["climate_pairwise"] = []
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = clim[names[i]], clim[names[j]]
        R["climate_pairwise"].append(dict(a=names[i], b=names[j], rho=round(float(spearmanr(a[smp], b[smp])[0]), 4),
                                          same_class_pct=round(100 * float((classify(a) == classify(b)).mean()), 2)))
del clim

# ---------------- T6 30 m and 90 m grids ----------------
full = lambda v, fill=0: (lambda o: (o.__setitem__(mask, v), o)[1])(np.full(shape, fill, "float32"))
L = {k: full(X[k]) for k in base}; M = mask
R["resolution"] = {}
S10 = full(S0, np.nan)
for b in (3, 9):
    H, W = shape[0] // b, shape[1] // b; c = b // 2
    cen = lambda a: a[c:H * b:b, c:W * b:b]
    blk = lambda a: a[:H * b, :W * b].reshape(H, b, W, b).transpose(0, 2, 1, 3).reshape(H, W, b * b)
    lu = blk(L["LULC"]).astype(np.int16)
    counts = np.stack([(lu == v).sum(-1) for v in (1, 2, 5, 7, 9)], -1)
    maj = np.array([1, 2, 5, 7, 9])[counts.argmax(-1)]; maj = np.where(counts.sum(-1) == 0, 0, maj)
    v = cen(M) & (maj > 0)
    Sb = sum(base[k] * (maj if k == "LULC" else cen(L[k])).astype("float64") for k in base)[v]
    Sr = cen(S10)[v]; Cb, Cr = classify(Sb), classify(Sr)
    q = np.random.default_rng(3).choice(Sb.size, min(200000, Sb.size), replace=False)
    R["resolution"][f"{10 * b} m"] = dict(cells=int(v.sum()), spearman_vs_10m=round(float(spearmanr(Sb[q], Sr[q])[0]), 4),
                                         same_class_pct=round(100 * float((Cb == Cr).mean()), 2),
                                         weighted_kappa=round(float(weighted_kappa(Cr, Cb)), 3),
                                         hvh_pct=round(100 * float((Cb >= 3).mean()), 2),
                                         hvh_pct_10m_same_cells=round(100 * float((Cr >= 3).mean()), 2))
del L

# ---------------- T9 positional sensitivity ----------------
idx = np.full(shape, -1, np.int64); idx[mask] = np.arange(n)
order = np.sort(S0); pct = lambda s: 100 * np.searchsorted(order, s, side="left") / n
R["positional"] = []
for pnt in csv.DictReader(open(os.path.join(ROOT, "data/points/apiaries_utm45n.csv"))):
    rr, cc = rasterio.transform.rowcol(tr, float(pnt["x"]), float(pnt["y"]))
    row = dict(id=pnt["id"], cell_percentile=round(float(pct(S0[idx[rr, cc]])), 1), cell_class=CLASSES[int(C0[idx[rr, cc]])])
    for rad in (50, 100, 250):
        k = int(rad // 10); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; inside = np.hypot(xx, yy) * 10 <= rad
        ii = idx[rr - k:rr + k + 1, cc - k:cc + k + 1][inside]; ii = ii[ii >= 0]
        s = S0[ii]; pc = pct(s)
        row.update({f"r{rad}_cells": int(ii.size), f"r{rad}_pct_min": round(float(pc.min()), 1),
                    f"r{rad}_pct_median": round(float(np.median(pc)), 1), f"r{rad}_pct_max": round(float(pc.max()), 1),
                    f"r{rad}_hvh_share": round(100 * float((C0[ii] >= 3).mean()), 1),
                    f"r{rad}_vh_share": round(100 * float((C0[ii] == 4).mean()), 1)})
    R["positional"].append(row)
with open(os.path.join(OUT, "positional_sensitivity.csv"), "w", newline="") as f:
    wr = csv.DictWriter(f, R["positional"][0].keys()); wr.writeheader(); wr.writerows(R["positional"])

# ---------------- T10 Monte Carlo error of bootstrap bounds ----------------
lohi = []
for seed in range(1, 21):
    rb = np.random.default_rng(seed); Bk = []
    for _ in range(5000):
        sub = [studies[i] for i in rb.integers(0, len(studies), len(studies))]
        if all(any(c in s["w"] for s in sub) for c in pool.C):
            Bk.append(pool.lls(sub))
    Bk = np.array(Bk); Bks = Bk[:, six] / Bk[:, six].sum(1, keepdims=True)
    lohi.append(np.concatenate([np.percentile(Bk, 5, 0), np.percentile(Bk, 95, 0),
                                np.percentile(Bks, 5, 0), np.percentile(Bks, 95, 0)]))
lohi = np.array(lohi); K = len(pool.C)
R["bootstrap_mc_error"] = {
    "eight": {pool.MODEL_NAME[c]: dict(lo_mean=round(float(lohi[:, i].mean()), 4), lo_sd=round(float(lohi[:, i].std(ddof=1)), 4),
                                         hi_mean=round(float(lohi[:, K + i].mean()), 4), hi_sd=round(float(lohi[:, K + i].std(ddof=1)), 4))
              for i, c in enumerate(pool.C)},
    "six": {k: dict(lo_mean=round(float(lohi[:, 2 * K + j].mean()), 4), lo_sd=round(float(lohi[:, 2 * K + j].std(ddof=1)), 4),
                    hi_mean=round(float(lohi[:, 2 * K + 6 + j].mean()), 4), hi_sd=round(float(lohi[:, 2 * K + 6 + j].std(ddof=1)), 4))
            for j, k in enumerate(keys)}}

# ---------------- T11 area accounting ----------------
import geopandas as gpd
from rasterio.features import rasterize
bd = os.path.join(ROOT, "data/boundaries/kavre/Kavrepalanchowk.shp")
if os.path.exists(bd):
    g = gpd.read_file(bd).to_crs(prof["crs"])
    inside = rasterize([(geom, 1) for geom in g.geometry], out_shape=shape, transform=tr, fill=0, dtype="uint8").astype(bool)
    reasons = {}
    for k, f in files.items():
        with rasterio.open(f) as r:
            reasons[k] = int((inside & ~(r.read(1) > 0)).sum())
    R["area"] = dict(polygon_km2=round(float(g.to_crs(prof["crs"]).area.sum() / 1e6), 2),
                     cells_centre_inside=int(inside.sum()), cells_centre_inside_km2=round(inside.sum() * cell_km2, 2),
                     mask_cells=n, mask_km2=round(n * cell_km2, 2),
                     inside_not_in_mask_cells=int((inside & ~mask).sum()), mask_outside_polygon_cells=int((mask & ~inside).sum()),
                     nodata_cells_by_layer_inside=reasons)

with open(os.path.join(OUT, "robustness_tests.csv"), "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, rows[0].keys(), extrasaction="ignore"); wr.writeheader(); wr.writerows(rows)
R["tests"] = rows
json.dump(R, open(os.path.join(OUT, "review_tests.json"), "w"), indent=1, default=float)
print(json.dumps({k: v for k, v in R.items() if k != "positional"}, indent=1, default=float)[:6000])

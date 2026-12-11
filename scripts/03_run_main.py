#!/usr/bin/env python3
"""Primary run of the six-criterion landscape index and its 66-scenario sensitivity ensemble (Sections 2.6-2.8).

Scenario groups (66 including the primary index as the reference; the count is generated from the configuration):
  Reference                 primary index
  Criterion weights (56)    each weight -30/-20/-10/+10/+20/+30 % with the others rescaled; each criterion removed;
                            each weight at the lower/upper bound of its 90 % bootstrap interval; equal; rank-order centroid
  Vegetation index (1)      land-cover weight split 50:50 with NDVI
  Climate-inclusive (4)     air temperature and precipitation added with the eight pooled weights (four climate inputs)
  Land-cover class scores (2)  recodings L1 and L2 in place of the land-cover layer
  Neighborhood land cover (2)  1 km and 3 km circular means of the land-cover score in place of the cell score
Outputs in --out: score.tif (float64), class.tif, stability_pct.tif (all scenarios), stability_weights_pct.tif (the 57
weight scenarios incl. the reference), score_sd.tif, class_<layer>.tif for the scenarios in save_class_rasters,
scenarios.csv, class_areas.csv, classification_methods.csv, points.csv, points_scenarios.csv, manifest.json.
Usage: python scripts/03_run_main.py --config config/weights_main.json --points data/points/apiaries_utm45n.csv --out results/main
"""
import argparse, csv, datetime, hashlib, json, os, sys
import numpy as np, rasterio
from scipy.stats import spearmanr

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from apiary_mcda import CLASSES, BREAKS, classify, weighted_kappa, load_stack

LABEL = {"LULC": "Land use/land cover", "WATER": "Distance to stream", "ELEV": "Elevation", "ROAD": "Distance to road",
         "ASPECT": "Aspect", "SLOPE": "Slope"}
OAT = [-0.30, -0.20, -0.10, 0.10, 0.20, 0.30]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norm(w):
    s = sum(w.values()); return {k: v / s for k, v in w.items()}


def scenarios(cfg, base):
    crit = cfg["criteria"]; sc = [("Reference", "Primary index (reference): six criteria, renormalized pooled weights", dict(base))]
    for k in base:
        for d in OAT:
            nk = base[k] * (1 + d)
            sc.append(("Criterion weights", f"{LABEL[k]} {'+' if d > 0 else '−'}{abs(d):.0%}",
                       {j: (nk if j == k else base[j] * (1 - nk) / (1 - base[k])) for j in base}))
    for k in base:
        sc.append(("Criterion weights", f"Remove {LABEL[k][0].lower() + LABEL[k][1:]}", norm({j: base[j] for j in base if j != k})))
    for k in base:
        for b, word in (("lo", "lower"), ("hi", "upper")):
            t = crit[k][b]
            sc.append(("Criterion weights", f"{LABEL[k]} at 90% {word} bound ({t:.3f})",
                       {j: (t if j == k else base[j] * (1 - t) / (1 - base[k])) for j in base}))
    sc.append(("Criterion weights", "Equal weights", {k: 1 / len(base) for k in base}))
    order = list(base); n = len(order)
    sc.append(("Criterion weights", "Rank-order centroid (ROC)", {k: sum(1 / j for j in range(i, n + 1)) / n for i, k in enumerate(order, 1)}))
    ns = cfg["ndvi_split"]; w = dict(base); half = w[ns["split"]] / 2; w[ns["split"]] = half; w[ns["with"]] = half
    sc.append(("Vegetation index", ns["name"], w))
    for name, use in cfg["climate_scenarios"].items():
        w = {k: cfg["climate_weights"][k] for k in base}
        for ck, layer in use.items():
            w[layer] = cfg["climate_weights"][ck]
        sc.append(("Climate-inclusive", name, norm(w)))
    for group, key in (("Land-cover class scores", "landcover_scenarios"), ("Neighborhood land cover", "neighbourhood_scenarios")):
        for name, layer in cfg[key].items():
            w = {k: v for k, v in base.items() if k != "LULC"}; w[layer] = base["LULC"]
            sc.append((group, name, w))
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True); ap.add_argument("--points"); ap.add_argument("--out", required=True)
    ap.add_argument("--no-scenarios", action="store_true", help="primary index only (robustness runs)")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    cfg = json.load(open(a.config))
    X, base, mask, prof, files = load_stack(a.config, include_scenario_layers=True)
    n = int(mask.sum()); tr = prof["transform"]; shape = mask.shape
    cell_km2 = abs(tr.a * tr.e) / 1e6; area = n * cell_km2

    def score(w):
        s = np.zeros(n, "float64")
        for k, v in w.items():
            s += float(v) * X[k].astype("float64")
        return s

    sc = [("Reference", "Primary index (reference): six criteria, renormalized pooled weights", dict(base))] if a.no_scenarios \
        else scenarios(cfg, base)
    S0 = score(base); C0 = classify(S0)
    rng = np.random.default_rng(42); smp = rng.choice(n, min(200000, n), replace=False)
    idx = np.full(shape, -1, np.int64); idx[mask] = np.arange(n)
    pts = []
    if a.points:
        for p in csv.DictReader(open(a.points)):
            rr, cc = rasterio.transform.rowcol(tr, float(p["x"]), float(p["y"]))
            pts.append((p["id"], float(p["x"]), float(p["y"]), int(idx[rr, cc])))
    P = prof.copy(); P.update(count=1, compress="deflate")

    def put(vec, fill, dtype):
        o = np.full(shape, fill, dtype); o[mask] = vec; return o

    rows, prow = [], []
    s1 = np.zeros(n); s2 = np.zeros(n); same_all = np.zeros(n, "int16"); same_w = np.zeros(n, "int16"); n_all = n_w = 0
    save = set(cfg.get("save_class_rasters", []))
    for grp, name, w in sc:
        S = S0 if grp == "Reference" else score(w); C = classify(S)
        s1 += S; s2 += S * S; same_all += (C == C0); n_all += 1                  # all scenarios incl. the reference
        if grp in ("Reference", "Criterion weights"):
            same_w += (C == C0); n_w += 1
        cnt = np.bincount(C, minlength=5); ch = float((C != C0).mean())
        rows.append(dict(group=grp, scenario=name, weights=json.dumps({k: round(v, 4) for k, v in w.items()}),
                         spearman_r=round(float(spearmanr(S0[smp], S[smp])[0]), 4), agreement_pct=round(100 * (1 - ch), 2),
                         weighted_kappa=round(float(weighted_kappa(C0, C)), 3), changed_km2=round(ch * area, 2),
                         changed_pct=round(100 * ch, 2), **{f"{CLASSES[i]}_pct": round(100 * cnt[i] / n, 3) for i in range(5)},
                         high_plus_very_high_pct=round(100 * (cnt[3] + cnt[4]) / n, 2)))
        for pid, x, y, i in pts:
            prow.append(dict(group=grp, scenario=name, id=pid, score=round(float(S[i]), 4), cls=CLASSES[int(C[i])],
                             landscape_percentile=round(100 * float(np.count_nonzero(S < S[i])) / n, 1)))
        lay = [k for k in w if k not in base]
        if grp in ("Land-cover class scores", "Neighborhood land cover", "Climate-inclusive") and lay and lay[0] in save and lay[0] != "AIRT" or \
                (grp == "Climate-inclusive" and "AIRT" in w and "AIRT" in save):
            tag = lay[0] if grp != "Climate-inclusive" else "CLIMATE_1991_2020"
            P.update(dtype="int8", nodata=0)
            with rasterio.open(os.path.join(a.out, f"class_{tag}.tif"), "w", **P) as o:
                o.write(put(C + 1, 0, "int8"), 1)
        print(f"{grp[:24]:24s} {name[:62]:62s} changed {rows[-1]['changed_pct']:6.2f}%  rho {rows[-1]['spearman_r']:.4f}  "
              f"H+VH {rows[-1]['high_plus_very_high_pct']:.2f}%", flush=True)
    with open(os.path.join(a.out, "scenarios.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, rows[0].keys()); wr.writeheader(); wr.writerows(rows)
    cnt = np.bincount(C0, minlength=5)
    with open(os.path.join(a.out, "class_areas.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["class", "score_range", "pixels", "area_km2", "area_pct"])
        for i in range(5):
            wr.writerow([CLASSES[i], f"{BREAKS[i]}-{BREAKS[i + 1]}", int(cnt[i]), round(cnt[i] * cell_km2, 3), round(100 * cnt[i] / n, 3)])
    lo_, hi_ = float(S0.min()), float(S0.max()); alt_rows = []
    alt = {"Fixed 1-9 equal interval (primary)": BREAKS, "Observed-range equal interval": list(np.linspace(lo_, hi_, 6)),
           "Quantile (quintiles)": [lo_] + list(np.quantile(S0, [0.2, 0.4, 0.6, 0.8])) + [hi_]}
    with open(os.path.join(a.out, "classification_methods.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["method", "breaks", "high_plus_very_high_pct", "agreement_with_primary_pct", "weighted_kappa"])
        for m, b in alt.items():
            C = classify(S0, b)
            r_ = [m, " / ".join(f"{x:.4f}" for x in b), round(100 * float(np.isin(C, [3, 4]).mean()), 2),
                  round(100 * float((C == C0).mean()), 2), round(float(weighted_kappa(C0, C)), 3)]
            wr.writerow(r_); alt_rows.append(r_)
    sd = np.sqrt(np.maximum(s2 / n_all - (s1 / n_all) ** 2, 0)).astype("float32")
    st_all = (100 * same_all / n_all).astype("float32"); st_w = (100 * same_w / n_w).astype("float32")
    for nm, vec, dt, nd in [("score.tif", S0, "float64", -9999), ("class.tif", C0 + 1, "int8", 0),
                            ("stability_pct.tif", st_all, "float32", -9999), ("stability_weights_pct.tif", st_w, "float32", -9999),
                            ("score_sd.tif", sd, "float32", -9999)]:
        if a.no_scenarios and nm not in ("score.tif", "class.tif"):
            continue
        P.update(dtype=dt, nodata=nd)
        with rasterio.open(os.path.join(a.out, nm), "w", **P) as o:
            o.write(put(vec, nd, dt), 1)
    psum = None
    if pts:
        prim = [dict(id=r["id"], x=x, y=y, score=r["score"], cls=r["cls"], landscape_percentile=r["landscape_percentile"])
                for r, (_, x, y, _) in zip([r for r in prow if r["group"] == "Reference"], pts)]
        with open(os.path.join(a.out, "points.csv"), "w", newline="") as f:
            wr = csv.DictWriter(f, prim[0].keys()); wr.writeheader(); wr.writerows(prim)
        with open(os.path.join(a.out, "points_scenarios.csv"), "w", newline="", encoding="utf-8") as f:
            wr = csv.DictWriter(f, prow[0].keys()); wr.writeheader(); wr.writerows(prow)
        psum = dict(n=len(prim), in_high_or_very_high=sum(r["cls"] in ("High", "Very High") for r in prim),
                    median_percentile=float(np.median([r["landscape_percentile"] for r in prim])))
    man = dict(run_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), python=sys.version.split()[0],
               numpy=np.__version__, rasterio=rasterio.__version__,
               inputs={k: dict(file=os.path.relpath(f, os.path.dirname(os.path.abspath(a.config))), sha256=sha256(f)) for k, f in files.items()},
               weights=base, breaks=BREAKS, cells=n, cell_km2=cell_km2, area_km2=area,
               score=dict(min=lo_, max=hi_, mean=float(S0.mean()), sd=float(S0.std()), median=float(np.median(S0))),
               class_pixels={CLASSES[i]: int(cnt[i]) for i in range(5)}, class_pct={CLASSES[i]: 100 * cnt[i] / n for i in range(5)},
               high_plus_very_high_pct=100 * float((cnt[3] + cnt[4]) / n), classification_methods=alt_rows,
               scenario_count=len(sc), scenario_count_note="includes the primary index as the reference",
               scenario_groups={g: sum(1 for s in sc if s[0] == g) for g in dict.fromkeys(s[0] for s in sc)}, points=psum)
    if not a.no_scenarios:
        man.update(stability=dict(all_mean_pct=float(st_all.mean()), all_ge90_pct=100 * float((st_all >= 90).mean()),
                                  weights_mean_pct=float(st_w.mean()), weights_ge90_pct=100 * float((st_w >= 90).mean()),
                                  n_all=n_all, n_weights=n_w),
                   score_sd=dict(mean=float(sd.mean()), max=float(sd.max()), p99=float(np.percentile(sd, 99))),
                   hvh_range_pct=[min(r["high_plus_very_high_pct"] for r in rows), max(r["high_plus_very_high_pct"] for r in rows)])
    json.dump(man, open(os.path.join(a.out, "manifest.json"), "w"), indent=1, ensure_ascii=False)
    print(f"cells {n} area {area:.2f} km2  H+VH {man['high_plus_very_high_pct']:.2f}%  scenarios {len(sc)} {man['scenario_groups']}")
    print("stability", man.get("stability"), "sd", man.get("score_sd"), "points", psum)


if __name__ == "__main__":
    main()

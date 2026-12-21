#!/usr/bin/env python3
"""Check a fresh run against the numbers reported in the revised manuscript (results/expected_results.json).
Prints PASS/FAIL per check, writes results/verification_report.txt and exits 1 on any failure.
Usage: python scripts/06_verify.py"""
import csv, json, os, sys
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
J = lambda p: json.load(open(os.path.join(R, p)))
E = J("expected_results.json"); lines = []; fails = 0


def check(name, got, want, tol=0.0):
    global fails
    ok = (got == want) if (tol == 0 or not isinstance(want, (int, float))) else abs(float(got) - float(want)) <= tol
    fails += not ok
    lines.append(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, expected {want}")


pw = J("pooled_weights.json"); e = E["weights"]
for k in ("n_studies", "n_pairs", "n_boot", "lulc_top_in"):
    check(f"weights {k}", pw[k], e[k])
check("weights median-share rho", pw["median_share_spearman"], e["median_share_spearman"], 1e-9)
check("weights sum of six", pw["sum_six"], e["sum_six"], 1e-12)
for grp in ("pooled", "landscape"):
    for k, v in e[grp].items():
        check(f"weight {grp} {k}", pw[grp][k], v, 1e-12)
m = J("main/manifest.json"); e = E["main"]
check("cells", m["cells"], e["cells"]); check("area km2", m["area_km2"], e["area_km2"], 1e-9)
for k, v in e["score"].items():
    check(f"score {k}", m["score"][k], v, 1e-9)
for k, v in e["class_pixels"].items():
    check(f"class pixels {k}", m["class_pixels"][k], v)
check("High + Very High %", m["high_plus_very_high_pct"], e["high_plus_very_high_pct"], 1e-9)
check("scenario count (incl. reference)", m["scenario_count"], e["scenario_count"])
check("scenario groups", m["scenario_groups"], e["scenario_groups"])
for k in ("all_mean_pct", "all_ge90_pct", "weights_mean_pct", "weights_ge90_pct"):
    check(f"stability {k}", m["stability"][k], e["stability"][k], 1e-4)
for k in ("mean", "max"):
    check(f"score SD {k}", m["score_sd"][k], e["score_sd"][k], 1e-6)
check("High + Very High range across scenarios", m["hvh_range_pct"], e["hvh_range_pct"])
sc = {r["scenario"]: r for r in csv.DictReader(open(os.path.join(R, "main/scenarios.csv"), encoding="utf-8"))}
check("scenarios listed", sorted(sc), sorted(E["scenarios"]))
for name, v in E["scenarios"].items():
    for k, x in v.items():
        check(f"[{name}] {k}", float(sc[name][k]), x, 1e-9)
cm = {r["method"]: r for r in csv.DictReader(open(os.path.join(R, "main/classification_methods.csv")))}
for k, v in E["classification"].items():
    check(f"classification [{k}] High + Very High", float(cm[k]["high_plus_very_high_pct"]), v["hvh"], 1e-9)
    check(f"classification [{k}] agreement", float(cm[k]["agreement_with_primary_pct"]), v["agreement"], 1e-9)
mc = {r["model"].split()[0]: r for r in csv.DictReader(open(os.path.join(R, "model_comparison/model_comparison.csv")))}
for k, v in E["models"].items():
    for f, col in (("hvh", "high_plus_very_high_pct"), ("agreement", "agreement_vs_WLC_pct"), ("kappa", "weighted_kappa_vs_WLC"), ("rho", "spearman_vs_WLC")):
        check(f"model {k} {f}", float(mc[k][col]), v[f], 1e-9)
mv = J("model_comparison/model_comparison_verification.json")
check("independent recomputation: max |difference|", mv["max_abs_difference"], E["verification"]["max_abs_difference"])
check("independent recomputation: class changes", mv["cells_with_class_change"], 0)
check("all three models same class %", mv["all_three_models_same_class_pct"], E["verification"]["all_three_same_class_pct"], 1e-9)
ps = {f"{r['scenario']} | {r['id']}": r for r in csv.DictReader(open(os.path.join(R, "main/points_scenarios.csv"), encoding="utf-8"))}
for k, v in E["points"].items():
    check(f"location [{k}] class", ps[k]["cls"], v["cls"]); check(f"location [{k}] percentile", float(ps[k]["landscape_percentile"]), v["percentile"], 1e-9)
pc = {r["id"]: r for r in csv.DictReader(open(os.path.join(R, "main/points_context.csv")))}
for pid, v in E["point_context"].items():
    for k, x in v.items():
        check(f"location context [{pid}] {k}", pc[pid][k] if isinstance(x, str) else float(pc[pid][k]), x, 1e-9)
osm = J("osm_water/comparison.json")
check("OSM waterways: High + Very High %", osm["hvh_other_pct"], E["osm_water"]["hvh"], 1e-9)
check("OSM waterways: same class %", osm["same_class_pct"], E["osm_water"]["same_class_pct"], 1e-9)
check("OSM waterways: locations that change class", osm["points_changed"], E["osm_water"]["points_changed"])
ls = J("main/layer_stats.json")
for k, v in E["correlations"].items():
    check(f"Spearman {k}", round(ls["spearman"][k], 3), v, 1e-9)
if "review" in E:
    RV, DT, PL = J("review/review_tests.json"), J("review/distance_tests.json"), J("planning/planning_summary.json")
    got = {t["test"]: t for t in RV["tests"] + DT["tests"]}
    for name, v in E["review"]["tests"].items():
        for k, x in v.items():
            check(f"review test [{name}] {k}", got[name][k], x, 1e-9)
    for k, x in E["review"]["joint_bootstrap"].items():
        check(f"joint bootstrap {k}", RV["joint_bootstrap"][k], x, 1e-9)
    for res, v in E["review"]["resolution"].items():
        for k, x in v.items():
            check(f"resolution {res} {k}", RV["resolution"][res][k], x, 1e-9)
    for g, v in E["review"]["stability_by_group"].items():
        for k, x in v.items():
            check(f"stability group [{g}] {k}", RV["stability_by_group"][g][k], x, 1e-9)
    for sname, v in E["review"]["planning"].items():
        for k, x in v.items():
            check(f"planning {sname} {k}", round(PL["sets"][sname][k], 3), x, 1e-9)
report = "\n".join(lines) + f"\n\n{len(lines) - fails} of {len(lines)} checks passed\n"
open(os.path.join(R, "verification_report.txt"), "w", encoding="utf-8").write(report)
print(report.splitlines()[-1]); sys.exit(1 if fails else 0)

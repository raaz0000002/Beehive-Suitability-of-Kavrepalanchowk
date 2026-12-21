#!/usr/bin/env python3
"""Freeze the numbers reported in the submitted manuscript (v3.1) and its Tables S1 and S3 from a finished run into
results/expected_results.json. Run once after a run that has been checked against the manuscript tables."""
import csv, json, os
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
J = lambda p: json.load(open(os.path.join(R, p)))
m, pw, mv, osm = J("main/manifest.json"), J("pooled_weights.json"), J("model_comparison/model_comparison_verification.json"), J("osm_water/comparison.json")
sc = list(csv.DictReader(open(os.path.join(R, "main/scenarios.csv"), encoding="utf-8")))
mc = {r["model"].split()[0]: r for r in csv.DictReader(open(os.path.join(R, "model_comparison/model_comparison.csv")))}
cm = {r["method"]: r for r in csv.DictReader(open(os.path.join(R, "main/classification_methods.csv")))}
ps = list(csv.DictReader(open(os.path.join(R, "main/points_scenarios.csv"), encoding="utf-8")))
pc = list(csv.DictReader(open(os.path.join(R, "main/points_context.csv"))))
ls = J("main/layer_stats.json")
RV, DT, PL = J("review/review_tests.json"), J("review/distance_tests.json"), J("planning/planning_summary.json")
E = {"_note": ("Numbers reported in the revised manuscript (revision 1, v3.2.0: six-criterion primary index, 15 pooled studies, "
               "66 scenarios including the reference, additional robustness tests, planning layer) and in Tables 11, 12, S1, S3. "
               "scripts/06_verify.py checks a fresh run against them."),
     "review": {"tests": {t["test"]: dict(spearman_r=t["spearman_r"], changed_pct=t["changed_pct"]) for t in RV["tests"] + DT["tests"]},
                "joint_bootstrap": RV["joint_bootstrap"], "resolution": RV["resolution"], "stability_by_group": RV["stability_by_group"],
                "planning": {k: dict(top10_km2=round(v["top10_km2"], 3), top20_km2=round(v["top20_km2"], 3)) for k, v in PL["sets"].items()}},
     "weights": dict(n_studies=pw["n_studies"], n_pairs=pw["n_pairs"], n_boot=pw["n_boot"], lulc_top_in=pw["lulc_top_in"],
                     median_share_spearman=pw["median_share_spearman"], sum_six=pw["sum_six"], pooled=pw["pooled"], landscape=pw["landscape"]),
     "main": dict(cells=m["cells"], area_km2=m["area_km2"], score=m["score"], class_pixels=m["class_pixels"],
                  high_plus_very_high_pct=m["high_plus_very_high_pct"], scenario_count=m["scenario_count"],
                  scenario_groups=m["scenario_groups"], stability=m["stability"], score_sd=m["score_sd"], hvh_range_pct=m["hvh_range_pct"]),
     "scenarios": {r["scenario"]: {k: float(r[k]) for k in ("spearman_r", "agreement_pct", "weighted_kappa", "changed_km2", "changed_pct",
                                                           "high_plus_very_high_pct")} for r in sc},
     "classification": {k: dict(hvh=float(v["high_plus_very_high_pct"]), agreement=float(v["agreement_with_primary_pct"]),
                                kappa=float(v["weighted_kappa"])) for k, v in cm.items()},
     "models": {k: dict(hvh=float(v["high_plus_very_high_pct"]), agreement=float(v["agreement_vs_WLC_pct"]),
                        kappa=float(v["weighted_kappa_vs_WLC"]), rho=float(v["spearman_vs_WLC"])) for k, v in mc.items()},
     "verification": dict(max_abs_difference=mv["max_abs_difference"], class_changes=mv["cells_with_class_change"],
                          all_three_same_class_pct=mv["all_three_models_same_class_pct"]),
     "points": {f"{r['scenario']} | {r['id']}": dict(score=float(r["score"]), cls=r["cls"], percentile=float(r["landscape_percentile"]))
                for r in ps if not r["scenario"].startswith(("Land use/land cover ", "Distance", "Elevation", "Aspect", "Slope", "Remove", "Equal", "Rank"))},
     "point_context": {r["id"]: {k: (v if k in ("id", "cell_land_cover") else float(v)) for k, v in r.items() if k != "id"} for r in pc},
     "osm_water": dict(hvh=osm["hvh_other_pct"], same_class_pct=osm["same_class_pct"], points_changed=osm["points_changed"]),
     "correlations": {k: round(v, 3) for k, v in ls["spearman"].items()}}
json.dump(E, open(os.path.join(R, "expected_results.json"), "w"), indent=1, ensure_ascii=False)
print("frozen", os.path.join(R, "expected_results.json"))

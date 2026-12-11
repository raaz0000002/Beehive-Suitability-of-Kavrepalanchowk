#!/usr/bin/env python3
"""Write the run configurations from the pooled weights (results/pooled_weights.json).

config/weights_main.json      primary six-criterion index (renormalized pooled weights; MERIT Hydro streams) and the
                              scenario layers and scenarios of the 66-scenario ensemble (Section 2.8 of the paper)
config/weights_osm_water.json the same index with OpenStreetMap waterways in place of MERIT Hydro streams (separate
                              robustness run, no scenarios)
Usage: python scripts/01b_make_config.py"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pw = json.load(open(os.path.join(ROOT, "results", "pooled_weights.json")))
S = "../data/standardised/"
PRIMARY = {"LULC": "LULC.tif", "WATER": "WATER_MERIT.tif", "ELEV": "ELEV.tif", "ROAD": "ROAD.tif",
           "ASPECT": "ASPECT.tif", "SLOPE": "SLOPE.tif"}
L, lo, hi = pw["landscape"], pw["landscape_lo"], pw["landscape_hi"]
order = sorted(L, key=lambda k: -L[k])
eight = {("AIRT" if k == "TEMP" else k): v for k, v in pw["pooled"].items()}


def criteria(water="WATER_MERIT.tif"):
    return {k: {"file": S + (water if k == "WATER" else PRIMARY[k]), "weight": L[k], "lo": lo[k], "hi": hi[k]} for k in order}


main = {
    "_note": ("Primary six-criterion landscape index. Weights: the six non-climate pooled weights (scripts/01_pool_weights.py; "
              "13 studies) renormalized to sum to 1 at full precision; lo/hi = 90% bootstrap interval of the renormalized "
              "weight. LULC = Esri 2024 land cover scored per 10 m cell (Trees 9, Rangeland 7, Crops 5, Water and Flooded "
              "Vegetation 2, Built Area, Bare Ground, Snow/Ice 1). Climate, NDVI, LST, recoded and neighbourhood land cover "
              "enter only the scenarios. Paths are relative to this file."),
    "criteria": criteria(),
    "scenario_layers": {k: {"file": S + f} for k, f in {
        "LULC_L1": "LULC_L1.tif", "LULC_L2": "LULC_L2.tif", "LULC_N1KM": "LULC_N1KM.tif", "LULC_N3KM": "LULC_N3KM.tif",
        "AIRT": "AIRT_1991_2020.tif", "PREC": "PREC_1991_2020.tif", "AIRT_WC": "AIRT_WC1960_1990.tif",
        "PREC_WC": "PREC_WC1960_1990.tif", "AIRT_TC": "AIRT_TC1991_2020.tif", "PREC_TC": "PREC_TC1991_2020.tif",
        "LST": "LST.tif", "NDVI": "NDVI.tif"}.items()},
    "ndvi_split": {"name": "Land use/land cover weight split 50:50 with NDVI", "split": "LULC", "with": "NDVI"},
    "climate_weights": eight,
    "climate_scenarios": {
        "Climate-inclusive: 1991–2020 normals (eight pooled weights)": {"AIRT": "AIRT", "PREC": "PREC"},
        "Climate-inclusive: WorldClim 1960–1990 normals": {"AIRT": "AIRT_WC", "PREC": "PREC_WC"},
        "Climate-inclusive: TerraClimate 1991–2020 (~4 km)": {"AIRT": "AIRT_TC", "PREC": "PREC_TC"},
        "Climate-inclusive: MODIS LST for temperature": {"AIRT": "LST", "PREC": "PREC"}},
    "landcover_scenarios": {
        "Land-cover scores L1: equal vegetation (Trees 7, Rangeland 7, Crops 7)": "LULC_L1",
        "Land-cover scores L2: reversed vegetation (Trees 5, Rangeland 7, Crops 9)": "LULC_L2"},
    "neighbourhood_scenarios": {
        "Neighborhood land cover: 1 km radius": "LULC_N1KM",
        "Neighborhood land cover: 3 km radius": "LULC_N3KM"},
    "save_class_rasters": ["LULC_L1", "LULC_L2", "LULC_N1KM", "LULC_N3KM", "AIRT"],
}
osm = {"_note": ("Robustness run: the primary index with OpenStreetMap waterways in place of MERIT Hydro streams (no scenarios). "
                 "The scenario layers are listed only so that the run uses the same common mask as the main run."),
       "criteria": criteria("WATER_OSM.tif"), "scenario_layers": main["scenario_layers"] | {"WATER_MERIT": {"file": S + "WATER_MERIT.tif"}}}
for name, cfg in (("weights_main.json", main), ("weights_osm_water.json", osm)):
    json.dump(cfg, open(os.path.join(ROOT, "config", name), "w"), indent=1, ensure_ascii=False)
    print("wrote config/" + name)
print({k: round(L[k], 4) for k in order}, "sum of six pooled weights", round(pw["sum_six"], 4))

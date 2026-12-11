# Landscape suitability for *Apis cerana* beekeeping in Kavrepalanchowk, Nepal

Code and data for the paper **"Mapping Relative Landscape Suitability for *Apis cerana* Beekeeping in Nepal's Mid-Hills:
Literature-Pooled Weights and Sensitivity Analysis"** (R. Acharya, U. Basnet, A. Akwemoh, I. Familusi, S. Adhikari and
B. Gyawali; submitted to *Agriculture*, MDPI; under review).

**Release v3.1.0** matches the submitted manuscript (version 3.1). The run outputs are archived on Zenodo at
https://doi.org/10.5281/zenodo.23492704 (v3); this release reproduces them exactly (`scripts/06_verify.py`, 690 checks).

A six-criterion GIS multi-criteria index (land use/land cover, distance to streams, elevation, distance to roads, aspect,
slope) on one 10 m grid (13,926,106 cells; 1,392.61 km²). Criterion weights are pooled from 13 published
apiary-suitability studies (log-linear model, 5,000 bootstrap draws, leave-one-out); the six non-climate weights are
renormalized for the primary index. Air temperature and precipitation (1991–2020 normals), NDVI and LST enter only the
sensitivity scenarios. The output is a relative landscape-suitability index for planning within the district, not a
prediction of apiary presence or productivity.

| Result (manuscript v3.1) | Value |
|---|---|
| Primary weights (LULC, stream, elevation, road, aspect, slope) | 0.491, 0.134, 0.103, 0.101, 0.096, 0.075 |
| High + Very High relative suitability (WLC, fixed 1–9 classes) | 91.10% |
| Sensitivity ensemble | 66 scenarios incl. the reference (56 weight, 2 land-cover scores, 2 neighbourhood, 4 climate, 1 NDVI) |
| ±30% weight changes | Spearman ρ ≥ 0.928 |
| Land-cover scores L1 / L2; 1 km / 3 km neighbourhood | 36.55% / 58.74%; 32.41% / 36.81% of cells change class |
| Climate added (1991–2020 normals) | 31.26% of cells change class; ρ 0.946 |
| Cells keeping their class in ≥ 90% of all / weight scenarios | 51.8% / 71.2% |
| WPM / TOPSIS: High + Very High; agreement with WLC | 74.26% / 89.63%; 63.93% / 81.27% |
| Documented locations (descriptive, no test): median landscape percentile | 6.2 (pixel), 12.5 (1 km), 39.5 (3 km) |

## Repository layout

```
apiary_mcda/              Python package
  models/wlc.py           weighted linear combination (primary model)
  models/wpm.py           weighted product model
  models/topsis.py        TOPSIS with fixed ideal (9) and anti-ideal (1)
  classify.py             fixed 1-9 class breaks, weighted kappa
  io.py                   load standardised rasters on one common mask
scripts/
  01_pool_weights.py      pool published weights (log-linear model, bootstrap, leave-one-out, median-share check,
                          six-criterion renormalization)
  01b_make_config.py      write config/weights_main.json (primary index + 66-scenario ensemble) and the OSM-water config
  02_prep_layers.py       align and score layers to 1-9: climate, neighbourhood (1 km / 3 km land cover from the 5 km-
                          buffered export), recode (land-cover scores L1 and L2), align, score, check
  03_run_main.py          primary WLC run, 66 scenarios, stability, class areas, classification methods, locations, manifest
  03b_compare_runs.py     compare the OpenStreetMap-waterway robustness run with the main run
  04_compare_models.py    independent WLC recomputation + WPM + TOPSIS
  05_make_figures.py      Figures 4-10 and S1;  05b_make_flowchart.py Figure 3;  05c_location_map.py Figure 2
  06_verify.py            checks a fresh run against results/expected_results.json (690 checks)
  07_point_context.py     land cover of the documented locations' cells and within 1 km and 3 km (Table S3)
  08_layer_stats.py       layer statistics (Table 5) and Spearman correlations among the layers
tools/freeze_expected.py  writes results/expected_results.json from a run checked against the manuscript tables
gee/                      Google Earth Engine scripts for every layer (05 = 1991-2020 climate; 06 = buffered land cover)
config/                   weights_main.json (primary + scenarios), weights_osm_water.json (robustness run)
data/standardised/        1-9 criterion and scenario rasters, EPSG:32645, 10 m (0 or -9999 = NoData)
raw/                      climate exports and the 5 km-buffered land-cover score layer (LULC_score_buffer5km.tif)
data/points/              documented beekeeping locations (UTM 45N and lat/lon)
data/literature/          study-by-study weights (evidence_weights.csv, 13 studies) and the reading list of candidate studies
tests/                    unit tests for the three models and the classifier
docs/                     data sources and licences; model testing
results/                  result tables, manifests, expected numbers and the verification report (rasters are on Zenodo)
```

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./reproduce.sh            # about 8 GB RAM, 5-10 minutes; ends with the unit tests and scripts/06_verify.py
```

`reproduce.sh` first builds the derived scenario layers (`LULC_N1KM`, `LULC_N3KM`, `LULC_L1`, `LULC_L2`) from the files in
`raw/` and `data/standardised/`, then runs the model and checks 690 reported numbers. To rebuild the input rasters
from the original public data, run the scripts in `gee/` in the Earth Engine code editor (set your own asset IDs), then
score them with `scripts/02_prep_layers.py`.

## Data

The standardised rasters, the climate exports and the buffered land-cover layer are included here. The raw input layers
are archived on Zenodo (https://doi.org/10.5281/zenodo.23490045), and the code, configuration, scenario layers, all output
rasters and tables, the expected-results file, the verification report and the run manifests of the analysis reported in
the manuscript at https://doi.org/10.5281/zenodo.23492704. Sources and licences: [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).
The GADM district boundary is not redistributed; download it from https://gadm.org.

## Citation

See `CITATION.cff`. Please cite the paper and the Zenodo archive.

## Licence

Code: MIT (see `LICENSE`). Data in `data/`: see `docs/DATA_SOURCES.md`; the road and OSM-water rasters are derived from
OpenStreetMap (© OpenStreetMap contributors, ODbL 1.0).

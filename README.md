# Landscape suitability for *Apis cerana* beekeeping in Kavrepalanchowk, Nepal

Code and data for the paper **"Mapping Landscape Suitability for *Apis cerana* Beekeeping in Kavrepalanchowk District,
Nepal: Literature-Pooled Weights, Land-Cover Scoring, and Foraging-Scale Sensitivity"** (*Agriculture*, MDPI; manuscript
agriculture-4793392, revision 1).

**Release v3.2.0** matches the revised manuscript (revision 1). It adds two studies found by a documented OpenAlex search
(15 pooled studies), the robustness tests and planning layer requested in review, and the revised figures and
supplementary tables. `scripts/06_verify.py` checks 757 reported numbers. Release v3.1.0 matches the submitted version
(Zenodo https://doi.org/10.5281/zenodo.23492704); all versions: https://doi.org/10.5281/zenodo.23490044.

A six-criterion GIS multi-criteria index (land use/land cover, distance to streams, elevation, distance to roads, aspect,
slope) on one 10 m grid (13,926,106 cells; 1,392.61 km²). Criterion weights are pooled from 15 published
apiary-suitability studies (log-linear model, 5,000 bootstrap draws, leave-one-out); the six non-climate weights are
renormalized for the primary index. Air temperature and precipitation (1991–2020 normals), NDVI and LST enter only the
sensitivity scenarios. The output is a relative landscape-suitability index for planning within the district, not a
prediction of apiary presence or productivity.

| Result (revised manuscript, v3.2.0) | Value |
|---|---|
| Primary weights (LULC, stream, aspect, road, elevation, slope) | 0.486, 0.148, 0.099, 0.095, 0.093, 0.078 |
| High + Very High relative suitability (WLC, fixed 1–9 classes) | 90.89% |
| Sensitivity ensemble | 66 scenarios incl. the reference (56 weight, 2 land-cover scores, 2 neighbourhood, 4 climate, 1 NDVI) |
| ±30% single-weight changes; 1000 joint bootstrap weight sets | Spearman ρ ≥ 0.930; median ρ 0.990 |
| Land-cover scores L1 / L2; 1 km / 3 km neighbourhood | 35.37% / 58.74%; 31.10% / 35.55% of cells change class |
| Climate added (1991–2020 normals) | 28.42% of cells change class; ρ 0.952 |
| Cells keeping their class in ≥ 90% of all / weight scenarios | 54.9% / 73.0% |
| WPM / TOPSIS: High + Very High; agreement with WLC | 72.07% / 89.63%; 62.64% / 81.45% |
| 30 m / 90 m analysis grid: class agreement with 10 m | 99.68% / 98.07% |
| Planning layer (after excluding built-up, water, slope > 40°): top 10% / top 20% | 111.52 / 223.08 km² |
| Documented locations (descriptive, no test): median landscape percentile | 6.1 (pixel), 14.2 (1 km), 41.4 (3 km) |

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
  05_make_figures.py      quick-look versions of the map figures (DejaVu Sans)
  05r_review_figures.py   Figures 2 and 4-11 and S1, S2, S4 of the revised manuscript;  05s_workflow_r1.py Figure 3;
  05t_figure1_notes.py    unit/source notes on Figure 1;  05d_prisma.py Figure S3 (PRISMA 2020 flow diagram)
  06_verify.py            checks a fresh run against results/expected_results.json (757 checks)
  07_point_context.py     land cover of the documented locations' cells and within 1 km and 3 km (Table S3)
  08_layer_stats.py       layer statistics (Table 5) and Spearman correlations among the layers
  08_planning_layer.py    percentile planning layer after constraints, by local level (Figure 11, Table 12)
  09_review_tests.py      robustness tests of revision 1 (aspect 1-9, precipitation direction, 2 km and distance-
                          weighted neighbourhoods, pooling subsets, 30/90 m grids, stability by group, climate pairwise,
                          positional sensitivity, Monte Carlo error of the bootstrap bounds) -> results/review
  09b_joint_bootstrap.py  1000 weight sets drawn jointly from the bootstrap (Figure S4)
  09c_distance_tests.py   stream thresholds, stream optimum, road disturbance, road distance in m, correlation matrix,
                          local-level summary (needs raw/review_distances_aligned.tif from gee/08_review_distances.js)
  10_supplement_tables.py Supplementary Tables S1-S12
  kavre_outline.py        district outline from the analysis mask; selects the 13 local levels
tools/freeze_expected.py  writes results/expected_results.json from a run checked against the manuscript tables
gee/                      Google Earth Engine scripts for every layer (05 = 1991-2020 climate; 06 = buffered land cover;
                          08 = raw stream and road distances and 30 m DEM for the review tests)
config/                   weights_main.json (primary + scenarios), weights_osm_water.json (robustness run)
data/standardised/        1-9 criterion and scenario rasters, EPSG:32645, 10 m (0 or -9999 = NoData)
raw/                      climate exports and the 5 km-buffered land-cover score layer (LULC_score_buffer5km.tif)
data/points/              documented beekeeping locations (UTM 45N and lat/lon)
data/literature/          study-by-study weights (evidence_weights.csv, 15 studies), the reading list, and the OpenAlex
                          search log of 8 December 2026 (search_2026-12-08/)
data/boundaries/          geoBoundaries NPL ADM0-3 (CC BY) and Natural Earth countries (public domain), for maps and local levels
data/supplement/          supplementary sheets carried over unchanged (screening logs, land-cover scores)
tests/                    unit tests for the three models and the classifier
docs/                     data sources and licences; model testing
results/                  result tables, manifests, expected numbers and the verification report (rasters are on Zenodo)
```

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./reproduce.sh            # about 8 GB RAM, 20-30 minutes; ends with the unit tests and scripts/06_verify.py
```

`reproduce.sh` first builds the derived scenario layers (`LULC_N1KM`, `LULC_N3KM`, `LULC_L1`, `LULC_L2`) from the files in
`raw/` and `data/standardised/`, then runs the model, the review tests and the figures, and checks 757 reported numbers. To rebuild the input rasters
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

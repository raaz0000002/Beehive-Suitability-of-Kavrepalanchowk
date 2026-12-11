# Changelog

## v3.1.0 (11 December 2026): code of the submitted manuscript (version 3.1)

Matches the manuscript submitted to *Agriculture* and the Zenodo archive https://doi.org/10.5281/zenodo.23492704 (v3).

- Primary index reduced to six criteria (land cover, distance to stream, elevation, distance to road, aspect, slope);
  air temperature and precipitation enter only climate-inclusive scenarios.
- Weights: the six non-climate pooled weights renormalized at full precision (`01_pool_weights.py` now also writes
  `results/pooled_weights.json`, the renormalized weights with their bootstrap and leave-one-out ranges, and the
  median-share check); `01b_make_config.py` writes the run configurations from them.
- Author AHP weights removed from the scenarios and figures.
- 66-scenario ensemble (including the reference): 56 weight scenarios, land-cover scores L1 and L2, 1 km and 3 km
  neighbourhood land cover, four climate-inclusive scenarios, NDVI split. Stability is reported for all scenarios and
  for the weight scenarios alone (`stability_pct.tif`, `stability_weights_pct.tif`).
- New layer steps in `02_prep_layers.py`: `neighbourhood` (circular means from the 5 km-buffered land-cover export,
  `gee/06_lulc_buffer.js`, `raw/LULC_score_buffer5km.tif`) and `recode` (L1, L2).
- `07_point_context.py`: land cover of each location's cell and within 1 km and 3 km (was 500 m).
- `03b_compare_runs.py` for the OpenStreetMap-waterway robustness run; `08_layer_stats.py` for Table 5 and correlations.
- `04_compare_models.py` uses the same common mask as the main run (all criterion and scenario layers).
- `06_verify.py` checks 690 numbers of the manuscript and Tables S1 and S3; the score is written in float64.
- Figures 4-10 and S1 redrawn for the six-criterion index; Figure 3 in black and white.
- Study table: 13 studies (`data/literature/evidence_weights.csv`), as screened in October 2026.

## v2.0.0 (20 October 2026)

Eight-criterion model with literature-pooled weights, 1991-2020 climate normals, WPM and TOPSIS comparison, 81 scenarios.
Zenodo: https://doi.org/10.5281/zenodo.23491480.

## v1.0.0 (25 June 2026)

AHP workflow. Zenodo (raw input layers): https://doi.org/10.5281/zenodo.23490045.

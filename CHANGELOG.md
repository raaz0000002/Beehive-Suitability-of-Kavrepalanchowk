# Changelog


## v3.2.1 (22 December 2026)
- Added `scripts/09d_climate_lapse.py` and `results/review/climate_lapse.json`: temperature-elevation check of the
  delta-method climate layer against TerraClimate used directly (response to the Academic Editor; Section 2.3).
- Manuscript changes only otherwise (references renumbered in order of first citation); no result changed.

## v3.2.0 (21 December 2026): code of the revised manuscript (revision 1)

Responds to the three reviews of manuscript agriculture-4793392 (*Agriculture*). Same six-criterion pixel index and
66-scenario ensemble as v3.1.0; every number is recomputed.

- Literature: OpenAlex search of 8 December 2026 (five recorded queries; `data/literature/search_2026-12-08/`); two further
  studies pooled (Mengistu et al. 2025; Bareke et al. 2024), so 15 studies and 93 study-criterion pairs. Primary weights:
  LULC 0.486, stream 0.148, aspect 0.099, road 0.095, elevation 0.093, slope 0.078 (sum of the six in the eight-criterion set 0.752).
- New robustness tests outside the ensemble (`09_review_tests.py`, `09b_joint_bootstrap.py`, `09c_distance_tests.py`):
  aspect 1-9; stream thresholds 0.5/2/5 km2; stream optimum 50-200 m; road disturbance rule; 2 km and distance-weighted
  1 km neighbourhoods; decreasing and mid-range precipitation; 1000 joint bootstrap weight sets; pooling without
  author-weighted or Turkish studies; 30 m and 90 m grids; stability by scenario group; one- versus two-class changes;
  climate scenarios compared pairwise; positional sensitivity of the documented locations; Monte Carlo error of the
  bootstrap bounds; correlation matrix; road distance in metres.
- `gee/08_review_distances.js`: raw distances to streams (four thresholds) and roads on the model grid; aligned copy in
  `raw/review_distances_aligned.tif`.
- Planning layer and local-level summary (`08_planning_layer.py`; Figure 11, Table 12); boundaries now come from
  geoBoundaries and the analysis-mask outline (`kavre_outline.py`), so no district file needs to be redistributed.
- Figures redrawn in the style of the submitted figures (`05r_review_figures.py`, `05s_workflow_r1.py`,
  `05t_figure1_notes.py`); new panels 6c (histogram), 7d (model agreement), 9c (high and stable), Figures 11, S2, S3, S4.
- `10_supplement_tables.py` writes Supplementary Tables S1-S12; `06_verify.py` checks 757 numbers.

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

# How the results were tested

All numbers below are produced by `reproduce.sh` and checked automatically by `scripts/06_verify.py` against
`results/expected_results.json` (690 checks: the manuscript's principal numbers and every row of Tables S1 and S3).

## 1. Three aggregation models

The same six standardised criteria (1–9) and the same renormalized pooled weights were combined with three models, each
in its own module under `apiary_mcda/models/`:

| Model | Formula | Character |
|---|---|---|
| **WLC** (primary) | S = Σ wᵢ xᵢ | fully compensatory |
| **WPM** (weighted product) | S = Π xᵢ^wᵢ | weighted geometric mean; a low score on any criterion pulls the result down |
| **TOPSIS** | S = 1 + 8·d⁻/(d⁺ + d⁻), with vᵢ = wᵢ(xᵢ − 1)/8, ideal = all 9, anti-ideal = all 1 | distance to fixed ideal / anti-ideal |

All three are classified with the same fixed breaks (1, 2.6, 4.2, 5.8, 7.4, 9; upper bound inclusive).

| Model | High + Very High | Agreement with WLC | Weighted κ | Spearman ρ |
|---|---|---|---|---|
| WLC | 91.10% | — | — | — |
| WPM | 74.26% | 63.93% | 0.740 | 0.9163 |
| TOPSIS | 89.63% | 81.27% | 0.836 | 0.9271 |

All three models give the same class on 51.14% of cells. The seven documented locations are a small, non-random set, so
their classes are reported as a descriptive overlay only; no statistical test is applied.

## 2. Independent recomputation of the primary score

`scripts/03_run_main.py` writes the primary score (float64). `scripts/04_compare_models.py` reads the same rasters through
separate code (`apiary_mcda.io.load_stack` + `apiary_mcda.models.wlc`) and compares the two cell by cell over
13,926,106 cells: maximum absolute difference 0.0 and 0 cells with a different class.

## 3. Unit tests

`tests/test_models.py` (pytest, 12 tests) checks each model against hand-calculated values, that a cell scoring v on every
criterion returns v, that all scores stay in 1–9 and rise when any criterion rises, that WPM ≤ WLC (AM–GM inequality),
the class-break edges, and the weighted kappa.

## 4. Sensitivity, classification and input checks

- 66 scenarios including the reference (`results/main/scenarios.csv`, Table S1): ±10/20/30% one-at-a-time weight
  changes, removal of each criterion, 90% bootstrap bounds, equal and rank-order centroid weights (56); land-cover scores
  L1 and L2 (2); 1 km and 3 km neighbourhood land cover (2); climate-inclusive with 1991–2020, WorldClim 1960–1990,
  TerraClimate ~4 km and LST (4); NDVI split (1).
- Class retention: 87.8% of scenarios on average and ≥ 90% retention in 51.8% of cells (all 66); 91.4% and 71.2% (the 57
  weight scenarios including the reference). Score SD across scenarios: mean 0.360, maximum 0.883.
- Three classification methods (`results/main/classification_methods.csv`): High + Very High 91.10% (fixed), 81.02%
  (observed-range equal intervals), 39.97% (quintiles).
- OpenStreetMap waterways instead of MERIT Hydro (`results/osm_water/`): High + Very High 90.37%, 84.60% of cells in the
  same class; one documented location (Mandandeupur) changes class.
- Climate resampling check: scoring the WorldClim 1960–1990 export locally (`02_prep_layers.py climate`) reproduces the
  Earth Engine-resampled scores in 99.7% (temperature) and 99.6% (precipitation) of cells; the rest differ by one unit.
- Neighbourhood layers: the buffered land-cover export equals the analysis land-cover layer in 100% of mask cells, and the
  buffer extends 4.8–5.2 km beyond the district rectangle on every side.
- Land cover of the documented locations within 1 km and 3 km: `results/main/points_context.csv` (Table S3).
- The pooled weights are recomputed from the study table by `scripts/01_pool_weights.py` (13 studies, 80 study-criterion
  pairs, 4,996 valid bootstrap draws, seed 1; median-share check ρ = 0.905).
- Every run's `manifest.json` records the SHA-256 hash of each input raster.

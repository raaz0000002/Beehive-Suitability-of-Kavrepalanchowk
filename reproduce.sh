#!/usr/bin/env bash
# Reproduce every number, table and figure of the submitted manuscript (v3.1) from data/standardised and raw/.
# Needs Python 3.10+ and the packages in requirements.txt; about 8 GB RAM; roughly 5-10 minutes.
set -euo pipefail
cd "$(dirname "$0")"
python scripts/01_pool_weights.py
python scripts/01b_make_config.py
python scripts/02_prep_layers.py neighbourhood --src raw/LULC_score_buffer5km.tif --template data/standardised/LULC.tif \
       --radii 1000,3000 --out-dir data/standardised
python scripts/02_prep_layers.py recode --src data/standardised/LULC.tif --out-dir data/standardised
python scripts/03_run_main.py --config config/weights_main.json --points data/points/apiaries_utm45n.csv --out results/main
python scripts/04_compare_models.py --config config/weights_main.json --main-score results/main/score.tif \
       --points data/points/apiaries_utm45n.csv --out results/model_comparison
python scripts/03_run_main.py --config config/weights_osm_water.json --points data/points/apiaries_utm45n.csv \
       --out results/osm_water --no-scenarios
python scripts/03b_compare_runs.py --main results/main --other results/osm_water --out results/osm_water/comparison.json
python scripts/07_point_context.py --lulc-buffer raw/LULC_score_buffer5km.tif --points data/points/apiaries_utm45n.csv \
       --out results/main/points_context.csv
python scripts/08_layer_stats.py --config config/weights_main.json --raw-dir raw --out results/main
python scripts/05_make_figures.py
python scripts/05b_make_flowchart.py results/figures/Figure3_workflow
python -m pytest -q tests
python scripts/06_verify.py

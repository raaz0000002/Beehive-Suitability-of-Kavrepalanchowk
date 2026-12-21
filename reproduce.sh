#!/usr/bin/env bash
# Reproduce every number, table and figure of the revised manuscript (revision 1, v3.2.0) from data/standardised and raw/.
# Needs Python 3.10+ and the packages in requirements.txt; about 8 GB RAM; roughly 20-30 minutes (the joint-bootstrap and
# Monte Carlo tests take most of the time).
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
# revision 1: planning layer, robustness tests, figures and supplementary tables
python scripts/08_planning_layer.py --score results/main/score.tif --std data/standardised \
       --adm3 data/boundaries/NPL_ADM3.geojson --points data/points/apiaries_utm45n.csv --out results/planning
python scripts/09_review_tests.py
python scripts/09b_joint_bootstrap.py
python scripts/09c_distance_tests.py
python scripts/05r_review_figures.py --out results/figures_r1
python scripts/05s_workflow_r1.py results/figures_r1/Figure3_workflow.png
python scripts/05d_prisma.py results/figures_r1/FigureS3_PRISMA
python scripts/10_supplement_tables.py results/Supplementary_Tables_S1-S12.xlsx
python -m pytest -q tests
python scripts/06_verify.py

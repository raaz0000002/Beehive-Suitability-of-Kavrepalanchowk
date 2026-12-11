"""Read the standardised 1-9 rasters named in a weights config onto one common mask."""
import json, os, sys
import numpy as np, rasterio


def _path(root, v):
    return os.path.join(root, v["file"] if isinstance(v, dict) else v)


def load_stack(config_path, include_scenario_layers=True):
    """Return (X, weights, mask, profile, files).

    X maps layer -> 1-D float32 vector of valid cells. A cell is valid when every layer read is > 0 (0 or negative =
    NoData), so with include_scenario_layers=True (default) the primary index and every scenario share one mask.
    All rasters must share shape, transform and CRS. Two passes keep memory at about 4 bytes per cell per layer."""
    cfg = json.load(open(config_path)); root = os.path.dirname(os.path.abspath(config_path))
    layers = {k: _path(root, v) for k, v in cfg["criteria"].items()}
    if include_scenario_layers:
        layers.update({k: _path(root, v) for k, v in cfg.get("scenario_layers", {}).items()})
    prof, mask = None, None
    for k, f in layers.items():
        with rasterio.open(f) as r:
            if prof is None:
                prof = r.profile
            elif (r.height, r.width) != (prof["height"], prof["width"]) or r.transform != prof["transform"] or r.crs != prof["crs"]:
                sys.exit(f"{f}: grid differs from the first raster")
            m = r.read(1) > 0
        mask = m if mask is None else (mask & m)
    X = {}
    for k, f in layers.items():
        with rasterio.open(f) as r:
            v = r.read(1)[mask].astype("float32")
        if v.min() < 1 - 1e-5 or v.max() > 9 + 1e-5:
            sys.exit(f"{k}: values outside 1-9 ({v.min()}..{v.max()}); standardise first")
        X[k] = v
    w = {k: float(v["weight"]) for k, v in cfg["criteria"].items()}
    s = sum(w.values()); w = {k: v / s for k, v in w.items()}
    return X, w, mask, prof, layers

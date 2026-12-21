"""District outline of the analysis mask (EPSG:32645), used to select the local levels and to draw map outlines,
so that no boundary file needs to be redistributed with the code."""
import numpy as np, rasterio
from rasterio.features import shapes
from shapely.geometry import shape
from shapely.ops import unary_union


def outline(path="data/standardised/LULC.tif", simplify=15):
    with rasterio.open(path) as r:
        m = (r.read(1) > 0).astype("uint8"); tr = r.transform
    return unary_union([shape(g) for g, v in shapes(m, mask=m == 1, transform=tr) if v == 1]).simplify(simplify)


def local_levels(adm3="data/boundaries/NPL_ADM3.geojson"):
    import geopandas as gpd
    K = outline()
    ll = gpd.read_file(adm3).to_crs(32645)
    return ll[ll.representative_point().within(K)].reset_index(drop=True)

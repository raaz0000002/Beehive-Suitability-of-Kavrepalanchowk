"""Temperature-elevation check of the climate inputs (response to the Academic Editor, revision 1).

Compares the flow-season air temperature of the delta-method layer (WorldClim 1960-1990 + TerraClimate change, ~1 km),
TerraClimate 1991-2020 used directly (~4 km), and WorldClim 1960-1990 against the elevation bands of Table 2
(band midpoints; upper band taken at 2650 m), on the 10 m analysis grid (bilinear resampling).
Usage: python scripts/09d_climate_lapse.py  ->  results/review/climate_lapse.json
"""
import rasterio, numpy as np, json
from rasterio.warp import reproject, Resampling
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")+"/"
el=rasterio.open(R+"data/standardised/ELEV.tif"); E=el.read(1)
mid={2:300,3:500,5:700,7:900,9:1250,8:1750,6:2250,4:2650}
out={}
for name,f in [("WorldClim+TerraClimate anomaly (~1 km, primary 1991-2020)","raw/clim_1991_2020_main_wcgrid.tif"),
               ("TerraClimate 1991-2020 direct (~4 km)","raw/clim_1991_2020_terraclimate_native.tif"),
               ("WorldClim 1960-1990 (~1 km)","raw/clim_1960_1990_worldclim_wcgrid.tif")]:
    src=rasterio.open(R+f); res={}
    for b,key in [(1,"temp"),(2,"prec")]:
        dst=np.full(E.shape,np.nan,np.float32)
        reproject(src.read(b),dst,src_transform=src.transform,src_crs=src.crs,dst_transform=el.transform,dst_crs=el.crs,resampling=Resampling.bilinear,dst_nodata=np.nan)
        ok=(E>0)&np.isfinite(dst)
        rows=[]
        for s,m in sorted(mid.items(),key=lambda x:x[1]):
            sel=ok&(E==s); n=int(sel.sum())
            rows.append(dict(band_mid=m,n=n,mean=float(dst[sel].mean()),sd=float(dst[sel].std())))
        x=np.array([r["band_mid"] for r in rows]); y=np.array([r["mean"] for r in rows]); w=np.array([r["n"] for r in rows],float)
        A=np.vstack([x,np.ones_like(x)]).T; W=np.sqrt(w)
        coef=np.linalg.lstsq(A*W[:,None],y*W,rcond=None)[0]
        # cell-level: R2 of value vs band midpoint
        xm=np.vectorize(lambda s: mid.get(s,np.nan))(E[ok][::50]).astype(float); ym=dst[ok][::50]
        r=np.corrcoef(xm,ym)[0,1]
        # within-band SD averaged (area-weighted) = unexplained variability
        wsd=float(np.average([r_["sd"] for r_ in rows],weights=w))
        res[key]=dict(slope_per_km=float(coef[0]*1000),r_cells=float(r),within_band_sd=wsd,
                      dist_range=[float(np.nanmin(dst[ok])),float(np.nanmax(dst[ok]))],bands=rows,
                      native_cells_in_bbox=int(np.isfinite(src.read(b)).sum()))
    out[name]=res
json.dump(out,open(R+"results/review/climate_lapse.json","w"),indent=1)
for n,r in out.items():
    t=r["temp"];p=r["prec"]
    print(n); print("  temp: %.2f °C/km  r=%.3f  within-band SD %.2f  range %.1f–%.1f"%(t["slope_per_km"],t["r_cells"],t["within_band_sd"],*t["dist_range"]))
    print("  prec: %.0f mm/km  r=%.3f  within-band SD %.0f  range %.0f–%.0f"%(p["slope_per_km"],p["r_cells"],p["within_band_sd"],*p["dist_range"]))
    print("  band means temp:",[round(b["mean"],2) for b in t["bands"]])

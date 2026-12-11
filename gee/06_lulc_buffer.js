// Land-cover score layer WITH a 5 km buffer beyond the district, for the 1 km and 3 km neighbourhood scenarios.
// Same product, year, class scores and 10 m grid as gee/01_build_layers.js, but NOT clipped to the district,
// so that circular focal means near the district edge use the real surrounding landscape.
// Scores: Trees 9, Rangeland 7, Crops 5, Water and Flooded Vegetation 2, Built Area, Bare Ground, Snow/Ice 1;
// Clouds (and no data) = 0. Python computes the 1 km and 3 km focal means (scripts/02_prep_layers.py neighbourhood).
//
// HOW TO RUN: paste into code.earthengine.google.com, press Run, check the Console, then in the Tasks tab click RUN on
// 'LULC_score_buffer5km'. Download the .tif from Google Drive (folder apiary_rasters) and attach it in the chat.

var BOUNDARY_ASSET = 'projects/extreme-clone-482209-b7/assets/kavre_boundary';
var CRS = 'EPSG:32645';
var GRID = [10, 0, 0, 0, -10, 0];            // same 10 m grid and origin as every other layer
var DHULIKHEL = ee.Geometry.Point([85.5461, 27.6195]);
var BUFFER_M = 5000;                          // > 3 km so the 3 km neighbourhood is complete at the district edge

var district = ee.FeatureCollection(BOUNDARY_ASSET).filterBounds(DHULIKHEL).geometry();
print('District area km2 (should be about 1,394):', district.area(1).divide(1e6));
var region = district.transform(CRS, 1).bounds(1, CRS).buffer(BUFFER_M, 1).bounds(1, CRS);
print('Export region area km2 (about 3,400):', region.area(1).divide(1e6));

var lulcCol = ee.ImageCollection('projects/sat-io/open-datasets/landcover/ESRI_Global-LULC_10m_TS')
  .filterDate('2024-01-01', '2025-01-01').filterBounds(region);
var lulcRaw = lulcCol.mosaic().select([0], ['lulc']).setDefaultProjection(lulcCol.first().projection());
var score = lulcRaw.remap([1, 2, 4, 5, 7, 8, 9, 11], [2, 9, 2, 5, 1, 1, 1, 7])   // 10 = Clouds -> masked
  .reproject({crs: CRS, crsTransform: GRID}).rename('lulc_score');

print('Score histogram in the export region (rough check at 100 m):',
      score.reduceRegion({reducer: ee.Reducer.frequencyHistogram(), geometry: region, scale: 100, maxPixels: 1e10}));

Export.image.toDrive({image: score.unmask(0).toByte(), description: 'LULC_score_buffer5km', folder: 'apiary_rasters',
  fileNamePrefix: 'LULC_score_buffer5km', region: region, crs: CRS, crsTransform: GRID, maxPixels: 1e10,
  fileFormat: 'GeoTIFF'});

Map.centerObject(district, 10);
Map.addLayer(ee.Image().paint(district, 0, 2), {palette: '000000'}, 'Kavre boundary');
Map.addLayer(ee.Image().paint(region, 0, 1), {palette: 'ff0000'}, 'Export region (5 km buffer)');

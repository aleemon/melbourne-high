# Fetching the source data

The elevation clip and street lines were fetched from public web services in a browser,
because they are served as queries rather than single files.

## Elevation: Geoscience Australia DEM SRTM 1 Second 2024 (WCS)

Four GeoTIFF tiles of 3510 x 2520 cells (1 arc-second) covering lon 144.30–146.25, lat -38.55 to -37.15:

```
https://services.ga.gov.au/gis/services/DEM_SRTM_1Second_2024/MapServer/WCSServer
  ?service=WCS&version=1.0.0&request=GetCoverage&coverage=1&crs=EPSG:4326&format=GeoTIFF
  &bbox=<minx>,<miny>,<maxx>,<maxy>&width=3510&height=2520
```

with bboxes starting at 144.300/-38.550 in steps of 0.975° (lon) and 0.700° (lat).
`compute.py` reads them packed into one file as: uint32 header length, JSON index, then the four TIFFs.

## Streets: Vicmap Transport road network (ArcGIS REST)

```
https://services-ap1.arcgis.com/P744lA0wf4LlBZ84/ArcGIS/rest/services/Vicmap_Transport/FeatureServer/1/query
  ?where=1=1&geometry=<x>,<y>,<x+0.1>,<y+0.1>&geometryType=esriGeometryEnvelope&inSR=4326&outSR=4326
  &spatialRel=esriSpatialRelIntersects&outFields=ufi,feature_type_code,class_code,ezi_road_name_label,road_seal
  &geometryPrecision=5&maxAllowableOffset=0.00003&resultOffset=<n>&resultRecordCount=2000&orderByFields=OBJECTID&f=geojson
```

over 0.1° cells from 144.3–145.9 E and 38.5–37.1 S, de-duplicated by `ufi`.

## Boundaries

- Suburbs and Localities 2026 (SAL_2026_AUST_SHP_GDA2020.zip) and Greater Capital City Statistical Areas 2026,
  plus Local Government Areas 2026 from the ABS map service (geo.abs.gov.au/arcgis/rest/services/ASGS2026/LGA/MapServer/0), all from
  ABS ASGS Edition 4 digital boundary files.

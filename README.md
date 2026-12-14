# Melbourne's highest ground, suburb by suburb

An interactive map of the highest point in each of Greater Melbourne's 573 suburbs or 32 councils (with a toggle between them), with streets and paths,
multi-select with CSV export, and bicycle routing through chosen high points using
[BRouter](https://brouter.de/brouter-web/), exportable as GPX or TCX.

Everything is static files, so it runs on GitHub Pages with no build step.

## Put it on GitHub Pages

1. Create a new repository on GitHub (public, or private on a plan that allows Pages for private repos).
2. Upload the contents of this folder to the repository root, keeping the `roads/` folder.
   - On github.com: **Add file → Upload files**, drag everything in (including the `roads` folder and the
     hidden `.nojekyll` file), then **Commit changes**.
   - Or from a terminal in this folder:
     ```
     git init && git add -A && git commit -m "Melbourne high points map"
     git branch -M main
     git remote add origin https://github.com/<you>/<repo>.git
     git push -u origin main
     ```
3. In the repository go to **Settings → Pages**, set **Source** to *Deploy from a branch*, choose **main** and
   **/ (root)**, and save.
4. After a minute or two the site is live at `https://<you>.github.io/<repo>/`.

To try it locally first, run `python3 -m http.server` in this folder and open http://localhost:8000
(opening `index.html` straight from disk won't work, because browsers block it from loading the data files).

## What's in the folder

| Path | What it is |
|---|---|
| `index.html` | The whole app: Leaflet map, list, selection, routing and exports |
| `councils.json` | 32 councils: the same fields as suburbs.json, with codes prefixed `L` |
| `suburbs.json` | 573 suburbs: simplified boundary, high point (m), lowest and mean ground, peak coordinates, nearest named street |
| `terrain.jpg`, `terrain.json` | Shaded-relief basemap (Web Mercator rows) and its bounds |
| `roads/major.json` | Freeways, highways and arterials |
| `roads/cX_Y.json` | Collector and local streets, tracks and paths, in 0.2° tiles loaded as you zoom in |
| `roads/index.json` | List of tiles |
| `scripts/` | Python used to build the data, and notes on where the source data came from |

## How the high points were found

Each suburb boundary (ABS Suburbs and Localities 2026) was rasterised onto Geoscience Australia's 1-second
(~30 m) SRTM-derived DEM; the highest cell inside the boundary is the high point and its centre is the marker.
Suburbs and councils count as Melbourne when at least half their area lies inside the ABS Greater Melbourne GCCSA: 573 suburbs, and 32 councils (the 31 metropolitan councils plus Macedon Ranges; Mitchell and Moorabool are mostly outside).
Heights are for ground, not buildings, and a 30 m cell averages its ground, so sharp summits read a few metres low.

## Routing

The page calls BRouter's public server at `https://brouter.de/brouter` with the selected points
(`lonlats`, `profile`, `format=geojson`). Profiles offered: `fastbike-lowtraffic`, `safety`, `shortest`,
`fastbike`, `trekking`, `quaelnix-gravel`. The visiting order is optimised by straight-line distance
(nearest neighbour plus 2-opt), keeping the first selected point as the start. The public server is a
free community service: for heavy use, run your own BRouter server and change the URL in `index.html`
(search for `brouter.de/brouter?`).

## Data and credits

- Suburbs and Localities 2026; Local Government Areas 2026; Greater Capital City Statistical Areas 2026 — Australian Bureau of Statistics, CC BY 4.0
- DEM SRTM 1 Second 2024 — Geoscience Australia, CC BY 4.0
- Vicmap Transport road network — State of Victoria (Department of Transport and Planning), CC BY 4.0
- Routing — BRouter; map data © OpenStreetMap contributors, ODbL
- Optional basemap tiles — © OpenStreetMap contributors
- Map library — Leaflet 1.9.4 (BSD-2-Clause), loaded from cdnjs

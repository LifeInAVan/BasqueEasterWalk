# Basque coast Easter walk, 2027

Trip page for a walk from Biarritz to San Sebastián on the Way of St James, with Holy Week in Hondarribia and Bilbao, 25–30 March 2027.

## Folders

- `site/` – the published page (`index.html`) and its photos. GitHub Pages serves this folder.
- `scripts/` – `template.html` is the page source; `build.py` fills it with the data below and writes `site/index.html`. The other scripts fetched routes, heights, coastline, relief and photos.
- `data/` – walk routes and height profiles (OSRM foot routing, EU-DEM heights), coastline (OpenStreetMap, Natural Earth), relief, and photo captions and credits.

## Change the page

1. Edit `scripts/template.html` (or a file in `data/`).
2. Run `python3 scripts/build.py` from the repository root.
3. Commit and push to `main`. The Actions workflow publishes it in a minute or two.

## Photos

From Wikimedia Commons and Openverse under the licences listed in the page footer. Location and camera data were removed. Some are non-commercial licences: fine for this personal page, not for paid use.

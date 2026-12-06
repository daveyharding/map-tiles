# Map styles

Two quiet base-map styles, **light** and **dark**, for apps that draw their own moving markers (aircraft, vehicles, pins) on top of a map. Any app can use them. The apps load a style from this site, so the tile source or the colours can change here without an app update.

| Style | URL |
|---|---|
| Light | `https://daveyharding.github.io/map-tiles/styles/light.json` |
| Dark | `https://daveyharding.github.io/map-tiles/styles/dark.json` |

Preview: <https://daveyharding.github.io/map-tiles/> (add `?style=dark` to see the dark one, `&terrain=1` for hill shading).

## What's in them

Land, water, parks, main roads, borders, airports (runways and taxiways drawn, IATA codes labelled) and place names. There are no icons, so there's no sprite sheet to download. Fonts are Noto Sans.

**Terrain (hill shading):** both styles include a `hillshade` layer that is hidden by default. An app shows it by setting the layer's `visibility` layout property to `visible` (MapLibre Native: `style.getLayer("hillshade").setProperties(visibility(VISIBLE))`; GL JS: `map.setLayoutProperty("hillshade", "visibility", "visible")`). While it's hidden, no elevation tiles are downloaded.

**No satellite view.** No free imagery source allows use in a paid, published app without a key or account: Esri World Imagery needs an ArcGIS subscription and limits commercial use, EOX Sentinel-2 cloudless is non-commercial unless licensed, and MapTiler and Mapbox need an API key and a paid plan for commercial use or past a free limit.

## Where the map comes from

The vector tiles and fonts come from [OpenFreeMap](https://openfreemap.org) (`tiles.openfreemap.org`): free, no API key, no account, no usage limits, commercial use allowed. The map data is OpenStreetMap. Hill shading comes from [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles) (`elevation-tiles-prod.s3.amazonaws.com`, terrarium encoding): public, no key or account, from the AWS Open Data programme. These two are the only hosts a style here may point to; `manifest.json` lists them, and apps can refuse a style that names any other host.

OpenFreeMap runs on donations. If an app here does well, please consider [sponsoring it](https://github.com/sponsors/hyperknot).

**Attribution is required** wherever a map is shown: "OpenFreeMap © OpenMapTiles, Data from OpenStreetMap". MapLibre shows it from the style automatically; keep its attribution button visible, or show the same text another way that is always reachable on the map. With terrain on, also credit "Terrain: Mapzen, USGS, NOAA and others"; the [full list of elevation sources](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) belongs in the app's About or credits.

## Files

- `styles/light.json`, `styles/dark.json`: MapLibre style spec v8.
- `manifest.json`: version date, style paths, the allowed hosts, the attribution lines and the terrain layer id.
- `tools/build_styles.py`: builds both styles and the manifest from one layer list and two palettes. Edit the script, then run `python3 tools/build_styles.py`; never edit the JSON by hand.
- `index.html`: the preview page (loads MapLibre GL JS from unpkg; apps don't use it).

Check a style after a change with the MapLibre validator: `npx -p @maplibre/maplibre-gl-style-spec gl-style-validate styles/light.json`.

## Publishing

GitHub Pages serves this repository from the `main` branch root. Merging to `main` publishes within a minute or two. Apps should keep a bundled copy of the style as a fallback, because Pages or the network can be down.

## Changing the tile source later

Point `TILES` in `tools/build_styles.py` at the new host, rebuild, and update `hosts` in the manifest. Apps that check the host list need an update to accept a new host, so add the new host to the apps first.

## Licence

The styles are CC0 (see `LICENSE`). The map data and tiles keep their own licences, and the attribution above is always required.

#!/usr/bin/env python3
"""Builds styles/light.json and styles/dark.json from one layer list and two palettes.

Run from the repo root:  python3 tools/build_styles.py
Edit the palettes or layers here, never the JSON files by hand, so both styles stay in step.

The styles are deliberately quiet: land, water, parks, main roads, borders, airports (runways
drawn, IATA codes labelled) and place names. No icons, so no sprite sheet to download. They are
made to sit under moving markers (aircraft, vehicles, pins) without competing with them.

Both styles also carry hill shading (the "hillshade" layer) from the free AWS Terrain Tiles,
hidden by default: an app turns it on by setting the layer's visibility to "visible". A hidden
layer downloads nothing.
"""
import json
import pathlib

TILES = "https://tiles.openfreemap.org"
# Terrain Tiles on AWS (Registry of Open Data, elevation-tiles-prod, terrarium encoding):
# public, no key or account. Credit: Mapzen plus the elevation sources (USGS, NOAA and others).
TERRAIN = "https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png"
TERRAIN_LAYER = "hillshade"
VERSION = "2026-12-07"

PALETTES = {
    "light": {
        "background": "#eef2ef",
        "wood": "#dde8dc",
        "grass": "#e3ece0",
        "residential": "#e8ebe9",
        "water": "#b9d3e6",
        "waterway": "#a9c8df",
        "water_label": "#4d7394",
        "building": "#dfe2e1",
        "road_minor": "#ffffff",
        "road_major": "#ffffff",
        "road_major_case": "#d3d9de",
        "motorway": "#fbe3b3",
        "motorway_case": "#e5c88f",
        "rail": "#c9ced3",
        "boundary_country": "#8f9aa8",
        "boundary_state": "#b3bcc6",
        "aerodrome": "#e2e6ee",
        "runway": "#9aa6b6",
        "taxiway": "#bcc5d1",
        "airport_text": "#284766",
        "place_text": "#34404e",
        "place_text_minor": "#5c6876",
        "halo": "#f7f9f8",
        # Stronger than the first cut (owner, 2026-12-07: "it doesn't change much visually when
        # terrain button pressed"): darker shadows and more exaggeration, so gentle hills show.
        "shade": "#36404a",
        "shade_light": "#ffffff",
        "shade_accent": "#4a5460",
        "shade_strength": 0.8,
    },
    "dark": {
        "background": "#0f1726",
        "wood": "#12201f",
        "grass": "#131f22",
        "residential": "#141d2c",
        "water": "#0a2238",
        "waterway": "#0f2a44",
        "water_label": "#4f7aa0",
        "building": "#182234",
        "road_minor": "#1d283a",
        "road_major": "#26344b",
        "road_major_case": "#0f1726",
        "motorway": "#3a4660",
        "motorway_case": "#0f1726",
        "rail": "#26324a",
        "boundary_country": "#56657f",
        "boundary_state": "#3a4862",
        "aerodrome": "#162238",
        "runway": "#5a6b88",
        "taxiway": "#34425c",
        "airport_text": "#8fb8dc",
        "place_text": "#b7c3d3",
        "place_text_minor": "#7d8a9c",
        "halo": "#0f1726",
        "shade": "#000000",
        "shade_light": "#5a6c8e",
        "shade_accent": "#05080f",
        "shade_strength": 0.85,
    },
}

REGULAR = ["Noto Sans Regular"]
BOLD = ["Noto Sans Bold"]
ITALIC = ["Noto Sans Italic"]
LINE = ["match", ["geometry-type"], ["LineString", "MultiLineString"], True, False]
POLYGON = ["match", ["geometry-type"], ["Polygon", "MultiPolygon"], True, False]
NAME = ["coalesce", ["get", "name:latin"], ["get", "name"]]


def width(*stops):
    """Line width by zoom, exponential so lines grow smoothly as you zoom in."""
    out = ["interpolate", ["exponential", 1.4], ["zoom"]]
    for z, w in stops:
        out += [z, w]
    return out


def layers(p):
    src = {"source": "openmaptiles"}
    return [
        {"id": "background", "type": "background", "paint": {"background-color": p["background"]}},
        {**src, "id": "landcover-wood", "type": "fill", "source-layer": "landcover",
         "filter": ["==", ["get", "class"], "wood"],
         "paint": {"fill-color": p["wood"], "fill-opacity": ["interpolate", ["linear"], ["zoom"], 5, 0.4, 10, 1]}},
        {**src, "id": "landcover-grass", "type": "fill", "source-layer": "landcover",
         "filter": ["match", ["get", "class"], ["grass", "farmland"], True, False],
         "paint": {"fill-color": p["grass"], "fill-opacity": 0.7}},
        {**src, "id": "park", "type": "fill", "source-layer": "park", "paint": {"fill-color": p["grass"]}},
        {**src, "id": "landuse-residential", "type": "fill", "source-layer": "landuse", "minzoom": 8,
         "filter": ["match", ["get", "class"], ["residential", "suburb", "neighbourhood"], True, False],
         "paint": {"fill-color": p["residential"], "fill-opacity": 0.8}},
        # Hill shading, hidden until an app turns it on (under water, roads and labels).
        {"id": TERRAIN_LAYER, "type": "hillshade", "source": "terrain",
         "layout": {"visibility": "none"},
         "paint": {"hillshade-shadow-color": p["shade"], "hillshade-highlight-color": p["shade_light"],
                   "hillshade-accent-color": p["shade_accent"], "hillshade-exaggeration": p["shade_strength"],
                   "hillshade-illumination-direction": 315}},
        {**src, "id": "water", "type": "fill", "source-layer": "water",
         "filter": ["!=", ["get", "brunnel"], "tunnel"], "paint": {"fill-color": p["water"]}},
        {**src, "id": "waterway", "type": "line", "source-layer": "waterway", "minzoom": 8,
         "filter": ["!=", ["get", "brunnel"], "tunnel"],
         "paint": {"line-color": p["waterway"], "line-width": width((8, 0.5), (14, 2), (18, 6))}},
        {**src, "id": "aerodrome-area", "type": "fill", "source-layer": "aeroway", "minzoom": 9,
         "filter": ["all", POLYGON, ["==", ["get", "class"], "aerodrome"]],
         "paint": {"fill-color": p["aerodrome"]}},
        {**src, "id": "building", "type": "fill", "source-layer": "building", "minzoom": 14,
         "paint": {"fill-color": p["building"], "fill-opacity": ["interpolate", ["linear"], ["zoom"], 14, 0, 15, 1]}},
        {**src, "id": "aeroway-area", "type": "fill", "source-layer": "aeroway", "minzoom": 10,
         "filter": ["all", POLYGON, ["match", ["get", "class"], ["runway", "taxiway", "apron"], True, False]],
         "paint": {"fill-color": ["match", ["get", "class"], "runway", p["runway"], p["taxiway"]],
                   "fill-opacity": ["match", ["get", "class"], "apron", 0.5, 1]}},
        {**src, "id": "aeroway-taxiway", "type": "line", "source-layer": "aeroway", "minzoom": 12,
         "filter": ["all", LINE, ["==", ["get", "class"], "taxiway"]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["taxiway"], "line-width": width((12, 0.5), (14, 2), (18, 12))}},
        {**src, "id": "aeroway-runway", "type": "line", "source-layer": "aeroway", "minzoom": 8,
         "filter": ["all", LINE, ["==", ["get", "class"], "runway"]],
         "layout": {"line-cap": "butt", "line-join": "round"},
         "paint": {"line-color": p["runway"], "line-width": width((8, 1), (11, 3), (14, 12), (18, 60))}},
        {**src, "id": "road-minor", "type": "line", "source-layer": "transportation", "minzoom": 12,
         "filter": ["all", LINE, ["match", ["get", "class"], ["minor", "service"], True, False]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["road_minor"], "line-width": width((12, 0.5), (14, 2), (18, 12))}},
        {**src, "id": "rail", "type": "line", "source-layer": "transportation", "minzoom": 11,
         "filter": ["all", LINE, ["==", ["get", "class"], "rail"], ["!", ["has", "service"]]],
         "paint": {"line-color": p["rail"], "line-width": width((11, 0.5), (16, 2))}},
        {**src, "id": "road-major-case", "type": "line", "source-layer": "transportation", "minzoom": 10,
         "filter": ["all", LINE, ["match", ["get", "class"], ["trunk", "primary", "secondary"], True, False]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["road_major_case"], "line-width": width((10, 1.2), (14, 5), (18, 26))}},
        {**src, "id": "road-major", "type": "line", "source-layer": "transportation", "minzoom": 7,
         "filter": ["all", LINE, ["match", ["get", "class"], ["trunk", "primary", "secondary"], True, False]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["road_major"], "line-width": width((7, 0.4), (10, 0.8), (14, 3.5), (18, 22))}},
        {**src, "id": "motorway-case", "type": "line", "source-layer": "transportation", "minzoom": 9,
         "filter": ["all", LINE, ["==", ["get", "class"], "motorway"]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["motorway_case"], "line-width": width((9, 1.6), (14, 6), (18, 30))}},
        {**src, "id": "motorway", "type": "line", "source-layer": "transportation", "minzoom": 5,
         "filter": ["all", LINE, ["==", ["get", "class"], "motorway"]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["motorway"], "line-width": width((5, 0.5), (9, 1), (14, 4.5), (18, 26))}},
        {**src, "id": "boundary-state", "type": "line", "source-layer": "boundary", "minzoom": 4,
         "filter": ["all", ["==", ["get", "admin_level"], 4], ["!=", ["get", "maritime"], 1]],
         "paint": {"line-color": p["boundary_state"], "line-dasharray": [3, 2], "line-width": width((4, 0.6), (12, 1.5))}},
        {**src, "id": "boundary-country", "type": "line", "source-layer": "boundary",
         "filter": ["all", ["==", ["get", "admin_level"], 2], ["!=", ["get", "maritime"], 1]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["boundary_country"], "line-width": width((1, 0.6), (8, 1.5), (14, 3))}},
        {**src, "id": "water-name", "type": "symbol", "source-layer": "water_name", "minzoom": 5,
         "layout": {"text-field": NAME, "text-font": ITALIC, "text-size": 12, "text-max-width": 6},
         "paint": {"text-color": p["water_label"], "text-halo-color": p["halo"], "text-halo-width": 1}},
        {**src, "id": "place-minor", "type": "symbol", "source-layer": "place", "minzoom": 10,
         "filter": ["match", ["get", "class"], ["village", "suburb"], True, False],
         "layout": {"text-field": NAME, "text-font": REGULAR, "text-size": 11, "text-max-width": 8},
         "paint": {"text-color": p["place_text_minor"], "text-halo-color": p["halo"], "text-halo-width": 1.2}},
        {**src, "id": "place-town", "type": "symbol", "source-layer": "place", "minzoom": 7,
         "filter": ["==", ["get", "class"], "town"],
         "layout": {"text-field": NAME, "text-font": REGULAR,
                    "text-size": ["interpolate", ["linear"], ["zoom"], 7, 11, 12, 14], "text-max-width": 8},
         "paint": {"text-color": p["place_text"], "text-halo-color": p["halo"], "text-halo-width": 1.2}},
        {**src, "id": "place-city", "type": "symbol", "source-layer": "place", "minzoom": 3,
         "filter": ["==", ["get", "class"], "city"],
         "layout": {"text-field": NAME, "text-font": BOLD,
                    "text-size": ["interpolate", ["linear"], ["zoom"], 4, 11, 10, 16], "text-max-width": 8},
         "paint": {"text-color": p["place_text"], "text-halo-color": p["halo"], "text-halo-width": 1.5}},
        {**src, "id": "place-country", "type": "symbol", "source-layer": "place", "maxzoom": 7,
         "filter": ["==", ["get", "class"], "country"],
         "layout": {"text-field": NAME, "text-font": BOLD, "text-size": 12, "text-transform": "uppercase",
                    "text-letter-spacing": 0.1, "text-max-width": 7},
         "paint": {"text-color": p["place_text_minor"], "text-halo-color": p["halo"], "text-halo-width": 1.5}},
        # Airports: IATA code (or ICAO, then name) in bold, from zoom 9.
        {**src, "id": "airport-label", "type": "symbol", "source-layer": "aerodrome_label", "minzoom": 9,
         "filter": ["any", ["has", "iata"], ["has", "icao"]],
         "layout": {"text-field": ["coalesce", ["get", "iata"], ["get", "icao"], NAME], "text-font": BOLD,
                    "text-size": ["interpolate", ["linear"], ["zoom"], 9, 11, 14, 15], "text-letter-spacing": 0.08,
                    "text-max-width": 8},
         "paint": {"text-color": p["airport_text"], "text-halo-color": p["halo"], "text-halo-width": 1.5}},
    ]


def style(name, p):
    return {
        "version": 8,
        "name": f"map-tiles {name}",
        "metadata": {"map-tiles:version": VERSION, "map-tiles:theme": name},
        "sources": {
            "openmaptiles": {
                "type": "vector",
                "url": f"{TILES}/planet",
                "attribution": '<a href="https://openfreemap.org" target="_blank">OpenFreeMap</a> '
                               '<a href="https://www.openmaptiles.org/" target="_blank">&copy; OpenMapTiles</a> '
                               'Data from <a href="https://www.openstreetmap.org/copyright" target="_blank">OpenStreetMap</a>',
            },
            "terrain": {
                "type": "raster-dem",
                "tiles": [TERRAIN],
                "encoding": "terrarium",
                "tileSize": 256,
                "maxzoom": 15,
                "attribution": 'Terrain: <a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md" '
                               'target="_blank">Mapzen, USGS, NOAA and others</a>',
            },
        },
        "glyphs": f"{TILES}/fonts/{{fontstack}}/{{range}}.pbf",
        "layers": layers(p),
    }


def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    for name, p in PALETTES.items():
        out = root / "styles" / f"{name}.json"
        out.write_text(json.dumps(style(name, p), indent=1) + "\n")
        print("wrote", out.relative_to(root))
    manifest = {
        "version": VERSION,
        "styles": {n: f"styles/{n}.json" for n in PALETTES},
        "hosts": ["tiles.openfreemap.org", "elevation-tiles-prod.s3.amazonaws.com"],
        "attribution": "OpenFreeMap, (c) OpenMapTiles, data (c) OpenStreetMap contributors",
        "terrain_layer": TERRAIN_LAYER,
        "terrain_attribution": "Terrain: Mapzen, USGS, NOAA and others "
                               "(https://github.com/tilezen/joerd/blob/master/docs/attribution.md)",
    }
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("wrote manifest.json")


if __name__ == "__main__":
    main()

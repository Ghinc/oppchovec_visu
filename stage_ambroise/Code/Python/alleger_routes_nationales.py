#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Écrit WEB/routes_nationales_legeres.geojson à partir de WEB/routes_nationales.geojson : c'est le seul fichier de routes chargé à l'ouverture.

Mêmes 647 tronçons et mêmes sommets (aucune simplification du tracé) : coordonnées arrondies à 5 décimales (environ 1 m)
et seuls les attributs lus par la bulle d'une route sont gardés (num_route, class_adm, toponyme). JSON compact.
Usage : python alleger_routes_nationales.py
"""
import json
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "WEB"
ATTRIBUTS = ("num_route", "class_adm", "toponyme")


def alleger(collection):
    troncons = []
    for f in collection["features"]:
        if f["geometry"]["type"] != "LineString":
            raise ValueError(f"géométrie inattendue : {f['geometry']['type']}")
        troncons.append({
            "type": "Feature",
            "properties": {k: f["properties"][k] for k in ATTRIBUTS if f["properties"].get(k)},
            "geometry": {"type": "LineString", "coordinates": [[round(x, 5), round(y, 5)] for x, y in f["geometry"]["coordinates"]]},
        })
    return {"type": "FeatureCollection", "name": "routes_nationales_legeres", "features": troncons}


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    source = json.loads((WEB / "routes_nationales.geojson").read_text(encoding="utf-8"))
    sortie = WEB / "routes_nationales_legeres.geojson"
    sortie.write_text(json.dumps(alleger(source), ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    print(f"{sortie.name} : {len(source['features'])} tronçons, {sortie.stat().st_size} octets")

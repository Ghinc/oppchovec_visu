"""Phase 1 du diagnostic Opp3 « arrêts » : lit l'export « Arrêts de transport en France » (Point d'accès national), garde les arrêts et les gares, les rattache à la commune qui les
contient (contours communaux de la France métropolitaine déjà utilisés pour les indicateurs nationaux : communes-100m.geojson.gz) et les dédoublonne à 30 m.

Entrée (hors dépôt)  : C:/These/Données2/arrets_transport/arrets_20260113.csv  (provenance : PROVENANCE.txt dans le même dossier)
Sortie (hors dépôt)  : C:/These/Données2/arrets_transport/arrets_communes.parquet  (un arrêt gardé par ligne : flux, coordonnées, commune, groupe à 30 m)

Règles :
  - location_type 0 (arrêt), 1 (gare) ou vide gardés ; 2 (entrée/sortie), 3 (nœud générique) et 4 (zone d'embarquement) écartés ;
  - rattachement par « le point est dans le contour de la commune » ; un point hors de tous les contours (contours simplifiés à 100 m) est rattaché à la commune la plus proche
    s'il en est à moins de 150 m, sinon écarté (compté dans le rapport) ;
  - groupe à 30 m : composantes connexes des arrêts distants de moins de 30 m (un arrêt desservi par plusieurs flux compte pour un seul lieu).

Usage : python rattacher_arrets_communes.py
"""
import gzip
import sys
import time
import warnings
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
D = Path("C:/These/Données2/arrets_transport")
CONTOURS = Path("C:/These/Données2/medianes_france/4g/communes-100m.geojson.gz")
SEUIL_M = 30.0
DISTANCE_MAX_M = 150.0


def lire_arrets():
    t = pd.read_csv(D / "arrets_20260113.csv", dtype={"location_type": "string"},
                    usecols=["dataset_custom_title", "dataset_organisation", "dataset_datagouv_id", "resource_id", "resource_title", "di_id", "stop_id", "stop_name",
                             "stop_lat", "stop_lon", "location_type", "agency_id", "agency_name"])
    bilan = {"lignes": len(t)}
    bilan["par_location_type"] = t["location_type"].fillna("vide").value_counts().to_dict()
    t = t[t["location_type"].isna() | t["location_type"].isin(["0", "0.0", "1", "1.0", ""])]
    bilan["gardees_type"] = len(t)
    t = t.dropna(subset=["stop_lat", "stop_lon"])
    t = t[(t["stop_lat"].between(41.0, 51.5)) & (t["stop_lon"].between(-5.5, 10.0))]
    bilan["dans_emprise_metropole"] = len(t)
    return t.reset_index(drop=True), bilan


def main():
    t0 = time.time()
    arrets, bilan = lire_arrets()
    print(bilan, f"{time.time() - t0:.0f} s", flush=True)
    with gzip.open(CONTOURS) as f:
        com = gpd.read_file(f)
    com = com[~com["code"].str.startswith("97")][["code", "nom", "geometry"]].to_crs(2154).reset_index(drop=True)
    bilan["communes_metropole"] = len(com)

    pts = gpd.GeoDataFrame(arrets, geometry=gpd.points_from_xy(arrets["stop_lon"], arrets["stop_lat"]), crs=4326).to_crs(2154)
    j = gpd.sjoin(pts[["geometry"]], com[["code", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated(keep="first")]
    arrets["code"] = j["code"].reindex(arrets.index).values
    sans = arrets["code"].isna().values
    bilan["hors_contours"] = int(sans.sum())
    if sans.any():
        pn = gpd.sjoin_nearest(pts.loc[sans, ["geometry"]], com[["code", "geometry"]], how="left", max_distance=DISTANCE_MAX_M, distance_col="d")
        pn = pn[~pn.index.duplicated(keep="first")]
        arrets.loc[pn.index, "code"] = pn["code"].values
    bilan["rattaches_par_proximite"] = int(sans.sum() - arrets["code"].isna().sum())
    bilan["ecartes_hors_france"] = int(arrets["code"].isna().sum())
    arrets = arrets.dropna(subset=["code"]).reset_index(drop=True)
    pts = pts.loc[pts.index.isin(arrets.index)]
    xy = np.column_stack([pts.geometry.x.values, pts.geometry.y.values])[: len(arrets)]
    # le tri de arrets a été remis à zéro : recalculer les coordonnées dans le même ordre
    p2 = gpd.GeoDataFrame(arrets, geometry=gpd.points_from_xy(arrets["stop_lon"], arrets["stop_lat"]), crs=4326).to_crs(2154)
    xy = np.column_stack([p2.geometry.x.values, p2.geometry.y.values])
    arrets["x"], arrets["y"] = xy[:, 0], xy[:, 1]
    print(f"rattachement fait : {len(arrets)} arrêts, {time.time() - t0:.0f} s", flush=True)

    # groupes à 30 m : composantes connexes (d'abord les points confondus au mètre, pour limiter le nombre de paires)
    uniq, inv = np.unique(np.round(xy).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    arbre = cKDTree(uniq.astype(float))
    paires = arbre.query_pairs(SEUIL_M, output_type="ndarray")
    g = coo_matrix((np.ones(len(paires)), (paires[:, 0], paires[:, 1])), shape=(len(uniq), len(uniq)))
    n, lab = connected_components(g, directed=False)
    arrets["groupe30"] = lab[inv]
    bilan["groupes_30m"] = int(n)
    print(f"groupes à 30 m : {n}, {time.time() - t0:.0f} s", flush=True)
    arrets.drop(columns=["stop_lat", "stop_lon"]).to_parquet(D / "arrets_communes.parquet", index=False)
    import json
    (D / "bilan_rattachement.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1, default=int), encoding="utf-8")
    print(bilan)


if __name__ == "__main__":
    main()

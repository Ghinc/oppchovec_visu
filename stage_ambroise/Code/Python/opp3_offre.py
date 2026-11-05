"""
Opp3 « offre de transport » (partie A) : indicateurs construits à partir de la POPULATION qui habite près d'un lieu d'arrêt. Ne touche ni l'indice ni l'Opp3 de l'appli.

  opp3_motorisation_offre     = V + 100 x [part de la population à moins de 500 m d'un lieu d'arrêt]     (variante principale ; sur 200 comme l'Opp3 d'origine)
  opp3_motorisation_offre_1km = V + 100 x [part de la population à moins de 1 km d'un lieu d'arrêt]       (sensibilité)
  opp3_pop_desservie          = 100 x [part de la population à moins de 500 m d'un lieu d'arrêt]         (comparaison : sans la motorisation)
  opp3_nb_arrets              = ln(1 + nombre de lieux d'arrêt de la commune)                            (comparaison)

V = part des ménages ayant au moins une voiture (%), recensement 2023, comme dans opp3_variantes.py. Pas de bonus « bus urbain ».

Lieux d'arrêt : mêmes arrêts que `opp3_arret` (export « Arrêts de transport en France » du 13 janvier 2026, flux scolaires purs / saisonniers / maritimes / aériens / autocars longue
distance exclus, arrêt d'aéroport de l'agrégat Pays de la Loire en Corse exclu ; Corse : fichiers actuels de Via Bastia hors lignes « SCOLAIRE » et des chemins de fer de la Corse
ajoutés), regroupés à 30 m (composantes connexes) : un lieu = un groupe.

Population : grille Filosofi 2021 à 200 m (colonne `ind`, individus des ménages fiscaux). Chaque carreau est rattaché à la commune qui contient son centre (contours à 100 m,
carreau hors contour : commune la plus proche à moins de 150 m, sinon écarté) et compté « desservi » si son centre est à moins de r du lieu d'arrêt le plus proche (r = 500 m ou 1 km).
Part d'une commune = population des carreaux desservis / population de ses carreaux. Une commune sans carreau habité (grille confidentielle) prend le drapeau d'arrêt de la commune
(100 % ou 0 %) : elles sont comptées et listées dans la sortie.

Écrit Données/electre_tri/opp3_offre_indicateurs.json (statistiques, fiche par commune corse) et, hors dépôt, C:/These/Données2/arrets_transport/opp3_offre_communes.parquet (toute la métropole).

Usage (depuis stage_ambroise/Code/Python/) :  python opp3_offre.py
"""
import datetime
import gzip
import json
import sys
import time
import warnings
import zipfile

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import construire_electre_tri as ce
import diagnostic_arrets as da
import opp3_variantes as ov

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
GRILLE = "C:/These/Données2/medianes_france/4g/carreaux-200m-met-3035_2021.parquet"
SORTIE = ce.DONNEES / "opp3_offre_indicateurs.json"
SORTIE_PARQUET = da.D / "opp3_offre_communes.parquet"
RAYONS = {"500": 500.0, "1000": 1000.0}
REGROUPEMENT = 30.0


def points_gtfs_actuel(nom_zip, exclure_route):
    """Coordonnées Lambert 93 des arrêts (type 0 + gares-mères des arrêts desservis) desservis par au moins une course d'une ligne retenue (comme ov.arrets_gtfs_actuel)."""
    z = zipfile.ZipFile(ov.GTFS / nom_zip)
    stops = pd.read_csv(z.open("stops.txt"), dtype=str)
    routes = pd.read_csv(z.open("routes.txt"), dtype=str)
    trips = pd.read_csv(z.open("trips.txt"), dtype=str, usecols=["trip_id", "route_id"])
    st = pd.read_csv(z.open("stop_times.txt"), dtype=str, usecols=["trip_id", "stop_id"])
    exclues = {r for r in routes["route_id"] if exclure_route(r)}
    gardees = trips[~trips["route_id"].isin(exclues)]
    desservis = set(st[st["trip_id"].isin(set(gardees["trip_id"]))]["stop_id"])
    s = stops[stops["location_type"].fillna("0").isin(["0", "1"])].copy()
    parents = set(stops.loc[stops["stop_id"].isin(desservis), "parent_station"].dropna())
    s = s[s["stop_id"].isin(desservis | parents)]
    s["lat"], s["lon"] = s["stop_lat"].astype(float), s["stop_lon"].astype(float)
    s = s[s["lat"].between(41, 43.2) & s["lon"].between(8, 9.8)]
    x, y = Transformer.from_crs(4326, 2154, always_xy=True).transform(s["lon"].to_numpy(), s["lat"].to_numpy())
    return np.column_stack([x, y])


def lieux_d_arret(univers_codes):
    """Points (Lambert 93) des arrêts retenus et leur groupe à 30 m recalculé sur ces seuls points. Renvoie (xy, groupe, code_commune_ou_None, bilan)."""
    a = pd.read_parquet(da.D / "arrets_communes.parquet")
    a = a[a["code"].notna()]
    hors_local = a["dataset_custom_title"].str.contains(da.RE_HORS_LOCAL)
    figari = (a["resource_id"].astype(int) == ov.RESSOURCE_AGREGAT_PDL) & a["code"].str.startswith(("2A", "2B"))
    g = a[~hors_local & ~figari]
    xy = g[["x", "y"]].to_numpy(float)
    code = g["code"].to_numpy(object)
    bastia = points_gtfs_actuel("via_bastia.zip", lambda r: r.upper().startswith("SCOLAIRE"))
    cfc = points_gtfs_actuel("chemins_de_fer_corse.zip", lambda r: False)
    ajout = np.vstack([bastia, cfc])
    xy_tot = np.vstack([xy, ajout])
    # regroupement à 30 m : composantes connexes
    arbre = cKDTree(xy_tot)
    paires = arbre.query_pairs(REGROUPEMENT, output_type="ndarray")
    n = len(xy_tot)
    _, lab = connected_components(coo_matrix((np.ones(len(paires)), (paires[:, 0], paires[:, 1])), shape=(n, n)), directed=False)
    bilan = {"lignes_export_gardees": int(len(g)), "points_via_bastia": int(len(bastia)), "points_chemins_de_fer": int(len(cfc)), "points_total": int(n), "lieux_distincts": int(lab.max() + 1)}
    return xy_tot, lab, bilan


def charger_contours():
    with gzip.open(da.CONTOURS) as f:
        com = gpd.read_file(f)
    return com[["code", "geometry"]].to_crs(2154).reset_index(drop=True)


def cellules():
    """Centres (Lambert 93), population et commune de chaque carreau habité de la grille 200 m. Renvoie un DataFrame et le bilan du rattachement."""
    g = pd.read_parquet(GRILLE, columns=["idcar_200m", "ind"])
    g = g[g["ind"] > 0].reset_index(drop=True)
    id_ = g["idcar_200m"].str.extract(r"N(\d+)E(\d+)").astype(float)
    xc, yc = id_[1].to_numpy() + 100.0, id_[0].to_numpy() + 100.0
    x, y = Transformer.from_crs(3035, 2154, always_xy=True).transform(xc, yc)
    df = pd.DataFrame({"x": x, "y": y, "ind": g["ind"].to_numpy()})
    com = charger_contours()
    # rattachement par commune : contient le centre, sinon plus proche à moins de 150 m (méthode de da.rattacher_points)
    p = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df["x"], df["y"]), crs=2154)
    j = gpd.sjoin(p[["geometry"]], com, how="left", predicate="within")
    j = j[~j.index.duplicated(keep="first")]
    code = j["code"].reindex(p.index)
    sans = code.isna()
    n_sans = int(sans.sum())
    if n_sans:
        pn = gpd.sjoin_nearest(p.loc[sans, ["geometry"]], com, how="left", max_distance=150, distance_col="d")
        pn = pn[~pn.index.duplicated(keep="first")]
        code.loc[pn.index] = pn["code"].values
    df["code"] = code.values
    bilan = {"carreaux_habites": int(len(df)), "population_totale": float(df["ind"].sum()), "centre_hors_contour": n_sans, "rattaches_par_proximite": int(n_sans - code.isna().sum()),
             "ecartes": int(code.isna().sum()), "population_ecartee": float(df.loc[code.isna().to_numpy(), "ind"].sum())}
    return df[df["code"].notna()].reset_index(drop=True), bilan


def statistiques(x):
    x = np.asarray(x, float)
    return ov.statistiques(x)


def main():
    t0 = time.time()
    d = ov.charger()
    I3, V, c360, communes, idx_corse = d["I3"], d["V"], d["c360"], d["communes"], d["idx_corse"]
    univers = list(I3.index)
    print(f"base chargée ({len(univers)} communes), {time.time() - t0:.0f} s", flush=True)
    xy, lab, bilan_pts = lieux_d_arret(set(univers))
    print("lieux d'arrêt", bilan_pts, f"{time.time() - t0:.0f} s", flush=True)
    cel, bilan_cel = cellules()
    print("carreaux", bilan_cel, f"{time.time() - t0:.0f} s", flush=True)
    arbre = cKDTree(xy)
    dist, _ = arbre.query(cel[["x", "y"]].to_numpy(), k=1)
    cel["dist"] = dist
    tot = cel.groupby("code")["ind"].sum()
    out = pd.DataFrame(index=pd.Index(univers, name="code"))
    out["pop_carreaux"] = tot.reindex(out.index)
    for nom, r in RAYONS.items():
        out[f"pop_desservie_{nom}"] = cel[cel["dist"] <= r].groupby("code")["ind"].sum().reindex(out.index).fillna(0.0)
    # distance médiane pondérée (information)
    # nombre de lieux d'arrêt par commune : groupes à 30 m dont au moins un point est dans la commune (le point est rattaché à sa commune par da.rattacher_points)
    a = pd.read_parquet(da.D / "arrets_communes.parquet")
    a = a[a["code"].notna()]
    hors_local = a["dataset_custom_title"].str.contains(da.RE_HORS_LOCAL)
    figari = (a["resource_id"].astype(int) == ov.RESSOURCE_AGREGAT_PDL) & a["code"].str.startswith(("2A", "2B"))
    g = a[~hors_local & ~figari]
    n_export = len(g)
    # les points ajoutés (Via Bastia, chemins de fer) sont rattachés à leur commune (Corse) avec les contours
    com = charger_contours()
    com_corse = com[com["code"].str.startswith(("2A", "2B"))].reset_index(drop=True)
    pts_ajout = xy[n_export:]
    pa = gpd.GeoDataFrame(geometry=gpd.points_from_xy(pts_ajout[:, 0], pts_ajout[:, 1]), crs=2154)
    j = gpd.sjoin(pa, com_corse, how="left", predicate="within")
    j = j[~j.index.duplicated(keep="first")]
    code_pts = np.concatenate([g["code"].to_numpy(object), j["code"].reindex(pa.index).to_numpy(object)])
    dfp = pd.DataFrame({"code": code_pts, "lieu": lab})
    dfp = dfp[dfp["code"].notna()]
    nb_lieux = dfp.groupby("code")["lieu"].nunique().reindex(out.index).fillna(0).astype(int)
    out["nb_lieux"] = nb_lieux
    out["arret_dans_commune"] = nb_lieux > 0
    sans_pop = out["pop_carreaux"].isna() | (out["pop_carreaux"] <= 0)
    for nom in RAYONS:
        part = 100.0 * out[f"pop_desservie_{nom}"] / out["pop_carreaux"]
        part[sans_pop] = 100.0 * out.loc[sans_pop, "arret_dans_commune"]
        out[f"part_{nom}"] = part.clip(0, 100)
    out["V"] = V.reindex(out.index)
    out["opp3_motorisation_offre"] = out["V"] + out["part_500"]
    out["opp3_motorisation_offre_1km"] = out["V"] + out["part_1000"]
    out["opp3_pop_desservie"] = out["part_500"]
    out["opp3_nb_arrets"] = np.log1p(out["nb_lieux"])
    out["opp3_usage"] = d["opp3"]["usage"].reindex(out.index)
    out["opp3_arret"] = d["opp3"]["arret"].reindex(out.index)
    out["opp3_actuel"] = I3.reindex(out.index)
    out["sans_population"] = sans_pop
    for c in [c for c in out.columns if c not in ("pop_carreaux", "sans_population")]:
        assert out[c].notna().all(), c
    out.to_parquet(SORTIE_PARQUET)
    print(f"écrit {SORTIE_PARQUET}, {time.time() - t0:.0f} s", flush=True)

    cles = ["opp3_motorisation_offre", "opp3_motorisation_offre_1km", "opp3_pop_desservie", "opp3_nb_arrets"]
    corse = out.loc[idx_corse]
    sortie = {"calcule_le": str(datetime.date.today()), "points_arrets": bilan_pts, "grille": bilan_cel, "communes_sans_population": {"france": int(sans_pop.sum()), "corse": int(corse["sans_population"].sum()),
              "codes_corse": [c360[c] for c in corse.index[corse["sans_population"]]]}, "indicateurs": {}}
    for k in cles + ["opp3_usage", "opp3_arret"]:
        sortie["indicateurs"][k] = {"france": statistiques(out[k]), "corse": statistiques(corse[k])}
    for nom in RAYONS:
        sortie["indicateurs"][f"part_{nom}"] = {"france": statistiques(out[f"part_{nom}"]), "corse": statistiques(corse[f"part_{nom}"])}
    sortie["corse"] = {nom: {"code": code, **{k: (float(corse.loc[code, k]) if k != "arret_dans_commune" else bool(corse.loc[code, k]))
                                               for k in ["V", "part_500", "part_1000", "nb_lieux", "arret_dans_commune", "pop_carreaux"] + cles + ["opp3_usage", "opp3_arret", "opp3_actuel"]}}
                       for nom, code in zip(communes, idx_corse)}
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit", SORTIE)


if __name__ == "__main__":
    sys.exit(main())

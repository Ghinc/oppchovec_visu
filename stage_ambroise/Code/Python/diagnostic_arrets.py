"""Phase 1 du diagnostic Opp3 « arrêts » : calcule les chiffres de Données/electre_tri/diagnostic_arrets.json (le rapport diagnostic_arrets.md est écrit par rapport_diagnostic_arrets.py).

Lit (hors dépôt, C:/These/Données2/arrets_transport/) : arrets_communes.parquet (rattacher_arrets_communes.py), grille_densite_2025.xlsx, pan_api_datasets_20261031.json,
gtfs_corse/*.zip et gtfs_corse/analyse_calendriers.json (gtfs_corse.py) ; et le calibrage national (calibrer_electre_tri_france.indicateurs_france).
Ne modifie ni l'indice ni les configurations d'ELECTRE TRI.

Usage : python diagnostic_arrets.py
"""
import gzip
import json
import re
import sys
import time
import warnings
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

import calibrer_electre_tri_france as cf
import construire_electre_tri as ce

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
D = Path("C:/These/Données2/arrets_transport")
CONTOURS = Path("C:/These/Données2/medianes_france/4g/communes-100m.geojson.gz")
APPLI = ce.RACINE / "Code" / "WEB"
SORTIE = ce.DONNEES / "diagnostic_arrets.json"
# flux qui ne sont pas un réseau local de transport en commun : scolaire pur, saisonnier, maritime, aérien, autocars longue distance
RE_HORS_LOCAL = re.compile(r"^Réseau scolaire|Navettes? saisonni|estival|Réseau maritime|Navettes maritimes|Ferries|Bateaux|vols|BlaBlaCar|FlixBus|Brittany", re.I)
RE_SCOLAIRE_SAISONNIER = re.compile(r"scolaire|saisonn|estival|estiv|navette|été", re.I)
SEUILS_GROUPES = [1, 2, 3, 5, 10, 20]


def nom_flux_corse(titre):
    return titre


def rattacher_points(df, com):
    """Rattache des points (colonnes lon, lat) à la commune qui les contient ; à défaut la plus proche à moins de 150 m (contours simplifiés à 100 m)."""
    p = gpd.GeoDataFrame(df.copy(), geometry=gpd.points_from_xy(df["lon"], df["lat"]), crs=4326).to_crs(2154)
    j = gpd.sjoin(p[["geometry"]], com[["code", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated(keep="first")]
    code = j["code"].reindex(p.index)
    sans = code.isna()
    if sans.any():
        pn = gpd.sjoin_nearest(p.loc[sans, ["geometry"]], com[["code", "geometry"]], how="left", max_distance=150, distance_col="d")
        pn = pn[~pn.index.duplicated(keep="first")]
        code.loc[pn.index] = pn["code"].values
    return code


def parts(codes, univers, a):
    """Part des communes de `univers` ayant au moins un arrêt dans `a` (DataFrame avec colonne code)."""
    avec = set(a["code"]) & set(univers)
    return {"communes": len(univers), "avec_arret": len(avec), "part": len(avec) / len(univers)}


def main():
    t0 = time.time()
    I = cf.indicateurs_france(cf.DOSSIER_DEFAUT)
    F = I.dropna()
    univers = list(F.index)
    a = pd.read_parquet(D / "arrets_communes.parquet")
    bilan = json.loads((D / "bilan_rattachement.json").read_text(encoding="utf-8"))
    corse = json.loads((ce.RACINE / "Données" / "Commune_Corse.geojson").read_text(encoding="utf-8"))
    c360 = {f["properties"]["code"]: f["properties"]["nom"] for f in corse["features"]}
    assert len(c360) == 360 and set(c360) <= set(univers)
    res = {"export": {"fichier": "arrets_20260113.csv", "date_export": "2026-01-13", "telecharge_le": "2026-10-31", "bilan": bilan}, "univers": len(univers)}

    # ---- a. part de communes avec au moins un arrêt, nationale, Corse, par classe de densité
    a["local"] = ~a["dataset_custom_title"].str.contains(RE_HORS_LOCAL)
    ng = a[a["code"].isin(univers)].groupby("code")["groupe30"].nunique().reindex(univers).fillna(0).astype(int)
    res["national"] = {"toutes": parts(None, univers, a), "hors_flux_non_locaux": parts(None, univers, a[a["local"]]),
                       "arret_type_0_seulement": parts(None, univers, a[a["location_type"].astype(str).isin(["0", "0.0"])]),
                       "groupes_30m": {str(k): float((ng >= k).mean()) for k in SEUILS_GROUPES}, "nb_groupes_median": float(ng.median()), "nb_groupes_moyen": float(ng.mean())}
    res["national"]["nb_flux"] = {"ressources": int(a["resource_id"].nunique()), "jeux_de_donnees": int(a["dataset_datagouv_id"].nunique())}
    res["national"]["flux_non_locaux_titres"] = sorted(a.loc[~a["local"], "dataset_custom_title"].unique().tolist())
    corse_codes = list(c360)
    ac = a[a["code"].isin(corse_codes)]
    res["corse"] = {"toutes": parts(None, corse_codes, a), "hors_flux_non_locaux": parts(None, corse_codes, a[a["local"]]),
                    "groupes_30m": {str(k): float((ng.reindex(corse_codes) >= k).mean()) for k in SEUILS_GROUPES}}
    metro_hors_corse = [c for c in univers if c not in c360]
    res["metropole_hors_corse"] = {"toutes": parts(None, metro_hors_corse, a)}

    dens = pd.read_excel(D / "grille_densite_2025.xlsx", sheet_name="Maille communale", header=4, dtype={"CODGEO": str})
    dens = dens.set_index("CODGEO")
    res["densite"] = {"communes_sans_densite": int((~pd.Index(univers).isin(dens.index)).sum()), "lignes": []}
    cols = list(dens.columns)
    col_lib7 = next(c for c in cols if c.startswith("LIBDENS7") or ("7" in c and "Libell" in c))
    lib7 = dens.groupby("DENS7")[col_lib7].first().to_dict()
    d7 = dens["DENS7"].reindex(univers)
    avec = pd.Series(univers).isin(set(a["code"])).values
    avec_corse = pd.Series(univers).isin(set(c360)).values
    for k in sorted(d7.dropna().unique()):
        m = (d7 == k).values
        res["densite"]["lignes"].append({"niveau": int(k), "libelle": lib7.get(k, ""), "communes": int(m.sum()), "avec_arret": int((m & avec).sum()), "part": float((m & avec).sum() / m.sum()),
                                         "dont_corse": int((m & avec_corse).sum()), "corse_avec_arret": int((m & avec_corse & avec).sum()),
                                         "groupes_30m_median": float(ng[m].median())})
    m = d7.isna().values
    res["densite"]["sans_classe"] = {"communes": int(m.sum()), "avec_arret": int((m & avec).sum())}
    d3 = dens["DENS"].reindex(univers)
    col_lib3 = next(c for c in cols if c.startswith("LIBDENS") and "AAV" not in c and "7" not in c)
    lib3 = dens.groupby("DENS")[col_lib3].first().to_dict()
    res["densite3"] = [{"niveau": int(k), "libelle": lib3.get(k, ""), "communes": int((d3 == k).sum()), "avec_arret": int(((d3 == k).values & avec).sum()),
                        "part": float(((d3 == k).values & avec).sum() / (d3 == k).sum())} for k in sorted(d3.dropna().unique())]

    # usage national (bonus actuel d'Opp3) : au moins un actif occupé qui va travailler en transports en commun (recensement 2023)
    emp = pd.read_csv("C:/These/Données2/medianes_france/rp2023/base_cc_caract_emp_2023.csv", sep=";", dtype={"CODGEO": str}, usecols=["CODGEO", "P23_ACTOCC15P_COMMUN"]).set_index("CODGEO")
    usage = (pd.to_numeric(emp["P23_ACTOCC15P_COMMUN"], errors="coerce").reindex(univers) > 0).values
    assert not pd.isna(pd.to_numeric(emp["P23_ACTOCC15P_COMMUN"], errors="coerce").reindex(univers)).any()
    res["usage_national"] = {"avec_usager": int(usage.sum()), "part": float(usage.mean()),
                             "croisement": {"usager_et_arret": int((usage & avec).sum()), "usager_sans_arret": int((usage & ~avec).sum()), "arret_sans_usager": int((~usage & avec).sum()),
                                            "ni_l_un_ni_l_autre": int((~usage & ~avec).sum())}}
    for l in res["densite"]["lignes"]:
        m = (d7 == l["niveau"]).values
        l["part_usager"] = float((m & usage).sum() / m.sum())
        l["usager_sans_arret"] = int((m & usage & ~avec).sum())
        l["arret_sans_usager"] = int((m & ~usage & avec).sum())
    # ---- b. flux corses de l'export
    pan = json.loads((D / "pan_api_datasets_20261031.json").read_text(encoding="utf-8"))
    ressources = {r["id"]: (x, r) for x in pan for r in x["resources"]}
    flux = []
    for rid, g in ac.groupby("resource_id"):
        x, r = ressources.get(int(rid), (None, None))
        m = (r or {}).get("metadata") or {}
        flux.append({"resource_id": int(rid), "reseau": g["dataset_custom_title"].iloc[0], "organisation": g["dataset_organisation"].iloc[0], "exploitant": g["agency_name"].iloc[0].split("\t")[0],
                     "fichier": g["resource_title"].iloc[0], "arrets": int(len(g)), "groupes_30m": int(g["groupe30"].nunique()), "communes": int(g["code"].nunique()),
                     "dans_pan_actuel": x is not None, "validite_pan_actuel": [m.get("start_date"), m.get("end_date")] if x else None,
                     "nom_evoque_scolaire_saisonnier": bool(RE_SCOLAIRE_SAISONNIER.search(g["dataset_custom_title"].iloc[0] + " " + g["resource_title"].iloc[0]))})
    res["flux_corse_export"] = sorted(flux, key=lambda f: -f["arrets"])
    # communes clés
    cles = {"2A004": "Ajaccio", "2B033": "Bastia", "2A247": "Porto-Vecchio", "2B134": "L'Île-Rousse", "2B096": "Corte", "2B049": "Calvi", "2A041": "Bonifacio"}
    res["communes_cles"] = {nom: {"code": k, "arrets": int((ac["code"] == k).sum()), "groupes_30m": int(ng.get(k, 0)),
                                  "flux": ac[ac["code"] == k].groupby("dataset_custom_title").size().to_dict()} for k, nom in cles.items()}

    # flux corses du PAN actuel absents de l'export
    rids = set(ac["resource_id"].astype(int))
    absents = []
    for x in pan:
        if x["type"] != "public-transit":
            continue
        cov = json.dumps(x.get("covered_area"), ensure_ascii=False)
        if any(k in cov for k in ("Corse", '"2A"', '"2B"', "Ajaccio", "Bastia")) or "Corse" in x["title"] or "Corsica" in x["title"]:
            for r in x["resources"]:
                if (r.get("format") or "").upper() == "GTFS" and r["id"] not in rids:
                    m = r.get("metadata") or {}
                    absents.append({"reseau": x["title"], "resource_id": r["id"], "fichier": r["title"], "validite": [m.get("start_date"), m.get("end_date")], "mis_a_jour": r.get("updated")})
    res["flux_corse_pan_absents_export"] = absents

    # ---- GTFS corses téléchargés : calendriers, arrêts desservis, communes
    cal = json.loads((D / "gtfs_corse" / "analyse_calendriers.json").read_text(encoding="utf-8"))
    with gzip.open(CONTOURS) as f:
        com = gpd.read_file(f)
    com = com[com["code"].str.startswith(("2A", "2B"))][["code", "nom", "geometry"]].to_crs(2154).reset_index(drop=True)
    lignes = []
    for flux_nom, r in cal.items():
        if "arrets" not in r:
            continue
        s = pd.DataFrame(r["arrets"])
        s = s.dropna(subset=["lat", "lon"]).copy()
        s["lat"], s["lon"] = s["lat"].astype(float), s["lon"].astype(float)
        s = s[(s["lat"].between(41, 43.2)) & (s["lon"].between(8, 9.8))]
        s["code"] = rattacher_points(s, com)
        cal[flux_nom]["arrets"] = s[["stop_id", "nom", "location_type", "desservi", "code"]].to_dict("records")
        lignes.append({"flux": flux_nom, "debut": r["debut"], "fin": r["fin"], "courses": r["courses"], "routes": r["routes"], "types_routes": r["types_routes"],
                       "jours": r["jours"], "arrets_declares": r["arrets_declares"], "arrets_desservis": r["arrets_desservis"],
                       "arrets_en_corse": int(s["code"].notna().sum()), "communes_arrets": int(s["code"].nunique()),
                       "communes_arrets_desservis": int(s.loc[s["desservi"], "code"].nunique()), "lignes_evoquant_scolaire_ou_saisonnier": r["noms_lignes_scolaire_ou_saisonnier"]})
    res["gtfs_corse_telecharges"] = lignes

    # ---- c. croisement usage (bonus actuel) x arrêt, 360 communes
    sc = json.loads((APPLI / "sous_composantes.json").read_text(encoding="utf-8"))
    nom_code = {n: c for c, n in c360.items()}
    assert set(nom_code) == set(sc), (set(nom_code) ^ set(sc))
    usager = {c: sc[n]["Opp3"]["tc"] > 0 for c, n in c360.items()}
    res["usagers_tc"] = int(sum(usager.values()))
    manquants = ["chemins_de_fer_corse", "via_bastia", "navette_corte_restonica", "corsica_linea"]
    stops_man = set()
    for fl in cal:
        if fl in manquants and "arrets" in cal[fl]:
            stops_man |= {s["code"] for s in cal[fl]["arrets"] if s["code"]}
    stops_desservis_tous = set()
    for fl, r in cal.items():
        if "arrets" in r:
            stops_desservis_tous |= {s["code"] for s in r["arrets"] if s["code"] and s["desservi"]}
    variantes = {"export": set(ac["code"]), "export_plus_flux_manquants": set(ac["code"]) | stops_man}
    # variante « desservis » : arrêts desservis des flux actuels téléchargés + arrêts de l'export pour le seul flux inaccessible (Haute-Corse)
    haute_corse = set(ac.loc[ac["resource_id"].astype(int) == 82994, "code"])
    variantes["actuel_desservis"] = stops_desservis_tous | haute_corse
    res["croisement"] = {}
    for nom, S in variantes.items():
        S = S & set(c360)
        cases = {"usager_et_arret": [], "usager_sans_arret": [], "arret_sans_usager": [], "ni_l_un_ni_l_autre": []}
        for c in c360:
            u, s = usager[c], c in S
            cases["usager_et_arret" if u and s else "usager_sans_arret" if u else "arret_sans_usager" if s else "ni_l_un_ni_l_autre"].append(c360[c])
        res["croisement"][nom] = {"effectifs": {k: len(v) for k, v in cases.items()}, "communes": {k: sorted(v) for k, v in cases.items()}, "avec_arret": len(S)}
    # d'où viennent les arrêts des communes « arrêt sans usager » (export) : flux
    sans_usager = [c for c in c360 if c in variantes["export"] and not usager[c]]
    res["arret_sans_usager_flux"] = {c360[c]: sorted(ac.loc[ac["code"] == c, "dataset_custom_title"].unique().tolist()) for c in sans_usager}
    res["arret_sans_usager_nb_arrets_exports"] = {c360[c]: int((ac["code"] == c).sum()) for c in sans_usager}

    # ---- d. faisabilité d'un niveau de desserte : flux GTFS du PAN actuel
    gt = [(x, r) for x in pan for r in x["resources"] if (r.get("format") or "").upper() == "GTFS" and r.get("is_available") and x["type"] == "public-transit"]
    outre_mer = lambda x: any(str(c.get("insee", "")).startswith(("97", "98")) for c in x.get("covered_area", []))
    gt_metro = [(x, r) for x, r in gt if not outre_mer(x)]
    complement = json.loads((D / "tailles_flux_gtfs.json").read_text(encoding="utf-8"))
    taille_de = lambda r: r.get("filesize") or complement.get(str(r["id"]))
    tailles = [taille_de(r) for x, r in gt_metro if taille_de(r)]
    jours = {"mardi 17 novembre 2026": "2026-11-17", "mardi 16 mars 2027": "2027-03-16", "mardi 20 juillet 2027": "2027-07-20", "aujourd'hui (2026-10-31)": "2026-10-31"}
    couv = {}
    for nom, j in jours.items():
        n = 0
        for x, r in gt_metro:
            m = r.get("metadata") or {}
            if m.get("start_date") and m.get("end_date") and m["start_date"] <= j <= m["end_date"]:
                n += 1
        couv[nom] = n
    # débit de traitement : lignes de stop_times par Mo compressé et vitesse de lecture sur les flux corses
    import zipfile
    t1 = time.time()
    lignes_st, octets_zip = 0, 0
    for f in sorted((D / "gtfs_corse").glob("*.zip")):
        z = zipfile.ZipFile(f)
        nom = next((n for n in z.namelist() if n.endswith("stop_times.txt")), None)
        if nom:
            with z.open(nom) as h:
                lignes_st += sum(1 for _ in h) - 1
            octets_zip += f.stat().st_size
    duree = time.time() - t1
    res["faisabilite"] = {"ressources_gtfs": len(gt), "ressources_gtfs_metropole": len(gt_metro), "jeux_de_donnees_metropole": len({x["id"] for x, r in gt_metro}),
                          "avec_taille_connue": len(tailles), "sans_taille": len(gt_metro) - len(tailles), "taille_totale_connue_octets": int(sum(tailles)), "taille_mediane_octets": float(np.median(tailles)), "taille_max_octets": int(max(tailles)),
                          "couverture_du_jour": couv, "stop_times_par_mo_zip_corse": lignes_st / (octets_zip / 1e6), "lecture_lignes_par_s": lignes_st / duree, "lignes_stop_times_corse": lignes_st,
                          "avec_validite": sum(1 for x, r in gt_metro if (r.get("metadata") or {}).get("start_date")),
                          "modes": {}}
    modes = {}
    for x, r in gt_metro:
        for m in (r.get("metadata") or {}).get("modes") or ["inconnu"]:
            modes[m] = modes.get(m, 0) + 1
    res["faisabilite"]["modes"] = modes
    res["versions_corse"] = json.loads((D / "gtfs_corse" / "analyse_versions.json").read_text(encoding="utf-8"))
    SORTIE.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    print(f"écrit {SORTIE} ({time.time() - t0:.0f} s)")
    for k in ("national", "corse", "metropole_hors_corse"):
        print(k, {a_: b_ for a_, b_ in res[k].items() if a_ in ("toutes", "hors_flux_non_locaux", "groupes_30m")})
    print({k: v["effectifs"] for k, v in res["croisement"].items()})
    print(res["faisabilite"])


if __name__ == "__main__":
    main()

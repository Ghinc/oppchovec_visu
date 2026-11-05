"""
Variantes d'Opp3 pour l'analyse de sensibilité (ELECTRE TRI) : « usage » et « arrêt ». Ne touche ni l'indice de l'application ni son Opp3.

  Opp3 actuel (appli)  = V + 100 x [au moins un actif de la commune va travailler en transports en commun] + 100 x [réseau de bus urbain] (4 communes corses)
  opp3_usage           = V + 100 x [au moins un actif en transports en commun]                 (indice d'origine, sans le bonus « bus urbain »)
  opp3_arret           = V + 100 x [au moins un arrêt desservi sur la commune]                 (Corse : export des arrêts complété par Via Bastia et les chemins de fer de la Corse)
  opp3_arret_export    = idem, mais la Corse n'a que les arrêts de l'export du 13 janvier 2026 (variante de sensibilité)

V (part des ménages ayant au moins une voiture, en %) est calculé séparément par commune à partir du recensement 2023 (P23_RP_VOIT1P / P23_RP) ; le script vérifie que
Opp3 actuel = V + 100 x tc + 100 x bus pour les 34 740 communes de métropole, donc que V est bien disponible séparément.

Arrêt défini comme en phase 1 (Données/electre_tri/diagnostic_arrets.md), avec les décisions validées :
  - export « Arrêts de transport en France » du 13 janvier 2026 (location_type 0 ou 1), arrêt compté pour la commune qui le contient ;
  - exclus partout : flux scolaires purs, saisonniers, maritimes, aériens, autocars longue distance (RE_HORS_LOCAL de diagnostic_arrets.py), et l'arrêt d'aéroport de l'agrégat des
    Pays de la Loire situé en Corse (resource 79818) ;
  - Corse, variante principale : on ajoute les fichiers actuels de Via Bastia (arrêts desservis par au moins une ligne qui n'est pas « Scola ») et des chemins de fer de la Corse.

Profils : mêmes populations et même méthode que profils_france.json (communes de métropole qui ont la valeur, numpy.quantile type 7).
Poids de Betti : mêmes formules que poids_betti.py (Corse : 360 communes, min-max ; France : 34 689 communes, percentiles 1-99).

Écrit Données/electre_tri/opp3_variantes.json, lu par construire_electre_tri.py (profils, seuils, poids et décalage d'Opp3 par commune corse de chaque configuration « Opp3 »).

Usage (depuis stage_ambroise/Code/Python/) :  python opp3_variantes.py
"""
import datetime
import gzip
import json
import sys
import zipfile
import warnings

import geopandas as gpd
import numpy as np
import pandas as pd

import calibrer_electre_tri_france as cf
import construire_electre_tri as ce
import diagnostic_arrets as da
import poids_betti as pb

warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
GTFS = da.D / "gtfs_corse"
RP = "C:/These/Données2/medianes_france/rp2023/"
SORTIE = ce.DONNEES / "opp3_variantes.json"
VARIANTES_OFFRE = {"offre": "opp3_motorisation_offre", "offre_1km": "opp3_motorisation_offre_1km", "pop_desservie": "opp3_pop_desservie", "nb_arrets": "opp3_nb_arrets"}   # opp3_offre.py, lancé avant
PARQUET_OFFRE = da.D / "opp3_offre_communes.parquet"
BUS_CORSE = {"2A004", "2B033", "2A247", "2B134"}                 # Ajaccio, Bastia, Porto-Vecchio, L'Île-Rousse (appli actuelle)
RESSOURCE_AGREGAT_PDL = 79818
QUANTILES = {"q1": 25, "mediane": 50, "q3": 75, "p10": 10, "p20": 20, "p80": 80, "p90": 90}
LIBELLES = {
    "usage": ("Opp3 : usage", "Opp3 = V + 100 x [au moins un actif en transports en commun] : l'indice d'origine, sans le bonus « réseau de bus urbain » (qui n'existe qu'en Corse)."),
    "arret": ("Opp3 : arrêt (analyse de sensibilité)", "Opp3 = V + 100 x [au moins un arrêt desservi sur la commune], sans le bonus « réseau de bus urbain ». Corse : export des arrêts du 13 janvier 2026 complété par les "
                                                       "fichiers actuels de Via Bastia et des chemins de fer de la Corse ; France hors Corse : export seul. Flux scolaires, saisonniers, maritimes, aériens et autocars longue distance exclus."),
    "offre": ("Opp3 : offre de transport (500 m)", "Opp3 = V + 100 x [part de la population à moins de 500 m d'un lieu d'arrêt] (grille Filosofi 200 m, lieux d'arrêt de `opp3_arret`), sans le bonus « réseau de bus urbain ». "
                                                  "Variante principale de l'offre de transport (opp3_offre.py)."),
    "offre_1km": ("Opp3 : offre de transport (1 km)", "Comme « offre », avec un rayon de 1 km (variante de sensibilité)."),
    "pop_desservie": ("Opp3 : population desservie seule", "Opp3 = 100 x [part de la population à moins de 500 m d'un lieu d'arrêt], sans la motorisation (comparaison)."),
    "nb_arrets": ("Opp3 : nombre de lieux d'arrêt", "Opp3 = ln(1 + nombre de lieux d'arrêt de la commune) (comparaison)."),
    "arret_export": ("Opp3 : arrêt, export seul", "Comme « arrêt », mais la Corse n'a que les arrêts de l'export du 13 janvier 2026 (variante de sensibilité)."),
}


def arrets_gtfs_actuel(nom_zip, com, exclure_route):
    """Arrêts (type 0, plus les gares-mères des arrêts desservis) desservis par au moins une course d'une ligne retenue, rattachés à leur commune. Renvoie (codes, nombres)."""
    z = zipfile.ZipFile(GTFS / nom_zip)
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
    s["code"] = da.rattacher_points(s, com)
    nb = {"arrets_declares": int(len(stops)), "lignes_exclues": sorted(exclues), "arrets_retenus": int(len(s)), "arrets_hors_commune": int(s["code"].isna().sum()),
          "communes": int(s["code"].nunique())}
    return set(s["code"].dropna()), nb


def drapeaux_arrets(univers, c360):
    """Ensembles de codes communaux avec au moins un arrêt : export filtré (partout), export + compléments (Corse). Renvoie aussi les chiffres de la sélection."""
    a = pd.read_parquet(da.D / "arrets_communes.parquet")
    a = a[a["code"].notna()]
    n0 = len(a)
    hors_local = a["dataset_custom_title"].str.contains(da.RE_HORS_LOCAL)
    figari = (a["resource_id"].astype(int) == RESSOURCE_AGREGAT_PDL) & a["code"].str.startswith(("2A", "2B"))
    garde = a[~hors_local & ~figari]
    export = set(garde["code"])
    sans_filtre = set(a["code"])
    bilan = {"lignes_avec_commune": int(n0), "lignes_flux_hors_local": int(hors_local.sum()), "lignes_agregat_pays_de_la_loire_en_corse": int(figari.sum()), "lignes_gardees": int(len(garde)),
             "communes_export_sans_filtre": len(sans_filtre & set(univers)), "communes_export_filtre": len(export & set(univers)),
             "flux_exclus": sorted(a.loc[hors_local, "dataset_custom_title"].unique().tolist())}
    with gzip.open(da.CONTOURS) as f:
        com = gpd.read_file(f)
    com = com[com["code"].str.startswith(("2A", "2B"))][["code", "nom", "geometry"]].to_crs(2154).reset_index(drop=True)
    bastia, nb_b = arrets_gtfs_actuel("via_bastia.zip", com, lambda r: r.upper().startswith("SCOLAIRE"))
    cfc, nb_c = arrets_gtfs_actuel("chemins_de_fer_corse.zip", com, lambda r: False)
    bilan["via_bastia"], bilan["chemins_de_fer_corse"] = nb_b, nb_c
    corse_export = export & set(c360)
    corse_complet = corse_export | (bastia & set(c360)) | (cfc & set(c360))
    bilan["corse"] = {"export_filtre": len(corse_export), "complete": len(corse_complet), "ajoutees_par_via_bastia": sorted(c360[c] for c in (bastia & set(c360)) - corse_export),
                      "ajoutees_par_les_chemins_de_fer": sorted(c360[c] for c in (cfc & set(c360)) - corse_export), "communes_via_bastia": sorted(c360[c] for c in bastia & set(c360)),
                      "communes_chemins_de_fer": sorted(c360[c] for c in cfc & set(c360))}
    return export, corse_complet, bilan


def quantiles(x):
    x = np.asarray(x, float)
    return {k: float(np.percentile(x, v)) if k not in ("q1", "mediane", "q3") else float(np.quantile(x, v / 100)) for k, v in QUANTILES.items()}


def statistiques(x):
    x = np.asarray(x, float)
    q = quantiles(x)
    return {"n": int(len(x)), "moyenne": float(x.mean()), "ecart_type": float(x.std()), "min": float(x.min()), "max": float(x.max()), **q, "iqr": q["q3"] - q["q1"]}


def seuils_et_separation(st):
    """Seuils de p20_50_80 (q = 0,10 iqr, p = 0,30 iqr, constants) et condition de séparation sur les profils (p20, médiane, p80) d'Opp3."""
    prof = [st["p20"], st["mediane"], st["p80"]]
    q, p = ce.Q_FRAC * st["iqr"], max(ce.P_FRAC * st["iqr"], ce.Q_FRAC * st["iqr"] + 1e-9)
    marges = [prof[h + 1] - p - (prof[h] + p) for h in range(2)]
    return {"profils": prof, "q": q, "p": p, "marges_separation": marges, "violations": [h + 1 for h, m in enumerate(marges) if m < -ce.TOLERANCE]}


def charger():
    """Opp3 de chaque variante pour les 34 740 communes de métropole, V et drapeaux, vérifications. Renvoie un dictionnaire (utilisé aussi par le calibrage et l'analyse)."""
    I = cf.indicateurs_france(cf.DOSSIER_DEFAUT)
    F = I.dropna()
    univers = list(F.index)
    corse = json.loads((ce.RACINE / "Données" / "Commune_Corse.geojson").read_text(encoding="utf-8"))
    c360 = {f["properties"]["code"]: f["properties"]["nom"] for f in corse["features"]}
    sc = json.loads((ce.WEB / "sous_composantes.json").read_text(encoding="utf-8"))
    communes, g_corse = ce.charger_communes()
    assert len(c360) == 360 and set(c360.values()) == set(communes) == set(sc)

    # Opp3 national complet (34 740 communes de métropole, population des quartiles de profils_france.json) : Opp3 actuel, V et tc recalculés depuis le recensement
    M = cf.Path(cf.DOSSIER_DEFAUT) / "medianes_france" / "resultats"
    I3 = pd.read_csv(M / "indicateurs_communes_france.csv", index_col=0, dtype={0: str})
    I3 = I3[~I3.index.str.startswith(("97", "98"))]["Opp3"].dropna()
    lg = pd.read_csv(RP + "base_cc_logement_2023.csv", sep=";", dtype={"CODGEO": str}, usecols=["CODGEO", "P23_RP", "P23_RP_VOIT1P"]).set_index("CODGEO")
    emp = pd.read_csv(RP + "base_cc_caract_emp_2023.csv", sep=";", dtype={"CODGEO": str}, usecols=["CODGEO", "P23_ACTOCC15P_COMMUN"]).set_index("CODGEO")
    V = (100 * pd.to_numeric(lg["P23_RP_VOIT1P"], errors="coerce") / pd.to_numeric(lg["P23_RP"], errors="coerce")).reindex(I3.index)
    tc = ((pd.to_numeric(emp["P23_ACTOCC15P_COMMUN"], errors="coerce").reindex(I3.index) > 0) * 100.0)
    assert V.notna().all() and tc.notna().all(), "V ou le drapeau transports en commun manque pour certaines communes"
    bus = pd.Series(100.0 * I3.index.isin(list(BUS_CORSE)), index=I3.index)
    ecart_v = float((I3 - tc - bus - V).abs().max())
    assert ecart_v < 1e-9, ecart_v                                   # Opp3 national = V + tc + bus : V est disponible séparément
    # l'appli (data_scores_0_10.json et sous_composantes.json) retombe sur les mêmes valeurs pour la Corse
    nom_de = c360
    for i, nom in enumerate(communes):
        code = next(c for c, n in nom_de.items() if n == nom)
        s = sc[nom]["Opp3"]
        assert abs(g_corse[i, ce.INDICATEURS.index("Opp3")] - (s["voiture"] + (100.0 if s["tc"] > 0 else 0.0) + 100.0 * s["bus"])) < 1e-9, nom
        assert abs(I3[code] - g_corse[i, ce.INDICATEURS.index("Opp3")]) < 1e-9, nom
        assert abs(V[code] - s["voiture"]) < 1e-9, nom
    bus_appli = sorted(n for n, v in sc.items() if v["Opp3"]["bus"] > 0)
    assert sorted(c360[c] for c in BUS_CORSE) == bus_appli, bus_appli

    export, complet, bilan = drapeaux_arrets(I3.index, c360)
    corse_codes = set(c360)
    arret = {"arret": pd.Series([(c in complet) if c in corse_codes else (c in export) for c in I3.index], index=I3.index),
             "arret_export": pd.Series([(c in export) for c in I3.index], index=I3.index)}
    opp3 = {"actuel": I3, "usage": V + tc, "arret": V + 100.0 * arret["arret"], "arret_export": V + 100.0 * arret["arret_export"]}
    if PARQUET_OFFRE.exists():                                      # variantes « offre de transport » (opp3_offre.py)
        offre = pd.read_parquet(PARQUET_OFFRE)
        for k, col in VARIANTES_OFFRE.items():
            opp3[k] = offre[col].reindex(I3.index)
    for k, s in opp3.items():
        assert s.notna().all() and (s >= 0).all() and (s <= 300).all(), k

    idx_corse = [next(c for c, n in nom_de.items() if n == nom) for nom in communes]        # codes dans l'ordre alphabétique des noms (ordre de g_corse)
    return {"F": F, "univers": univers, "c360": c360, "sc": sc, "communes": communes, "g_corse": g_corse, "I3": I3, "V": V, "tc": tc, "bus": bus, "ecart_v": ecart_v, "bus_appli": bus_appli,
            "bilan": bilan, "arret": arret, "opp3": opp3, "idx_corse": idx_corse}


def main():
    d = charger()
    F, c360, communes, g_corse, I3, V, tc, bus_appli, ecart_v = d["F"], d["c360"], d["communes"], d["g_corse"], d["I3"], d["V"], d["tc"], d["bus_appli"], d["ecart_v"]
    bilan, arret, opp3, idx_corse, univers = d["bilan"], d["arret"], d["opp3"], d["idx_corse"], d["univers"]
    j3 = ce.INDICATEURS.index("Opp3")
    sortie = {"calcule_le": str(datetime.date.today()), "description": "Variantes d'Opp3 pour l'analyse de sensibilité d'ELECTRE TRI (opp3_variantes.py). Ne modifie ni l'indice ni l'Opp3 de l'appli.",
              "export_arrets": "Arrêts de transport en France, export du 13 janvier 2026 (ressource 81333), téléchargé le 31 octobre 2026 ; fichiers actuels de Via Bastia (ressource 83962) et des chemins de fer de la Corse (ressource 83882), téléchargés le 31 octobre 2026",
              "verification_v": {"communes": int(len(I3)), "ecart_max_opp3_moins_v_tc_bus": ecart_v, "formule_v": "100 x P23_RP_VOIT1P / P23_RP (INSEE, recensement 2023, base_cc_logement_2023)",
                                 "formule_tc": "100 x [P23_ACTOCC15P_COMMUN > 0] (base_cc_caract_emp_2023)"},
              "bilan_arrets": bilan, "communes_avec_bonus_bus": bus_appli, "variantes": {}}
    G_france = F.to_numpy(float)
    for k in ("actuel", "usage", "arret", "arret_export") + tuple(k for k in VARIANTES_OFFRE if k in opp3):
        st_france = statistiques(opp3[k].to_numpy())                            # population des profils : les 34 740 communes de métropole
        val_corse = opp3[k].reindex(idx_corse).to_numpy()
        entree = {"france": st_france, "corse": statistiques(val_corse), "seuils_p20_50_80": seuils_et_separation(st_france),
                  "quartiles_et_percentiles": {q: st_france[q] for q in QUANTILES}}
        if k != "actuel":
            if k in VARIANTES_OFFRE:
                entree["part_drapeau"] = None                       # pas un drapeau : part de la population desservie, continue
            else:
                entree["part_drapeau"] = {"france": float(((opp3[k] - V) > 50).mean()), "corse": float(((opp3[k].reindex(idx_corse) - V.reindex(idx_corse)) > 50).mean())}
            lib, desc = LIBELLES[k]
            entree.update({"libelle": lib, "description": desc})
            delta = val_corse - g_corse[:, j3]
            if k not in VARIANTES_OFFRE:
                assert np.abs(delta / 100 - np.round(delta / 100)).max() < 1e-9, "les décalages sont des multiples de 100"
                delta = 100.0 * np.round(delta / 100)        # exacts (le bruit de 1e-14 des différences de flottants est écarté)
            entree["delta"] = {n: float(d) for n, d in zip(communes, delta) if abs(d) > 1e-12}
            # Betti : Corse (360 communes, min-max) et France (34 689 communes, percentiles 1-99), Opp3 remplacé par la variante
            gc = g_corse.copy()
            gc[:, j3] = val_corse
            gf = G_france.copy()
            gf[:, j3] = opp3[k].reindex(F.index).to_numpy()
            sort = {}
            for cle, g, norm in (("betti_corse", gc, pb.normaliser_minmax), ("betti_france_p1p99", gf, pb.normaliser_p1p99)):
                N, bornes = norm(g)
                b = pb.betti(pb.scores_dimension(N))
                sort[cle] = {"libelle": pb.LIBELLES[cle], "communes": int(g.shape[0]), "normalisation": "min-max" if norm is pb.normaliser_minmax else "percentiles 1 et 99",
                             "bornes_opp3": [bornes["bas"][j3], bornes["haut"][j3]], **b, "dimensions": pb.DIMS, "poids_indicateurs": pb.poids_indicateurs(b["pk"])}
            entree["poids"] = sort
        sortie["variantes"][k] = entree
    # contrôle : avec l'Opp3 actuel, les deux calculs de Betti retombent sur poids_betti.json
    ref = json.loads((ce.DONNEES / "poids_betti.json").read_text(encoding="utf-8"))
    gc, gf = g_corse.copy(), G_france.copy()
    for cle, g, norm in (("betti_corse", gc, pb.normaliser_minmax), ("betti_france_p1p99", gf, pb.normaliser_p1p99)):
        pk = pb.betti(pb.scores_dimension(norm(g)[0]))["pk"]
        assert np.allclose(pk, ref[cle]["pk"], atol=1e-12), (cle, pk, ref[cle]["pk"])
    sortie["controle_betti_actuel"] = "avec l'Opp3 actuel, les poids de Betti recalculés ici retombent sur ceux de poids_betti.json (à 1e-12)"
    # fiche par commune corse
    sortie["corse"] = {nom: {"code": code, "V": float(V[code]), "tc": bool(tc[code] > 0), "bus": bool(code in BUS_CORSE), "arret_export": bool(arret["arret_export"][code]), "arret": bool(arret["arret"][code]),
                             **{f"opp3_{k}": float(opp3[k][code]) for k in ("actuel", "usage", "arret", "arret_export") + tuple(k for k in VARIANTES_OFFRE if k in opp3)}}
                       for nom, code in zip(communes, idx_corse)}
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit", SORTIE)
    print(f"V séparé : écart max {ecart_v:.2e} sur {len(I3)} communes ; bonus bus : {bus_appli}")
    print("arrêt, communes de France avec un arrêt (calibrage) :", int(arret["arret_export"].reindex(univers).sum()), "(export filtré) ;", "Corse export", bilan["corse"]["export_filtre"], "complété", bilan["corse"]["complete"])
    for k, e in sortie["variantes"].items():
        print(f"{k:<14} part du drapeau France {100 * (e.get('part_drapeau') or {'france': float('nan')})['france']:.1f} % ; p20/med/p80 {[round(x, 1) for x in e['seuils_p20_50_80']['profils']]} ; "
              f"violations {e['seuils_p20_50_80']['violations']}" + (f" ; Betti Corse {[round(x, 4) for x in e['poids']['betti_corse']['pk']]}" if "poids" in e else ""))


if __name__ == "__main__":
    sys.exit(main())

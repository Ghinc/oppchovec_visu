"""
Construit les 10 indicateurs de l'indice courant « v2 » à partir de sources officielles de millésimes homogènes (2023 à 2025), commune par commune, et les écrit dans
Données/indice_v2/sources_indice_v2.json (fichier versionné : composantes brutes de chaque indicateur, avec la provenance de chaque source).

Remplace l'indice « v1 » (millésimes 2020-2024, dont plusieurs sources inconnues : voir RAPPORT_AUDIT_SOURCES_INDICE_COURANT) ; l'ancien reste reconstructible (archive_indice_v1.py).

Indicateurs (mêmes définitions que la v1 sauf mention) :
  Opp1  niveau de diplôme moyen (7 niveaux) des 18 ans et plus non scolarisés ; recensement 2023, base communale « Diplômes - Formation » ; 15-17 ans non scolarisés retirés du niveau 1.
  Opp2  diversité sociale = (nuit + jour) / 2, chacune = 1 - Theil / ln n (plus haut = plus diversifié) ; nuit : 8 catégories socioprofessionnelles des habitants de 15 ans et plus ; jour : 6 groupes d'actifs occupés à leur commune de travail (fichier Mobilités professionnelles) + retraités à leur commune de résidence ; recensement 2023, base « Évolution et structure de la population ».
  Opp3  (v + g + h) / 3 (article European Planning Studies, tableau 1 ; opp3_acces.py) : v = part des ménages avec au moins une voiture (base « Logement 2023 ») ;
        g = 1 si la commune a au moins un arrêt de car interurbain ou une gare desservie (Données/opp3_acces_corse.json, construire_opp3_acces.py) ; h = 1 pour Ajaccio, Bastia,
        Porto-Vecchio et L'Île-Rousse (réseaux de bus urbains réguliers). Entre 0 et 1.
        Jusqu'en novembre 2026 : % voiture + 100 si au moins un actif occupé va travailler en transports en commun + 100 pour les 4 villes (étiquette Git these-v1).
  Opp4  (4G + débit >= 30 Mbit/s + fibre) / 3, en % : 4G = population couverte par au moins un opérateur (ARCEP T4 2024 x grille INSEE de 200 m) ; débit et fibre = locaux éligibles
        (ARCEP « Ma connexion internet » T4 2024, offres filaires).
  Cho1  exp(- part de la population municipale vivant en quartier prioritaire), part entre 0 et 1, 1 sans quartier (article European Planning Studies, tableau 1 ; cho1_part.py) ;
        INSEE, population municipale en QPV 2024 au 1er janvier 2020 (publiée en 2025) / population municipale 2020 (séries historiques de population).
        Jusqu'en novembre 2026 : -log(nombre de personnes en QPV), 0 sans quartier (étiquette Git these-v1).
  Cho2  % de Français de 18 ans et plus (proxy des personnes ayant le droit de vote) parmi la population de 16 ans et plus (personnes en âge de travailler), définition du guide
        BRRISE (Bourdeau-Lepage, 2020) ; étrangers de 18-24 ans estimés selon la structure d'âge de la commune (cho2_droit_de_vote.py) ; recensement 2023, tables NAT1 et POP1.
        Jusqu'en novembre 2026 : 100 - étrangers de 18 ans et plus (facteur 0,7) / population totale (étiquette Git indice-courant-v2-cho2-pop-totale).
  Vec1  revenu fiscal moyen par foyer fiscal (DGFiP, IRCOM revenus 2024) ; communes sous secret statistique : moyenne du département.
  Vec2  (exp(-personnes par pièce) + part de maisons) / 2 ; recensement 2023, base « Logement ». Personnes par pièce = personnes des ménages / pièces des résidences principales ;
        maisons = part des résidences principales de type maison. La v1 avait un terme de confort (salle de bain + chauffage)/2 (poids 1/3) qui ne reposait sur aucune donnée mesurée :
        le chauffage valait 1 pour toutes les communes, et la salle de bain (baignoire ou douche et WC) n'est plus publiée par commune dans le recensement 2023 (cellules « nd »). Ce terme
        étant (quasi) constant, le retirer ne change pas les scores normalisés (transformation affine) mais retire une donnée sans source.
  Vec3  stabilité de l'emploi : chômeurs 0, autres contrats 0,5, CDI-fonctionnaires et non-salariés 1. Le recensement 2023 ne distingue plus CDD, intérim, emplois aidés et apprentis (une seule
        catégorie « autre contrat ») : elles sont regroupées au poids moyen 0,5 (0,25 ; 0,5 ; 0,75 en v1). Simulé sur 2021, ce regroupement donne une corrélation de 0,98 avec l'ancien calcul.
  Vec4  nombre d'équipements de la BPE 2024 accessibles en 20 minutes en voiture (OSRM) : inchangé, déjà de 2024.

Usage (depuis stage_ambroise/Code/Python/) :
    python construire_indice_v2.py "C:/These/Données2/indice_v2_sources"
Contenu attendu du dossier : voir son LISEZ_MOI.md.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from calculer_diversite_jour import effectifs_jour
from cho1_part import table_cho1_2020
from opp3_acces import H_CORSE, detail_corse, opp3
from cho2_droit_de_vote import cho2, effectifs_nat1_large, effectifs_pop1_large
from construire_serie_temporelle import indicateur_revenu_fiscal, opp2_nuit_jour

RACINE = Path(__file__).resolve().parents[2]
GEOJSON = RACINE / "Données" / "Commune_Corse.geojson"
SORTIE = RACINE / "Données" / "indice_v2" / "sources_indice_v2.json"
NIVEAUX = {"DIPLMIN": 1, "BEPC": 2, "CAPBEP": 3, "BAC": 4, "SUP2": 5, "SUP34": 6, "SUP5": 7}


def lire(chemin, **kw):
    d = pd.read_csv(chemin, sep=";", dtype={"CODGEO": str}, **kw).set_index("CODGEO")
    for col in d.columns:
        if col != "LIBGEO":
            d[col] = pd.to_numeric(d[col], errors="coerce")       # cellules non diffusées (« s », « ns ») -> NaN
    return d


def indicateurs(dossier):
    dossier = Path(dossier)
    noms = {f["properties"]["code"]: f["properties"]["nom"] for f in json.loads(GEOJSON.read_text(encoding="utf-8"))["features"]}
    codes = list(noms)
    rp = dossier / "rp2023"
    sortie = {c: {"code": c} for c in codes}

    def ajouter(nom, serie_ou_df):
        for c in codes:
            v = serie_ou_df.loc[c]
            sortie[c][nom] = {k: float(x) for k, x in v.items()} if isinstance(v, pd.Series) else float(v)

    # --- Opp1 : diplôme (base communale 2023, mêmes colonnes qu'avant)
    d = lire(rp / "base_cc_diplomes_formation_2023.csv").reindex(codes)
    eff = pd.DataFrame({n: d[f"P23_NSCOL15P_{k}"] for k, n in NIVEAUX.items()})
    if (eff.sum(axis=1) - d["P23_NSCOL15P"]).abs().max() > 1e-3:
        sys.exit("Opp1 : la somme des 7 niveaux n'est pas le total des 15 ans et plus non scolarisés")
    retire = (d["P23_POP1517"] - d["P23_SCOL1517"]).clip(lower=0).clip(upper=eff[1])
    eff[1] = eff[1] - retire
    opp1 = (eff * eff.columns.to_numpy()).sum(axis=1) / eff.sum(axis=1)
    for c in codes:
        sortie[c]["Opp1"] = {"valeur": float(opp1[c]), "retire_15_17": float(retire[c]), **{f"niveau{n}": float(eff.loc[c, n]) for n in eff.columns}}

    # --- Opp2 : Theil sur les 8 catégories socioprofessionnelles
    d = lire(rp / "base_cc_evol_struct_pop_2023.csv").reindex(codes)
    cs = [c for c in d.columns if c.startswith("C23_POP15P_STAT_GSEC")]
    if len(cs) != 8:
        sys.exit(f"Opp2 : 8 catégories attendues, trouvé {cs}")
    x = d[cs].astype(float)
    x.columns = [f"cs{i}" for i in range(1, 9)]
    xj = effectifs_jour(dossier, codes, x["cs7"])                       # présents de jour : actifs occupés à leur commune de travail + retraités
    valeur, comp = opp2_nuit_jour(x, xj)                                 # 0 = tout dans une catégorie, 1 = répartition parfaitement équilibrée
    for c in codes:
        sortie[c]["Opp2"] = {"valeur": float(valeur[c]), **{k: float(v) for k, v in comp.loc[c].items()}}

    # --- Opp3 (voiture, accès au train ou au car, bus régulier) et Vec2 (logement) : base Logement 2023, arrêts de transport (opp3_acces_corse.json)
    lg = lire(rp / "base_cc_logement_2023.csv").reindex(codes)
    voiture = 100 * lg["P23_RP_VOIT1P"] / lg["P23_RP"]
    acces = detail_corse()["communes"]
    for c in codes:
        a, h = acces[c], int(c in H_CORSE)
        sortie[c]["Opp3"] = {"valeur": float(opp3(voiture[c], a["g"], h)), "voiture": float(voiture[c]), "g": a["g"], "bus": h,
                             "arrets_car": a["arrets_car_2A"] + a["arrets_car_2B"], "gares": a["gares"]}
    ppp = lg["P23_PMEN"] / lg["P23_NBPI_RP"]
    maisons = lg["P23_RPMAISON"] / lg["P23_RP"]
    for c in codes:
        sortie[c]["Vec2"] = {"valeur": float((math.exp(-ppp[c]) + maisons[c]) / 2), "pers_piece": float(ppp[c]), "maisons": float(maisons[c]),
                             "residences_principales": float(lg.loc[c, "P23_RP"])}

    # --- Vec3 : stabilité de l'emploi (3 catégories en 2023)
    ce = lire(rp / "base_cc_caract_emp_2023.csv").reindex(codes)
    ac = lire(rp / "base_cc_emploi_pop_active_2023.csv").reindex(codes)
    autre_h = next(k for k in ce.columns if k.startswith("(P23_HSAL15P_CDD)"))
    autre_f = next(k for k in ce.columns if k.startswith("(P23_FSAL15P_CDD)"))
    chom = ac["P23_CHOM1564"]
    stable = ce["P23_HSAL15P_CDI"] + ce["P23_FSAL15P_CDI"] + ce["P23_NSAL15P"]
    autres = ce[autre_h] + ce[autre_f]
    tot = chom + stable + autres
    for c in codes:
        sortie[c]["Vec3"] = {"valeur": float((0.5 * autres[c] + stable[c]) / tot[c]), "chomeur": float(chom[c]), "autres": float(autres[c]), "stable": float(stable[c])}

    # --- Cho2 : Français de 18 ans et plus parmi les 16 ans et plus (cho2_droit_de_vote.py)
    pop = lire(rp / "TD_POP1_2023.csv").reindex(codes)
    nat = lire(rp / "TD_NAT1_2023.csv").reindex(codes)
    total = pop.drop(columns=["LIBGEO"]).astype(float).sum(axis=1)
    c2 = cho2(**effectifs_pop1_large(pop), **effectifs_nat1_large(nat))
    if c2["plafond_utilise"].any():
        print("ATTENTION Cho2 > 100 avant plafond (données à vérifier) :", ", ".join(noms[c] for c in c2.index[c2["plafond_utilise"]]))
    for c in codes:
        sortie[c]["Cho2"] = {"valeur": float(c2.loc[c, "valeur"]), "population": float(total[c]),
                             **{k: float(c2.loc[c, k]) for k in ["pop_16_plus", "pop_18_plus", "pop_15_24", "pop_18_24", "etrangers_15_24", "etrangers_25_plus",
                                                                  "etrangers_18_plus", "francais_18_plus", "etrangers_18_plus_min", "etrangers_18_plus_max"]}}

    # --- Opp4 : 4G, débit, fibre
    deb = pd.read_csv(dossier / "arcep_2024_T4" / "commune_debit_filaire.csv", sep=";", dtype={"code_insee": str}).set_index("code_insee")
    tec = pd.read_csv(dossier / "arcep_2024_T4" / "commune_techno.csv", sep=";", dtype={"code_insee": str}).set_index("code_insee")
    g4 = json.loads((dossier / "couverture_4g" / "couverture4g_2024_T4.json").read_text(encoding="utf-8"))["communes"]
    for c in codes:
        a = float(g4[noms[c]]["part_population_couverte_4g_pct"]["au_moins_un"])
        b = 100 * float(deb.loc[c, "elig_thd30"]) / float(deb.loc[c, "nbr"])
        f = 100 * float(tec.loc[c, "elig_ftth"]) / float(tec.loc[c, "nbr"])
        sortie[c]["Opp4"] = {"valeur": (a + b + f) / 3, "g4": a, "debit": b, "fibre": f}

    # --- Cho1 : quartiers prioritaires
    t = table_cho1_2020(dossier)
    for c in codes:
        r = t.loc[c]
        sortie[c]["Cho1"] = {"valeur": float(r.Cho1), "part_qpv": float(r.part_qpv), "personnes_qpv": float(r.personnes_qpv), "population_2020": float(r.population)}

    # --- Vec1 : revenu fiscal moyen par foyer fiscal (IRCOM)
    moy, moy_dep, comp = indicateur_revenu_fiscal(dossier / "ircom_2024")
    for c in codes:
        propre = not pd.isna(moy.get(c))
        sortie[c]["Vec1"] = {"valeur": float(moy[c]) if propre else float(moy_dep[c[:2]]), "foyers": float(comp.loc[c, "nb_foyers"]),
                             "revenu_fiscal": float(comp.loc[c, "revenu_fiscal"]), "departemental": not propre}

    # --- Vec4 : services à 20 minutes (BPE 2024, inchangé)
    v4 = pd.read_csv(dossier / "vec4_bpe2024" / "services_accessibles_20min_local.csv").set_index("code_commune")["nb_services_20min"]
    for c in codes:
        sortie[c]["Vec4"] = {"valeur": float(v4[c])}
    return noms, sortie


SOURCES = {
    "Opp1": "INSEE, recensement 2023, base communale Diplômes - Formation (base_cc_diplomes_formation_2023), mise en ligne le 25/06/2026",
    "Opp2": "INSEE, recensement 2023, base communale Évolution et structure de la population (base_cc_evol_struct_pop_2023) pour les résidents (nuit) et les retraités ; fichier détail Mobilités professionnelles (RP2023_mobpro) pour les actifs occupés à leur commune de travail (jour)",
    "Opp3": "INSEE, recensement 2023, base communale Logement (ménages avec voiture) ; accès au train ou au car : arrêts des réseaux interurbains de Corse-du-Sud et de Haute-Corse (export « Arrêts de transport en France » du Point d'accès national, 13 janvier 2026) et gares desservies des chemins de fer de la Corse (fichier GTFS du 3 mars 2026) ; réseaux de bus urbains réguliers : Muvitarra, Via Bastia, A Citadina, A Balanina (transport.data.gouv.fr), sélection faite par la doctorante",
    "Opp4": "ARCEP, couvertures théoriques 4G T4 2024 (4 opérateurs) x grille de population INSEE Filosofi 200 m (2021) ; ARCEP « Ma connexion internet » T4 2024, offres filaires (commune_debit_filaire, commune_techno)",
    "Cho1": "INSEE, population municipale en QPV 2024 (pop_reference_communales_QPV24, référence 1er janvier 2020, publiée le 10/07/2025) / population municipale 2020 (séries historiques de population, base-pop-historiques-1876-2023)",
    "Cho2": "INSEE, recensement 2023, tables détaillées NAT1 (nationalité) et POP1 (population par sexe et âge)",
    "Vec1": "DGFiP, IRCOM revenus 2024 (ircom-2025-revenus-2024) : revenu fiscal de référence total / nombre de foyers fiscaux, ligne « Total » de la commune",
    "Vec2": "INSEE, recensement 2023, base communale Logement (base_cc_logement_2023)",
    "Vec3": "INSEE, recensement 2023, bases communales Caractéristiques de l'emploi et Emploi - population active",
    "Vec4": "INSEE, base permanente des équipements 2024 ; temps de trajet OSRM sur OpenStreetMap (Geofabrik, 06/11/2025)",
}
MILLESIMES = {"Opp1": "2023", "Opp2": "2023", "Opp3": "voiture 2023 ; arrêts janvier-mars 2026", "Opp4": "T4 2024", "Cho1": "QPV 2024 (population au 1er janvier 2020)", "Cho2": "2023", "Vec1": "revenus 2024",
              "Vec2": "2023", "Vec3": "2023", "Vec4": "2024"}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    noms, sortie = indicateurs(sys.argv[1])
    donnees = {"version": "v2", "description": "Composantes brutes des 10 indicateurs de l'indice courant v2 (sources 2023-2025)", "sources": SOURCES, "millesimes": MILLESIMES,
               "communes": {noms[c]: v for c, v in sortie.items()}}
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(json.dumps(donnees, indent=1, ensure_ascii=False), encoding="utf-8")
    for k in MILLESIMES:
        v = np.array([c[k]["valeur"] for c in donnees["communes"].values()])
        print(f"{k}  moyenne {v.mean():10.3f}  min {v.min():10.3f}  max {v.max():10.3f}  NaN {int(np.isnan(v).sum())}")
    print("écrit :", SORTIE)


if __name__ == "__main__":
    main()

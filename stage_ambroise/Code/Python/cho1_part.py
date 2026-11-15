"""
Cho1 « Ne pas être discriminé(e) » : Cho1 = exp(- s), s = part de la population municipale de la commune qui vit dans un quartier prioritaire de la politique de la ville (QPV),
entre 0 et 1 ; une commune sans QPV vaut exp(0) = 1.

Définition de l'article European Planning Studies (Bourdeau-Lepage, Comiti et al., tableau 1) : « Cho1i = e(-ci) avec ci pourcentage de personnes habitant dans un quartier prioritaire
de la politique de la ville [...] dans chaque commune i ». Le mot « pourcentage » est lu comme une part entre 0 et 1 (décision de la doctorante, 2026-11-14) : en pourcentage (0-100),
exp(-c) vaudrait presque 0 dès 5 % et l'indicateur deviendrait binaire.
Jusqu'en novembre 2026 : Cho1 = -ln(nombre de personnes en QPV), 0 sans QPV (étiquette Git these-v1).

Numérateur et dénominateur de la même année :
  - indice courant : population municipale en QPV 2024 au 1er janvier 2020 (INSEE, pop_reference_communales_QPV24) / population municipale 2020 (INSEE, séries historiques) ;
  - série 2016-2021 : QPV de la géographie 2015, population 2013 puis 2018 / population municipale 2013 puis 2018 (Données/qpv2015_population.json).

Géographie : le fichier QPV 2024 est en communes au 01/01/2022, avec les arrondissements de Paris, Lyon et Marseille ; la série historique de l'INSEE est en géographie récente
(Paris par arrondissement, Lyon et Marseille entiers). Les deux sont ramenés à la commune (75056, 69123, 13055) et aux communes nouvelles créées depuis 2022 (CORRESPONDANCES).
"""

import math
from pathlib import Path

import pandas as pd

# communes du fichier QPV 2024 (géographie 2022) absentes de la géographie récente : fusionnées depuis
FUSIONS = {"69152": "69149",      # Pierre-Bénite -> Oullins-Pierre-Bénite (2024)
           "93059": "93066"}      # Pierrefitte-sur-Seine -> Saint-Denis (2025)
# Mayotte, Saint-Martin et collectivités du Pacifique : absents de la série historique de l'INSEE, hors du champ (Corse ; France métropolitaine pour ELECTRE TRI)
HORS_CHAMP = ("976", "977", "978", "98")


def commune_de(code):
    """Code de la commune (arrondissements municipaux et communes fusionnées ramenés à leur commune)."""
    code = str(code)
    if code.startswith("751") and len(code) == 5 and code != "75100":
        return "75056"
    if code.startswith("6938"):
        return "69123"
    if code.startswith("132") and 13201 <= int(code) <= 13216:
        return "13055"
    return FUSIONS.get(code, code)


def cho1(part):
    """Cho1 = exp(- part), part entre 0 et 1."""
    if not 0 <= part <= 1:
        raise ValueError(f"part hors de [0, 1] : {part}")
    return math.exp(-part)


def lire_qpv_2024(chemin):
    """Population municipale en QPV au 1er janvier 2020 par commune (Series indexée par code commune, arrondissements regroupés)."""
    q = pd.read_excel(chemin, sheet_name=0, header=None)
    q = q[q[1].astype(str).str.match(r"^(\d\d|2[AB])\d{3}$")]
    q = q[~q[1].astype(str).str.startswith(HORS_CHAMP)]
    s = pd.Series(q[3].astype(float).to_numpy(), index=q[1].astype(str).map(commune_de).to_numpy())
    return s.groupby(level=0).sum()


def lire_population(chemin, annees):
    """Population municipale de chaque commune (index : code commune, arrondissements de Paris regroupés) pour les années demandées (colonnes = années)."""
    p = pd.read_excel(chemin, sheet_name=0, header=5, dtype={"CODGEO": str})
    p = p[["CODGEO"] + [f"PMUN{a}" for a in annees]]
    p.columns = ["CODGEO"] + list(annees)
    p["CODGEO"] = p["CODGEO"].map(commune_de)
    return p.groupby("CODGEO").sum()


def table_cho1(qpv, population):
    """DataFrame (index = code commune, toutes les communes de `population`) : personnes_qpv, population, part_qpv, Cho1.
    qpv : Series des personnes en QPV ; population : Series de la population municipale de la même année."""
    absentes = sorted(set(qpv.index) - set(population.index))
    if absentes:
        raise ValueError(f"communes avec QPV sans population : {absentes}")
    t = pd.DataFrame({"personnes_qpv": qpv.reindex(population.index).fillna(0.0), "population": population.astype(float)})
    if (t.population.isna() | ((t.population <= 0) & (t.personnes_qpv > 0))).any():
        raise ValueError(f"population manquante ou nulle : {t[t.population.isna() | ((t.population <= 0) & (t.personnes_qpv > 0))].index.tolist()[:10]}")
    # communes sans habitant (« mortes pour la France ») et sans QPV : part 0
    t["part_qpv"] = (t["personnes_qpv"] / t["population"].where(t.population > 0)).fillna(0.0)
    if (t["part_qpv"] > 1).any():
        raise ValueError(f"part > 1 : {t[t.part_qpv > 1].index.tolist()}")
    t["Cho1"] = t["part_qpv"].map(cho1)
    return t


def table_cho1_2020(dossier_sources):
    """Cho1 de toutes les communes de France (géographie récente) à partir du dossier des sources de l'indice (qpv_2024/ et pop_historiques/)."""
    dossier = Path(dossier_sources)
    qpv = lire_qpv_2024(dossier / "qpv_2024" / "pop_reference_communales_QPV24.xlsx")
    pop = lire_population(dossier / "pop_historiques" / "base-pop-historiques-1876-2023.xlsx", [2020])[2020]
    return table_cho1(qpv, pop)

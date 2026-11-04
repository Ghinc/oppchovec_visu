"""
Cho2 « Avoir les moyens d'influencer les décisions publiques » : part des Français de 18 ans et plus (proxy des personnes ayant le droit de vote)
parmi la population de 16 ans et plus (personnes en âge de travailler). Définition du guide BRRISE (Bourdeau-Lepage, 2020), tableau des indicateurs OppChoVec.

Les tables de nationalité du recensement (NAT1) n'ont que quatre classes d'âge (moins de 15, 15-24, 25-54, 55 ans et plus) : les étrangers de 18 à 24 ans
sont estimés en appliquant aux étrangers de 15-24 ans la part des 18-24 ans parmi les 15-24 ans de la commune (table POP1, âge détaillé, toutes nationalités) :
    étrangers 18-24 = étrangers 15-24 x pop 18-24 / pop 15-24
    Français 18+    = pop 18+ - (étrangers 18-24 + étrangers 25+)
    Cho2            = 100 x Français 18+ / pop 16+
L'estimation reste dans l'encadrement exact que donnent NAT1 et POP1 (0 <= étrangers 15-17 <= min(étrangers 15-24, pop 15-17)).
Remplace (novembre 2026) l'ancienne formule 100 - 100 x [(pop 18-24 - 0,7 x Français 15-24) + étrangers 25+] / population totale.

Partagé par construire_indice_v2.py (indice courant), construire_serie_temporelle.py (série 2016-2021) et le calcul des profils nationaux d'ELECTRE TRI.
"""

import numpy as np
import pandas as pd

LIBELLE = ("part des Français de 18 ans et plus (proxy des personnes ayant le droit de vote) parmi la population de 16 ans et plus (personnes en âge de travailler)")
REFERENCE = "guide BRRISE (Bourdeau-Lepage, 2020), tableau des indicateurs OppChoVec"


def cho2(pop_15_24, pop_18_24, pop_16_plus, pop_18_plus, etrangers_15_24, etrangers_25_plus):
    """Effectifs par commune (Series alignées) -> DataFrame : valeur (Cho2, %), composantes, bornes exactes et drapeau « plafond utilisé »."""
    part_18_24 = (pop_18_24 / pop_15_24).where(pop_15_24 > 0, 0.0)
    etr_18_24 = etrangers_15_24 * part_18_24
    etr_18p = etr_18_24 + etrangers_25_plus
    fr_18p = pop_18_plus - etr_18p
    brut = (100 * fr_18p / pop_16_plus).where(pop_16_plus > 0, np.nan)
    pop_15_17 = pop_15_24 - pop_18_24
    return pd.DataFrame({
        "valeur": brut.clip(upper=100),                  # sécurité : ne doit jamais servir (test_05)
        "plafond_utilise": brut > 100 + 1e-9,
        "pop_16_plus": pop_16_plus, "pop_18_plus": pop_18_plus, "pop_15_24": pop_15_24, "pop_18_24": pop_18_24,
        "etrangers_15_24": etrangers_15_24, "etrangers_25_plus": etrangers_25_plus,
        "etrangers_18_plus": etr_18p, "francais_18_plus": fr_18p,
        "etrangers_18_plus_min": etrangers_25_plus + (etrangers_15_24 - pop_15_17).clip(lower=0),
        "etrangers_18_plus_max": etrangers_25_plus + np.minimum(etrangers_15_24, pop_18_24),
    })


def effectifs_pop1_large(pop):
    """TD_POP1 « large » (colonnes « Homme\\n18 ans », …, « Femme\\n100 ans ou plus ») -> effectifs par tranche."""
    cols = [c for c in pop.columns if c.startswith(("Homme", "Femme"))]
    age = {c: int(c.split("\n")[-1].strip().split(" ")[0]) for c in cols}
    somme = lambda lo, hi: pop[[c for c in cols if lo <= age[c] <= hi]].astype(float).sum(axis=1)
    return {"pop_15_24": somme(15, 24), "pop_18_24": somme(18, 24), "pop_16_plus": somme(16, 200), "pop_18_plus": somme(18, 200)}


def effectifs_nat1_large(nat):
    """TD_NAT1 « large » (colonnes « De 15 à 24 ans\\nEtranger\\nHomme », …) -> étrangers 15-24 et 25+."""
    s = lambda debuts: nat[[c for c in nat.columns if c.startswith(debuts) and "Etranger" in c]].astype(float).sum(axis=1)
    return {"etrangers_15_24": s(("De 15",)), "etrangers_25_plus": s(("De 25", "55"))}


def effectifs_pop1b_long(pop):
    """TD_POP1B « long » (colonnes CODGEO, AGED100 = âge sur 3 chiffres, NB) -> effectifs par tranche, indexés par CODGEO."""
    age = pop["AGED100"].astype(int)
    somme = lambda m: pop.loc[m, "NB"].astype(float).groupby(pop.loc[m, "CODGEO"]).sum()
    tout = pop["NB"].astype(float).groupby(pop["CODGEO"]).sum()
    r = {"pop_15_24": somme((age >= 15) & (age <= 24)), "pop_18_24": somme((age >= 18) & (age <= 24)), "pop_16_plus": somme(age >= 16), "pop_18_plus": somme(age >= 18)}
    return {k: v.reindex(tout.index).fillna(0.0) for k, v in r.items()}, tout


def effectifs_nat1_long(nat, index):
    """TD_NAT1 « long » (colonnes CODGEO, AGE4 = 00/15/25/55, INATC = 1 Français / 2 étranger, NB) -> étrangers 15-24 et 25+."""
    somme = lambda m: nat.loc[m, "NB"].astype(float).groupby(nat.loc[m, "CODGEO"]).sum().reindex(index).fillna(0.0)
    return {"etrangers_15_24": somme((nat["AGE4"] == "15") & (nat["INATC"] == "2")),
            "etrangers_25_plus": somme(nat["AGE4"].isin(["25", "55"]) & (nat["INATC"] == "2"))}

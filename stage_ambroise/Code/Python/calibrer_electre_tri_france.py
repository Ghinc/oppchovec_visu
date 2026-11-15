"""
Calibrage d'ELECTRE TRI sur la France métropolitaine : profils de Cho1 (terciles), répartition des communes françaises par classe selon lambda, choix de lambda.

Pour chaque configuration de construire_electre_tri.py (v2, quartiles_bruts, cho1_haut_seul), applique ELECTRE TRI aux communes de France métropolitaine qui ont les 10 indicateurs,
pour lambda de 0,50 à 0,85 par pas de 0,05, en règle pessimiste et optimiste, sans veto et avec veto (3 écarts interquartiles) ; donne la répartition par classe et la part de communes incomparables
(classe pessimiste différente de la classe optimiste).

Règle de choix du lambda par défaut (sans veto) : le plus élevé pour lequel (a) aucune classe nationale ne descend sous 5 % des communes en règle pessimiste et
(b) moins de 5 % des communes sont incomparables. La configuration quartiles_bruts garde le lambda de la version précédente (0,70) ; la règle est quand même calculée pour la comparaison.

Lit les indicateurs nationaux par commune, calculés hors dépôt (dossier de données de la thèse, medianes_france/scripts_et_resultats) :
  medianes_france/resultats/indicateurs_communes_france.csv   Opp1, Cho2, Vec2, Vec3 (ses colonnes Cho1 et Opp3, anciennes formules, ne sont plus lues ; Opp3 sert à garder les mêmes communes)
  medianes_france/rp2023 + arrêts de transport (opp3_acces.py)  Opp3 = (v + g + h) / 3, même formule que pour la Corse ; g hors Corse = au moins un arrêt d'un flux local non urbain
  indice_v2_sources/qpv_2024 + pop_historiques (cho1_part.py)  Cho1 = exp(- part de la population en quartier prioritaire), 1 sans quartier, même formule que pour la Corse
  medianes_france/resultats/g4_communes_france.csv + ARCEP T4 2024 (indice_v2_sources)   Opp4
  medianes_france/resultats/opp2_nuit_jour_france.csv         Opp2 (diversité de nuit et de jour)
  vec4_france/vec4_france_communes.csv                        Vec4

Écrit (Données/electre_tri/) :
  profils_france.json         bloc « profils », entrée Opp3 (quartiles nationaux de la nouvelle formule, novembre 2026) ; bloc « cho1_v2 » : nombre de communes avec quartier prioritaire, terciles, pire valeur, écart de référence (écart interquartile des communes avec quartier
                              prioritaire), provenance ; bloc « profils », entrée Cho1 (quartiles nationaux : 1, 1, 1) ; le reste du fichier est inchangé
  calibrage_france.json       tableaux de calibrage par configuration, lambda par défaut
  resultats_france_v2.json    répartition de la France et des communes avec quartier prioritaire au lambda par défaut de chaque configuration (pour le rapport)

Usage (depuis stage_ambroise/Code/Python/) :
    python calibrer_electre_tri_france.py [dossier scripts_et_resultats]
"""

import datetime
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import construire_electre_tri as ce
from cho1_part import table_cho1_2020
from opp3_acces import opp3_france

DOSSIER_DEFAUT = "C:/These/Données2/medianes_france/scripts_et_resultats"
SOURCES_INDICE = "C:/These/Données2/indice_v2_sources/"
SOURCES_ARCEP = SOURCES_INDICE + "arcep_2024_T4/"


def indicateurs_france(dossier):
    """DataFrame des 10 indicateurs des communes de France métropolitaine (index = code INSEE), avec NaN pour les communes incomplètes."""
    M = Path(dossier) / "medianes_france" / "resultats"
    I = pd.read_csv(M / "indicateurs_communes_france.csv", index_col=0, dtype={0: str})
    g4 = pd.read_csv(M / "g4_communes_france.csv", index_col=0, dtype={0: str})["g4"]
    deb = pd.read_csv(SOURCES_ARCEP + "commune_debit_filaire.csv", sep=";", dtype={"code_insee": str}).set_index("code_insee")
    tec = pd.read_csv(SOURCES_ARCEP + "commune_techno.csv", sep=";", dtype={"code_insee": str}).set_index("code_insee")
    I["Opp4"] = pd.concat([g4, (100 * deb.elig_thd30 / deb.nbr).rename("d"), (100 * tec.elig_ftth / tec.nbr).rename("f")], axis=1, join="inner").mean(axis=1)
    I["Vec4"] = pd.read_csv(Path(dossier) / "vec4_france" / "vec4_france_communes.csv", index_col=0, dtype={0: str})["vec4"].astype(float)
    I["Opp2"] = pd.read_csv(M / "opp2_nuit_jour_france.csv", index_col=0, dtype={0: str})["Opp2"]
    I["Cho1"] = table_cho1_2020(SOURCES_INDICE)["Cho1"].reindex(I.index)          # arrondissements de Paris, Lyon, Marseille : NaN (comptés dans leur commune)
    present = I["Opp3"].notna()                                                      # mêmes communes que l'ancien Opp3 (34 740 en métropole)
    o3 = opp3_france(list(I.index[present]))[0]
    I["Opp3"] = o3.reindex(I.index)
    assert I.loc[present, "Opp3"].notna().all(), "part des ménages avec voiture manquante"
    I = I[~I.index.str.startswith(("97", "98"))]
    return I[ce.INDICATEURS]


def bloc_cho1(I):
    """Terciles de Cho1 parmi les communes qui ont au moins un quartier prioritaire (Cho1 < 1), pire valeur de France, écart de référence (écart interquartile des mêmes communes)."""
    c = I["Cho1"].dropna()
    avec = c[c < 1]
    t = np.quantile(avec.to_numpy(), [1 / 3, 2 / 3])            # interpolation linéaire (type 7, valeur par défaut de numpy et de pandas)
    q1, q3 = np.quantile(avec.to_numpy(), [0.25, 0.75])
    assert t[0] < t[1] < 1, t
    return {
        "calcule_le": str(datetime.date.today()),
        "provenance": "INSEE, population municipale en quartier prioritaire 2024 (pop_reference_communales_QPV24, référence 1er janvier 2020) / population municipale 2020 (séries historiques de population), "
                      "indicateur Cho1 = exp(- part), même formule que pour la Corse (cho1_part.py) ; arrondissements de Paris, Lyon et Marseille regroupés dans leur commune ; "
                      "communes de France métropolitaine (hors 97x et 98x) qui ont au moins un quartier prioritaire (Cho1 < 1)",
        "population_de_reference": f"{len(c)} communes de France métropolitaine avec une valeur de Cho1, dont {len(avec)} avec au moins un quartier prioritaire",
        "communes_avec_qpv": int(len(avec)), "communes_total": int(len(c)),
        "tercile_bas": float(t[0]), "tercile_haut": float(t[1]), "pire_valeur_france": float(c.min()), "meilleure_valeur_avec_qpv": float(avec.max()),
        "methode_terciles": "numpy.quantile aux probabilités 1/3 et 2/3, interpolation linéaire ; b1 = tercile bas, b2 = tercile haut, b3 = 1 (pas de quartier prioritaire)",
        "q1_avec_qpv": float(q1), "q3_avec_qpv": float(q3), "ecart_reference": float(q3 - q1),
        "ecart_reference_convention": "L'écart interquartile national de Cho1 est nul (plus de 97 % des communes n'ont pas de quartier prioritaire : Q1 = médiane = Q3 = 1). Les seuils q et p de Cho1 "
                                      "(0,10 et 0,30 fois l'écart de référence) prennent l'écart interquartile des communes qui ont un quartier prioritaire, la population sur laquelle sont "
                                      "tirés les profils b1 et b2. L'ancienne convention (écart fixé à 1, pensée pour -ln du nombre de personnes) donnerait q = 0,10 et p = 0,30 sur une échelle de 0,38 à 1.",
    }


def verifier_corse(I):
    """Le recalcul national de Cho1 retrouve les valeurs de l'appli pour les communes corses (même formule) : les trois communes avec quartier prioritaire, et 1 pour les autres."""
    data = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    if "Zone" in next(iter(data.values())):
        data = {v["Zone"]: v for v in data.values()}
    ref = {n: v["Cho1"] for n, v in data.items() if v["Cho1"] < 1}
    corse = I[I.index.str.startswith(("2A", "2B"))]["Cho1"]
    assert len(corse) == 360 and (corse.drop(["2A004", "2B033", "2A247"]) == 1).all()
    # codes INSEE : les trois communes corses avec quartier prioritaire (Ajaccio, Bastia, Porto-Vecchio)
    codes = {"Ajaccio": "2A004", "Bastia": "2B033", "Porto-Vecchio": "2A247"}
    assert set(ref) == set(codes), ref
    for n, code in codes.items():
        assert abs(I.loc[code, "Cho1"] - ref[n]) < 1e-9, (n, I.loc[code, "Cho1"], ref[n])
    return {n: ref[n] for n in codes}


def verifier_opp3_corse(I):
    """Le recalcul national d'Opp3 retrouve les valeurs de l'appli pour les 360 communes corses (même formule, mêmes données)."""
    data = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    src = json.loads((ce.RACINE / "Données" / "indice_v2" / "sources_indice_v2.json").read_text(encoding="utf-8"))["communes"]
    ecart = max(abs(I.loc[v["code"], "Opp3"] - v["Opp3"]["valeur"]) for v in src.values())
    assert ecart < 1e-12, ecart
    assert all(abs(data[n]["Opp3"] - src[n]["Opp3"]["valeur"]) < 1e-12 for n in src) if "Opp3" in next(iter(data.values())) else True


def repartition(classes, H=4):
    return [round(100 * float((classes == h).mean()), 1) for h in range(H)]


def tableau(F, profils_json, cle, veto):
    """Lignes de calibrage (une par lambda) de la configuration cle, avec ou sans veto."""
    kw = ce.options_complet(cle, profils_json)
    lignes = []
    for lam in ce.LAMBDAS_CALIBRAGE:
        ps, op = ce.classer(F, profils_json["profils"], lam, v_frac=ce.V_FRAC if veto else None, **kw)
        lignes.append({
            "lambda": lam, "pessimiste": repartition(ps), "optimiste": repartition(op), "incomparables": round(100 * float((ps != op).mean()), 1),
            "effectifs_pessimiste": np.bincount(ps, minlength=4).tolist(), "effectifs_optimiste": np.bincount(op, minlength=4).tolist(), "n_incomparables": int((ps != op).sum()),
        })
    return lignes


def lambda_de_la_regle(lignes):
    """Plus grand lambda tel qu'aucune classe pessimiste ne soit sous 5 % et que moins de 5 % des communes soient incomparables (None si aucun)."""
    n = sum(lignes[0]["effectifs_pessimiste"])
    ok = [l["lambda"] for l in lignes if min(l["effectifs_pessimiste"]) / n >= 0.05 and l["n_incomparables"] / n < 0.05]
    return max(ok) if ok else None


def main():
    dossier = sys.argv[1] if len(sys.argv) > 1 else DOSSIER_DEFAUT
    I = indicateurs_france(dossier)
    cho1_corse = verifier_corse(I)
    F = I.dropna()
    print(f"{len(I)} communes métropolitaines, dont {len(F)} avec les 10 indicateurs")

    chemin_profils = ce.DONNEES / "profils_france.json"
    profils_json = json.loads(chemin_profils.read_text(encoding="utf-8"))
    profils_json["cho1_v2"] = bloc_cho1(I)
    profils_json["cho1_v2"]["verification_corse"] = {n: round(x, 6) for n, x in cho1_corse.items()}
    c = I["Cho1"].dropna()
    profils_json["profils"]["Cho1"] = {"n": int(len(c)), "q1": float(np.quantile(c, 0.25)), "mediane": float(np.quantile(c, 0.5)), "q3": float(np.quantile(c, 0.75)),
                                       "provenance": "INSEE, population municipale en quartier prioritaire 2024 / population municipale 2020 (Cho1 = exp(- part) ; 1 sans quartier) : Q1 = médiane = Q3 = 1"}
    assert profils_json["profils"]["Cho1"]["q1"] == profils_json["profils"]["Cho1"]["q3"] == 1
    o = I["Opp3"].dropna()
    profils_json["profils"]["Opp3"] = {"n": int(len(o)), "q1": float(np.quantile(o, 0.25)), "mediane": float(np.quantile(o, 0.5)), "q3": float(np.quantile(o, 0.75)),
                                       "provenance": "Opp3 = (v + g + h) / 3 (article EPS, opp3_acces.py) : v = part des ménages avec voiture (INSEE, recensement 2023) ; g = au moins un arrêt d'un flux local "
                                                     "non urbain (export « Arrêts de transport en France » du 13 janvier 2026 ; Corse : cars interurbains et chemins de fer de la Corse) ; h = 1 pour les "
                                                     "4 villes corses à réseau de bus urbain, 0 ailleurs (non mesuré hors Corse)"}
    verifier_opp3_corse(I)
    chemin_profils.write_text(json.dumps(profils_json, ensure_ascii=False, indent=1), encoding="utf-8")
    c = profils_json["cho1_v2"]
    print(f"Cho1 : {c['communes_avec_qpv']} communes avec quartier prioritaire ; terciles {c['tercile_bas']:.4f} / {c['tercile_haut']:.4f} ; pire valeur {c['pire_valeur_france']:.4f}")

    g = F.to_numpy(float)
    avec_qpv = (F["Cho1"] < 1).to_numpy()
    calibrage = {
        "description": "Répartition (en %) des communes de France métropolitaine par classe d'ELECTRE TRI selon lambda, pour chaque configuration (profils et seuils), en règle pessimiste et optimiste, sans veto et avec veto "
                       "(3 écarts interquartiles). « incomparables » = part des communes dont la classe pessimiste diffère de la classe optimiste. Sert à choisir lambda : une valeur trop forte rend la plupart des communes incomparables.",
        "regle_de_choix": "lambda le plus élevé (sans veto) tel qu'aucune classe pessimiste ne soit sous 5 % des communes et que moins de 5 % des communes soient incomparables ; quartiles_bruts garde 0,70 (version précédente)",
        "calcule_le": str(datetime.date.today()), "communes": int(len(F)), "communes_avec_qpv": int(avec_qpv.sum()), "configurations": {},
    }
    resultats = {"calcule_le": calibrage["calcule_le"], "communes": int(len(F)), "communes_avec_qpv": int(avec_qpv.sum()), "configurations": {}}
    for cle in ce.CONFIGS_V2:
        sans, avec = tableau(g, profils_json, cle, False), tableau(g, profils_json, cle, True)
        regle = lambda_de_la_regle(sans)
        # Depuis le Cho2 corrigé, certaines configurations n'ont plus de lambda qui respecte cette règle : lambda provisoire, signalé (le moins d'incomparables, à égalité le plus haut)
        provisoire = regle is None
        lam = ce.LAMBDA_QUARTILES_BRUTS if cle == "quartiles_bruts" else regle if not provisoire else min(sans, key=lambda l: (l["n_incomparables"], -l["lambda"]))["lambda"]
        calibrage["configurations"][cle] = {"sans_veto": sans, "avec_veto": avec, "lambda_regle": regle, "lambda_defaut": lam, "regle_de_choix_verifiee_sur": "sans veto", "lambda_provisoire": provisoire}
        ps, op = ce.classer(g, profils_json["profils"], lam, **ce.options_configuration(cle, profils_json))
        resultats["configurations"][cle] = {
            "lambda": lam, "pessimiste": repartition(ps), "optimiste": repartition(op), "incomparables": round(100 * float((ps != op).mean()), 1),
            "qpv": {"n": int(avec_qpv.sum()), "pessimiste": repartition(ps[avec_qpv]), "optimiste": repartition(op[avec_qpv]), "incomparables": round(100 * float((ps[avec_qpv] != op[avec_qpv]).mean()), 1)},
            "sans_qpv": {"n": int((~avec_qpv).sum()), "pessimiste": repartition(ps[~avec_qpv])},
        }
        print(f"{cle:<16} lambda de la règle {regle}, retenu {lam:.2f} : France {repartition(ps)} (incomparables {resultats['configurations'][cle]['incomparables']} %) ; communes avec quartier {repartition(ps[avec_qpv])}")
    (ce.DONNEES / "calibrage_france.json").write_text(json.dumps(calibrage, ensure_ascii=False), encoding="utf-8")
    (ce.DONNEES / "resultats_france_v2.json").write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())

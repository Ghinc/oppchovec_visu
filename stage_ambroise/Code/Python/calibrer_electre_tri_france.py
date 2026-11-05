"""
Calibrage d'ELECTRE TRI sur la France métropolitaine : profils de Cho1 (terciles), répartition des communes françaises par classe selon lambda, choix de lambda.

Pour chaque configuration de construire_electre_tri.py (v2, quartiles_bruts, cho1_haut_seul), applique ELECTRE TRI aux communes de France métropolitaine qui ont les 10 indicateurs,
pour lambda de 0,50 à 0,85 par pas de 0,05, en règle pessimiste et optimiste, sans veto et avec veto (3 écarts interquartiles) ; donne la répartition par classe et la part de communes incomparables
(classe pessimiste différente de la classe optimiste).

Règle de choix du lambda par défaut (sans veto) : le plus élevé pour lequel (a) aucune classe nationale ne descend sous 5 % des communes en règle pessimiste et
(b) moins de 5 % des communes sont incomparables. La configuration quartiles_bruts garde le lambda de la version précédente (0,70) ; la règle est quand même calculée pour la comparaison.

Lit les indicateurs nationaux par commune, calculés hors dépôt (dossier de données de la thèse, medianes_france/scripts_et_resultats) :
  medianes_france/resultats/indicateurs_communes_france.csv   Opp1, Opp3, Cho1 (-ln de la population en quartier prioritaire, 0 sans quartier, même formule que pour la Corse), Cho2, Vec2, Vec3
  medianes_france/resultats/g4_communes_france.csv + ARCEP T4 2024 (indice_v2_sources)   Opp4
  medianes_france/resultats/opp2_nuit_jour_france.csv         Opp2 (diversité de nuit et de jour)
  vec4_france/vec4_france_communes.csv                        Vec4

Écrit (Données/electre_tri/) :
  profils_france.json         bloc « cho1_v2 » : nombre de communes avec quartier prioritaire, terciles, pire valeur, provenance (le reste du fichier est inchangé)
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

DOSSIER_DEFAUT = "C:/These/Données2/medianes_france/scripts_et_resultats"
SOURCES_ARCEP = "C:/These/Données2/indice_v2_sources/arcep_2024_T4/"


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
    I = I[~I.index.str.startswith(("97", "98"))]
    return I[ce.INDICATEURS]


def bloc_cho1(I):
    """Terciles de Cho1 parmi les communes qui ont au moins un quartier prioritaire (Cho1 < 0), pire valeur de France."""
    c = I["Cho1"].dropna()
    avec = c[c < 0]
    t = np.quantile(avec.to_numpy(), [1 / 3, 2 / 3])            # interpolation linéaire (type 7, valeur par défaut de numpy et de pandas)
    assert t[0] < t[1] < 0, t
    return {
        "calcule_le": str(datetime.date.today()),
        "provenance": "INSEE, population communale en quartier prioritaire 2024 (pop_reference_communales_QPV24, référence 1er janvier 2020), indicateur Cho1 = -ln(nombre de personnes), "
                      "même formule que pour la Corse ; communes de France métropolitaine (hors 97x et 98x) qui ont au moins un quartier prioritaire (Cho1 < 0)",
        "population_de_reference": f"{len(c)} communes de France métropolitaine avec une valeur de Cho1, dont {len(avec)} avec au moins un quartier prioritaire",
        "communes_avec_qpv": int(len(avec)), "communes_total": int(len(c)),
        "tercile_bas": float(t[0]), "tercile_haut": float(t[1]), "pire_valeur_france": float(c.min()), "meilleure_valeur_avec_qpv": float(avec.max()),
        "methode_terciles": "numpy.quantile aux probabilités 1/3 et 2/3, interpolation linéaire ; b1 = tercile bas (le plus négatif), b2 = tercile haut, b3 = 0 (pas de quartier prioritaire)",
    }


def verifier_corse(I):
    """Le recalcul national de Cho1 retrouve les valeurs de l'appli pour les communes corses (même formule)."""
    data = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    if "Zone" in next(iter(data.values())):
        data = {v["Zone"]: v for v in data.values()}
    ref = {n: v["Cho1"] for n, v in data.items() if v["Cho1"] < 0}
    # codes INSEE : les trois communes corses avec quartier prioritaire (Ajaccio, Bastia, Porto-Vecchio)
    codes = {"Ajaccio": "2A004", "Bastia": "2B033", "Porto-Vecchio": "2A247"}
    assert set(ref) == set(codes), ref
    for n, code in codes.items():
        assert abs(I.loc[code, "Cho1"] - ref[n]) < 1e-9, (n, I.loc[code, "Cho1"], ref[n])
    return {n: ref[n] for n in codes}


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
    chemin_profils.write_text(json.dumps(profils_json, ensure_ascii=False, indent=1), encoding="utf-8")
    c = profils_json["cho1_v2"]
    print(f"Cho1 : {c['communes_avec_qpv']} communes avec quartier prioritaire ; terciles {c['tercile_bas']:.4f} / {c['tercile_haut']:.4f} ; pire valeur {c['pire_valeur_france']:.4f}")

    g = F.to_numpy(float)
    avec_qpv = (F["Cho1"] < 0).to_numpy()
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

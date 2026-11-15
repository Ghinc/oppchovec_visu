"""
Calibrage d'ELECTRE TRI sur la France métropolitaine, version 3 : percentiles nationaux 10, 20, 80 et 90 comme profils possibles, et cinq nouvelles configurations
(cho1_seul, p20_50_80, p10_50_90, p20_50_80_hybride, p10_50_90_hybride ; voir construire_electre_tri.py).

Complète, sans rien modifier aux trois configurations existantes (quartiles_bruts, v2, cho1_haut_seul) :
  Données/electre_tri/profils_france.json     bloc « percentiles » : percentiles 10, 20, 80 et 90 de chaque indicateur sauf Cho1, avec la méthode et la provenance
  Données/electre_tri/calibrage_france.json   tableaux de calibrage des cinq nouvelles configurations (mêmes colonnes que les existantes), et bloc « regle_v3 »
  Données/electre_tri/resultats_france_v3.json  répartition de la France et des communes avec quartier prioritaire au lambda par défaut des cinq nouvelles configurations

Les percentiles sont calculés comme les quartiles actuels : mêmes séries nationales par indicateur (indicateurs_france() de calibrer_electre_tri_france.py), numpy.quantile (type 7).
Le script vérifie qu'il retrouve les quartiles enregistrés à l'identique avant d'écrire quoi que ce soit.

Règle de choix du lambda par défaut des nouvelles configurations (règle v3) : le lambda le plus élevé de la grille (0,50 à 0,85, pas de 0,05) pour lequel aucune classe pessimiste n'est sous 5 %
des communes, sans veto ; la part d'incomparables est affichée mais n'entre plus dans le choix. Les trois configurations existantes gardent leur lambda (0,70, 0,55, 0,55) ;
le lambda que leur donnerait la règle v3 est consigné à titre d'information (bloc « regle_v3 »).

Usage (depuis stage_ambroise/Code/Python/) :
    python calibrer_electre_tri_france_v3.py [dossier scripts_et_resultats]
"""

import datetime
import json
import sys

import numpy as np

import calibrer_electre_tri_france as cf
import construire_electre_tri as ce

NOUVELLES = ["cho1_seul", "p20_50_80", "p10_50_90", "p20_50_80_hybride", "p10_50_90_hybride"]
PERCENTILES = (10, 20, 80, 90)


def lambda_regle_v3(lignes):
    """Plus grand lambda tel qu'aucune classe pessimiste ne soit sous 5 % des communes (sans veto) ; les incomparables n'interviennent pas."""
    n = sum(lignes[0]["effectifs_pessimiste"])
    ok = [l["lambda"] for l in lignes if min(l["effectifs_pessimiste"]) / n >= 0.05]
    return max(ok) if ok else None


def lambda_provisoire(lignes):
    """Quand aucun lambda ne satisfait la règle v3 (percentiles 10-90 : jamais 5 % des communes sous le profil bas ET au-dessus du profil haut) : le lambda qui maximise la plus petite classe nationale
    (le plus équilibré). Valeur provisoire, signalée comme telle dans les fichiers et le rapport, à valider."""
    n = sum(lignes[0]["effectifs_pessimiste"])
    return max(lignes, key=lambda l: (min(l["effectifs_pessimiste"]) / n, l["lambda"]))["lambda"]


def main():
    dossier = sys.argv[1] if len(sys.argv) > 1 else cf.DOSSIER_DEFAUT
    I = cf.indicateurs_france(dossier)
    chemin_profils = ce.DONNEES / "profils_france.json"
    profils_json = json.loads(chemin_profils.read_text(encoding="utf-8"))
    pq = profils_json["profils"]

    # 1. percentiles, après avoir vérifié que la méthode retrouve les quartiles enregistrés
    for k in ce.INDICATEURS:
        s = I[k].dropna().to_numpy()
        assert len(s) == pq[k]["n"], (k, len(s), pq[k]["n"])
        assert np.abs(np.quantile(s, [0.25, 0.5, 0.75]) - [pq[k]["q1"], pq[k]["mediane"], pq[k]["q3"]]).max() < 1e-9, f"{k} : les quartiles recalculés diffèrent des quartiles enregistrés"
    profils_json["percentiles"] = {
        "calcule_le": str(datetime.date.today()),
        "methode": "numpy.quantile (interpolation linéaire, type 7), sur les mêmes séries nationales que les quartiles de « profils » (communes de France métropolitaine, non pondérées, effectif n de chaque indicateur) ; "
                   "le script retrouve d'abord ces quartiles à l'identique",
        "provenance": "mêmes données nationales que les quartiles (INSEE, ARCEP, DGFiP, BPE : voir la provenance de chaque indicateur dans « profils ») ; Cho1 n'a pas de percentiles : ses profils sont les terciles du bloc « cho1_v2 »",
        **{f"p{p}": {k: float(np.quantile(I[k].dropna().to_numpy(), p / 100)) for k in ce.INDICATEURS if k != "Cho1"} for p in PERCENTILES},
        "profils_egaux_ou_presque": [],
    }
    # critères dont deux profils d'une même configuration sont égaux ou presque (écart inférieur à 5 % de l'écart interquartile)
    for lo, hi in ((20, 80), (10, 90)):
        for k in ce.INDICATEURS:
            if k == "Cho1":
                continue
            b = [profils_json["percentiles"][f"p{lo}"][k], pq[k]["mediane"], profils_json["percentiles"][f"p{hi}"][k]]
            iqr = pq[k]["q3"] - pq[k]["q1"]
            for a, c in ((0, 1), (1, 2)):
                if b[c] - b[a] < 0.05 * iqr:
                    profils_json["percentiles"]["profils_egaux_ou_presque"].append({"configuration": f"p{lo}_50_{hi}", "cle": k, "profils": [a + 1, c + 1], "ecart": float(b[c] - b[a])})
    # plafonds : le percentile haut égale le troisième quartile
    profils_json["percentiles"]["plafonds"] = [{"cle": k, "valeur": pq[k]["q3"], "percentiles": [p for p in PERCENTILES if profils_json["percentiles"].get(f"p{p}", {}).get(k) == pq[k]["q3"]]}
                                              for k in ce.INDICATEURS if k != "Cho1" and any(profils_json["percentiles"][f"p{p}"][k] == pq[k]["q3"] for p in (80, 90))]
    chemin_profils.write_text(json.dumps(profils_json, ensure_ascii=False, indent=1), encoding="utf-8")

    # 2. calibrage des nouvelles configurations
    F = I.dropna()
    g = F.to_numpy(float)
    avec_qpv = (F["Cho1"] < 1).to_numpy()
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    assert cal["communes"] == len(F), (cal["communes"], len(F))
    resultats = {"calcule_le": str(datetime.date.today()), "communes": int(len(F)), "communes_avec_qpv": int(avec_qpv.sum()), "configurations": {}}
    cal["regle_v3"] = {"description": "Règle v3 : lambda le plus élevé de la grille pour lequel aucune classe pessimiste n'est sous 5 % des communes (sans veto) ; les incomparables n'entrent plus dans le choix. "
                                      "Pour quartiles_bruts, v2 et cho1_haut_seul, information seulement : leur lambda par défaut reste 0,70, 0,55 et 0,55.", "lambda": {}}
    for cle in ce.CONFIGS_AVANT_BETTI:
        if cle in NOUVELLES:
            sans, avec = cf.tableau(g, profils_json, cle, False), cf.tableau(g, profils_json, cle, True)
            regle = lambda_regle_v3(sans)
            lam = regle if regle is not None else lambda_provisoire(sans)
            cal["configurations"][cle] = {"sans_veto": sans, "avec_veto": avec, "lambda_regle": regle, "lambda_defaut": lam, "regle_de_choix_verifiee_sur": "sans veto (règle v3 : aucune classe sous 5 %)",
                                          "lambda_provisoire": regle is None,
                                          "note": "" if regle is not None else "aucun lambda de la grille ne satisfait la règle v3 (une classe est toujours sous 5 %) : lambda provisoire = celui qui maximise la plus petite classe nationale ; à valider"}
            ps, op = ce.classer(g, profils_json["profils"], lam, **ce.options_configuration(cle, profils_json))
            resultats["configurations"][cle] = {
                "lambda": lam, "pessimiste": cf.repartition(ps), "optimiste": cf.repartition(op), "incomparables": round(100 * float((ps != op).mean()), 1),
                "qpv": {"n": int(avec_qpv.sum()), "pessimiste": cf.repartition(ps[avec_qpv]), "optimiste": cf.repartition(op[avec_qpv]), "incomparables": round(100 * float((ps[avec_qpv] != op[avec_qpv]).mean()), 1)},
                "sans_qpv": {"n": int((~avec_qpv).sum()), "pessimiste": cf.repartition(ps[~avec_qpv])},
            }
            print(f"{cle:<20} lambda {lam:.2f} : France {cf.repartition(ps)} (incomparables {resultats['configurations'][cle]['incomparables']} %) ; avec quartier {cf.repartition(ps[avec_qpv])}")
        cal["regle_v3"]["lambda"][cle] = lambda_regle_v3(cal["configurations"][cle]["sans_veto"])      # None : aucun lambda ne satisfait la règle
    # part des communes françaises avec quartier prioritaire en classe basse (vue prudente) et incomparables parmi elles, selon lambda, pour les huit configurations (sans veto)
    resultats["qpv_selon_lambda"] = {}
    for cle in ce.CONFIGS_AVANT_BETTI:
        lignes = []
        for lam in ce.LAMBDAS_CALIBRAGE:
            ps, op = ce.classer(g, profils_json["profils"], lam, **ce.options_configuration(cle, profils_json))
            lignes.append({"lambda": lam, "classe_basse": round(100 * float((ps[avec_qpv] == 0).mean()), 1), "incomparables": round(100 * float((ps[avec_qpv] != op[avec_qpv]).mean()), 1),
                           "classe_basse_sans_quartier": round(100 * float((ps[~avec_qpv] == 0).mean()), 1)})
        resultats["qpv_selon_lambda"][cle] = lignes
    (ce.DONNEES / "calibrage_france.json").write_text(json.dumps(cal, ensure_ascii=False), encoding="utf-8")
    (ce.DONNEES / "resultats_france_v3.json").write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")
    print("règle v3 :", cal["regle_v3"]["lambda"])
    print("profils égaux ou presque :", profils_json["percentiles"]["profils_egaux_ou_presque"])
    print("plafonds :", profils_json["percentiles"]["plafonds"])


if __name__ == "__main__":
    sys.exit(main())

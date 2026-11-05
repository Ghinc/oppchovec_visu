"""
Calibrage d'ELECTRE TRI sur la France métropolitaine, version « poids de Betti » : six nouvelles configurations (cho1_seul et p20_50_80 avec les poids betti_corse, betti_france et betti_france_p1p99)
et règle de choix de lambda « v4 » appliquée à TOUTES les configurations.

Ne modifie rien aux huit configurations existantes (profils, seuils, lambda par défaut) : complète
  Données/electre_tri/poids_betti.json          (produit par poids_betti.py, lancé d'abord)
  Données/electre_tri/calibrage_france.json     tableaux de calibrage des six nouvelles configurations (mêmes colonnes) et bloc « regle_v4 » (les 14 configurations)
  Données/electre_tri/resultats_france_v4.json  répartition de la France et des communes avec quartier prioritaire au lambda par défaut des six nouvelles configurations,
                                                et des deux configurations de base à poids égaux au lambda de la règle v4 (pour comparer les quatre jeux de poids)

Règle v4 : le lambda le plus élevé de la grille (0,50 à 0,85, pas de 0,05) pour lequel, sans veto, (a) aucune classe pessimiste nationale n'est sous 5 % des communes et
(b) au plus 25 % des communes françaises sont incomparables (classe pessimiste différente de la classe optimiste). Les lambda obtenus avec des plafonds de 20 % et 30 % sont consignés aussi.
Les six nouvelles configurations prennent le lambda au plafond de 25 % comme lambda par défaut ; pour les huit anciennes, c'est une information (leur lambda par défaut ne change pas).
Si aucun lambda de la grille ne satisfait la règle, le lambda par défaut est provisoire (signalé) : parmi les lambda dont les incomparables sont sous le plafond, celui qui maximise la plus petite classe ;
à défaut, celui qui minimise les incomparables.

Usage (depuis stage_ambroise/Code/Python/) :  python calibrer_electre_tri_france_v4.py [dossier scripts_et_resultats]
"""

import datetime
import json
import sys

import numpy as np

import calibrer_electre_tri_france as cf
import construire_electre_tri as ce

SEUIL_CLASSE = 0.05


def lambda_regle_v4(lignes, plafond):
    """Plus grand lambda tel qu'aucune classe pessimiste ne soit sous 5 % des communes et qu'au plus `plafond` des communes soient incomparables (sans veto) ; None si aucun."""
    n = sum(lignes[0]["effectifs_pessimiste"])
    ok = [l["lambda"] for l in lignes if min(l["effectifs_pessimiste"]) / n >= SEUIL_CLASSE and l["n_incomparables"] <= plafond * n + 1e-9]
    return max(ok) if ok else None


def lambda_provisoire_v4(lignes, plafond):
    n = sum(lignes[0]["effectifs_pessimiste"])
    sous_plafond = [l for l in lignes if l["n_incomparables"] <= plafond * n + 1e-9]
    if sous_plafond:
        return max(sous_plafond, key=lambda l: (min(l["effectifs_pessimiste"]), l["lambda"]))["lambda"]
    return min(lignes, key=lambda l: (l["n_incomparables"], -l["lambda"]))["lambda"]


def main():
    dossier = sys.argv[1] if len(sys.argv) > 1 else cf.DOSSIER_DEFAUT
    I = cf.indicateurs_france(dossier)
    F = I.dropna()
    g = F.to_numpy(float)
    avec_qpv = (F["Cho1"] < 0).to_numpy()
    profils_json = json.loads((ce.DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    pq = profils_json["profils"]
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    assert cal["communes"] == len(F), (cal["communes"], len(F))

    anciens = {cle: json.dumps(cal["configurations"][cle], sort_keys=True) for cle in ce.CONFIGS_AVANT_BETTI}
    resultats = {"calcule_le": str(datetime.date.today()), "communes": int(len(F)), "communes_avec_qpv": int(avec_qpv.sum()), "configurations": {}}
    cal["regle_v4"] = {
        "description": "Règle v4 : lambda le plus élevé de la grille (0,50 à 0,85, pas de 0,05) pour lequel, sans veto, aucune classe pessimiste nationale n'est sous 5 % des communes et au plus 25 % "
                       "des communes françaises sont incomparables ; lambda aussi donné avec des plafonds de 20 % et de 30 %. Lambda par défaut des six configurations « betti » ; "
                       "pour les huit autres, information seulement (leur lambda par défaut ne change pas).",
        "plafonds": list(ce.LAMBDA_PLAFONDS), "lambda": {},
    }
    for cle in ce.CONFIGURATIONS:
        nouvelle = cle in ce.CONFIGS_BETTI
        if not nouvelle and cle not in cal["configurations"]:          # variantes d'Opp3 : calibrées ensuite par calibrer_electre_tri_france_opp3.py
            continue
        if nouvelle:
            sans, avec = cf.tableau(g, profils_json, cle, False), cf.tableau(g, profils_json, cle, True)
        else:
            sans = cal["configurations"][cle]["sans_veto"]
        par_plafond = {f"{int(100 * pl)}": lambda_regle_v4(sans, pl) for pl in ce.LAMBDA_PLAFONDS}
        cal["regle_v4"]["lambda"][cle] = par_plafond
        if nouvelle:
            regle = par_plafond[f"{int(100 * ce.PLAFOND_DEFAUT)}"]
            lam = regle if regle is not None else lambda_provisoire_v4(sans, ce.PLAFOND_DEFAUT)
            cal["configurations"][cle] = {
                "sans_veto": sans, "avec_veto": avec, "lambda_regle": regle, "lambda_defaut": lam, "regle_de_choix_verifiee_sur": "sans veto (règle v4 : aucune classe sous 5 %, au plus 25 % d'incomparables)",
                "lambda_provisoire": regle is None,
                "note": "" if regle is not None else "aucun lambda de la grille ne satisfait la règle v4 : lambda provisoire (voir calibrer_electre_tri_france_v4.py) ; à valider"}
            ps, op = ce.classer(g, pq, lam, **ce.options_complet(cle, profils_json))
            resultats["configurations"][cle] = {
                "lambda": lam, "pessimiste": cf.repartition(ps), "optimiste": cf.repartition(op), "incomparables": round(100 * float((ps != op).mean()), 1),
                "qpv": {"n": int(avec_qpv.sum()), "pessimiste": cf.repartition(ps[avec_qpv]), "optimiste": cf.repartition(op[avec_qpv]), "incomparables": round(100 * float((ps[avec_qpv] != op[avec_qpv]).mean()), 1)},
                "sans_qpv": {"n": int((~avec_qpv).sum()), "pessimiste": cf.repartition(ps[~avec_qpv])},
            }
            print(f"{cle:<34} lambda {lam:.2f}{' (provisoire)' if regle is None else ''} : France {cf.repartition(ps)} (incomparables {resultats['configurations'][cle]['incomparables']} %) ; avec quartier {cf.repartition(ps[avec_qpv])}")
    # les huit configurations existantes n'ont pas changé d'un octet
    for cle, avant in anciens.items():
        assert json.dumps(cal["configurations"][cle], sort_keys=True) == avant, cle
    # part des communes françaises avec quartier prioritaire en classe basse selon lambda (sans veto), pour les six nouvelles configurations
    resultats["qpv_selon_lambda"] = {}
    for cle in ce.CONFIGS_BETTI:
        lignes = []
        for lam in ce.LAMBDAS_CALIBRAGE:
            ps, op = ce.classer(g, pq, lam, **ce.options_complet(cle, profils_json))
            lignes.append({"lambda": lam, "classe_basse": round(100 * float((ps[avec_qpv] == 0).mean()), 1), "incomparables": round(100 * float((ps[avec_qpv] != op[avec_qpv]).mean()), 1),
                           "classe_basse_sans_quartier": round(100 * float((ps[~avec_qpv] == 0).mean()), 1)})
        resultats["qpv_selon_lambda"][cle] = lignes
    (ce.DONNEES / "calibrage_france.json").write_text(json.dumps(cal, ensure_ascii=False), encoding="utf-8")
    (ce.DONNEES / "resultats_france_v4.json").write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nrègle v4 (plafonds 20 / 25 / 30 %) :")
    for cle, v in cal["regle_v4"]["lambda"].items():
        print(f"  {cle:<34} {v}")


if __name__ == "__main__":
    sys.exit(main())

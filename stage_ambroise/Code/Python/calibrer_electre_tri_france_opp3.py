"""
Calibrage d'ELECTRE TRI sur la France métropolitaine pour les six configurations « Opp3 : usage / arrêt » (p20_50_80 avec poids égaux, Betti Corse et Betti France P1-P99),
règle de lambda v4 (aucune classe pessimiste sous 5 %, au plus 25 % d'incomparables ; plafonds de 20 % et 30 % donnés pour information).

Ne modifie rien aux 14 configurations existantes : complète
  Données/electre_tri/calibrage_france.json     tableaux de calibrage des six configurations (mêmes colonnes) et lambda de la règle v4 (bloc « regle_v4 »)
  Données/electre_tri/resultats_france_opp3.json  répartition de la France (et des communes avec quartier prioritaire) au lambda par défaut
Lit Données/electre_tri/opp3_variantes.json (produit par opp3_variantes.py, lancé d'abord) et recalcule l'Opp3 de chaque variante pour les 34 689 communes (opp3_variantes.charger).

Usage (depuis stage_ambroise/Code/Python/) :  python calibrer_electre_tri_france_opp3.py
"""
import datetime
import json
import sys

import numpy as np

import calibrer_electre_tri_france as cf
import calibrer_electre_tri_france_v4 as v4
import construire_electre_tri as ce
import opp3_variantes as ov


def main():
    d = ov.charger()
    F = d["F"]
    g0 = F.to_numpy(float)
    j3 = ce.INDICATEURS.index("Opp3")
    avec_qpv = (F["Cho1"] < 1).to_numpy()
    profils_json = json.loads((ce.DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    assert cal["communes"] == len(F)
    anciens = {cle: json.dumps(cal["configurations"][cle], sort_keys=True) for cle in cal["configurations"]}
    anciens_v4 = {cle: json.dumps(v, sort_keys=True) for cle, v in cal["regle_v4"]["lambda"].items()}
    resultats = {"calcule_le": str(datetime.date.today()), "communes": int(len(F)), "communes_avec_qpv": int(avec_qpv.sum()), "configurations": {}}
    for cle in ce.CONFIGS_OPP3:
        v = ce.CONFIGURATIONS[cle]["opp3"]
        g = g0.copy()
        g[:, j3] = d["opp3"][v].reindex(F.index).to_numpy()
        g = np.asfortranarray(g)                   # même disposition en mémoire que F.to_numpy() des calibrages précédents (aux égalités exactes à lambda = 0,50, l'ordre des sommes compte)
        sans, avec = cf.tableau(g, profils_json, cle, False), cf.tableau(g, profils_json, cle, True)
        par_plafond = {f"{int(100 * pl)}": v4.lambda_regle_v4(sans, pl) for pl in ce.LAMBDA_PLAFONDS}
        cal["regle_v4"]["lambda"][cle] = par_plafond
        regle = par_plafond[f"{int(100 * ce.PLAFOND_DEFAUT)}"]
        lam = regle if regle is not None else v4.lambda_provisoire_v4(sans, ce.PLAFOND_DEFAUT)
        cal["configurations"][cle] = {
            "sans_veto": sans, "avec_veto": avec, "lambda_regle": regle, "lambda_defaut": lam, "regle_de_choix_verifiee_sur": "sans veto (règle v4 : aucune classe sous 5 %, au plus 25 % d'incomparables)",
            "lambda_provisoire": regle is None, "note": "" if regle is not None else "aucun lambda de la grille ne satisfait la règle v4 : lambda provisoire (voir calibrer_electre_tri_france_v4.py) ; à valider"}
        ps, op = ce.classer(g, profils_json["profils"], lam, **ce.options_complet(cle, profils_json))
        resultats["configurations"][cle] = {
            "opp3": v, "lambda": lam, "lambda_provisoire": regle is None, "regle_v4": par_plafond, "pessimiste": cf.repartition(ps), "optimiste": cf.repartition(op),
            "incomparables": round(100 * float((ps != op).mean()), 1),
            "qpv": {"n": int(avec_qpv.sum()), "pessimiste": cf.repartition(ps[avec_qpv]), "optimiste": cf.repartition(op[avec_qpv]), "incomparables": round(100 * float((ps[avec_qpv] != op[avec_qpv]).mean()), 1)},
            "sans_qpv": {"n": int((~avec_qpv).sum()), "pessimiste": cf.repartition(ps[~avec_qpv])}}
        print(f"{cle:<34} lambda {lam:.2f}{' (provisoire)' if regle is None else ''} règle v4 {par_plafond} : France {cf.repartition(ps)} (incomparables {resultats['configurations'][cle]['incomparables']} %)")
    for cle, avant in anciens.items():
        if cle not in ce.CONFIGS_OPP3:
            assert json.dumps(cal["configurations"][cle], sort_keys=True) == avant, cle
    for cle, avant in anciens_v4.items():
        if cle not in ce.CONFIGS_OPP3:
            assert json.dumps(cal["regle_v4"]["lambda"][cle], sort_keys=True) == avant, cle
    (ce.DONNEES / "calibrage_france.json").write_text(json.dumps(cal, ensure_ascii=False), encoding="utf-8")
    (ce.DONNEES / "resultats_france_opp3.json").write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())

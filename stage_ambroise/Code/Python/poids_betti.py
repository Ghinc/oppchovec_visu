"""
Poids de Betti et al. (2008) entre les trois dimensions (Opp, Cho, Vec), calculés de trois façons, pour les configurations ELECTRE TRI « betti_* ».

Formule : exactement calculerPkBetti de Code/WEB/script.js, sur les scores de dimension 0-1 (moyenne des indicateurs normalisés de la dimension : Opp 1/4 chacun, Cho 1/2, Vec 1/4) :
  p1_k = écart-type / moyenne (écart-type de la population, diviseur N)
  p2_k = 1 / moyenne sur k' de |corrélation de Pearson(k, k')|   (k' parcourt les 3 dimensions, k lui-même compris : rho_kk = 1)
  p_k  = p1_k x p2_k, normalisé pour que la somme des trois vaille 1
Dans chaque dimension, le poids est ensuite partagé à égalité entre ses indicateurs (Opp : p/4 chacun, Cho : p/2, Vec : p/4).

Trois populations / normalisations :
  betti_corse         les 360 communes corses, données actuelles de l'appli (data_scores_0_10.json), min-max de chaque indicateur sur la Corse (comme l'appli) ;
  betti_france        communes de France métropolitaine qui ont les 10 indicateurs (calibrer_electre_tri_france.indicateurs_france), min-max sur la France ;
  betti_france_p1p99  idem, mais normalisation entre les percentiles 1 et 99 de chaque indicateur (valeurs ramenées dans [0, 1]).

Écrit Données/electre_tri/poids_betti.json (ingrédients et poids), lu par construire_electre_tri.py.

Usage (depuis stage_ambroise/Code/Python/) :  python poids_betti.py [dossier scripts_et_resultats]
"""

import datetime
import json
import sys

import numpy as np

import construire_electre_tri as ce

DIMS = ["Opp", "Cho", "Vec"]
VARIANTES = ["betti_corse", "betti_france", "betti_france_p1p99"]
LIBELLES = {
    "egaux": "Poids égaux entre dimensions", "betti_corse": "Betti, calculé sur la Corse", "betti_france": "Betti, calculé sur la France",
    "betti_france_p1p99": "Betti, calculé sur la France (normalisation entre les percentiles 1 et 99)",
}


def scores_dimension(N):
    """Scores de dimension 0-1 (3 x communes) : moyenne des indicateurs normalisés de chaque dimension. N : communes x 10 indicateurs, dans [0, 1]."""
    return np.array([N[:, [ce.INDICATEURS.index(k) for k in ks]].mean(axis=1) for ks in ce.DIMENSIONS.values()])


def betti(M):
    """Ingrédients et poids de Betti pour des scores de dimension M (3 x communes), exactement comme calculerPkBetti."""
    moyenne, ecart = M.mean(axis=1), M.std(axis=1)                         # écart-type de la population (diviseur N)
    cv = ecart / moyenne
    corr = np.corrcoef(M)
    p2 = 1 / np.abs(corr).mean(axis=1)                                      # moyenne sur les 3 dimensions, soi-même compris
    brut = cv * p2
    pk = brut / brut.sum()
    return {"moyenne": moyenne.tolist(), "ecart_type": ecart.tolist(), "cv": cv.tolist(), "correlations": corr.tolist(), "moyenne_abs_correlations": np.abs(corr).mean(axis=1).tolist(),
            "p1": cv.tolist(), "p2": p2.tolist(), "p1_fois_p2": brut.tolist(), "pk": pk.tolist()}


def poids_indicateurs(pk):
    """Poids de chacun des 10 indicateurs : le poids de la dimension partagé à égalité entre ses indicateurs."""
    return {k: float(pk[i] / len(ks)) for i, (d, ks) in enumerate(ce.DIMENSIONS.items()) for k in ks}


def normaliser_minmax(g):
    mn, mx = g.min(axis=0), g.max(axis=0)
    return (g - mn) / (mx - mn), {"bas": mn.tolist(), "haut": mx.tolist()}


def normaliser_p1p99(g):
    p1, p99 = np.percentile(g, 1, axis=0), np.percentile(g, 99, axis=0)
    assert (p99 > p1).all(), f"percentiles 1 et 99 confondus : {dict(zip(ce.INDICATEURS, zip(p1, p99)))}"
    return np.clip((g - p1) / (p99 - p1), 0, 1), {"bas": p1.tolist(), "haut": p99.tolist()}


def calculer(g_corse, g_france):
    """Les trois jeux de poids. g_corse, g_france : communes x 10 indicateurs (valeurs brutes de l'appli, plus haut = mieux)."""
    sorties = {}
    for cle, g, norm in (("betti_corse", g_corse, normaliser_minmax), ("betti_france", g_france, normaliser_minmax), ("betti_france_p1p99", g_france, normaliser_p1p99)):
        N, bornes = norm(g)
        assert N.min() >= -1e-12 and N.max() <= 1 + 1e-12
        b = betti(scores_dimension(N))
        sorties[cle] = {"libelle": LIBELLES[cle], "communes": int(g.shape[0]), "normalisation": "min-max" if norm is normaliser_minmax else "percentiles 1 et 99 (valeurs ramenées dans [0, 1])",
                        "bornes": {k: [bornes["bas"][i], bornes["haut"][i]] for i, k in enumerate(ce.INDICATEURS)}, **b,
                        "dimensions": DIMS, "poids_indicateurs": poids_indicateurs(b["pk"])}
    return sorties


def main():
    import calibrer_electre_tri_france as cf
    dossier = sys.argv[1] if len(sys.argv) > 1 else cf.DOSSIER_DEFAUT
    F = cf.indicateurs_france(dossier).dropna()
    _, g_corse = ce.charger_communes()
    sorties = calculer(g_corse, F.to_numpy(float))
    egaux = np.array([1 / 3] * 3)
    sorties = {"calcule_le": str(datetime.date.today()), "formule": "calculerPkBetti (script.js) : p_k = cv_k x 1 / moyenne|rho_kk'| normalisé ; poids de dimension partagé à égalité entre ses indicateurs",
               "egaux": {"libelle": LIBELLES["egaux"], "pk": egaux.tolist(), "poids_indicateurs": poids_indicateurs(egaux)}, **sorties}
    (ce.DONNEES / "poids_betti.json").write_text(json.dumps(sorties, ensure_ascii=False, indent=1), encoding="utf-8")
    for cle in ["egaux", *VARIANTES]:
        print(f"{cle:<20} " + "  ".join(f"{d} {100 * x:5.2f} %" for d, x in zip(DIMS, sorties[cle]["pk"])))


if __name__ == "__main__":
    sys.exit(main())

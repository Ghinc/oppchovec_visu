"""
Valide l'implémentation numpy d'ELECTRE TRI (construire_electre_tri.py) contre la bibliothèque py-mcda (paquet pip « mcda », classe ElectreTri) sur les 360 communes.

py-mcda n'accepte qu'UN seuil d'indifférence, de préférence et de veto par critère : elle ne gère pas les seuils propres à chaque profil. Pour valider quand même les seuils q_j(b_h) et p_j(b_h) :
on fait tourner py-mcda une fois par profil (ElectreTri à un seul profil, donc deux catégories, avec les seuils de CE profil), puis on recompose les classes comme le fait ELECTRE TRI-B :
  pessimiste = plus haut profil h tel que « la commune surclasse b_h » (la commune est dans la catégorie du haut du tirage h) ;
  optimiste  = premier profil h tel que « b_h est strictement préféré à la commune » (la commune est dans la catégorie du bas du tirage h en règle optimiste).
Chaque tirage utilise le calcul de concordance, de discordance et de crédibilité de py-mcda ; seule la recomposition par profil est faite ici (c'est l'affectation habituelle d'ELECTRE TRI-B).
La version précédente (seuils constants) est aussi validée avec les trois profils d'un coup, comme le 2026-10-21.

Usage (depuis stage_ambroise/Code/Python/, paquet mcda installé : pip install mcda) :
    python valider_electre_tri_pymcda.py [configuration ...]
"""

import json
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import construire_electre_tri as ce                                # noqa: E402
from mcda import PerformanceTable                                  # noqa: E402
from mcda.outranking.electre import ElectreTri                     # noqa: E402


def classes_pymcda(g, noms, prof, q, p, v, lam, w=None, bloc=45):
    """Idem par blocs de `bloc` communes : la classe d'une commune ne dépend que de ses comparaisons avec les profils, mais construct() calcule aussi toutes les paires commune-commune
    (coût quadratique) ; par blocs, la validation de 360 communes passe de plusieurs minutes à moins d'une minute par jeu de paramètres, avec les mêmes résultats."""
    sorties = [_classes_pymcda_bloc(g[i:i + bloc], noms[i:i + bloc], prof, q, p, v, lam, w) for i in range(0, len(noms), bloc)]
    return np.concatenate([x[0] for x in sorties]), np.concatenate([x[1] for x in sorties])


def _classes_pymcda_bloc(g, noms, prof, q, p, v, lam, w=None):
    """Classes (pessimiste, optimiste) calculées à partir des crédibilités de py-mcda, un profil à la fois (seuils q[h], p[h] de ce profil). g : N x m ; prof, q, p : H x m ; v : m.
    sigma(a, b_h) et sigma(b_h, a) viennent de ElectreTri.construct() ; l'affectation (pessimiste : plus haut profil surclassé ; optimiste : premier profil strictement préféré) est celle d'ELECTRE TRI-B."""
    H = prof.shape[0]
    cols = ce.INDICATEURS
    v_lib = np.where(np.isinf(v), 1e12, v)
    perf = PerformanceTable(pd.DataFrame(g, columns=cols, index=noms))
    poids = dict(zip(cols, ce.POIDS if w is None else w))          # poids de la configuration (égaux entre dimensions, ou de Betti)
    ab, ba = [], []
    for h in range(H):
        m = ElectreTri(perf, poids, PerformanceTable(pd.DataFrame(prof[h:h + 1], columns=cols, index=["b"])),
                       dict(zip(cols, q[h])), dict(zip(cols, p[h])), dict(zip(cols, v_lib)), lam, categories=["bas", "haut"])
        cred = m.construct().data
        ab.append(cred.loc[noms, "b"].to_numpy(float) >= lam - ce.TOLERANCE)   # même tolérance aux égalités crédibilité = lambda que les trois implémentations
        ba.append(cred.loc["b", noms].to_numpy(float) >= lam - ce.TOLERANCE)
    pess = np.zeros(len(noms), dtype=int)
    for h in range(H - 1, -1, -1):
        pess = np.where((pess == 0) & ab[h], h + 1, pess)
    opt = np.full(len(noms), H, dtype=int)
    trouve = np.zeros(len(noms), dtype=bool)
    for h in range(H):
        pref = ba[h] & ~ab[h]
        opt = np.where(~trouve & pref, h, opt)
        trouve |= pref
    return pess, opt


def main():
    profils_json = json.loads((ce.DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    calibrage = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    communes, g = ce.charger_communes()
    total, ok = 0, 0
    cles = sys.argv[1:] or list(ce.CONFIGURATIONS)          # configurations à valider (par défaut toutes ; chacune prend plusieurs minutes)
    for cle in cles:
        kw = ce.options_complet(cle, profils_json)
        w = kw.pop("w")
        lam0 = ce.lambda_defaut(cle, calibrage)
        gv = ce.valeurs_config(g, communes, cle)                  # configurations « Opp3 » : Opp3 de la variante
        for lam, veto in ((lam0, None), (lam0, ce.V_FRAC)) + (((0.60, None),) if cle in ce.CONFIGS_BETTI + ce.CONFIGS_OPP3 and lam0 != 0.60 else ()):
            prof, q, p, v, sens, _ = ce.parametres_numeriques(profils_json["profils"], v_frac=veto, **kw)           # kw : profils et écart interquartile d'Opp3 de la variante pour les configurations « Opp3 »
            mine = ce.electre_tri(gv, prof, w, q, p, v, lam)
            try:
                lib = classes_pymcda(gv, communes, prof, q, p, v, lam, w)
            except Exception as e:                                  # seuils nuls (variante Cho1 au profil du haut) : py-mcda divise par p - q
                print(f"{cle:<16} lambda {lam:.2f} veto {'aucun' if veto is None else veto:<6} : py-mcda ne calcule pas ({type(e).__name__}: {str(e)[:60]})")
                continue
            for etiq, a, b in (("pessimiste", mine[0], lib[0]), ("optimiste", mine[1], lib[1])):
                n = int((a == b).sum())
                total += 360
                ok += n
                print(f"{cle:<16} lambda {lam:.2f} veto {'aucun' if veto is None else veto:<6} {etiq:<10} : {n}/360 identiques")
    print(f"TOTAL : {ok}/{total} classes identiques")
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())

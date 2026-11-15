"""
Chiffres de l'indice courant avant / après Opp3 = (v + g + h) / 3 (article European Planning Studies), seul et avec le nouveau Cho1 (novembre 2026).

Quatre états, recalculés à partir des 10 indicateurs (mêmes formules que l'appli : min-max sur la Corse, p_k de Betti, alpha = 2,5, beta = 1,5, sur 10, Jenks à 5 classes) :
  avant      commit 9d0ffb8 (ancien Cho1, ancien Opp3)
  cho1_seul  avant + Cho1 de la branche
  opp3_seul  avant + Opp3 de la branche
  les_deux   la branche (dossier de travail)
Plus : croisement usage (ancien g) / accès (nouveau g) en Corse, série 2016-2021 avant / après.

Usage (depuis ce dossier) : python3 chiffres_avant_apres.py <sources avant Opp3 (json)> <série avant Opp3 (json)>  ->  chiffres_avant_apres.json
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "analyses" / "cho1_part"))
from chiffres_avant_apres import DIMENSIONS, INDICATEURS, ALPHA, BETA, WEB, avant, apres, classes, jenks, min_max, pk_detail, rang  # noqa: E402

SUIVIES = ["Ajaccio", "Bastia", "Porto-Vecchio", "Île-Rousse", "Corte", "Calvi", "Bonifacio", "Alata", "Afa", "Bastelicaccia", "Furiani", "Biguglia", "Lucciana"]


def indicateurs(lire):
    data = json.loads(lire(f"{WEB}/data_scores_0_10.json"))
    return pd.DataFrame({i: {n: data[n][i] for n in data} for i in INDICATEURS})


def calculer(ind):
    s = pd.DataFrame({d: sum(min_max(ind[i]) for i in inds) / len(inds) for d, inds in DIMENSIONS.items()})
    pk = pk_detail(s)[0]
    ib = 10 * min_max((1 / 3) * ((s ** BETA) * pk).sum(axis=1) ** (ALPHA / BETA))
    ie = 10 * min_max((1 / 3) * (s ** BETA).sum(axis=1) ** (ALPHA / BETA))
    opp10 = 10 * min_max(s["Opp"])
    jb, je, jo = jenks(ib), jenks(ie), jenks(opp10)
    return {"s": s, "pk": pk, "ib": ib, "ie": ie, "opp10": opp10, "cb": classes(ib, jb), "ce": classes(ie, je), "co": classes(opp10, jo),
            "rb": rang(ib), "re": rang(ie), "ro": rang(opp10), "jb": jb}


def comparer(A, B):
    out = {}
    for cle, (ia, ib_, ra, rb, ca, cb) in {"betti": ("ib", "ib", "rb", "rb", "cb", "cb"), "egal": ("ie", "ie", "re", "re", "ce", "ce"), "opp": ("opp10", "opp10", "ro", "ro", "co", "co")}.items():
        d = B[rb] - A[ra]
        out[cle] = {"spearman": float(spearmanr(A[ia], B[ib_]).statistic), "ecart_median": float(d.abs().median()), "ecart_max": int(d.abs().max()),
                    "nb_ecart_10_plus": int((d.abs() >= 10).sum()), "changements_classe": int((A[ca] != B[cb]).sum()),
                    "plus_gros_gains": [(n, int(A[ra][n]), int(B[rb][n])) for n in d.sort_values(kind="stable").index[:8] if d[n] < 0],
                    "plus_gros_reculs": [(n, int(A[ra][n]), int(B[rb][n])) for n in d.sort_values(ascending=False, kind="stable").index[:8] if d[n] > 0]}
    return out


def serie(d):
    c = d["communes"]
    out = {"p_k": d["p_k_betti"]}
    for v in ("OppChoVec", "Opp"):
        dv = np.array([c[n]["2021"]["scores_0_10"][v] - c[n]["2016"]["scores_0_10"][v] for n in c])
        out[v] = {"progression": int((dv > 0.5).sum()), "stables": int(((dv >= -0.5) & (dv <= 0.5)).sum()), "recul": int((dv < -0.5).sum()), "ecart_type_variation": float(dv.std())}
    o3 = np.array([c[n]["2021"]["indicateurs"]["Opp3"] - c[n]["2016"]["indicateurs"]["Opp3"] for n in c])
    out["opp3_variation_abs_moyenne_sur_echelle"] = float(np.abs(o3).mean() / (d["echelle"]["Opp3"][1] - d["echelle"]["Opp3"][0]))
    return out


def main():
    src_avant_opp3, serie_avant_opp3 = sys.argv[1], sys.argv[2]
    IA, ID = indicateurs(avant), indicateurs(apres)
    IB, IC = IA.copy(), IA.copy()
    IB["Cho1"], IC["Opp3"] = ID["Cho1"], ID["Opp3"]
    E = {k: calculer(v) for k, v in {"avant": IA, "cho1_seul": IB, "opp3_seul": IC, "les_deux": ID}.items()}
    R = {"etats": {}, "comparaisons_a_avant": {}}
    for k, e in E.items():
        R["etats"][k] = {"pk": dict(zip(["Opp", "Cho", "Vec"], map(float, e["pk"]))),
                         "villes": {n: {"opp3": float((IA if k in ("avant", "cho1_seul") else ID)["Opp3"][n]), "score_opp": float(e["opp10"][n]), "rang_opp": int(e["ro"][n]),
                                        "indice_betti": float(e["ib"][n]), "rang_betti": int(e["rb"][n]), "classe_betti": int(e["cb"][n]),
                                        "indice_egal": float(e["ie"][n]), "rang_egal": int(e["re"][n])} for n in SUIVIES},
                         "top10_betti": list(e["rb"].sort_values(kind="stable").index[:10]), "bas10_betti": list(e["rb"].sort_values(kind="stable").index[-10:]),
                         "jenks_betti": e["jb"]}
        if k != "avant":
            R["comparaisons_a_avant"][k] = comparer(E["avant"], e)
    R["opp3_seul_vs_cho1_seul"] = comparer(E["cho1_seul"], E["les_deux"])

    # croisement usage / accès (Corse)
    sa = json.loads(Path(src_avant_opp3).read_text(encoding="utf-8"))["communes"]
    sb = json.loads(apres("stage_ambroise/Données/indice_v2/sources_indice_v2.json"))["communes"]
    u = pd.Series({n: int(sa[n]["Opp3"]["tc"] > 0) for n in sa}); g = pd.Series({n: sb[n]["Opp3"]["g"] for n in sb})
    R["croisement_usage_acces"] = {"usage_et_acces": int(((u == 1) & (g == 1)).sum()), "usage_sans_acces": int(((u == 1) & (g == 0)).sum()),
                                   "acces_sans_usage": int(((u == 0) & (g == 1)).sum()), "ni_l_un_ni_l_autre": int(((u == 0) & (g == 0)).sum()),
                                   "liste_usage_sans_acces": sorted(g.index[(u == 1) & (g == 0)]), "liste_acces_sans_usage": sorted(g.index[(u == 0) & (g == 1)])}
    R["opp3_echelle"] = {"avant": [float(IA.Opp3.min()), float(IA.Opp3.max())], "apres": [float(ID.Opp3.min()), float(ID.Opp3.max())]}
    R["serie"] = {"avant": serie(json.loads(Path(serie_avant_opp3).read_text(encoding="utf-8"))), "apres": serie(json.loads(apres(f"{WEB}/serie_temporelle.json")))}
    (ICI / "chiffres_avant_apres.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps({k: R[k] for k in ("comparaisons_a_avant", "croisement_usage_acces", "serie")}, ensure_ascii=False, default=float, indent=1)[:6000])


if __name__ == "__main__":
    main()

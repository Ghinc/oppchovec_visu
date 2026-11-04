"""
Chiffres de l'indice courant avant / après le changement de Cho2 (novembre 2026), pour la section « Chiffres qui changent » du rapport.

Avant = étiquette Git indice-courant-v2-cho2-pop-totale ; après = fichiers de la branche (dossier de travail).
Mêmes formules que l'appli (script.js : min-max sur la Corse, p_k de Betti et al., alpha = 2,5, beta = 1,5, passage sur 10, Jenks à 5 classes) ;
fourchettes de rang avec rang_fourchette.js (exécuté sous Node).

Usage (depuis ce dossier) : python3 chiffres_avant_apres.py   ->  chiffres_avant_apres.json
"""

import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau, spearmanr

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
ETIQUETTE = "indice-courant-v2-cho2-pop-totale"
WEB = "stage_ambroise/Code/WEB"
ALPHA, BETA = 2.5, 1.5
DIMENSIONS = {"Opp": ["Opp1", "Opp2", "Opp3", "Opp4"], "Cho": ["Cho1", "Cho2"], "Vec": ["Vec1", "Vec2", "Vec3", "Vec4"]}
INDICATEURS = [k for v in DIMENSIONS.values() for k in v]
SUIVIES = ["Ajaccio", "Bastia", "Porto-Vecchio", "Afa", "Érone"]


def avant(chemin):
    return subprocess.run(["git", "show", f"{ETIQUETTE}:{chemin}"], cwd=RACINE, capture_output=True, check=True).stdout.decode("utf-8")


def apres(chemin):
    return (RACINE / chemin).read_text(encoding="utf-8")


def js_objet(texte):
    """Contenu JSON d'un fichier « const X = {...}; »."""
    return json.loads(texte[texte.index("{"): texte.rindex("}") + 1])


def min_max(s):
    return (s - s.min()) / (s.max() - s.min())


def pk_detail(s):
    x = s[["Opp", "Cho", "Vec"]].to_numpy()
    cv = x.std(axis=0, ddof=0) / x.mean(axis=0)
    rho = np.abs(np.corrcoef(x, rowvar=False)).mean(axis=1)
    p = cv / rho
    return p / p.sum(), cv, rho


def jenks(valeurs, n=5):
    """calculerJenksBreaks de script.js."""
    v = np.sort(np.asarray(valeurs, dtype=float)); N = len(v)
    ps, ps2 = np.concatenate([[0], np.cumsum(v)]), np.concatenate([[0], np.cumsum(v * v)])
    ssd = lambda i, j: (ps2[j + 1] - ps2[i]) - (ps[j + 1] - ps[i]) ** 2 / (j - i + 1)
    dp = np.full((N + 1, n + 1), np.inf); prev = np.zeros((N + 1, n + 1), dtype=int); dp[0, 0] = 0
    for i in range(1, N + 1):
        dp[i, 1] = ssd(0, i - 1)
    for k in range(2, n + 1):
        for i in range(k, N + 1):
            for m in range(k - 1, i):
                c = dp[m, k - 1] + ssd(m, i - 1)
                if c < dp[i, k]:
                    dp[i, k], prev[i, k] = c, m
    br, i = [], N
    for k in range(n, 1, -1):
        m = prev[i, k]; br.insert(0, float(v[m - 1])); i = m
    return [0.0] + br + [10.0]


def classes(v, seuils):
    return v.apply(lambda x: int(np.searchsorted(seuils[1:-1], x, side="left") + 1))


def rang(v):
    return v.rank(ascending=False, method="min").astype(int)


def fourchettes(scores):
    """Meilleur et pire rang possibles (rang_fourchette.js)."""
    with tempfile.TemporaryDirectory() as d:
        entree = Path(d) / "scores.json"
        entree.write_text(json.dumps(scores), encoding="utf-8")
        code = (f"const R = require({json.dumps(str(RACINE / WEB / 'rang_fourchette.js'))});"
                f"const s = JSON.parse(require('fs').readFileSync({json.dumps(str(entree))}, 'utf8'));"
                "const c = R.comparerUnites(s); const o = {}; for (const n of c.noms) o[n] = R.fourchetteRang(c, n);"
                "process.stdout.write(JSON.stringify(o));")
        return json.loads(subprocess.run(["node", "-e", code], capture_output=True, check=True).stdout)


def etat(lire):
    data = json.loads(lire(f"{WEB}/data_scores_0_10.json"))
    ind = pd.DataFrame({i: {n: data[n][i] for n in data} for i in INDICATEURS})
    s = pd.DataFrame({d: sum(min_max(ind[i]) for i in inds) / len(inds) for d, inds in DIMENSIONS.items()})
    pk, cv, rho = pk_detail(s)
    brut_b = (1 / 3) * ((s ** BETA) * pk).sum(axis=1) ** (ALPHA / BETA)
    brut_e = (1 / 3) * (s ** BETA).sum(axis=1) ** (ALPHA / BETA)
    ib, ie = 10 * min_max(brut_b), 10 * min_max(brut_e)
    cho10 = 10 * min_max(s["Cho"])
    jb, je, jc = jenks(ib), jenks(ie), jenks(cho10)
    seuils = json.loads(lire(f"{WEB}/seuils_jenks_optimal_gvf.json"))
    f = fourchettes({n: {"Score_Opp": s.loc[n, "Opp"], "Score_Cho": s.loc[n, "Cho"], "Score_Vec": s.loc[n, "Vec"]} for n in s.index})
    larg = pd.Series({n: v["largeur"] for n, v in f.items()})
    lisa = {k: js_objet(lire(f"{WEB}/{k}.js")) for k in ["lisa_data", "lisa_data_1pct", "lisa_data_betti", "lisa_data_betti_1pct"]}
    cah = {k: json.loads(lire(f"{WEB}/cah_{k}_clusters.json")) for k in (3, 5)}
    return {"ind": ind, "s": s, "pk": pk, "cv": cv, "rho": rho, "ib": ib, "ie": ie, "cho10": cho10, "jb": jb, "je": je, "jc": jc,
            "cb": classes(ib, jb), "ce": classes(ie, je), "cc": classes(cho10, jc), "rb": rang(ib), "re": rang(ie),
            "seuils_fichier": seuils, "fourchettes": f, "largeur": larg, "lisa": lisa, "cah": cah}


def resume(e):
    ind, ib, ie = e["ind"], e["ib"], e["ie"]
    eff = lambda c: {int(k): int(v) for k, v in c.value_counts().sort_index().items()}
    r = {
        "pk": dict(zip(["Opp", "Cho", "Vec"], e["pk"])), "cv": dict(zip(["Opp", "Cho", "Vec"], e["cv"])), "moyenne_abs_rho": dict(zip(["Opp", "Cho", "Vec"], e["rho"])),
        "cho2_min": float(ind.Cho2.min()), "cho2_min_communes": sorted(ind.index[ind.Cho2 == ind.Cho2.min()]),
        "cho2_max": float(ind.Cho2.max()), "cho2_nb_au_max": int((ind.Cho2 == ind.Cho2.max()).sum()), "cho2_mediane": float(ind.Cho2.median()), "cho2_moyenne": float(ind.Cho2.mean()),
        "indice_betti_0": sorted(ib.index[ib == 0]), "indice_betti_10": sorted(ib.index[ib == 10]),
        "indice_egal_0": sorted(ie.index[ie == 0]), "indice_egal_10": sorted(ie.index[ie == 10]),
        "cho_0": sorted(e["cho10"].index[e["cho10"] == 0]), "cho_10_nb": int((e["cho10"] == 10).sum()),
        "spearman_betti_egal": spearmanr(ib, ie).statistic, "kendall_betti_egal": kendalltau(ib, ie).statistic,
        "ajaccio": {"betti": float(ib["Ajaccio"]), "egal": float(ie["Ajaccio"]), "rang_betti": int(e["rb"]["Ajaccio"]), "rang_egal": int(e["re"]["Ajaccio"])},
        "jenks_indice_betti": e["jb"], "effectifs_indice_betti": eff(e["cb"]),
        "jenks_indice_egal": e["je"], "effectifs_indice_egal": eff(e["ce"]),
        "jenks_cho": e["jc"], "effectifs_cho": eff(e["cc"]),
        "fourchette_largeur": {"min": int(e["largeur"].min()), "mediane": float(e["largeur"].median()), "max": int(e["largeur"].max()),
                               "communes_largeur_max": sorted(e["largeur"].index[e["largeur"] == e["largeur"].max()]),
                               "nb_rang_fixe": int((e["largeur"] == 0).sum())},
        "fourchettes_suivies": {n: {**e["fourchettes"][n], "rang_betti": int(e["rb"][n])} for n in SUIVIES},
        "top10_betti": list(e["rb"].sort_values().index[:10]), "bas10_betti": list(e["rb"].sort_values().index[-10:]),
        "lisa": {k: v["metadata"].get("nb_significatives") for k, v in e["lisa"].items()},
        "moran_I": {k: v["metadata"].get("moran_global_I") for k, v in e["lisa"].items()},
        "cah_effectifs": {k: {int(a): int(b) for a, b in pd.Series([c if not isinstance(c, dict) else c.get("cluster") for c in v["clusters"].values()]).value_counts().sort_index().items()} for k, v in e["cah"].items()},
    }
    return r


def serie(d):
    """Résumé de la série 2016-2021 comme l'onglet Évolution (evolution.js : hausse > +0,5, baisse < -0,5, stable entre les deux)."""
    c = d["communes"]
    out = {"p_k": d["p_k_betti"], "seuils_jenks_indice": d["seuils_jenks"]["OppChoVec"], "seuils_jenks_variation_indice": d["seuils_jenks_variation"]["OppChoVec"]}
    for v in ("OppChoVec", "Cho"):
        x0 = np.array([c[n]["2016"]["scores_0_10"][v] for n in c]); x1 = np.array([c[n]["2021"]["scores_0_10"][v] for n in c])
        w0 = np.array([c[n]["2016"]["composantes"]["Cho2"]["population"] for n in c]); w1 = np.array([c[n]["2021"]["composantes"]["Cho2"]["population"] for n in c])
        dv = x1 - x0
        out[v] = {"moyenne_2016": float(x0.mean()), "moyenne_2021": float(x1.mean()),
                  "moyenne_ponderee_2016": float((x0 * w0).sum() / w0.sum()), "moyenne_ponderee_2021": float((x1 * w1).sum() / w1.sum()),
                  "progression": int((dv > 0.5).sum()), "stables": int(((dv >= -0.5) & (dv <= 0.5)).sum()), "recul": int((dv < -0.5).sum())}
    cho2 = {an: np.array([c[n][an]["indicateurs"]["Cho2"] for n in c]) for an in ("2016", "2021")}
    out["Cho2"] = {an: {"mediane": float(np.median(v)), "moyenne": float(v.mean()), "min": float(v.min()), "a_100": int((v >= 100 - 1e-9).sum())} for an, v in cho2.items()}
    return out


def main():
    A, B = etat(avant), etat(apres)
    R = {"avant": resume(A), "apres": resume(B)}
    chg = B["cb"] != A["cb"]
    R["changements_classe_betti"] = [{"commune": n, "classe_avant": int(A["cb"][n]), "classe_apres": int(B["cb"][n]), "rang_avant": int(A["rb"][n]), "rang_apres": int(B["rb"][n]),
                                      "cho2_avant": float(A["ind"].Cho2[n]), "cho2_apres": float(B["ind"].Cho2[n])} for n in A["cb"].index[chg]]
    chg_e = B["ce"] != A["ce"]
    R["nb_changements_classe_egal"] = int(chg_e.sum())
    R["nb_changements_classe_cho"] = int((B["cc"] != A["cc"]).sum())
    d = (B["rb"] - A["rb"])
    R["rangs"] = {"spearman": spearmanr(A["ib"], B["ib"]).statistic, "kendall": kendalltau(A["ib"], B["ib"]).statistic,
                  "ecart_median": float(d.abs().median()), "ecart_max": int(d.abs().max()), "commune_ecart_max": d.abs().idxmax(),
                  "nb_ecart_10_plus": int((d.abs() >= 10).sum()),
                  "plus_gros_reculs": [(n, int(A["rb"][n]), int(B["rb"][n])) for n in d.sort_values(ascending=False).index[:10]],
                  "plus_gros_gains": [(n, int(A["rb"][n]), int(B["rb"][n])) for n in d.sort_values().index[:10]]}
    # lien entre l'écart de Cho2 et la structure d'âge (lecture)
    v2 = json.loads(apres("stage_ambroise/Données/indice_v2/sources_indice_v2.json"))["communes"]
    part_16_17 = pd.Series({n: 100 * (c["Cho2"]["pop_16_plus"] - c["Cho2"]["pop_18_plus"]) / c["Cho2"]["pop_16_plus"] for n, c in v2.items()})
    part_etr = pd.Series({n: 100 * c["Cho2"]["etrangers_18_plus"] / c["Cho2"]["pop_18_plus"] for n, c in v2.items()})
    dcho2 = B["ind"].Cho2 - A["ind"].Cho2
    R["lecture"] = {"dcho2_mediane": float(dcho2.median()), "dcho2_min": float(dcho2.min()), "dcho2_max": float(dcho2.max()),
                    "nb_cho2_monte": int((dcho2 > 1e-9).sum()), "nb_cho2_baisse": int((dcho2 < -1e-9).sum()),
                    "spearman_dcho2_part_16_17": spearmanr(dcho2, part_16_17.reindex(dcho2.index)).statistic,
                    "spearman_drang_part_etrangers": spearmanr(d, part_etr.reindex(d.index)).statistic,
                    "spearman_drang_part_16_17": spearmanr(d, part_16_17.reindex(d.index)).statistic}
    R["serie"] = {}
    for f in ("serie_temporelle", "serie_temporelle_robuste"):
        R["serie"][f] = {"avant": serie(json.loads(avant(f"{WEB}/{f}.json"))), "apres": serie(json.loads(apres(f"{WEB}/{f}.json")))}
    (ICI / "chiffres_avant_apres.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps({k: R[k] for k in ["rangs", "lecture", "nb_changements_classe_egal", "nb_changements_classe_cho"]}, ensure_ascii=False, default=float, indent=1))


if __name__ == "__main__":
    main()

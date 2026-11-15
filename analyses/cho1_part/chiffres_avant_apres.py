"""
Chiffres de l'indice courant avant / après le changement de Cho1 (novembre 2026) : Cho1 = exp(- part de la population en QPV) au lieu de -ln(nombre de personnes en QPV).

Avant = commit 9d0ffb8 (tête de these_outil au départ de la branche) ; après = fichiers de la branche these_outil_cho1_part (dossier de travail).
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
ETIQUETTE = "9d0ffb8"
WEB = "stage_ambroise/Code/WEB"
ALPHA, BETA = 2.5, 1.5
DIMENSIONS = {"Opp": ["Opp1", "Opp2", "Opp3", "Opp4"], "Cho": ["Cho1", "Cho2"], "Vec": ["Vec1", "Vec2", "Vec3", "Vec4"]}
INDICATEURS = [k for v in DIMENSIONS.values() for k in v]
SUIVIES = ["Ajaccio", "Bastia", "Porto-Vecchio"]
EPCI_SUIVIS = {"242000354": "CA de Bastia", "242010056": "CA du Pays Ajaccien"}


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
    ind, ib, ie, s = e["ind"], e["ib"], e["ie"], e["s"]
    eff = lambda c: {int(k): int(v) for k, v in c.value_counts().sort_index().items()}
    n1 = min_max(ind.Cho1)
    return {
        "pk": dict(zip(["Opp", "Cho", "Vec"], e["pk"])), "cv": dict(zip(["Opp", "Cho", "Vec"], e["cv"])), "moyenne_abs_rho": dict(zip(["Opp", "Cho", "Vec"], e["rho"])),
        "correlations_dimensions": {f"{a}-{b}": float(np.corrcoef(s[a], s[b])[0, 1]) for a, b in (("Opp", "Cho"), ("Opp", "Vec"), ("Cho", "Vec"))},
        "cho1_min": float(ind.Cho1.min()), "cho1_max": float(ind.Cho1.max()),
        "villes": {n: {"cho1": float(ind.Cho1[n]), "cho1_normalise": float(n1[n]), "score_cho": float(e["cho10"][n]), "indice_betti": float(ib[n]), "indice_egal": float(ie[n]),
                       "rang_betti": int(e["rb"][n]), "rang_egal": int(e["re"][n]), "classe_betti": int(e["cb"][n]), "classe_cho": int(e["cc"][n]),
                       "fourchette": e["fourchettes"][n]} for n in SUIVIES},
        "indice_betti_0": sorted(ib.index[ib == 0]), "indice_betti_10": sorted(ib.index[ib == 10]),
        "indice_egal_0": sorted(ie.index[ie == 0]), "indice_egal_10": sorted(ie.index[ie == 10]),
        "cho_0": sorted(e["cho10"].index[e["cho10"] == 0]), "cho_10_nb": int((e["cho10"] == 10).sum()),
        "spearman_betti_egal": spearmanr(ib, ie).statistic, "kendall_betti_egal": kendalltau(ib, ie).statistic,
        "jenks_indice_betti": e["jb"], "effectifs_indice_betti": eff(e["cb"]),
        "jenks_indice_egal": e["je"], "effectifs_indice_egal": eff(e["ce"]),
        "jenks_cho": e["jc"], "effectifs_cho": eff(e["cc"]),
        "fourchette_largeur": {"min": int(e["largeur"].min()), "mediane": float(e["largeur"].median()), "max": int(e["largeur"].max()),
                               "communes_largeur_max": sorted(e["largeur"].index[e["largeur"] == e["largeur"].max()]),
                               "nb_rang_fixe": int((e["largeur"] == 0).sum())},
        "top10_betti": list(e["rb"].sort_values(kind="stable").index[:10]), "bas10_betti": list(e["rb"].sort_values(kind="stable").index[-10:]),
        "top10_egal": list(e["re"].sort_values(kind="stable").index[:10]), "bas10_egal": list(e["re"].sort_values(kind="stable").index[-10:]),
        "lisa": {k: v["metadata"].get("nb_significatives") for k, v in e["lisa"].items()},
        "cah_effectifs": {k: {int(a): int(b) for a, b in pd.Series([c if not isinstance(c, dict) else c.get("cluster") for c in v["clusters"].values()]).value_counts().sort_index().items()} for k, v in e["cah"].items()},
    }


def serie(d):
    """Résumé de la série 2016-2021 comme l'onglet Évolution (evolution.js : hausse > +0,5, baisse < -0,5, stable entre les deux)."""
    c = d["communes"]
    out = {"p_k": d["p_k_betti"]}
    for v in ("OppChoVec", "Cho"):
        x0 = np.array([c[n]["2016"]["scores_0_10"][v] for n in c]); x1 = np.array([c[n]["2021"]["scores_0_10"][v] for n in c])
        dv = x1 - x0
        out[v] = {"moyenne_2016": float(x0.mean()), "moyenne_2021": float(x1.mean()),
                  "progression": int((dv > 0.5).sum()), "stables": int(((dv >= -0.5) & (dv <= 0.5)).sum()), "recul": int((dv < -0.5).sum())}
    out["villes"] = {n: {an: {"cho1": c[n][an]["indicateurs"]["Cho1"], "indice": c[n][an]["scores_0_10"]["OppChoVec"], "cho": c[n][an]["scores_0_10"]["Cho"]} for an in ("2016", "2021")} for n in SUIVIES}
    return out


def epci(lire, ind, s):
    """Cho1 et score Cho des deux agglomérations : moyenne des communes pondérée par la population 2020 (méthode précédente de l'appli), valeur exacte (nouvelle),
    moyenne simple ; score Cho sur 10 avec les bornes des communes, comme epci.js (Cho2 pondéré par la population 2023)."""
    e = {x["siren"]: x for x in json.loads(lire(f"{WEB}/epci_agregation.json"))["epci"]}
    lo, hi = ind.min(), ind.max()
    smin, smax = s["Cho"].min(), s["Cho"].max()
    out = {}
    for siren, nom in EPCI_SUIVIS.items():
        com = e[siren]["communes"]
        w = pd.Series({n: c["pop"]["Cho1"] for n, c in com.items()}); w2 = pd.Series({n: c["pop"]["Cho2"] for n, c in com.items()})
        c1 = ind.Cho1[w.index]
        cho2 = float((ind.Cho2[w2.index] * w2).sum() / w2.sum())
        valeurs = {"moyenne_ponderee": float((c1 * w).sum() / w.sum()), "moyenne_simple": float(c1.mean())}
        if (c1 <= 1).all() and (c1 > 0).all():
            valeurs["exacte"] = float(np.exp(-((-np.log(c1)) * w).sum() / w.sum()))
        score = lambda v: float(10 * (((v - lo.Cho1) / (hi.Cho1 - lo.Cho1) + (cho2 - lo.Cho2) / (hi.Cho2 - lo.Cho2)) / 2 - smin) / (smax - smin))
        out[nom] = {k: {"cho1": v, "score_cho": score(v)} for k, v in valeurs.items()}
    return out


def main():
    A, B = etat(avant), etat(apres)
    R = {"avant": resume(A), "apres": resume(B)}
    v2 = json.loads(apres("stage_ambroise/Données/indice_v2/sources_indice_v2.json"))["communes"]
    R["parts_qpv"] = {n: {k: v2[n]["Cho1"][k] for k in ("personnes_qpv", "population_2020", "part_qpv")} for n in SUIVIES}
    for cle, (ra, rb, ia, ib) in {"betti": (A["rb"], B["rb"], A["ib"], B["ib"]), "egal": (A["re"], B["re"], A["ie"], B["ie"])}.items():
        d = rb - ra
        R[f"rangs_{cle}"] = {"spearman": spearmanr(ia, ib).statistic, "kendall": kendalltau(ia, ib).statistic,
                             "ecart_median": float(d.abs().median()), "ecart_max": int(d.abs().max()), "communes_ecart_max": sorted(d.index[d.abs() == d.abs().max()]),
                             "nb_rang_change": int((d != 0).sum()), "nb_ecart_10_plus": int((d.abs() >= 10).sum()),
                             "top10_communs": sorted(set(R["avant"][f"top10_{cle}"]) & set(R["apres"][f"top10_{cle}"])),
                             "bas10_communs": sorted(set(R["avant"][f"bas10_{cle}"]) & set(R["apres"][f"bas10_{cle}"])),
                             "plus_gros_reculs": [(n, int(ra[n]), int(rb[n])) for n in d.sort_values(ascending=False, kind="stable").index[:10] if d[n] > 0],
                             "plus_gros_gains": [(n, int(ra[n]), int(rb[n])) for n in d.sort_values(kind="stable").index[:10] if d[n] < 0]}
    lister = lambda ca, cb, ra, rb: [{"commune": n, "classe_avant": int(ca[n]), "classe_apres": int(cb[n]), "rang_avant": int(ra[n]), "rang_apres": int(rb[n])} for n in ca.index[ca != cb]]
    R["changements_classe_betti"] = lister(A["cb"], B["cb"], A["rb"], B["rb"])
    R["changements_classe_egal"] = lister(A["ce"], B["ce"], A["re"], B["re"])
    R["changements_classe_cho"] = [{"commune": n, "classe_avant": int(A["cc"][n]), "classe_apres": int(B["cc"][n]), "score_avant": float(A["cho10"][n]), "score_apres": float(B["cho10"][n])}
                                   for n in A["cc"].index[A["cc"] != B["cc"]]]
    R["epci"] = {"avant": epci(avant, A["ind"], A["s"]), "apres": epci(apres, B["ind"], B["s"])}
    R["serie"] = {}
    for f in ("serie_temporelle", "serie_temporelle_robuste"):
        R["serie"][f] = {"avant": serie(json.loads(avant(f"{WEB}/{f}.json"))), "apres": serie(json.loads(apres(f"{WEB}/{f}.json")))}
    (ICI / "chiffres_avant_apres.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps({k: R[k] for k in ["rangs_betti", "rangs_egal", "epci"]}, ensure_ascii=False, default=float, indent=1))


if __name__ == "__main__":
    main()

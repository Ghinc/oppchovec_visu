"""
ELECTRE TRI, version de la thèse : chiffres avant / après pour le rapport. Ne modifie aucun fichier de l'application.

Scénarios (Corse et France métropolitaine) :
  ancien_onglet        ce qu'affichait l'onglet de these-v1 : quartiles, poids égaux, Opp3 avec bonus bus, lambda 0,70, Cho2 corrigé (configuration quartiles_bruts)
  retenue_ancien_cho2  configuration p20_50_80_usage_betti_france_p1p99 avec l'ancien Cho2 (paramètres de la branche electre_tri_opp3_offre, données de l'étiquette indice-courant-v2-cho2-pop-totale)
  cho2_poids_anciens   la même, Cho2 corrigé (valeurs corses et profils), poids encore ceux de l'ancien Cho2 : effet des valeurs et des profils seuls
  retenue              la même, Cho2 corrigé et poids recalculés : défaut de l'onglet
  quartiles_ancien_cho2  quartiles_bruts avec l'ancien Cho2, pour mesurer aussi l'effet de Cho2 dans l'ancienne configuration

Usage (depuis ce dossier) : python3 avant_apres.py   ->  avant_apres.json
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "stage_ambroise" / "Code" / "Python"))
import calibrer_electre_tri_france as cf     # noqa: E402
import construire_electre_tri as ce          # noqa: E402

CLE = "p20_50_80_usage_betti_france_p1p99"
SUIVIES = ("Ajaccio", "Bastia", "Porto-Vecchio", "Corte")
BUS = ["2A004", "2B033", "2A247", "2B134"]
RESULTATS = Path(cf.DOSSIER_DEFAUT) / "medianes_france" / "resultats"


def git_json(ref, chemin):
    return json.loads(subprocess.run(["git", "show", f"{ref}:{chemin}"], cwd=RACINE, capture_output=True, check=True).stdout.decode("utf-8"))


def numerique(cfg, criteres):
    prof = np.array([cfg["profils"][k] for k in ce.INDICATEURS], dtype=float).T
    iqr = np.array([cfg["iqr"][k] for k in ce.INDICATEURS], dtype=float)
    w = np.array([cfg["poids"][k] if cfg.get("poids") else next(c["poids"] for c in criteres if c["cle"] == k) for k in ce.INDICATEURS], dtype=float)
    return prof, iqr, w


def classer(g, prof, iqr, w, lam, qf=0.10, pf=0.30):
    q = qf * iqr
    p = np.maximum(pf * iqr, q + 1e-9)
    return ce.electre_tri(g, prof, w, q, p, np.full(len(iqr), np.inf), lam)


def fiabilite(g, prof, iqr, w, rob):
    rng = np.random.default_rng(rob["graine"])
    cpt = np.zeros((g.shape[0], 4))
    for _ in range(rob["tirages"]):
        wt = rng.dirichlet(w * rob["concentration_poids"])
        qf = rng.uniform(*rob["q_frac"])
        pf = qf * rng.uniform(*rob["p_sur_q"])
        ps, _o = classer(g, prof, iqr, wt, rng.uniform(*rob["lambda"]), qf, pf)
        cpt[np.arange(g.shape[0]), ps] += 1
    return cpt.max(axis=1) / rob["tirages"]


def indice_betti(data, noms):
    """Indice OppChoVec en mode Betti, comme l'appli."""
    ind = pd.DataFrame({k: {n: float(data[n][k]) for n in noms} for k in ce.INDICATEURS})
    mm = lambda s: (s - s.min()) / (s.max() - s.min())
    s = pd.DataFrame({d: sum(mm(ind[i]) for i in ks) / len(ks) for d, ks in ce.DIMENSIONS.items()})
    x = s.to_numpy()
    cv = x.std(axis=0) / x.mean(axis=0)
    pk = cv / np.abs(np.corrcoef(x, rowvar=False)).mean(axis=1)
    pk = pk / pk.sum()
    return mm((1 / 3) * ((s ** 1.5) * pk).sum(axis=1) ** (2.5 / 1.5))


def corse(data, noms, usage):
    g = np.array([[float(data[n][k]) for k in ce.INDICATEURS] for n in noms])
    if usage:
        for n in ("Ajaccio", "Bastia", "Porto-Vecchio", "Île-Rousse"):
            g[noms.index(n), ce.INDICATEURS.index("Opp3")] -= 100.0
    return g


def bilan(g_c, g_f, prof, iqr, w, lam, rob, indice, noms):
    ps, op = classer(g_c, prof, iqr, w, lam)
    pf, of = classer(g_f, prof, iqr, w, lam)
    st = fiabilite(g_c, prof, iqr, w, rob)
    rep = lambda c: [int((c == h).sum()) for h in range(4)]
    pct = lambda c: [round(100 * float((c == h).mean()), 1) for h in range(4)]
    return {
        "lambda": lam, "poids_dimensions": [float(w[[ce.INDICATEURS.index(k) for k in ks]].sum()) for ks in ce.DIMENSIONS.values()],
        "corse": {"prudente": rep(ps), "favorable": rep(op), "contrastees": int((ps != op).sum()), "fiabilite_mediane": float(np.median(st)),
                  "spearman_prudente": float(spearmanr(indice[noms], ps).statistic), "spearman_favorable": float(spearmanr(indice[noms], op).statistic),
                  "spearman_moyenne": float(spearmanr(indice[noms], (ps + op) / 2).statistic),
                  "suivies": {n: {"prudente": int(ps[noms.index(n)]), "favorable": int(op[noms.index(n)]), "fiabilite": float(st[noms.index(n)])} for n in SUIVIES}},
        "france": {"communes": int(g_f.shape[0]), "prudente": pct(pf), "favorable": pct(of), "contrastees": round(100 * float((pf != of).mean()), 1)},
    }, ps, op


def main():
    actuel = json.loads((ce.WEB / "electre_tri_parametres.json").read_text(encoding="utf-8"))
    ancien = git_json("electre_tri_opp3_offre", "stage_ambroise/Code/WEB/electre_tri_parametres.json")
    data_n = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    data_a = git_json("indice-courant-v2-cho2-pop-totale", "stage_ambroise/Code/WEB/data_scores_0_10.json")
    noms = sorted(data_n)
    assert noms == sorted(data_a)

    I = cf.indicateurs_france(cf.DOSSIER_DEFAUT)
    I["Cho2_ancien"] = pd.read_csv(RESULTATS / "indicateurs_communes_france_cho2_pop_totale_avant_2026-11-04.csv", index_col=0, dtype={0: str})["Cho2"].reindex(I.index)
    F = I.dropna()
    jc = ce.INDICATEURS.index("Cho2")
    j3 = ce.INDICATEURS.index("Opp3")
    gf_bonus = F[ce.INDICATEURS].to_numpy(float)
    gf_bonus_a = gf_bonus.copy()
    gf_bonus_a[:, jc] = F["Cho2_ancien"].to_numpy()
    est_bus = F.index.isin(BUS)
    gf_usage, gf_usage_a = gf_bonus.copy(), gf_bonus_a.copy()
    gf_usage[est_bus, j3] -= 100.0
    gf_usage_a[est_bus, j3] -= 100.0
    gc_n_u, gc_a_u, gc_n_b, gc_a_b = corse(data_n, noms, True), corse(data_a, noms, True), corse(data_n, noms, False), corse(data_a, noms, False)
    in_n, in_a = indice_betti(data_n, noms), indice_betti(data_a, noms)

    cfg_n, cfg_a, q_n, q_a = actuel["configurations"][CLE], ancien["configurations"][CLE], actuel["configurations"]["quartiles_bruts"], ancien["configurations"]["quartiles_bruts"]
    pn, inn, wn = numerique(cfg_n, actuel["criteres"])
    pa, ina, wa = numerique(cfg_a, ancien["criteres"])
    qpn, qin, qwn = numerique(q_n, actuel["criteres"])
    qpa, qia, qwa = numerique(q_a, ancien["criteres"])

    R, cl = {}, {}
    R["ancien_onglet"], *cl["ancien_onglet"] = bilan(gc_n_b, gf_bonus, qpn, qin, qwn, q_n["lambda"]["defaut"], q_n["robustesse"], in_n, noms)
    R["quartiles_ancien_cho2"], *cl["quartiles_ancien_cho2"] = bilan(gc_a_b, gf_bonus_a, qpa, qia, qwa, q_a["lambda"]["defaut"], q_a["robustesse"], in_a, noms)
    R["retenue_ancien_cho2"], *cl["retenue_ancien_cho2"] = bilan(gc_a_u, gf_usage_a, pa, ina, wa, cfg_a["lambda"]["defaut"], cfg_a["robustesse"], in_a, noms)
    R["cho2_poids_anciens"], *cl["cho2_poids_anciens"] = bilan(gc_n_u, gf_usage, pn, inn, wa, cfg_n["lambda"]["defaut"], cfg_n["robustesse"], in_n, noms)
    R["retenue"], *cl["retenue"] = bilan(gc_n_u, gf_usage, pn, inn, wn, cfg_n["lambda"]["defaut"], cfg_n["robustesse"], in_n, noms)

    def change(a, b):
        return {"prudente": int((cl[a][0] != cl[b][0]).sum()), "favorable": int((cl[a][1] != cl[b][1]).sum()),
                "prudente_monte": int((cl[b][0] > cl[a][0]).sum()), "prudente_baisse": int((cl[b][0] < cl[a][0]).sum())}
    R["changements"] = {"ancien_onglet_vers_retenue": change("ancien_onglet", "retenue"), "cho2_seul_retenue": change("retenue_ancien_cho2", "retenue"),
                        "cho2_valeurs_et_profils": change("retenue_ancien_cho2", "cho2_poids_anciens"), "cho2_poids": change("cho2_poids_anciens", "retenue"),
                        "cho2_seul_quartiles": change("quartiles_ancien_cho2", "ancien_onglet")}
    R["controle_rapport_2_novembre"] = R["retenue_ancien_cho2"]["corse"]["prudente"] == [144, 183, 31, 2] and R["retenue_ancien_cho2"]["corse"]["contrastees"] == 159
    assert R["controle_rapport_2_novembre"], R["retenue_ancien_cho2"]["corse"]
    assert R["ancien_onglet"]["corse"]["prudente"] == [222, 108, 27, 3], R["ancien_onglet"]["corse"]
    (ICI / "avant_apres.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: (v if k in ("changements", "controle_rapport_2_novembre") else {"c": {a: b for a, b in v["corse"].items() if a != "suivies"}, "f": v["france"]}) for k, v in R.items()}, ensure_ascii=False)[:3500])


if __name__ == "__main__":
    main()

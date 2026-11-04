"""
ELECTRE TRI (branche electre_tri) avec le nouveau Cho2 (Français de 18 ans et plus / population de 16 ans et plus) : profils nationaux de Cho2, calibrage de lambda,
classes des communes corses. Calcul à part : ne modifie aucun fichier de la branche electre_tri.

1. Contrôles : avec l'ancien Cho2, les indicateurs nationaux redonnent profils_france.json (quartiles de Cho2) et calibrage_france.json (répartition de la France par lambda).
2. Nouveau Cho2 national (cho2_droit_de_vote.py sur les tables NAT1 et POP1 nationales du RP 2023) : plafond et encadrement exact contrôlés, Corse = indice courant.
3. Nouveaux profils, calibrage (lambda de 0,50 à 0,85), lambda selon la règle de la branche (répartition nationale équilibrée, 0,70 retenu jusqu'ici)
   et selon la règle écrite des branches dérivées (le plus haut lambda sans classe nationale sous 5 % en règle pessimiste et avec moins de 5 % d'incomparables).
4. Classes des 360 communes corses avant / après au lambda par défaut, profils contrastés, corrélation avec l'indice.

Usage (depuis ce dossier) : python3 electre_tri_cho2.py   ->  electre_tri_cho2.json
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
ELECTRE = Path("C:/These/wt/electre")                                   # dossier de travail de la branche electre_tri (lecture seule)
SCRIPTS = Path("C:/These/Données2/medianes_france/scripts_et_resultats")
RP_FRANCE = Path("C:/These/Données2/medianes_france/rp2023")
ARCEP = Path("C:/These/Données2/indice_v2_sources/arcep_2024_T4")
ETIQUETTE = "indice-courant-v2-cho2-pop-totale"
LAMBDAS = [0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85]

sys.path.insert(0, str(ELECTRE / "stage_ambroise" / "Code" / "Python"))
import construire_electre_tri as ce                                     # noqa: E402  moteur de la branche electre_tri
sys.path.insert(0, str(RACINE / "stage_ambroise" / "Code" / "Python"))
from cho2_droit_de_vote import cho2, effectifs_nat1_large, effectifs_pop1_large   # noqa: E402


def lire(chemin):
    d = pd.read_csv(chemin, sep=";", dtype={"CODGEO": str}).set_index("CODGEO")
    for col in d.columns:
        if col != "LIBGEO":
            d[col] = pd.to_numeric(d[col], errors="coerce")
    return d


def indicateurs_france():
    """Les 10 indicateurs des communes de France métropolitaine, assemblés comme pour le calibrage de la branche (Opp2 nuit + jour)."""
    M = SCRIPTS / "medianes_france" / "resultats"
    I = pd.read_csv(M / "indicateurs_communes_france.csv", index_col=0, dtype={0: str})
    g4 = pd.read_csv(M / "g4_communes_france.csv", index_col=0, dtype={0: str})["g4"]
    deb = pd.read_csv(ARCEP / "commune_debit_filaire.csv", sep=";", dtype={"code_insee": str}).set_index("code_insee")
    tec = pd.read_csv(ARCEP / "commune_techno.csv", sep=";", dtype={"code_insee": str}).set_index("code_insee")
    I["Opp4"] = pd.concat([g4, (100 * deb.elig_thd30 / deb.nbr).rename("d"), (100 * tec.elig_ftth / tec.nbr).rename("f")], axis=1, join="inner").mean(axis=1)
    I["Vec4"] = pd.read_csv(SCRIPTS / "vec4_france" / "vec4_france_communes.csv", index_col=0, dtype={0: str})["vec4"].astype(float)
    I["Opp2"] = pd.read_csv(M / "opp2_nuit_jour_france.csv", index_col=0, dtype={0: str})["Opp2"]
    I = I[~I.index.str.startswith(("97", "98"))]
    return I[ce.INDICATEURS]


def cho2_france():
    pop = lire(RP_FRANCE / "TD_POP1_2023.csv")
    nat = lire(RP_FRANCE / "TD_NAT1_2023.csv").reindex(pop.index)
    c = cho2(**effectifs_pop1_large(pop), **effectifs_nat1_large(nat))
    return c[~c.index.str.startswith(("97", "98"))]


def quartiles(s):
    s = s.dropna()
    return {"n": int(len(s)), "q1": float(s.quantile(0.25)), "mediane": float(s.median()), "q3": float(s.quantile(0.75))}


def calibrage(F, profils):
    g = np.asfortranarray(F.to_numpy(float))                     # même disposition mémoire que les calibrages précédents (crédibilités à 0,5 exactement)
    out = []
    for lam in LAMBDAS:
        ps, op = ce.classer(g, profils, lam)
        out.append({"lambda": lam, "pessimiste": [round(100 * float((ps == h).mean()), 1) for h in range(4)],
                    "optimiste": [round(100 * float((op == h).mean()), 1) for h in range(4)], "incomparables": round(100 * float((ps != op).mean()), 1)})
    return out


def regle_ecrite(tab):
    ok = [r["lambda"] for r in tab if min(r["pessimiste"]) >= 5 and r["incomparables"] < 5]
    return max(ok) if ok else None


def corse(data_scores, profils, lam):
    noms = sorted(data_scores)
    g = np.array([[data_scores[n][k] for k in ce.INDICATEURS] for n in noms], dtype=float)
    ps, op = ce.classer(g, profils, lam)
    return noms, ps, op


def betti(data_scores, noms):
    """Indice aux poids de Betti, comme l'appli (min-max sur la Corse)."""
    ind = pd.DataFrame({k: {n: data_scores[n][k] for n in noms} for k in ce.INDICATEURS})
    mm = lambda s: (s - s.min()) / (s.max() - s.min())
    s = pd.DataFrame({d: sum(mm(ind[i]) for i in ks) / len(ks) for d, ks in ce.DIMENSIONS.items()})
    x = s.to_numpy()
    cv = x.std(axis=0) / x.mean(axis=0)
    p = cv / np.abs(np.corrcoef(x, rowvar=False)).mean(axis=1)
    p = p / p.sum()
    b = (1 / 3) * ((s ** 1.5) * p).sum(axis=1) ** (2.5 / 1.5)
    return 10 * mm(b)


def resume_corse(noms, ps, op, indice):
    rep = lambda c: [int((c == h).sum()) for h in range(4)]
    moy = (ps + op) / 2
    return {"pessimiste": rep(ps), "optimiste": rep(op), "contrastees": int((ps != op).sum()),
            "spearman_indice_pessimiste": spearmanr(indice[noms], ps).statistic, "spearman_indice_optimiste": spearmanr(indice[noms], op).statistic,
            "spearman_indice_classe_moyenne": spearmanr(indice[noms], moy).statistic}


def main():
    R = {}
    prof_actuel = json.loads((ELECTRE / "stage_ambroise" / "Données" / "electre_tri" / "profils_france.json").read_text(encoding="utf-8"))["profils"]
    cal_actuel = json.loads((ELECTRE / "stage_ambroise" / "Données" / "electre_tri" / "calibrage_france.json").read_text(encoding="utf-8"))
    I = indicateurs_france()

    # 1. Contrôles avec l'ancien Cho2
    qa = quartiles(I["Cho2"])
    R["controle_profils_cho2"] = {k: (qa[k], prof_actuel["Cho2"][k]) for k in ("n", "q1", "mediane", "q3")}
    assert all(abs(qa[k] - prof_actuel["Cho2"][k]) < 1e-9 for k in ("n", "q1", "mediane", "q3")), R["controle_profils_cho2"]
    F_avant = I.dropna()
    tab_avant = calibrage(F_avant, prof_actuel)
    R["controle_calibrage"] = {"communes": (len(F_avant), cal_actuel["communes"]),
                               "identique": all(a["pessimiste"] == b["pessimiste"] and a["optimiste"] == b["optimiste"] and a["incomparables"] == b["incomparables"]
                                                for a, b in zip(tab_avant, cal_actuel["resultats"]))}
    assert R["controle_calibrage"]["identique"] and len(F_avant) == cal_actuel["communes"], R["controle_calibrage"]

    # 2. Nouveau Cho2 national
    c2 = cho2_france()
    R["cho2_france"] = {"communes": int(c2["valeur"].notna().sum()), "plafond_utilise": sorted(c2.index[c2["plafond_utilise"]]),
                        "hors_encadrement": sorted(c2.index[(c2.etrangers_18_plus < c2.etrangers_18_plus_min - 1e-9) | (c2.etrangers_18_plus > c2.etrangers_18_plus_max + 1e-9)]),
                        "sans_population_16_plus": sorted(c2.index[c2["valeur"].isna()])}
    v2 = json.loads((RACINE / "stage_ambroise" / "Données" / "indice_v2" / "sources_indice_v2.json").read_text(encoding="utf-8"))["communes"]
    R["corse_identique_indice"] = max(abs(c2.loc[v["code"], "valeur"] - v["Cho2"]["valeur"]) for v in v2.values())
    I_apres = I.copy()
    I_apres["Cho2"] = c2["valeur"].reindex(I.index)
    qn = quartiles(I_apres["Cho2"])
    prof_nouveau = json.loads(json.dumps(prof_actuel))
    prof_nouveau["Cho2"].update(qn)
    R["profils_cho2"] = {"avant": {k: prof_actuel["Cho2"][k] for k in ("n", "q1", "mediane", "q3")}, "apres": qn,
                         "iqr_avant": prof_actuel["Cho2"]["q3"] - prof_actuel["Cho2"]["q1"], "iqr_apres": qn["q3"] - qn["q1"],
                         "part_100_avant": float((I["Cho2"].dropna() >= 100 - 1e-9).mean()), "part_100_apres": float((I_apres["Cho2"].dropna() >= 100 - 1e-9).mean())}

    # 3. Calibrage de lambda
    F_apres = I_apres.dropna()
    tab_apres = calibrage(F_apres, prof_nouveau)
    R["calibrage"] = {"communes_avant": len(F_avant), "communes_apres": len(F_apres), "avant": tab_avant, "apres": tab_apres,
                      "regle_ecrite_avant": regle_ecrite(tab_avant), "regle_ecrite_apres": regle_ecrite(tab_apres)}

    # 4. Corse au lambda par défaut de la branche
    lam = ce.LAMBDA["defaut"]
    ds_avant = json.loads(subprocess.run(["git", "show", f"{ETIQUETTE}:stage_ambroise/Code/WEB/data_scores_0_10.json"], cwd=RACINE, capture_output=True, check=True).stdout.decode("utf-8"))
    ds_apres = json.loads((RACINE / "stage_ambroise" / "Code" / "WEB" / "data_scores_0_10.json").read_text(encoding="utf-8"))
    na, psa, opa = corse(ds_avant, prof_actuel, lam)
    nb, psb, opb = corse(ds_apres, prof_nouveau, lam)
    R["corse"] = {"lambda": lam, "avant": resume_corse(na, psa, opa, betti(ds_avant, na)), "apres": resume_corse(nb, psb, opb, betti(ds_apres, nb))}
    # séparer l'effet des données corses et celui des profils nationaux
    _, psm, opm = corse(ds_apres, prof_actuel, lam)
    R["corse"]["donnees_nouvelles_profils_anciens"] = {"pessimiste": [int((psm == h).sum()) for h in range(4)], "optimiste": [int((opm == h).sum()) for h in range(4)]}
    pa, pb = pd.Series(psa, index=na), pd.Series(psb, index=nb)
    oa, ob = pd.Series(opa, index=na), pd.Series(opb, index=nb)
    R["corse"]["changent_pessimiste"] = [{"commune": n, "avant": int(pa[n]), "apres": int(pb[n])} for n in na if pa[n] != pb[n]]
    R["corse"]["changent_optimiste"] = [{"commune": n, "avant": int(oa[n]), "apres": int(ob[n])} for n in na if oa[n] != ob[n]]
    for n in ("Ajaccio", "Bastia", "Porto-Vecchio", "Afa", "Érone", "Corte"):
        R["corse"].setdefault("suivies", {})[n] = {"avant": [int(pa[n]), int(oa[n])], "apres": [int(pb[n]), int(ob[n])]}
    (ICI / "electre_tri_cho2.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps({k: R[k] for k in ("controle_profils_cho2", "controle_calibrage", "cho2_france", "corse_identique_indice", "profils_cho2")}, ensure_ascii=False, indent=1, default=float)[:3000])


if __name__ == "__main__":
    main()

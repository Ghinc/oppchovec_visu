"""
Analyse de sensibilité « Opp3 : usage ou arrêt » : écrit Données/electre_tri/resultats_opp3_usage_arret.json (le rapport rapport_opp3_usage_arret.md est écrit par rapport_opp3_usage_arret.py).

Quatre Opp3 : l'actuel (avec le bonus « bus urbain » de 4 communes corses), opp3_usage (V + 100 x [actifs en transports en commun], sans le bonus bus), opp3_arret (V + 100 x [au moins un arrêt],
Corse complétée par Via Bastia et les chemins de fer) et opp3_arret_export (idem, Corse = export des arrêts seul). Trois jeux de poids (égaux, Betti Corse, Betti France P1-P99, recalculés avec chaque Opp3),
profils p20_50_80, lambda = 0,65 (décomposition) puis lambda de la règle v4 de chaque configuration. L'indice de l'application n'est pas modifié : il est recalculé ici, hors application, avec chaque Opp3.

Lit : opp3_variantes.json (opp3_variantes.py), profils_france.json, calibrage_france.json, poids_betti.json, les indicateurs nationaux (hors dépôt, via opp3_variantes.charger).
Ne modifie ni l'indice ni les configurations existantes.

Usage (depuis stage_ambroise/Code/Python/) :  python analyse_opp3_usage_arret.py
"""
import datetime
import json
import sys

import numpy as np
from scipy.stats import kendalltau, spearmanr

import calibrer_electre_tri_france_v4 as v4
import construire_electre_tri as ce
import opp3_variantes as ov

sys.stdout.reconfigure(encoding="utf-8")
VARIANTES = ["actuel", "usage", "arret", "arret_export"]
JEUX = ["egaux", "betti_corse", "betti_france_p1p99"]
LAM_FIXE = 0.65
CONFIG_APP = {("actuel", "egaux"): "p20_50_80", ("actuel", "betti_corse"): "p20_50_80_betti_corse", ("actuel", "betti_france_p1p99"): "p20_50_80_betti_france_p1p99",
              **{(v, j): f"p20_50_80_{v}" + ("" if j == "egaux" else f"_{j}") for v in ("usage", "arret") for j in JEUX}}
ALPHA, BETA = 2.5, 1.5
SUIVIES_FIXES = ["Ajaccio", "Bastia", "Porto-Vecchio", "Île-Rousse", "Corte"]
NIVEAU_NATIONAL_11 = ["Afa", "Alata", "Appietto", "Bastelicaccia", "Biguglia", "Ciamannacce", "Cuttoli-Corticchiato", "Forciolo", "Matra", "Santa-Maria-di-Lota", "Villanova"]
ANCIENNES_12 = ["Campi", "Ciamannacce", "Cuttoli-Corticchiato", "Forciolo", "Granace", "Matra", "Porri", "Prato-di-Giovellina", "Quercitello", "Santa-Maria-di-Lota", "Sermano", "Villanova"]


def blocage(a, prof, q, p, w, h):
    """Critères qui retiennent une commune sous le profil h (perte de concordance pondérée la plus forte) : liste de (cle, perte)."""
    c = ce.concordance_partielle(a[None, :], prof[h], q[h], p[h])[0]
    pertes = sorted(((float(w[j] * (1 - c[j])), ce.INDICATEURS[j]) for j in range(len(c)) if w[j] * (1 - c[j]) > 1e-9), reverse=True)
    return [(k, x) for x, k in pertes[:2]]


def rang(x):
    """Rang 1 = valeur la plus haute (indice le plus élevé)."""
    return (-np.asarray(x)).argsort(kind="stable").argsort(kind="stable") + 1


def main():
    O = json.loads((ce.DONNEES / "opp3_variantes.json").read_text(encoding="utf-8"))
    pj = json.loads((ce.DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    pb = json.loads((ce.DONNEES / "poids_betti.json").read_text(encoding="utf-8"))
    params = json.loads((ce.WEB / "electre_tri_parametres.json").read_text(encoding="utf-8"))
    pq = pj["profils"]
    d = ov.charger()
    F, communes, g0 = d["F"], d["communes"], d["g_corse"]
    j3 = ce.INDICATEURS.index("Opp3")
    nf = len(F)
    assert cal["communes"] == nf
    data = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    if "Zone" in next(iter(data.values())):
        data = {v["Zone"]: v for v in data.values()}

    # ---- valeurs par variante : Corse (360 x 10) et France (34 689 x 10)
    GC, GF = {}, {}
    for v in VARIANTES:
        gc = g0.copy()
        gc[:, j3] = [O["corse"][c][f"opp3_{v}"] for c in communes]
        GC[v] = gc
        gf = F.to_numpy(float).copy()
        gf[:, j3] = d["opp3"][v].reindex(F.index).to_numpy()
        GF[v] = np.asfortranarray(gf)          # disposition de F.to_numpy() (calibrages enregistrés)
    assert np.allclose(GC["actuel"], g0, atol=1e-9, rtol=0) and np.allclose(GF["actuel"], F.to_numpy(float))
    for v in ("usage", "arret"):                       # le décalage de la fiche d'ELECTRE TRI redonne l'Opp3 de la variante
        assert np.allclose(ce.valeurs_config(g0, communes, f"p20_50_80_{v}")[:, j3], GC[v][:, j3], atol=1e-9)

    # ---- poids et options (profils p20_50_80, Opp3 de la variante) pour chaque variante et jeu de poids
    def poids(v, j):
        if j == "egaux":
            return ce.POIDS
        src = pb[j]["poids_indicateurs"] if v == "actuel" else O["variantes"][v]["poids"][j]["poids_indicateurs"]
        return np.array([src[k] for k in ce.INDICATEURS])

    def options(v, j):
        kw = ce.options_configuration("p20_50_80", pj)
        if v != "actuel":
            st = O["variantes"][v]["france"]
            kw["autres"] = {**kw["autres"], "Opp3": [st["p20"], st["mediane"], st["p80"]]}
            kw["iqr_surcharge"] = {"Opp3": st["iqr"]}
        return {**kw, "w": poids(v, j)}

    # les options reconstruites ici sont celles des configurations de l'application
    for (v, j), cle in CONFIG_APP.items():
        a, b = options(v, j), ce.options_complet(cle, pj)
        assert np.array_equal(a["w"], b["w"]) and a["autres"] == b["autres"] and a.get("iqr_surcharge") == b.get("iqr_surcharge") and a["cho1"] == b["cho1"], (v, j)

    # ---- lambda : règle v4 (plafond 25 %) pour chaque variante et jeu de poids
    TABLES, LAM_V4, PROVISOIRE, LAMBDA_PLAFONDS = {}, {}, {}, {}
    for v in VARIANTES:
        for j in JEUX:
            kw = options(v, j)
            lignes = []
            for lam in ce.LAMBDAS_CALIBRAGE:
                ps, op = ce.classer(GF[v], pq, lam, **kw)
                lignes.append({"lambda": lam, "effectifs_pessimiste": np.bincount(ps, minlength=4).tolist(), "effectifs_optimiste": np.bincount(op, minlength=4).tolist(), "n_incomparables": int((ps != op).sum())})
            TABLES[(v, j)] = lignes
            LAMBDA_PLAFONDS[(v, j)] = {f"{int(100 * pl)}": v4.lambda_regle_v4(lignes, pl) for pl in ce.LAMBDA_PLAFONDS}
            r = LAMBDA_PLAFONDS[(v, j)]["25"]
            PROVISOIRE[(v, j)] = r is None
            LAM_V4[(v, j)] = r if r is not None else v4.lambda_provisoire_v4(lignes, ce.PLAFOND_DEFAUT)
            cle = CONFIG_APP.get((v, j))
            if cle:                                    # contrôle avec le calibrage enregistré
                assert LAMBDA_PLAFONDS[(v, j)] == cal["regle_v4"]["lambda"][cle], (v, j, LAMBDA_PLAFONDS[(v, j)], cal["regle_v4"]["lambda"][cle])
                ref = cal["configurations"][cle]["sans_veto"]
                assert [l["effectifs_pessimiste"] for l in ref] == [l["effectifs_pessimiste"] for l in lignes], (v, j, [(l["lambda"], l["effectifs_pessimiste"], m["effectifs_pessimiste"]) for l, m in zip(ref, lignes) if l["effectifs_pessimiste"] != m["effectifs_pessimiste"]])

    # ---- classes (Corse et France) à lambda 0,65 et à lambda v4
    def classes(v, j, lam):
        kw = options(v, j)
        psc, opc = ce.classer(GC[v], pq, lam, **kw)
        psf, opf = ce.classer(GF[v], pq, lam, **kw)
        return {"corse_ps": psc, "corse_op": opc, "france_ps": psf, "france_op": opf}

    CL = {}
    for v in VARIANTES:
        for j in JEUX:
            for mode, lam in (("fixe", LAM_FIXE), ("v4", LAM_V4[(v, j)])):
                CL[(v, j, mode)] = classes(v, j, lam)

    def repart(ps, op):
        n = len(ps)
        return {"pessimiste": np.bincount(ps, minlength=4).tolist(), "optimiste": np.bincount(op, minlength=4).tolist(), "incomparables": int((ps != op).sum()), "n": int(n)}

    sorties = {"calcule_le": str(datetime.date.today()), "lambda_fixe": LAM_FIXE, "variantes": VARIANTES, "jeux": JEUX, "config_app": {f"{v}|{j}": c for (v, j), c in CONFIG_APP.items()}}
    # ---- 1. Opp3 : statistiques, profils, seuils, séparation, poids de Betti côte à côte
    s1 = {}
    for v in VARIANTES:
        e = O["variantes"][v]
        kw = options(v, "egaux")
        prof, q, p, vv, sens, iqr = ce.parametres_numeriques(pq, v_frac=None, **{k: x for k, x in kw.items() if k != "w"})
        viol = ce.violations_separation(prof, p)
        s1[v] = {"france": e["france"], "corse": e["corse"], "seuils": e["seuils_p20_50_80"], "part_drapeau": e.get("part_drapeau"),
                 "violations_separation": [{"cle": k, "profil": h, "marge": m} for k, h, m in viol], "violations_opp3": [x for x in [{"cle": k, "profil": h, "marge": m} for k, h, m in viol] if x["cle"] == "Opp3"],
                 "pk": {j: (pb[j]["pk"] if v == "actuel" else O["variantes"][v]["poids"][j]["pk"]) for j in ("betti_corse", "betti_france_p1p99")},
                 "poids_opp3": {j: float(poids(v, j)[j3]) for j in JEUX}, "poids_indicateurs": {j: {k: float(x) for k, x in zip(ce.INDICATEURS, poids(v, j))} for j in JEUX}}
    sorties["opp3"] = s1
    sorties["lambda"] = {f"{v}|{j}": {"v4_25": LAMBDA_PLAFONDS[(v, j)]["25"], "plafonds": LAMBDA_PLAFONDS[(v, j)], "utilise": LAM_V4[(v, j)], "provisoire": PROVISOIRE[(v, j)],
                                      "min_classe_pct_a_065": float(100 * min(TABLES[(v, j)][3]["effectifs_pessimiste"]) / nf), "incomparables_pct_a_065": float(100 * TABLES[(v, j)][3]["n_incomparables"] / nf),
                                      "lambda_065": TABLES[(v, j)][3]["lambda"]} for v in VARIANTES for j in JEUX}
    # ---- 2. décomposition pas à pas
    s2 = {"france_communes": nf, "etapes": {}}
    for j in JEUX:
        for mode in ("fixe", "v4"):
            lignes = []
            for k, v in enumerate(VARIANTES):
                c = CL[(v, j, mode)]
                lam = LAM_FIXE if mode == "fixe" else LAM_V4[(v, j)]
                ligne = {"variante": v, "lambda": lam, "provisoire": (mode == "v4" and PROVISOIRE[(v, j)]), "corse": repart(c["corse_ps"], c["corse_op"]), "france": repart(c["france_ps"], c["france_op"])}
                if k:
                    pr = CL[(VARIANTES[k - 1], j, mode)]["corse_ps"]
                    ligne["corse"]["vs_etape_precedente"] = {"monte": int((c["corse_ps"] > pr).sum()), "identique": int((c["corse_ps"] == pr).sum()), "baisse": int((c["corse_ps"] < pr).sum())}
                    ligne["corse"]["communes_qui_changent"] = {communes[i]: [int(pr[i]), int(c["corse_ps"][i])] for i in range(360) if c["corse_ps"][i] != pr[i]}
                lignes.append(ligne)
            s2["etapes"][f"{j}|{mode}"] = lignes
    sorties["decomposition"] = s2
    # ---- 3. croisement usage x arrêt (360 communes)
    tc = np.array([O["corse"][c]["tc"] for c in communes])
    cases = {}
    for nom, ar in (("complete", np.array([O["corse"][c]["arret"] for c in communes])), ("export", np.array([O["corse"][c]["arret_export"] for c in communes]))):
        cs = {"usage_et_arret": tc & ar, "usage_sans_arret": tc & ~ar, "arret_sans_usage": ~tc & ar, "ni_l_un_ni_l_autre": ~tc & ~ar}
        cases[nom] = {"effectifs": {k: int(m.sum()) for k, m in cs.items()}, "communes": {k: [communes[i] for i in np.where(m)[0]] for k, m in cs.items()}}
        if nom == "complete":
            masques = cs
    sorties["croisement"] = {"definition": "usage = au moins un actif en transports en commun (recensement 2023) ; arrêt = au moins un arrêt desservi (flux scolaires, saisonniers, maritimes, aériens et autocars longue distance exclus)",
                             "cases": cases, "repartition": {}}
    for j in JEUX:
        for mode in ("fixe", "v4"):
            sorties["croisement"]["repartition"][f"{j}|{mode}"] = {
                v: {k: np.bincount(CL[(v, j, mode)]["corse_ps"][m], minlength=4).tolist() for k, m in masques.items()} for v in VARIANTES}
    sorties["croisement"]["repartition_favorable"] = {f"{j}|{mode}": {v: {k: np.bincount(CL[(v, j, mode)]["corse_op"][m], minlength=4).tolist() for k, m in masques.items()} for v in VARIANTES}
                                                     for j in JEUX for mode in ("fixe", "v4")}

    # ---- indice OppChoVec recalculé hors application (bornes figées sur le jeu de la variante, poids égaux ou Betti Corse)
    def indice(gc, pk):
        N = (gc - gc.min(axis=0)) / (gc.max(axis=0) - gc.min(axis=0))
        S = np.array([N[:, [ce.INDICATEURS.index(k) for k in ks]].mean(axis=1) for ks in ce.DIMENSIONS.values()])
        return (1 / 3) * (sum(pk[i] * S[i] ** BETA for i in range(3))) ** (ALPHA / BETA), S

    IND, S_DIM = {}, {}
    for v in VARIANTES:
        pk_betti = np.array(pb["betti_corse"]["pk"] if v == "actuel" else O["variantes"][v]["poids"]["betti_corse"]["pk"])
        for mode, pk in (("egal", np.ones(3)), ("betti", pk_betti)):
            IND[(v, mode)], S_DIM[(v, mode)] = indice(GC[v], pk)
    ind_app = np.array([data[c]["OppChoVec"] for c in communes])                     # indice de l'appli, poids égaux (brut)
    assert np.allclose(IND[("actuel", "egal")], ind_app, atol=1e-9, rtol=1e-9), "l'indice recalculé avec l'Opp3 actuel ne retrouve pas data_scores_0_10.json"
    ind_app10 = np.array([data[c]["OppChoVec_0_10"] for c in communes])
    brut = IND[("actuel", "egal")]
    assert np.allclose((brut - brut.min()) / (brut.max() - brut.min()) * 10, ind_app10, atol=1e-9), "0-10"
    sorties["indice"] = {"controle": "avec l'Opp3 actuel, l'indice recalculé (poids égaux) retrouve OppChoVec et OppChoVec_0_10 de data_scores_0_10.json à 1e-9 ; Betti Corse : poids de poids_betti.json",
                         "valeurs_0_10": {f"{v}|{mode}": ((IND[(v, mode)] - IND[(v, mode)].min()) / (IND[(v, mode)].max() - IND[(v, mode)].min()) * 10).tolist() for v in VARIANTES for mode in ("egal", "betti")},
                         "pk_betti": {v: (pb["betti_corse"]["pk"] if v == "actuel" else O["variantes"][v]["poids"]["betti_corse"]["pk"]) for v in VARIANTES}, "communes": communes}
    # ---- 4. communes à suivre
    top_egal = [communes[i] for i in np.argsort(-IND[("actuel", "egal")])[:5]]
    top_betti = [communes[i] for i in np.argsort(-IND[("actuel", "betti")])[:5]]
    suivies = []
    for c in SUIVIES_FIXES + ["Ajaccio", "Bastia", "Porto-Vecchio"] + top_egal + top_betti + NIVEAU_NATIONAL_11 + ANCIENNES_12:
        if c not in suivies:
            suivies.append(c)
    groupes = {"villes": SUIVIES_FIXES, "quartier_prioritaire": ["Ajaccio", "Bastia", "Porto-Vecchio"], "cinq_premieres_indice_egal": top_egal, "cinq_premieres_indice_betti": top_betti,
               "niveau_national_v3_11": NIVEAU_NATIONAL_11, "niveau_national_demande_12": ANCIENNES_12}
    suivi = {}
    for j in JEUX:
        for v in VARIANTES:
            kw = options(v, j)
            lam = LAM_FIXE
            prm = ce.parametres_numeriques(pq, v_frac=None, **{k: x for k, x in kw.items() if k != "w"})
            prof, q, p = prm[0], prm[1], prm[2]
            w = kw["w"]
            stab, modale = ce.stabilite(GC[v], pq, config=ce.robustesse_de("x", lam), **dict(kw))
            c = CL[(v, j, "fixe")]
            for nom in suivies:
                i = communes.index(nom)
                h = int(c["corse_ps"][i])
                suivi.setdefault(nom, {})[f"{j}|{v}"] = {
                    "prudente": h, "favorable": int(c["corse_op"][i]), "stabilite": float(stab[i]), "classe_modale": int(modale[i]),
                    "bloque": blocage(GC[v][i] * 1.0, prof, q, p, w, h) if h < 3 else [],
                    "opp3": float(GC[v][i, j3])}
    sorties["suivi"] = {"lambda": LAM_FIXE, "groupes": groupes, "communes": suivies, "resultats": suivi}
    # ---- 5. rangs dans l'indice recalculé : dix premières et dix dernières, avec et sans le passage à opp3_arret
    s5 = {}
    for mode in ("egal", "betti"):
        R = {v: rang(IND[(v, mode)]) for v in VARIANTES}
        base = R["usage"]
        premieres = [communes[i] for i in np.argsort(base)[:10]]
        dernieres = [communes[i] for i in np.argsort(-base)[:10]]
        nouv_prem = [communes[i] for i in np.argsort(R["arret"])[:10]]
        nouv_dern = [communes[i] for i in np.argsort(-R["arret"])[:10]]
        s5[mode] = {"rangs": {v: {communes[i]: int(R[v][i]) for i in range(360)} for v in VARIANTES},
                    "dix_premieres_usage": premieres, "dix_dernieres_usage": dernieres, "dix_premieres_arret": nouv_prem, "dix_dernieres_arret": nouv_dern,
                    "entrent_dans_les_dix_premieres": [c for c in nouv_prem if c not in premieres], "sortent_des_dix_premieres": [c for c in premieres if c not in nouv_prem],
                    "entrent_dans_les_dix_dernieres": [c for c in nouv_dern if c not in dernieres], "sortent_des_dix_dernieres": [c for c in dernieres if c not in nouv_dern],
                    "ecart_max_rang_usage_arret": int(np.abs(R["usage"] - R["arret"]).max()), "ecart_median_rang_usage_arret": float(np.median(np.abs(R["usage"] - R["arret"]))),
                    "commune_ecart_max": communes[int(np.abs(R["usage"] - R["arret"]).argmax())]}
    sorties["rangs"] = s5
    # ---- 6. corrélations de rang
    s6 = {"indice_actuel_contre_variante": {}, "electre_contre_indice": {}}
    for mode in ("egal", "betti"):
        for v in VARIANTES[1:]:
            a, b = IND[("actuel", mode)], IND[(v, mode)]
            s6["indice_actuel_contre_variante"][f"{mode}|{v}"] = {"spearman": float(spearmanr(a, b)[0]), "kendall": float(kendalltau(a, b)[0]), "top10_commun": len(set(np.argsort(-a)[:10]) & set(np.argsort(-b)[:10])),
                                                                 "bottom10_commun": len(set(np.argsort(a)[:10]) & set(np.argsort(b)[:10]))}
        for v in VARIANTES[2:]:
            a, b = IND[("usage", mode)], IND[(v, mode)]
            s6["indice_actuel_contre_variante"][f"{mode}|usage_contre_{v}"] = {"spearman": float(spearmanr(a, b)[0]), "kendall": float(kendalltau(a, b)[0]), "top10_commun": len(set(np.argsort(-a)[:10]) & set(np.argsort(-b)[:10])),
                                                                              "bottom10_commun": len(set(np.argsort(a)[:10]) & set(np.argsort(b)[:10]))}
    correspondance = {"egaux": "egal", "betti_corse": "betti", "betti_france_p1p99": "betti"}
    for v in VARIANTES:
        for j in JEUX:
            for mode in ("fixe", "v4"):
                c = CL[(v, j, mode)]
                m = IND[(v, correspondance[j])]
                milieu = (c["corse_ps"] + c["corse_op"]) / 2
                s6["electre_contre_indice"][f"{v}|{j}|{mode}"] = {"mode_indice": correspondance[j], "pessimiste": float(spearmanr(c["corse_ps"], m)[0]), "optimiste": float(spearmanr(c["corse_op"], m)[0]),
                                                                  "milieu": float(spearmanr(milieu, m)[0]), "kendall_pessimiste": float(kendalltau(c["corse_ps"], m)[0])}
    sorties["correlations"] = s6
    (ce.DONNEES / "resultats_opp3_usage_arret.json").write_text(json.dumps(sorties, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit resultats_opp3_usage_arret.json")
    for j in JEUX:
        for mode in ("fixe", "v4"):
            print(f"-- {j} / {mode}")
            for l in s2["etapes"][f"{j}|{mode}"]:
                print(f"   {l['variante']:<13} λ {l['lambda']:.2f}{'*' if l['provisoire'] else ' '} Corse {l['corse']['pessimiste']} / {l['corse']['optimiste']} inc {l['corse']['incomparables']} ; "
                      f"France {[round(100 * x / nf, 1) for x in l['france']['pessimiste']]} inc {100 * l['france']['incomparables'] / nf:.1f} %" + (f" ; vs précédente {l['corse']['vs_etape_precedente']}" if "vs_etape_precedente" in l["corse"] else ""))
    print("croisement", {k: v["effectifs"] for k, v in cases.items()})
    print("spearman indice", {k: round(v["spearman"], 4) for k, v in s6["indice_actuel_contre_variante"].items()})
    print("electre vs indice (λ 0,65, pessimiste)", {k: round(v["pessimiste"], 3) for k, v in s6["electre_contre_indice"].items() if k.endswith("fixe")})


if __name__ == "__main__":
    sys.exit(main())

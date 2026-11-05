"""
Partie B de l'Opp3 « offre de transport » : écrit Données/electre_tri/resultats_opp3_offre.json (le rapport est écrit par rapport_opp3_offre_b.py).

Sept Opp3 : usage (référence), arrêt, offre (500 m, variante principale), offre_1km (sensibilité), pop_desservie et nb_arrets (comparaison seulement, pas de configuration dans l'onglet). Trois jeux de poids
(égaux, Betti Corse, Betti France P1-P99, recalculés avec chaque Opp3), profils p20_50_80, lambda de la règle v4 de chaque configuration (lambda provisoire quand aucun lambda de la grille ne convient).
Configuration de référence : p20_50_80_usage_betti_france_p1p99. L'indice de l'application n'est pas modifié : il est recalculé ici, hors application, avec chaque Opp3.

Lit : opp3_variantes.json (opp3_variantes.py, lancé après opp3_offre.py), profils_france.json, calibrage_france.json, poids_betti.json, electre_tri_parametres.json.

Usage (depuis stage_ambroise/Code/Python/) :  python analyse_opp3_offre.py
"""
import datetime
import json
import sys

import numpy as np
from scipy.stats import kendalltau, spearmanr

import analyse_opp3_usage_arret as au
import calibrer_electre_tri_france_v4 as v4
import construire_electre_tri as ce
import opp3_variantes as ov

sys.stdout.reconfigure(encoding="utf-8")
VARIANTES = ["usage", "arret", "offre", "offre_1km", "pop_desservie", "nb_arrets"]
EN_APPLI = ["usage", "arret", "offre", "offre_1km"]
JEUX = au.JEUX
REFERENCE = ("usage", "betti_france_p1p99")
ALPHA, BETA = au.ALPHA, au.BETA
SUIVIES = ["Ajaccio", "Bastia", "Porto-Vecchio", "Île-Rousse", "Corte", "Calvi", "Bonifacio", "Sartène", "Propriano", "Ghisonaccia", "Cervione", "Aléria"]


def cle_app(v, j):
    return f"p20_50_80_{v}" + ("" if j == "egaux" else f"_{j}")


def main():
    O = json.loads((ce.DONNEES / "opp3_variantes.json").read_text(encoding="utf-8"))
    pj = json.loads((ce.DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    params = json.loads((ce.WEB / "electre_tri_parametres.json").read_text(encoding="utf-8"))
    pq = pj["profils"]
    d = ov.charger()
    F, communes, g0 = d["F"], d["communes"], d["g_corse"]
    j3 = ce.INDICATEURS.index("Opp3")
    nf = len(F)
    data = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    if "Zone" in next(iter(data.values())):
        data = {v["Zone"]: v for v in data.values()}
    corse = O["corse"]

    GC, GF = {}, {}
    for v in VARIANTES:
        gc = g0.copy()
        gc[:, j3] = [corse[c][f"opp3_{v}"] for c in communes]
        GC[v] = gc
        gf = F.to_numpy(float).copy()
        gf[:, j3] = d["opp3"][v].reindex(F.index).to_numpy()
        GF[v] = np.asfortranarray(gf)
    for v in EN_APPLI:                      # le décalage de la fiche d'ELECTRE TRI redonne l'Opp3 de la variante
        assert np.allclose(ce.valeurs_config(g0, communes, cle_app(v, "egaux"))[:, j3], GC[v][:, j3], atol=1e-9), v

    def poids(v, j):
        if j == "egaux":
            return ce.POIDS
        return np.array([O["variantes"][v]["poids"][j]["poids_indicateurs"][k] for k in ce.INDICATEURS])

    def options(v, j):
        kw = ce.options_configuration("p20_50_80", pj)
        st = O["variantes"][v]["france"]
        kw["autres"] = {**kw["autres"], "Opp3": [st["p20"], st["mediane"], st["p80"]]}
        kw["iqr_surcharge"] = {"Opp3": st["iqr"]}
        return {**kw, "w": poids(v, j)}

    for v in EN_APPLI:                      # les options reconstruites ici sont celles des configurations de l'application
        for j in JEUX:
            a, b = options(v, j), ce.options_complet(cle_app(v, j), pj)
            assert np.array_equal(a["w"], b["w"]) and a["autres"] == b["autres"] and a.get("iqr_surcharge") == b.get("iqr_surcharge") and a["cho1"] == b["cho1"], (v, j)

    # ---- lambda : règle v4 pour chaque (variante, jeu de poids)
    TABLES, GRILLES, LAM, PROV, PLAF = {}, {}, {}, {}, {}
    for v in VARIANTES:
        for j in JEUX:
            kw = options(v, j)
            lignes = []
            for lam in ce.LAMBDAS_CALIBRAGE:
                ps, op = ce.classer(GF[v], pq, lam, **kw)
                lignes.append({"lambda": lam, "effectifs_pessimiste": np.bincount(ps, minlength=4).tolist(), "effectifs_optimiste": np.bincount(op, minlength=4).tolist(), "n_incomparables": int((ps != op).sum())})
            TABLES[(v, j)] = lignes
            PLAF[(v, j)] = {f"{int(100 * pl)}": v4.lambda_regle_v4(lignes, pl) for pl in ce.LAMBDA_PLAFONDS}
            r = PLAF[(v, j)]["25"]
            PROV[(v, j)] = r is None
            LAM[(v, j)] = r if r is not None else v4.lambda_provisoire_v4(lignes, ce.PLAFOND_DEFAUT)
            if v in EN_APPLI:
                c_ = cle_app(v, j)
                assert PLAF[(v, j)] == cal["regle_v4"]["lambda"][c_], (v, j)
                assert [l["effectifs_pessimiste"] for l in cal["configurations"][c_]["sans_veto"]] == [l["effectifs_pessimiste"] for l in lignes], (v, j)
                assert abs(params["configurations"][c_]["lambda"]["defaut"] - LAM[(v, j)]) < 1e-12, (v, j)
    nf_ = float(nf)

    sorties = {"calcule_le": str(datetime.date.today()), "variantes": VARIANTES, "en_appli": EN_APPLI, "jeux": JEUX, "reference": f"{REFERENCE[0]}|{REFERENCE[1]}", "france_communes": nf}
    # ---- 1. Opp3 : statistiques, profils, séparation, poids
    s1 = {}
    for v in VARIANTES:
        e = O["variantes"][v]
        kw = options(v, "egaux")
        prof, q, p, vv, sens, iqr = ce.parametres_numeriques(pq, v_frac=None, **{k: x for k, x in kw.items() if k != "w"})
        viol = [{"cle": k, "profil": h, "marge": m} for k, h, m in ce.violations_separation(prof, p)]
        s1[v] = {"libelle": e["libelle"], "france": e["france"], "corse": e["corse"], "seuils": e["seuils_p20_50_80"], "violations_opp3": [x for x in viol if x["cle"] == "Opp3"],
                 "pk": {j: e["poids"][j]["pk"] for j in ("betti_corse", "betti_france_p1p99")}, "poids_opp3": {j: float(poids(v, j)[j3]) for j in JEUX}}
    sorties["opp3"] = s1
    sorties["lambda"] = {f"{v}|{j}": {"plafonds": PLAF[(v, j)], "utilise": LAM[(v, j)], "provisoire": PROV[(v, j)], "grille": TABLES[(v, j)],
                                      "min_classe_pct_a_065": float(100 * min(TABLES[(v, j)][3]["effectifs_pessimiste"]) / nf), "incomparables_pct_a_065": float(100 * TABLES[(v, j)][3]["n_incomparables"] / nf),
                                      "en_appli": v in EN_APPLI} for v in VARIANTES for j in JEUX}

    # ---- 2. classes (Corse et France) au lambda de chaque configuration, robustesse
    CL, STAB = {}, {}
    for v in VARIANTES:
        for j in JEUX:
            kw = options(v, j)
            lam = LAM[(v, j)]
            psc, opc = ce.classer(GC[v], pq, lam, **kw)
            psf, opf = ce.classer(GF[v], pq, lam, **kw)
            stab, modale = ce.stabilite(GC[v], pq, config=ce.robustesse_de("x", lam), **kw)
            CL[(v, j)] = {"ps": psc, "op": opc, "fps": psf, "fop": opf}
            STAB[(v, j)] = (stab, modale)
            if v in EN_APPLI:                   # contrôle avec la référence de l'application
                pass

    def repart(ps, op):
        return {"pessimiste": np.bincount(ps, minlength=4).tolist(), "optimiste": np.bincount(op, minlength=4).tolist(), "incomparables": int((ps != op).sum()), "n": int(len(ps))}

    s2 = {}
    for v in VARIANTES:
        for j in JEUX:
            c = CL[(v, j)]
            stab, modale = STAB[(v, j)]
            s2[f"{v}|{j}"] = {"lambda": LAM[(v, j)], "provisoire": PROV[(v, j)], "corse": repart(c["ps"], c["op"]), "france": repart(c["fps"], c["fop"]),
                              "stabilite_mediane": float(np.median(stab)), "part_stabilite_80": float((stab >= 0.8).mean()), "fiabilite_basse_50": int((stab < 0.5).sum())}
    sorties["classes"] = s2

    # ---- 3. mouvements par rapport à la référence et à l'Opp3 « arrêt » (Corse, prudente et favorable)
    def matrice(a, b):
        m = np.zeros((4, 4), int)
        for x, y in zip(a, b):
            m[x, y] += 1
        return m.tolist()

    tc = np.array([corse[c]["tc"] for c in communes])
    ar = np.array([corse[c]["arret"] for c in communes])
    part500 = np.array([corse[c]["opp3_offre"] - corse[c]["V"] for c in communes])
    V = np.array([corse[c]["V"] for c in communes])
    s3 = {"matrices": {}, "mouvements": {}}
    for j in JEUX:
        base_ref = CL[REFERENCE]["ps"] if j == REFERENCE[1] else CL[("usage", j)]["ps"]
        for v in ("arret", "offre", "offre_1km", "pop_desservie", "nb_arrets"):
            for mode, cle in (("prudente", "ps"), ("favorable", "op")):
                ref = CL[("usage", j)][cle]
                nouv = CL[(v, j)][cle]
                s3["matrices"][f"{v}|{j}|{mode}"] = matrice(ref, nouv)
            ref, nouv = CL[("usage", j)]["ps"], CL[(v, j)]["ps"]
            s3["mouvements"][f"{v}|{j}"] = {"monte": int((nouv > ref).sum()), "identique": int((nouv == ref).sum()), "baisse": int((nouv < ref).sum())}
        ref, nouv = CL[("arret", j)]["ps"], CL[("offre", j)]["ps"]
        s3["mouvements"][f"offre_contre_arret|{j}"] = {"monte": int((nouv > ref).sum()), "identique": int((nouv == ref).sum()), "baisse": int((nouv < ref).sum())}
        s3["matrices"][f"offre_contre_arret|{j}|prudente"] = matrice(ref, nouv)
        ref, nouv = CL[("offre", j)]["ps"], CL[("offre_1km", j)]["ps"]
        s3["mouvements"][f"offre_1km_contre_offre|{j}"] = {"monte": int((nouv > ref).sum()), "identique": int((nouv == ref).sum()), "baisse": int((nouv < ref).sum())}
    sorties["mouvements"] = s3

    # communes qui changent de classe (offre contre la référence et contre l'arrêt), avec les critères en cause
    jr = REFERENCE[1]
    kwo, kwr = options("offre", jr), options("usage", jr)
    def parametres(kw):
        prm = ce.parametres_numeriques(pq, v_frac=None, **{k: x for k, x in kw.items() if k != "w"})
        return prm[0], prm[1], prm[2]
    po, qo, pp_o = parametres(kwo)
    pr_, qr, pp_r = parametres(kwr)
    mv = []
    for i, c in enumerate(communes):
        a, b = int(CL[("usage", jr)]["ps"][i]), int(CL[("offre", jr)]["ps"][i])
        if a != b:
            blq = au.blocage(GC["offre"][i] * 1.0, po, qo, pp_o, kwo["w"], b) if b < 3 else []
            blq_ref = au.blocage(GC["usage"][i] * 1.0, pr_, qr, pp_r, kwr["w"], a) if a < 3 else []
            mv.append({"commune": c, "ref": a, "offre": b, "arret": int(CL[("arret", jr)]["ps"][i]), "V": float(V[i]), "part_500": float(part500[i]), "tc": bool(tc[i]), "arret_dans_commune": bool(ar[i]),
                       "opp3_ref": float(GC["usage"][i, j3]), "opp3_offre": float(GC["offre"][i, j3]), "bloque_offre": blq, "bloque_ref": blq_ref,
                       "stab_offre": float(STAB[("offre", jr)][0][i]), "stab_ref": float(STAB[REFERENCE][0][i])})
    sorties["communes_qui_changent_offre_vs_reference"] = mv

    # ---- 4. croisement usage x arrêt x part (Corse)
    cases = {"usage_et_arret": tc & ar, "usage_sans_arret": tc & ~ar, "arret_sans_usage": ~tc & ar, "ni_l_un_ni_l_autre": ~tc & ~ar}
    sorties["croisement_cases"] = {j: {mode: {v: {k: np.bincount(CL[(v, j)][cle][m], minlength=4).tolist() for k, m in cases.items()} for v in ("usage", "arret", "offre")} for mode, cle in (("prudente", "ps"), ("favorable", "op"))}
                                   for j in JEUX}
    sorties["croisement_effectifs"] = {k: int(m.sum()) for k, m in cases.items()}
    classes_part = {"nulle": part500 == 0, "de_0_a_50": (part500 > 0) & (part500 < 50), "50_et_plus": part500 >= 50}
    sorties["croisement_part"] = {j: {v: {k: np.bincount(CL[(v, j)]["ps"][m], minlength=4).tolist() for k, m in classes_part.items()} for v in ("usage", "arret", "offre")} for j in JEUX}
    sorties["croisement_part_effectifs"] = {k: int(m.sum()) for k, m in classes_part.items()}

    # ---- 5. indice recalculé hors application
    def indice(gc, pk):
        N = (gc - gc.min(axis=0)) / (gc.max(axis=0) - gc.min(axis=0))
        S = np.array([N[:, [ce.INDICATEURS.index(k) for k in ks]].mean(axis=1) for ks in ce.DIMENSIONS.values()])
        return (1 / 3) * (sum(pk[i] * S[i] ** BETA for i in range(3))) ** (ALPHA / BETA)

    IND = {}
    for v in VARIANTES:
        pk_b = np.array(O["variantes"][v]["poids"]["betti_corse"]["pk"])
        IND[(v, "egal")], IND[(v, "betti")] = indice(GC[v], np.ones(3)), indice(GC[v], pk_b)
    ind_app = np.array([data[c]["OppChoVec"] for c in communes])
    gA = g0.copy()
    assert np.allclose(indice(gA, np.ones(3)), ind_app, atol=1e-9, rtol=1e-9), "l'indice recalculé avec l'Opp3 actuel ne retrouve pas data_scores_0_10.json"
    rg = lambda x: (-np.asarray(x)).argsort(kind="stable").argsort(kind="stable") + 1
    s5 = {"indice_vs_indice": {}, "electre_vs_indice": {}}
    for mode in ("egal", "betti"):
        for v in VARIANTES[1:]:
            a, b = IND[("usage", mode)], IND[(v, mode)]
            s5["indice_vs_indice"][f"{mode}|{v}"] = {"spearman": float(spearmanr(a, b)[0]), "kendall": float(kendalltau(a, b)[0]), "top10_commun": len(set(np.argsort(-a)[:10]) & set(np.argsort(-b)[:10])),
                                                    "bottom10_commun": len(set(np.argsort(a)[:10]) & set(np.argsort(b)[:10])), "ecart_max_rang": int(np.abs(rg(a) - rg(b)).max()),
                                                    "ecart_median_rang": float(np.median(np.abs(rg(a) - rg(b))))}
    corr = {"egaux": "egal", "betti_corse": "betti", "betti_france_p1p99": "betti"}
    for v in VARIANTES:
        for j in JEUX:
            c = CL[(v, j)]
            m = IND[(v, corr[j])]
            s5["electre_vs_indice"][f"{v}|{j}"] = {"mode_indice": corr[j], "pessimiste": float(spearmanr(c["ps"], m)[0]), "optimiste": float(spearmanr(c["op"], m)[0]),
                                                  "milieu": float(spearmanr((c["ps"] + c["op"]) / 2, m)[0]), "kendall_pessimiste": float(kendalltau(c["ps"], m)[0])}
    sorties["correlations"] = s5
    s6 = {}
    for mode in ("egal", "betti"):
        R = {v: rg(IND[(v, mode)]) for v in VARIANTES}
        base = R["usage"]
        s6[mode] = {"rangs": {v: {communes[i]: int(R[v][i]) for i in range(360)} for v in VARIANTES}}
        for v in ("arret", "offre"):
            e = R[v] - base
            ordre = np.argsort(e)
            s6[mode][f"monte_{v}"] = [[communes[i], int(base[i]), int(R[v][i])] for i in ordre[:8]]
            s6[mode][f"baisse_{v}"] = [[communes[i], int(base[i]), int(R[v][i])] for i in ordre[::-1][:8]]
            s6[mode][f"dix_premieres_{v}"] = [communes[i] for i in np.argsort(R[v])[:10]]
            s6[mode][f"dix_dernieres_{v}"] = [communes[i] for i in np.argsort(-R[v])[:10]]
        s6[mode]["dix_premieres_usage"] = [communes[i] for i in np.argsort(base)[:10]]
        s6[mode]["dix_dernieres_usage"] = [communes[i] for i in np.argsort(-base)[:10]]
    sorties["rangs"] = s6

    # ---- 6. communes à suivre : classes sous chaque Opp3 (poids Betti France P1-P99 et poids égaux)
    suivi = {}
    for nom in SUIVIES + [m["commune"] for m in mv]:
        i = communes.index(nom)
        suivi[nom] = {f"{v}|{j}": {"prudente": int(CL[(v, j)]["ps"][i]), "favorable": int(CL[(v, j)]["op"][i]), "stabilite": float(STAB[(v, j)][0][i]), "modale": int(STAB[(v, j)][1][i])}
                      for v in EN_APPLI for j in JEUX}
        suivi[nom]["fiche"] = {"V": float(V[i]), "part_500": float(part500[i]), "part_1000": float(corse[nom]["opp3_offre_1km"] - corse[nom]["V"]), "tc": bool(tc[i]), "arret": bool(ar[i]),
                               "opp3": {v: float(GC[v][i, j3]) for v in VARIANTES}}
    sorties["suivi"] = {"communes": SUIVIES, "resultats": suivi}
    (ce.DONNEES / "resultats_opp3_offre.json").write_text(json.dumps(sorties, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit resultats_opp3_offre.json")
    for j in JEUX:
        print("--", j)
        for v in VARIANTES:
            s = s2[f"{v}|{j}"]
            print(f"  {v:<14} λ {s['lambda']:.2f}{'*' if s['provisoire'] else ' '} Corse {s['corse']['pessimiste']} / {s['corse']['optimiste']} inc {s['corse']['incomparables']} ; "
                  f"France {[round(100 * x / nf_, 1) for x in s['france']['pessimiste']]} ; stab {s['stabilite_mediane']:.2f}")
    print("changent offre vs réf:", len(mv))


if __name__ == "__main__":
    sys.exit(main())

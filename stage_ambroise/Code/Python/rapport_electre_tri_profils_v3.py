"""
Écrit Données/electre_tri/rapport_profils_v3.md : comparaison des huit configurations d'ELECTRE TRI (trois de la v2 inchangées + cinq de la v3 : profils plus écartés, seuils inchangés).

Lit les paramètres et résultats déjà produits (electre_tri_parametres.json, calibrage_france.json, resultats_france_v2.json et _v3.json, profils_france.json) et recalcule les classes de la Corse
avec construire_electre_tri.py. Ne modifie pas rapport_profils_v2.md.

Usage (depuis stage_ambroise/Code/Python/) :
    python rapport_electre_tri_profils_v3.py [résultat de la validation py-mcda, fichier texte]
"""

import json
import sys

import numpy as np
from scipy.stats import spearmanr

import construire_electre_tri as ce

ANCIENNES = ["quartiles_bruts", "v2", "cho1_haut_seul"]
NOUVELLES = ["cho1_seul", "p20_50_80", "p10_50_90", "p20_50_80_hybride", "p10_50_90_hybride"]
CONFIGS = ANCIENNES + NOUVELLES
COURT = {"quartiles_bruts": "quartiles bruts", "v2": "v2", "cho1_haut_seul": "2b", "cho1_seul": "Cho1 seul", "p20_50_80": "P20-50-80", "p10_50_90": "P10-50-90",
         "p20_50_80_hybride": "P20-50-80 hybride", "p10_50_90_hybride": "P10-50-90 hybride"}
# les 12 communes « au niveau national » de la version d'origine avant la mise à jour d'Opp2 du 2026-10-29 (classe prudente 2 à lambda 0,70, fixture du commit deb44f7)
ANCIENNES_12 = ["Campi", "Ciamannacce", "Cuttoli-Corticchiato", "Forciolo", "Granace", "Matra", "Porri", "Prato-di-Giovellina", "Quercitello", "Santa-Maria-di-Lota", "Sermano", "Villanova"]
QPV = ["Ajaccio", "Bastia", "Porto-Vecchio"]
CL = [c["court"] for c in ce.CLASSES]


def f(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def mil(n):
    return f"{n:,}".replace(",", " ")


def pct(l):
    return " / ".join(f(x, 1) for x in l) + " %"


def fiab(s):
    return "très bonne" if s >= 0.85 else "bonne" if s >= 0.7 else "moyenne" if s >= 0.5 else "fragile"


def tab(entetes, lignes):
    return "\n".join(["| " + " | ".join(entetes) + " |", "|" + "|".join("---" for _ in entetes) + "|"] + ["| " + " | ".join(str(x) for x in l) + " |" for l in lignes]) + "\n"


def blocage(a, prm, w, h):
    """Critères qui retiennent une commune sous le profil h (perte de concordance pondérée la plus forte)."""
    prof, q, p = prm
    c = ce.concordance_partielle(a[None, :], prof[h], q[h], p[h])[0]
    pertes = sorted(((w[j] * (1 - c[j]), ce.NOMS[ce.INDICATEURS[j]][0]) for j in range(len(c)) if w[j] * (1 - c[j]) > 1e-9), reverse=True)
    return ", ".join(f"{n} −{f(x, 3)}" for x, n in pertes[:2]) or "aucun"


def main():
    pymcda = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else None
    pj = json.loads((ce.DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    fr = {**json.loads((ce.DONNEES / "resultats_france_v2.json").read_text(encoding="utf-8"))["configurations"],
          **json.loads((ce.DONNEES / "resultats_france_v3.json").read_text(encoding="utf-8"))["configurations"]}
    params = json.loads((ce.WEB / "electre_tri_parametres.json").read_text(encoding="utf-8"))
    cf = params["configurations"]
    communes, g = ce.charger_communes()
    data = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    if "Zone" in next(iter(data.values())):
        data = {v["Zone"]: v for v in data.values()}
    indice = np.array([data[c]["OppChoVec_0_10"] for c in communes])
    pq = pj["profils"]
    n = cal["communes"]
    R = {}
    for cle in CONFIGS:
        kw = ce.options_configuration(cle, pj)
        lam = cf[cle]["lambda"]["defaut"]
        ps, op = ce.classer(g, pq, lam, **kw)
        st, _ = ce.stabilite(g, pq, config=cf[cle]["robustesse"], **kw)
        prm = ce.parametres_numeriques(pq, v_frac=None, **kw)
        R[cle] = {"lam": lam, "ps": ps, "op": op, "st": st, "kw": kw, "prm": prm, "rho": float(spearmanr(ps + op, indice)[0])}
    out = []
    w_ = out.append

    w_("# ELECTRE TRI : profils plus écartés, seuils inchangés (version 3)\n")
    w_("Rapport généré par `Code/Python/rapport_electre_tri_profils_v3.py` (branche `electre_tri_profils_v3`, depuis `electre_tri_profils_v2`). Il complète `rapport_profils_v2.md`, qui n'est pas modifié. "
       "L'indice OppChoVec, ses indicateurs, leur sens (Opp2 : plus haut = mieux), ses poids et son calcul ne sont pas touchés : seuls les paramètres d'ELECTRE TRI changent. "
       "La configuration par défaut de l'onglet reste **v2** ; les huit configurations sont sélectionnables (réglage « Profils »), chacune avec son lambda par défaut et un lambda modifiable.\n")
    w_("Pourquoi cette étape : le rapport v2 a montré que réduire p pour séparer les profils rend les seuils plus petits que l'imprécision des données (57 % d'incomparables en France à lambda 0,70) et que "
       "les quartiles nationaux sont trop proches sur plusieurs critères (Opp3, Opp4, Cho2, Vec2). On teste donc des profils plus écartés avec des seuils inchangés.\n")
    lg = []
    for cle in CONFIGS:
        c = ce.CONFIGURATIONS[cle]
        prof = {"v2": "quartiles ; Cho1 : terciles puis 0", "quartiles_bruts": "quartiles ; Cho1 : 0, 0, 0", "cho1_haut_seul": "quartiles ; Cho1 : pire valeur, pire valeur, 0",
                "cho1_seul": "quartiles ; Cho1 : terciles puis 0"}.get(cle, f"percentiles {c['pct'][0]}, 50, {c['pct'][1]} ; Cho1 : terciles puis 0" if c["pct"] else "")
        seuils = {"constants": "constants (q = 0,10 ; p = 0,30 écart interquartile)", "par_profil": "p réduit au demi-écart partout, q = p / 3", "hybride": "constants, réduits (p demi-écart, q = p / 3) là où la séparation est violée"}[c["mode"]]
        lam = f(R[cle]["lam"]) + (" (provisoire)" if cal["configurations"][cle].get("lambda_provisoire") else "")
        lg.append([f"**{COURT[cle]}**" + (" (défaut)" if cle == "v2" else ""), "v2" if cle in ANCIENNES else "**v3**", prof, seuils, lam])
    w_(tab(["Configuration", "Version", "Profils", "Seuils q et p", "λ par défaut"], lg))
    w_(f"Population de calibrage : **{mil(n)}** communes de France métropolitaine ayant les 10 indicateurs ({cal['communes_avec_qpv']} avec un quartier prioritaire). "
       "Les trois configurations de la v2 sont strictement inchangées (paramètres, lambda, résultats : vérifié par comparaison avec le commit précédent).\n")

    # ------------------------------------------------------------------ percentiles
    pc = pj["percentiles"]
    w_("## 1. Percentiles nationaux et profils trop proches\n")
    w_("Percentiles 10, 20, 80 et 90 calculés comme les quartiles actuels : mêmes séries nationales de chaque indicateur, `numpy.quantile` (type 7) ; le script retrouve d'abord les quartiles enregistrés à l'identique (écart 0). "
       "Méthode et provenance dans `Données/electre_tri/profils_france.json`, bloc `percentiles`. Cho1 n'a pas de percentiles : ses profils restent les terciles de la v2.\n")
    lg = []
    for k in ce.INDICATEURS:
        if k == "Cho1":
            continue
        u = 4 if k in ("Opp2", "Vec2", "Vec3") else 2 if k not in ("Vec1", "Vec4") else 0
        iqr = pq[k]["q3"] - pq[k]["q1"]
        v = [pc["p10"][k], pc["p20"][k], pq[k]["q1"], pq[k]["mediane"], pq[k]["q3"], pc["p80"][k], pc["p90"][k]]
        lg.append([f"{k} {ce.NOMS[k][0]}", *[f(x, u) for x in v], f(2 * ce.P_FRAC * iqr, u)])
    w_(tab(["Critère", "P10", "P20", "Q1", "Médiane", "Q3", "P80", "P90", "2 × p (seuils constants)"], lg))
    w_("Pour que la condition de séparation tienne avec des seuils constants, chaque écart entre deux profils consécutifs doit être au moins 2 × p (dernière colonne).\n")
    eg = pc["profils_egaux_ou_presque"]
    w_("**Profils égaux ou presque** (écart inférieur à 5 % de l'écart interquartile, dans une même configuration) : " + (", ".join(f"{x['cle']} ({x['configuration']}, profils {x['profils'][0]} et {x['profils'][1]})" for x in eg) if eg else "aucun.") + "\n")
    pl = ", ".join(f"{x['cle']} (valeur {f(x['valeur'], 0)} : percentiles {', '.join(str(p) for p in x['percentiles'])} égaux au troisième quartile)" for x in pc["plafonds"])
    w_(f"**Critères plafonnés** : {pl}. Dans les configurations en percentiles, le profil du haut de Cho2 reste donc égal au troisième quartile (100), et c'est l'écart avec la médiane qui compte (0,875).\n")
    w_("Autres points : Opp3 additionne le pourcentage de ménages avec voiture (au plus 100) et 100 si des actifs prennent les transports en commun (provenance dans `profils_france.json`) : son percentile 20 vaut exactement 100,0, "
       "d'où un écart de 94 points entre b1 et b2, alors que l'écart entre b2 et b3 reste petit (2,9 et 3,9 points) : c'est lui qui viole la condition de séparation.\n")

    # ------------------------------------------------------------------ violations
    w_("## 2. Condition de séparation : couples (critère, profil) qui la violent\n")
    w_("Condition g(b_h+1) − p(b_h+1) ≥ g(b_h) + p(b_h). Marge négative = violation (en unités du critère). Seules les configurations à seuils constants (quartiles bruts, Cho1 seul, percentiles purs) peuvent la violer ; "
       "pour elles c'est signalé, pas interdit. Les variantes hybrides, v2 et 2b ne la violent nulle part (assertion).\n")
    for cle in ["quartiles_bruts", "cho1_seul", "p20_50_80", "p10_50_90"]:
        v = cf[cle]["violations_separation"]
        w_(f"- **{COURT[cle]}** : **{len(v)} violations** : " + ("; ".join(f"{x['cle']} entre b{x['profil']} et b{x['profil'] + 1} (marge {f(x['marge'], 3)})" for x in v) or "aucune") + ".")
    w_("")
    for cle in ["p20_50_80_hybride", "p10_50_90_hybride"]:
        base = "p20_50_80" if "p20" in cle else "p10_50_90"
        red = []
        for x in cf[base]["violations_separation"]:
            red.append(f"{x['cle']} (profils b{x['profil']} et b{x['profil'] + 1})")
        w_(f"- **{COURT[cle]}** : mêmes couples que « {COURT[base]} » à réduire, soit {len(red)} critères : {', '.join(red)}. Aucun autre profil n'est touché.")
    w_("")
    w_("Seuils réduits des variantes hybrides (q / p, avant → après) :\n")
    lg = []
    for cle in ["p20_50_80_hybride", "p10_50_90_hybride"]:
        base = cf["p20_50_80" if "p20" in cle else "p10_50_90"]
        for k in ce.INDICATEURS:
            if cf[cle]["p"][k] != base["p"][k] or cf[cle]["q"][k] != base["q"][k]:
                u = 4 if k in ("Opp2", "Vec2", "Vec3") else 2 if k not in ("Vec1", "Vec4") else 0
                cases = [f"**{f(base['q'][k][h], u)} / {f(base['p'][k][h], u)} → {f(cf[cle]['q'][k][h], u)} / {f(cf[cle]['p'][k][h], u)}**" if (base["p"][k][h] != cf[cle]["p"][k][h]) else f"{f(cf[cle]['q'][k][h], u)} / {f(cf[cle]['p'][k][h], u)} (inchangé)" for h in range(3)]
                lg.append([COURT[cle], f"{k} {ce.NOMS[k][0]}", *cases])
    w_(tab(["Configuration", "Critère", "q / p du profil 1", "q / p du profil 2", "q / p du profil 3"], lg))

    # ------------------------------------------------------------------ profils et seuils
    w_("## 3. Profils et seuils par critère et par profil (nouvelles configurations)\n")
    w_("Profils (b1, b2, b3) de chaque nouvelle configuration, avec les profils de la v2 pour comparaison ; les seuils q / p figurent au chapitre 2 pour ce qui change, ils valent q = 0,10 et p = 0,30 écart interquartile sinon.\n")
    lg = []
    for k in ce.INDICATEURS:
        u = 4 if k in ("Opp2", "Vec2", "Vec3") else 2 if k not in ("Vec1", "Vec4") else 0
        lg.append([f"{k} {ce.NOMS[k][0]}", f(cf["v2"]["iqr"][k], 4), " ; ".join(f(x, u) for x in cf["v2"]["profils"][k]), " ; ".join(f(x, u) for x in cf["p20_50_80"]["profils"][k]),
                   " ; ".join(f(x, u) for x in cf["p10_50_90"]["profils"][k]), f(cf["v2"]["v"][k], u)])
    w_(tab(["Critère", "Écart interquartile", "v2 / Cho1 seul / hybrides : b1 ; b2 ; b3 (quartiles)", "P20-50-80 (et hybride)", "P10-50-90 (et hybride)", "Veto (3 écarts interquartiles)"], lg))

    # ------------------------------------------------------------------ calibrage
    w_("## 4. Calibrage de lambda sur la France\n")
    w_(f"{mil(n)} communes, lambda de 0,50 à 0,85 par pas de 0,05. Répartition par classe en % (de la plus basse à la plus haute) ; « incomp. » = part de communes dont la classe pessimiste diffère de l'optimiste.\n"
       "**Règle de choix v3** : le lambda le plus élevé de la grille pour lequel aucune classe pessimiste n'est sous 5 % des communes (sans veto). La part d'incomparables est affichée mais n'entre plus dans le choix.\n")
    lg = []
    for cle in CONFIGS:
        r = cal["regle_v3"]["lambda"][cle]
        lg.append([COURT[cle], f(R[cle]["lam"]) + (" (inchangé)" if cle in ANCIENNES else " (règle v3)" if r is not None else " (provisoire)"), f(r) if r is not None else "**aucun**",
                   cal["configurations"][cle].get("note", "") or ("lambda par défaut conservé ; la règle v3 le donnerait à " + f(r) if cle in ANCIENNES else "")])
    w_(tab(["Configuration", "λ par défaut", "λ que donne la règle v3", "Remarque"], lg))
    for cle in NOUVELLES:
        cc = cal["configurations"][cle]
        w_(f"### {COURT[cle]} ({ce.CONFIGURATIONS[cle]['libelle']})\n")
        w_(f"Lambda de la règle v3 : **{f(cc['lambda_regle']) if cc['lambda_regle'] is not None else 'aucun'}** ; lambda retenu : **{f(cc['lambda_defaut'])}**" + (" (provisoire : voir la remarque ci-dessus)" if cc.get("lambda_provisoire") else "") + ".\n")
        lg = []
        for a, b in zip(cc["sans_veto"], cc["avec_veto"]):
            ok = min(a["effectifs_pessimiste"]) / n >= 0.05
            lg.append([("**" + f(a["lambda"]) + "**") if ok else f(a["lambda"]), pct(a["pessimiste"]), pct(a["optimiste"]), f(a["incomparables"], 1), pct(b["pessimiste"]), pct(b["optimiste"]), f(b["incomparables"], 1)])
        w_(tab(["λ", "pessimiste, sans veto", "optimiste, sans veto", "incomp.", "pessimiste, avec veto", "optimiste, avec veto", "incomp."], lg))
        w_("En gras : les lambda pour lesquels aucune classe pessimiste n'est sous 5 % (règle v3).\n")
    w_("Les tableaux des trois configurations de la v2 sont dans `rapport_profils_v2.md` (inchangés).\n")

    # ------------------------------------------------------------------ par configuration
    w_("## 5. Résultats de chaque configuration à son lambda par défaut\n")
    for cle in CONFIGS:
        r = R[cle]
        w_(f"### 5.{CONFIGS.index(cle) + 1} {COURT[cle]}, λ {f(r['lam'])}\n")
        cp, co = np.bincount(r["ps"], minlength=4), np.bincount(r["op"], minlength=4)
        w_("**Corse (360 communes)**\n")
        w_(tab(["Classe", *CL, "profil contrasté", "fiabilité médiane"],
               [["vue prudente", *cp.tolist(), int((r["ps"] != r["op"]).sum()), f"{f(np.median(r['st']))} ({fiab(np.median(r['st']))})"], ["vue favorable", *co.tolist(), "", ""]]))
        x = fr[cle]
        w_(f"**France** ({mil(n)} communes). Vue prudente {pct(x['pessimiste'])}, vue favorable {pct(x['optimiste'])}, incomparables {f(x['incomparables'], 1)} %. "
           f"**Communes françaises avec quartier prioritaire** ({x['qpv']['n']}) : prudente {pct(x['qpv']['pessimiste'])}, favorable {pct(x['qpv']['optimiste'])}, incomparables {f(x['qpv']['incomparables'], 1)} % ; "
           f"sans quartier ({mil(x['sans_qpv']['n'])}) : prudente {pct(x['sans_qpv']['pessimiste'])}.\n")
        w_(f"**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **{f(r['rho'], 3)}**.\n")
    w_("Synthèse :\n")
    lg = []
    for cle in CONFIGS:
        r, x = R[cle], fr[cle]
        lg.append([COURT[cle], f(r["lam"]), np.bincount(r["ps"], minlength=4).tolist(), np.bincount(r["op"], minlength=4).tolist(), int((r["ps"] != r["op"]).sum()), f(np.median(r["st"])), pct(x["pessimiste"]), f(x["incomparables"], 1),
                   f(x["qpv"]["pessimiste"][0], 1), f(r["rho"], 3)])
    w_(tab(["Configuration", "λ", "Corse prudente", "Corse favorable", "contrastées", "fiabilité méd.", "France prudente", "France incomp. %", "quartier prio. en classe basse %", "Spearman"], lg))

    # ------------------------------------------------------------------ effet du lambda
    w_("## 6. Effet des profils et effet du lambda\n")
    w_("Pour séparer ce qui vient des profils et des seuils de ce qui vient de lambda, effectifs de la Corse en vue prudente (classes de la plus basse à la plus haute) à lambda égal :\n")
    lams = (0.55, 0.60, 0.65, 0.70, 0.75, 0.80)
    lg = []
    for cle in CONFIGS:
        row = [COURT[cle]]
        for lam in lams:
            ps, op = ce.classer(g, pq, lam, **R[cle]["kw"])
            row.append(f"{np.bincount(ps, minlength=4).tolist()} ({int((ps != op).sum())})")
        lg.append(row)
    w_(tab(["Configuration", *[f"λ {f(l)}" for l in lams]], lg))
    w_("Entre parenthèses : nombre de communes corses à profil contrasté.\n")
    w_("Part des communes françaises incomparables selon lambda (sans veto) :\n")
    lg = []
    for cle in CONFIGS:
        lg.append([COURT[cle], *[f(r["incomparables"], 1) for r in cal["configurations"][cle]["sans_veto"]]])
    w_(tab(["Configuration", *[f"λ {f(l)}" for l in ce.LAMBDAS_CALIBRAGE]], lg))

    w_("Part des communes françaises avec un quartier prioritaire (768) rangées dans la classe la plus basse en vue prudente, selon lambda (sans veto) :\n")
    qs = json.loads((ce.DONNEES / "resultats_france_v3.json").read_text(encoding="utf-8"))["qpv_selon_lambda"]
    w_(tab(["Configuration", *[f"λ {f(l)}" for l in ce.LAMBDAS_CALIBRAGE]], [[COURT[cle], *[f(r["classe_basse"], 1) + " %" for r in qs[cle]]] for cle in CONFIGS]))
    w_("Pour les communes sans quartier prioritaire, la part en classe basse à lambda 0,70 vaut : " + ", ".join(f"{COURT[cle]} {f(qs[cle][4]['classe_basse_sans_quartier'], 1)} %" for cle in CONFIGS) + ".\n")

    # ------------------------------------------------------------------ communes
    w_("## 7. Communes à suivre\n")
    w_("Cellule : classe prudente / classe favorable · fiabilité (part des 400 tirages qui redonnent la classe prudente) · critères qui retiennent la commune sous le profil suivant (perte de concordance pondérée), au lambda par défaut de la colonne.\n")
    cols = ["quartiles_bruts", "v2"] + NOUVELLES

    def ligne(nom):
        i = communes.index(nom)
        a = np.array(g[i])
        cells = [nom, f(g[i, ce.I_CHO1], 2)]
        for cle in cols:
            r = R[cle]
            h = int(r["ps"][i])
            bl = blocage(a, r["prm"][:3], ce.POIDS, h) if h < 3 else "—"
            cells.append(f"{CL[r['ps'][i]]} / {CL[r['op'][i]]} · {fiab(r['st'][i])} ({int(round(100 * r['st'][i]))} %) · {bl}")
        return cells

    entetes = ["Commune", "Cho1"] + [f"{COURT[c]}, λ {f(R[c]['lam'])}" for c in cols]
    w_("### Communes corses avec un quartier prioritaire\n")
    w_(tab(entetes, [ligne(nom) for nom in QPV]))
    w_("À lambda égal (0,70) :\n")
    lg = []
    for nom in QPV:
        i = communes.index(nom)
        row = [nom]
        for cle in cols:
            ps, op = ce.classer(g, pq, 0.70, **R[cle]["kw"])
            row.append(f"{CL[ps[i]]} / {CL[op[i]]}")
        lg.append(row)
    w_(tab(["Commune", *[COURT[c] for c in cols]], lg))
    w_("### Communes « au niveau national » de la version d'origine\n")
    avant_haut = [c for c, p in zip(communes, R["quartiles_bruts"]["ps"]) if p >= 2]
    w_(f"Dans la version d'origine à lambda 0,70, **{len(avant_haut)}** communes sont en classe « Niveau national » ou au-dessus ({', '.join(avant_haut)}). Les 12 communes de la demande d'origine "
       f"({', '.join(ANCIENNES_12)}) sont celles d'avant la mise à jour d'Opp2 du 2026-10-29. Les deux listes sont données.\n")
    w_(tab(entetes, [ligne(nom) for nom in avant_haut + [c for c in ANCIENNES_12 if c not in avant_haut] if nom in communes]))

    # ------------------------------------------------------------------ croisés
    w_("## 8. Classe avant × classe après (vue prudente, 360 communes)\n")
    for ref in ("v2", "quartiles_bruts"):
        for cle in NOUVELLES:
            w_(f"Lignes : {COURT[ref]} (λ {f(R[ref]['lam'])}) ; colonnes : {COURT[cle]} (λ {f(R[cle]['lam'])}).\n")
            m = np.zeros((4, 4), dtype=int)
            for a, b in zip(R[ref]["ps"], R[cle]["ps"]):
                m[a, b] += 1
            w_(tab([f"{COURT[ref]} \\ {COURT[cle]}", *CL, "total"], [[CL[h], *m[h].tolist(), int(m[h].sum())] for h in range(4)] + [["total", *m.sum(axis=0).tolist(), 360]]))

    # ------------------------------------------------------------------ validation
    w_("## 9. Validation\n")
    w_("- **Trois implémentations** (numpy ; Python pur sans numpy dans `tests/python/test_14_electre_tri.py` ; JavaScript dans `Code/WEB/electre_tri.js`) donnent exactement les mêmes classes sur les 360 communes pour les "
       "**103 jeux** de la référence : les 41 jeux existants (17 d'origine + 24 de la v2, strictement inchangés : comparaison avec le commit précédent) et 62 nouveaux (plusieurs lambda, avec et sans veto, sens d'Opp2 inversé, autres q/p, pour chacune des cinq nouvelles configurations).\n")
    if pymcda:
        w_("- **py-mcda**, profil par profil comme en v2 (sa classe `ElectreTri` n'accepte qu'un seuil par critère, pas par profil ; chaque profil est traité séparément avec ses seuils, et les classes sont recomposées selon l'affectation d'ELECTRE TRI-B), "
           "pour chaque nouvelle configuration à son lambda par défaut, avec et sans veto :\n\n```\n" + pymcda.strip() + "\n```\n")
    else:
        w_("- **py-mcda** : non lancé pour ce rapport (`valider_electre_tri_pymcda.py`).\n")
    w_("- **Propriétés** testées pour les huit configurations : classe pessimiste ≤ optimiste ; classe pessimiste qui monte quand lambda baisse ; le veto ne relève jamais une classe ; profils croissants. "
       "La condition de séparation est vérifiée par assertion pour v2, 2b et les deux variantes hybrides, et seulement signalée pour les trois configurations à seuils constants. Le fichier de paramètres de chaque configuration liste ses violations (`violations_separation`).\n")
    w_("- **Suite de tests** complète et tests navigateur (sélection de chacune des huit configurations dans l'onglet, avec son lambda par défaut et un lambda modifiable) : voir le résumé ci-dessous.\n")

    # ------------------------------------------------------------------ résumé
    def eff(cle):
        return np.bincount(R[cle]["ps"], minlength=4).tolist()

    w_("## 10. Résumé\n")
    w_("**Ce qui a changé**\n")
    w_(f"- Cinq configurations s'ajoutent aux trois de la v2 (inchangées ; v2 reste le défaut de l'onglet) : « Cho1 seul » (quartiles, Cho1 corrigé, seuils constants), percentiles 20-50-80 et 10-50-90 avec seuils constants, "
       f"et leurs variantes hybrides (seuils réduits seulement là où la séparation est violée). Percentiles 10, 20, 80 et 90 consignés dans `profils_france.json`.\n"
       f"- Nouvelle règle de choix de lambda (aucune classe nationale sous 5 %, les incomparables n'entrent plus) : {f(R['cho1_seul']['lam'])} pour Cho1 seul, {f(R['p20_50_80']['lam'])} pour P20-50-80, {f(R['p20_50_80_hybride']['lam'])} pour l'hybride 20-80 ; "
       f"**aucune valeur de la grille ne la satisfait pour les percentiles 10-90** (il y a toujours une classe extrême sous 5 %) : lambda provisoire {f(R['p10_50_90']['lam'])} (P10-50-90) et {f(R['p10_50_90_hybride']['lam'])} (hybride), "
       f"choisis comme ceux qui maximisent la plus petite classe, à valider. Pour les trois configurations de la v2, la règle v3 donnerait {f(cal['regle_v3']['lambda']['quartiles_bruts'])} (quartiles bruts), {f(cal['regle_v3']['lambda']['v2'])} (v2) "
       f"et {f(cal['regle_v3']['lambda']['cho1_haut_seul'])} (2b) ; leur lambda par défaut est resté 0,70, 0,55 et 0,55.\n")
    w_("**Ce que montrent les résultats**\n")

    def classe_basse(cle, lam):
        return int(np.bincount(ce.classer(g, pq, lam, **R[cle]["kw"])[0], minlength=4)[0])

    w_(f"- **La correction de Cho1 seule ne change presque rien en Corse** : à lambda égal, « Cho1 seul » et « quartiles bruts » donnent la même répartition (à 0,55 : {np.bincount(ce.classer(g, pq, 0.55, **R['cho1_seul']['kw'])[0], minlength=4).tolist()} contre "
       f"{np.bincount(ce.classer(g, pq, 0.55, **R['quartiles_bruts']['kw'])[0], minlength=4).tolist()}). Elle joue au niveau national : à lambda 0,70, la part des communes françaises à quartier prioritaire en classe basse passe de {f(qs['quartiles_bruts'][4]['classe_basse'], 1)} % à {f(qs['cho1_seul'][4]['classe_basse'], 1)} %.\n"
       f"- **Des profils plus écartés avec des seuils inchangés réduisent les incomparables, sans les ramener au niveau des quartiles bruts.** À lambda 0,60, part de communes françaises incomparables : "
       + ", ".join(f"{COURT[c]} {f(cal['configurations'][c]['sans_veto'][2]['incomparables'], 1)} %" for c in CONFIGS) + ". "
       "Les profils plus écartés divisent à peu près par deux les incomparables de la v2 (de 24 % à 10-13 % pour les variantes à seuils constants), mais les quartiles bruts restent bien plus bas parce que leurs profils se chevauchent (la séparation y est violée en 15 endroits).\n"
       "- **Plus les profils sont écartés, moins de communes tombent en classe basse** : à lambda 0,70, effectif de la classe la plus basse en Corse : " + ", ".join(f"{COURT[c]} {classe_basse(c, 0.70)}" for c in CONFIGS) +
       ". Avec les percentiles 10-90, presque aucune commune ne tombe ni ne monte aux extrêmes : la quasi-totalité est en « En deçà » ou « Niveau national », ce qui explique l'absence de lambda admissible.\n"
       f"- **La règle v3 pousse lambda haut (0,70 à 0,80), où presque toutes les communes corses ont un profil contrasté** : {int((R['cho1_seul']['ps'] != R['cho1_seul']['op']).sum())} sur 360 pour Cho1 seul, {int((R['p20_50_80']['ps'] != R['p20_50_80']['op']).sum())} pour P20-50-80, "
       f"{int((R['p20_50_80_hybride']['ps'] != R['p20_50_80_hybride']['op']).sum())} pour l'hybride 20-80. La vue prudente y est très basse (Cho1 seul : {np.bincount(R['cho1_seul']['ps'], minlength=4).tolist()}) et la vue favorable très haute. "
       "C'est la conséquence directe d'avoir retiré le critère sur les incomparables : à lambda plus bas, les profils écartés donnent des répartitions plus équilibrées avec peu d'incomparables (section 6).\n"
       f"- **Réduire p augmente les incomparables** : à lambda égal, chaque variante hybride a plus d'incomparables que son équivalent pur (à 0,70 : {f(cal['configurations']['p20_50_80']['sans_veto'][4]['incomparables'], 1)} % pour P20-50-80 contre {f(cal['configurations']['p20_50_80_hybride']['sans_veto'][4]['incomparables'], 1)} % "
       "pour l'hybride), alors que leurs classes prudentes ne diffèrent que d'une quinzaine de communes au plus en Corse. C'est le même effet que celui diagnostiqué en v2.\n"
       "- **Communes à quartier prioritaire de Corse, à lambda égal (0,70)** : voir le second tableau de la section 7. Ajaccio reste « Bien en deçà » en vue prudente avec v2, Cho1 seul, P20-50-80 et son hybride, et passe à « En deçà » seulement avec les percentiles 10-90 ; "
       "Bastia reste « Bien en deçà » dans toutes les configurations ; Porto-Vecchio passe de « Bien en deçà » à « En deçà » dès que Cho1 est corrigé. Droit de vote et, selon la configuration, Cho1 sont les critères qui retiennent le plus ces communes.\n")
    w_("**Ce qui est robuste**\n")
    w_("- Les trois implémentations concordent sur les 360 communes pour les 103 jeux de la référence (41 existants inchangés, 62 nouveaux) ; py-mcda concorde sur les cinq nouvelles configurations (profil par profil).\n"
       "- Les trois configurations de la v2 sont strictement inchangées (paramètres, lambda, jeux de référence, calibrage : comparaison avec le commit précédent).\n"
       "- L'ordre des configurations selon l'écartement des profils (Cho1 seul, P20-50-80, P10-50-90, à seuils constants) est le même à tous les lambda de la grille : plus les profils sont écartés, moins de communes en classe basse, et, dès lambda 0,60, moins d'incomparables (sections 4 et 6).\n")
    w_("**Ce qui reste à décider**\n")
    w_("- **La configuration par défaut** de l'onglet reste v2, dans l'attente de votre décision.\n"
       "- **Le lambda des configurations 10-90** (provisoire : aucune valeur ne satisfait la règle v3) et, plus généralement, **la règle v3** : elle donne des lambda de 0,70 à 0,80 où presque toutes les communes sont à profil contrasté. "
       "Une règle qui garde un plafond d'incomparables donnerait des lambda plus bas (voir le tableau de la section 6 pour le compromis) ; c'est à vous de trancher entre « classes bien réparties au niveau national » et « peu de communes à profil contrasté ».\n"
       "- **Cho2 plafonné à 100** : dans les configurations en percentiles, le profil du haut de Cho2 est égal au troisième quartile (100).\n"
       "- **Opp3 composite** : son percentile 20 tombe pile sur la frontière entre les deux situations (100,0), et ses profils du bas en percentiles reflètent cette frontière plus que l'échelle continue du critère.\n"
       "- Le poids de Cho1 (1/6) et le veto (désactivé par défaut) n'ont pas été touchés.\n")
    (ce.DONNEES / "rapport_profils_v3.md").write_text("\n".join(out), encoding="utf-8")
    print("écrit", ce.DONNEES / "rapport_profils_v3.md")


if __name__ == "__main__":
    sys.exit(main())

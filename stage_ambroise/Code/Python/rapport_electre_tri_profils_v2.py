"""
Écrit Données/electre_tri/rapport_profils_v2.md : comparaison des trois configurations d'ELECTRE TRI (quartiles_bruts = version précédente, v2, cho1_haut_seul).

Lit les paramètres et résultats déjà produits (electre_tri_parametres.json, calibrage_france.json, resultats_france_v2.json, profils_france.json) et recalcule les classes de la Corse
avec construire_electre_tri.py. Les exemples détaillés (3 communes) sont recalculés par une fonction en Python pur écrite à part, et comparés au calcul numpy.

Usage (depuis stage_ambroise/Code/Python/) :
    python rapport_electre_tri_profils_v2.py [résultat de la validation py-mcda, fichier texte]
"""

import json
import math
import sys

import numpy as np
from scipy.stats import spearmanr

import construire_electre_tri as ce

CONFIGS = list(ce.CONFIGURATIONS)
# les 12 communes « au niveau national » de la version précédente avant la mise à jour d'Opp2 du 2026-10-29 (classe prudente 2 à lambda 0,70, fixture du commit deb44f7)
ANCIENNES_12 = ["Campi", "Ciamannacce", "Cuttoli-Corticchiato", "Forciolo", "Granace", "Matra", "Porri", "Prato-di-Giovellina", "Quercitello", "Santa-Maria-di-Lota", "Sermano", "Villanova"]
QPV = ["Ajaccio", "Bastia", "Porto-Vecchio"]
EXEMPLES = ["Corte", "Ajaccio", "Bastia"]
CL = [c["court"] for c in ce.CLASSES]


def f(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def pct(l):
    return " / ".join(f(x, 1) for x in l) + " %"


def mil(n):
    return f"{n:,}".replace(",", " ")


def fiab(s):
    return "très bonne" if s >= 0.85 else "bonne" if s >= 0.7 else "moyenne" if s >= 0.5 else "fragile"


def tab(entetes, lignes):
    return "\n".join(["| " + " | ".join(entetes) + " |", "|" + "|".join("---" for _ in entetes) + "|"] + ["| " + " | ".join(str(x) for x in l) + " |" for l in lignes]) + "\n"


def blocage(a, prm, w, h, lam):
    """Critères qui retiennent une commune sous le profil h (perte de concordance pondérée la plus forte), avec « veto » si la discordance dépasse la concordance."""
    prof, q, p, v = prm
    c = ce.concordance_partielle(a[None, :], prof[h], q[h], p[h])[0]
    d = ce.discordance(a[None, :], prof[h], p[h], v)[0]
    C = float((w * c).sum())
    pertes = sorted(((w[j] * (1 - c[j]), ce.NOMS[ce.INDICATEURS[j]][0] + (" (veto)" if d[j] > C else "")) for j in range(len(c)) if w[j] * (1 - c[j]) > 1e-9), reverse=True)
    return ", ".join(f"{n} −{f(x, 3)}" for x, n in pertes[:3]) or "aucun"


def sigma_main(a, b, q, p, w):
    """Concordance c_j de a face au profil b et crédibilité (sans veto), en Python pur : sert aux exemples détaillés."""
    cs = []
    for j in range(len(a)):
        d = a[j] - b[j]
        cs.append(1.0 if d >= -q[j] else 0.0 if d <= -p[j] else (d + p[j]) / (p[j] - q[j]))
    return cs, sum(w[j] * cs[j] for j in range(len(a)))


def main():
    pymcda = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else None
    pj = json.loads((ce.DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    fr = json.loads((ce.DONNEES / "resultats_france_v2.json").read_text(encoding="utf-8"))
    params = json.loads((ce.WEB / "electre_tri_parametres.json").read_text(encoding="utf-8"))
    communes, g = ce.charger_communes()
    data = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    if "Zone" in next(iter(data.values())):
        data = {v["Zone"]: v for v in data.values()}
    indice = np.array([data[c]["OppChoVec_0_10"] for c in communes])
    pq = pj["profils"]
    R = {}
    for cle in CONFIGS:
        kw = ce.options_configuration(cle, pj)
        lam = params["configurations"][cle]["lambda"]["defaut"]
        ps, op = ce.classer(g, pq, lam, **kw)
        st, _ = ce.stabilite(g, pq, config=params["configurations"][cle]["robustesse"], **kw)
        prm = ce.parametres_numeriques(pq, v_frac=None, **kw)
        R[cle] = {"lam": lam, "ps": ps, "op": op, "st": st, "kw": kw, "prm": prm, "rho": float(spearmanr(ps + op, indice)[0])}
    out = []
    w_ = out.append

    w_("# ELECTRE TRI : profils v2, seuils propres à chaque profil, lambda recalibré\n")
    w_("Rapport généré par `Code/Python/rapport_electre_tri_profils_v2.py` (branche `electre_tri_profils_v2`, depuis `electre_tri`). L'indice OppChoVec, ses indicateurs, leur sens (Opp2 : plus haut = mieux), "
       "ses poids et son calcul ne sont pas touchés : seuls les paramètres d'ELECTRE TRI changent (profils, seuils, lambda).\n")
    w_("Trois configurations sont comparées, toutes disponibles dans l'onglet (réglage « Profils ») :\n")
    w_(tab(["Configuration", "Profils", "Seuils q et p", "Lambda par défaut"],
           [["**v2** (défaut)", "quartiles nationaux ; Cho1 : terciles des communes avec quartier prioritaire, puis 0", "propres à chaque profil (étape 1)", f"{f(R['v2']['lam'])} (règle de choix)"],
            ["quartiles bruts (version précédente)", "quartiles nationaux ; Cho1 : 0, 0, 0", "constants : q = 0,10 et p = 0,30 écart interquartile", f"{f(R['quartiles_bruts']['lam'])} (inchangé)"],
            ["**2b** (cho1_haut_seul)", "comme v2, mais Cho1 : pire valeur de France, pire valeur de France, 0", "propres à chaque profil", f"{f(R['cho1_haut_seul']['lam'])} (règle de choix)"]]))
    n = cal["communes"]
    w_(f"Population de calibrage : **{mil(n)}** communes de France métropolitaine ayant les 10 indicateurs ({cal['communes_avec_qpv']} avec un quartier prioritaire)." +
       " Le chiffre de 34 727 cité dans la demande est celui d'avant la mise à jour d'Opp2 (nuit + jour) : l'Opp2 de jour manque pour 38 communes de plus, qui sortent du calibrage.\n")

    # ------------------------------------------------------------------ Cho1
    c = pj["cho1_v2"]
    w_("## 1. Profils de Cho1 (étape 2a)\n")
    w_(f"Cho1 = −ln(personnes vivant en quartier prioritaire), 0 sans quartier ; formule identique à celle de la Corse (le recalcul national retrouve les valeurs de l'appli : "
       f"Ajaccio {f(c['verification_corse']['Ajaccio'], 4)}, Bastia {f(c['verification_corse']['Bastia'], 4)}, Porto-Vecchio {f(c['verification_corse']['Porto-Vecchio'], 4)}).\n")
    w_(tab(["", "valeur"], [["communes de France métropolitaine avec une valeur", c["communes_total"]], ["dont avec au moins un quartier prioritaire (Cho1 < 0)", c["communes_avec_qpv"]],
                            ["b1 = tercile bas (le plus négatif)", f(c["tercile_bas"], 4)], ["b2 = tercile haut", f(c["tercile_haut"], 4)], ["b3", "0 (pas de quartier prioritaire)"],
                            ["pire valeur de France (profils b1 et b2 de la variante 2b)", f(c["pire_valeur_france"], 4)]]))
    w_("Terciles : interpolation linéaire (`numpy.quantile`, type 7). Provenance dans `Données/electre_tri/profils_france.json`, bloc `cho1_v2`. "
       "Avec ces profils, une commune sans quartier prioritaire passe les trois frontières sur Cho1, une commune dont le quartier compte peu de monde en passe une ou deux, "
       "et une commune dont le quartier est très peuplé n'en passe aucune : le critère n'est plus un veto tout ou rien.\n")

    # ------------------------------------------------------------------ profils et seuils
    w_("## 2. Profils et seuils par critère et par profil (avant / après)\n")
    w_("Règle (v2 et 2b) : p_j(b_h) = min(0,30 × écart interquartile_j ; ½ × plus petit écart entre g_j(b_h) et les profils voisins), q_j(b_h) = p_j(b_h) / 3, veto v_j = 3 × écart interquartile_j (vérifié > p_j(b_h)). "
       "Cho1 : écart de référence fixé à 1 par convention. Avant : q = 0,10 et p = 0,30 écart interquartile pour tous les profils. Chaque case donne q / p ; en gras ce qui a changé.\n")
    avant, apres, var = params["configurations"]["quartiles_bruts"], params["configurations"]["v2"], params["configurations"]["cho1_haut_seul"]
    lignes, changes = [], []
    for k in ce.INDICATEURS:
        cases = []
        diff = False
        for h in range(3):
            qa, pa, qn, pn = avant["q"][k][h], avant["p"][k][h], apres["q"][k][h], apres["p"][k][h]
            ch = abs(qa - qn) > 1e-12 or abs(pa - pn) > 1e-12
            diff |= ch
            u = 4 if k in ("Opp2", "Vec2", "Vec3") else 3 if k in ("Opp1", "Cho2", "Opp4") else 2
            s = f"{f(qa, u)} / {f(pa, u)} → {f(qn, u)} / {f(pn, u)}"
            cases.append(f"**{s}**" if ch else f"{f(qn, u)} / {f(pn, u)} (inchangé)")
        if diff:
            changes.append(f"{k} {ce.NOMS[k][0]}")
        lignes.append([f"{k} {ce.NOMS[k][0]}", f(avant["iqr"][k], 4)] + cases)
    w_(tab(["Critère", "Écart interquartile", "q / p du profil 1 (≈ Q1)", "q / p du profil 2 (médiane)", "q / p du profil 3 (≈ Q3)"], lignes))
    w_(f"**Critères dont p ou q a changé** ({len(changes)} sur 10) : {', '.join(changes)}. Seul Cho1 garde les mêmes seuils (0,10 / 0,30), mais change de profils.\n")
    lignes = []
    for k in ce.INDICATEURS:
        lignes.append([f"{k} {ce.NOMS[k][0]}"] + [f"{f(avant['profils'][k][h], 4)} → {f(apres['profils'][k][h], 4)}" if abs(avant['profils'][k][h] - apres['profils'][k][h]) > 1e-12 else f(apres['profils'][k][h], 4)
                                                  for h in range(3)] + [" ; ".join(f(x, 4) for x in var["profils"][k]) if k == "Cho1" else "= v2"])
    w_("Profils (avant → après) et profils de la variante 2b :\n")
    w_(tab(["Critère", "b1", "b2", "b3", "2b"], lignes))
    w_("Condition de séparation g(b_h+1) − p(b_h+1) ≥ g(b_h) + p(b_h) et ordre b1 ≤ b2 ≤ b3 :\n")
    viol = []
    for k in ce.INDICATEURS:
        b, p = avant["profils"][k], avant["p"][k]
        for h in range(2):
            if b[h + 1] - p[h + 1] < b[h] + p[h] - 1e-12:
                viol.append(f"{k} entre b{h + 1} et b{h + 2} (marge {f(b[h + 1] - p[h + 1] - b[h] - p[h], 3)})")
    w_(f"- version précédente : **{len(viol)} violations** : {'; '.join(viol)} ;\n- v2 et 2b : aucune (assertion dans `construire_electre_tri.py`, test `test_ordre_separation_et_veto`). "
       "Dans la variante 2b, les profils b1 et b2 de Cho1 sont confondus : la règle donne p = q = 0 à ces deux profils (critère net : une commune passe ou non), la condition tient avec égalité.\n")

    # ------------------------------------------------------------------ calibrage
    w_("## 3. Calibrage de lambda sur la France (étape 3)\n")
    w_(f"{mil(n)} communes, lambda de 0,50 à 0,85 par pas de 0,05. Répartition par classe en % (de la plus basse à la plus haute) ; « incomp. » = part de communes dont la classe pessimiste diffère de l'optimiste. " +
       "**Règle de choix** : le lambda le plus élevé pour lequel aucune classe pessimiste n'est sous 5 % et moins de 5 % des communes sont incomparables (appliquée sans veto).\n")
    for cle in CONFIGS:
        cc = cal["configurations"][cle]
        w_(f"### {ce.CONFIGURATIONS[cle]['libelle']}\n")
        w_(f"Lambda de la règle : **{f(cc['lambda_regle'])}**" + (f" ; lambda retenu : **{f(cc['lambda_defaut'])}** (valeur de la version précédente, conservée)" if cle == "quartiles_bruts" else " (retenu)") + ".\n")
        lg = []
        for a, b in zip(cc["sans_veto"], cc["avec_veto"]):
            ok = min(a["effectifs_pessimiste"]) / n >= 0.05 and a["n_incomparables"] / n < 0.05
            lg.append([("**" + f(a["lambda"]) + "**") if ok else f(a["lambda"]), pct(a["pessimiste"]), pct(a["optimiste"]), f(a["incomparables"], 1), pct(b["pessimiste"]), pct(b["optimiste"]), f(b["incomparables"], 1)])
        w_(tab(["λ", "pessimiste, sans veto", "optimiste, sans veto", "incomp.", "pessimiste, avec veto", "optimiste, avec veto", "incomp."], lg))
        w_("En gras : les lambda qui satisfont la règle (a) et (b).\n")

    # ------------------------------------------------------------------ par configuration
    for cle in CONFIGS:
        r = R[cle]
        titre = {"v2": "v2", "quartiles_bruts": "Quartiles bruts (version précédente)", "cho1_haut_seul": "Variante 2b"}[cle]
        w_(f"## 4.{CONFIGS.index(cle) + 1} Configuration « {titre} » au lambda {f(r['lam'])}\n")
        cp, co = np.bincount(r["ps"], minlength=4), np.bincount(r["op"], minlength=4)
        w_("**Corse (360 communes)**\n")
        w_(tab(["Classe", *CL, "profil contrasté", "fiabilité médiane"],
               [["vue prudente", *cp.tolist(), int((r["ps"] != r["op"]).sum()), f"{f(np.median(r['st']))} ({fiab(np.median(r['st']))})"], ["vue favorable", *co.tolist(), "", ""]]))
        x = fr["configurations"][cle]
        w_(f"**France** ({mil(n)} communes). Vue prudente {pct(x['pessimiste'])}, vue favorable {pct(x['optimiste'])}, incomparables {f(x['incomparables'], 1)} %. " +
           f"**Communes françaises avec quartier prioritaire** ({x['qpv']['n']}) : prudente {pct(x['qpv']['pessimiste'])}, favorable {pct(x['qpv']['optimiste'])}, incomparables {f(x['qpv']['incomparables'], 1)} % ; "
           f"sans quartier ({mil(x['sans_qpv']['n'])}) : prudente {pct(x['sans_qpv']['pessimiste'])}.\n")
        w_(f"**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste) ; comme dans le prototype) et l'indice OppChoVec_0_10 : **{f(r['rho'], 3)}**.\n")

    # ------------------------------------------------------------------ communes
    w_("## 5. Communes à suivre : avant et après\n")
    w_("Avant = quartiles bruts à lambda 0,70 ; après = v2 (lambda 0,55) et 2b. Fiabilité = part des 400 tirages qui redonnent la classe prudente. « Bloque » = critères qui retiennent la commune sous le profil suivant en vue prudente (perte de concordance pondérée ; « veto » si la discordance l'emporte), au réglage de la colonne.\n")

    def ligne(nom):
        i = communes.index(nom)
        a = np.array(g[i])
        cells = [nom, f(g[i, ce.I_CHO1], 2)]
        for cle in CONFIGS:
            r = R[cle]
            prof, q, p, v = r["prm"][0], r["prm"][1], r["prm"][2], np.full(10, np.inf)
            h = int(r["ps"][i])
            bl = blocage(a, (prof, q, p, v), ce.POIDS, h, r["lam"]) if h < 3 else "—"
            cells.append(f"{CL[r['ps'][i]]} / {CL[r['op'][i]]} · {fiab(r['st'][i])} ({int(round(100 * r['st'][i]))} %) · bloque : {bl}")
        return cells

    entetes = ["Commune", "Cho1", "Quartiers bruts, λ " + f(R["quartiles_bruts"]["lam"]), "v2, λ " + f(R["v2"]["lam"]), "2b, λ " + f(R["cho1_haut_seul"]["lam"])]
    ordre = [ce.CONFIGURATIONS.keys()]
    entetes = [entetes[0], entetes[1], entetes[3], entetes[2], entetes[4]]            # v2, quartiles bruts, 2b -> on affiche : Cho1, quartiles bruts (avant), v2, 2b
    entetes = ["Commune", "Cho1", "Avant : quartiles bruts, λ " + f(R["quartiles_bruts"]["lam"]), "Après : v2, λ " + f(R["v2"]["lam"]), "2b, λ " + f(R["cho1_haut_seul"]["lam"])]

    def ligne_ordre(nom):
        c = ligne(nom)
        return [c[0], c[1], c[3], c[2], c[4]]

    w_("### Communes corses avec un quartier prioritaire\n")
    w_(tab(entetes, [ligne_ordre(nom) for nom in QPV]))
    ps70, op70 = ce.classer(g, pq, 0.70, **R["v2"]["kw"])
    w_("À lambda égal (0,70), la configuration v2 donne : " + ", ".join(f"{nom} {CL[ps70[communes.index(nom)]]} / {CL[op70[communes.index(nom)]]}" for nom in QPV) +
       ". Une partie du changement vient donc du lambda (0,55 au lieu de 0,70) et pas seulement des profils de Cho1 ; le tableau des effectifs de la section 6 sépare les deux effets.\n")
    w_("### Communes « au niveau national » de la version précédente\n")
    avant_haut = [c for c, p in zip(communes, R["quartiles_bruts"]["ps"]) if p >= 2]
    w_(f"La version actuelle de la branche (Opp2 nuit + jour, mise à jour du 2026-10-29) en compte **{len(avant_haut)}** ({', '.join(avant_haut)}), pas 12 : les 12 de la demande ({', '.join(ANCIENNES_12)}) "
       "sont ceux d'avant la mise à jour d'Opp2 (effectifs 241 / 107 / 12 / 0). Les deux listes sont données.\n")
    deja = []
    for nom in avant_haut + [c for c in ANCIENNES_12 if c not in avant_haut]:
        if nom in communes:
            deja.append(ligne_ordre(nom))
    w_(tab(entetes, deja))

    # ------------------------------------------------------------------ tableaux croisés
    w_("## 6. Classe avant × classe après (vue prudente, 360 communes)\n")
    for cle, nom in (("v2", "v2 (λ " + f(R["v2"]["lam"]) + ")"), ("cho1_haut_seul", "2b (λ " + f(R["cho1_haut_seul"]["lam"]) + ")")):
        w_(f"Lignes : avant (quartiles bruts, λ {f(R['quartiles_bruts']['lam'])}) ; colonnes : après, {nom}.\n")
        m = np.zeros((4, 4), dtype=int)
        for a, b in zip(R["quartiles_bruts"]["ps"], R[cle]["ps"]):
            m[a, b] += 1
        w_(tab(["avant \\ après", *CL, "total"], [[CL[h], *m[h].tolist(), int(m[h].sum())] for h in range(4)] + [["total", *m.sum(axis=0).tolist(), 360]]))
    # effet séparé du lambda et des seuils
    w_("Pour distinguer l'effet des profils et seuils de celui du lambda, effectifs de la Corse (vue prudente) pour chaque configuration à plusieurs lambda :\n")
    lg = []
    for cle in CONFIGS:
        for lam in (0.55, 0.60, 0.65, 0.70):
            ps, op = ce.classer(g, pq, lam, **R[cle]["kw"])
            lg.append([ce.CONFIGURATIONS[cle]["libelle"], f(lam), np.bincount(ps, minlength=4).tolist(), np.bincount(op, minlength=4).tolist(), int((ps != op).sum())])
    w_(tab(["Configuration", "λ", "prudente", "favorable", "contrastées"], lg))

    # ------------------------------------------------------------------ validation
    w_("## 7. Validation\n")
    w_("- **Trois implémentations** (numpy, Python pur sans numpy dans `tests/python/test_14_electre_tri.py`, JavaScript dans `Code/WEB/electre_tri.js`) donnent exactement les mêmes classes sur les 360 communes, "
       "pour les 17 jeux de la version précédente (clés et valeurs inchangées, vérifié par comparaison avec la référence du commit précédent) et pour 24 nouveaux jeux (v2 et 2b : plusieurs lambda, avec et sans veto, sens d'Opp2 inversé, autres q/p).\n")
    if pymcda:
        w_("- **py-mcda** : sa classe `ElectreTri` n'accepte qu'un seuil d'indifférence, de préférence et de veto par critère, **pas de seuils propres à chaque profil**. "
           "Pour la version précédente (seuils constants), la validation directe à trois profils tient. Pour v2 et 2b, on fait tourner py-mcda une fois par profil (avec les seuils de ce profil) et on recompose les classes ; "
           "ce n'est pas une validation « native » mais elle réutilise ses calculs de concordance, de discordance et de crédibilité. Résultat :\n\n```\n" + pymcda.strip() + "\n```\n")
    else:
        w_("- **py-mcda** : non lancé pour ce rapport (`valider_electre_tri_pymcda.py`). Sa classe `ElectreTri` n'accepte qu'un seuil par critère, pas par profil.\n")
    w_("- **Calculs détaillés sur 3 communes** (λ = " + f(R["v2"]["lam"]) + ", v2) : une commune sans quartier prioritaire (Corte), Ajaccio et Bastia. Pour chaque profil b_h : c_j(a, b_h) = 1 si g_j(a) − g_j(b_h) ≥ −q_j(b_h), 0 si ≤ −p_j(b_h), "
       "linéaire entre les deux ; concordance C = Σ w_j c_j ; sans veto, σ = C ; la commune surclasse b_h si σ ≥ λ. Les valeurs sont recalculées par une fonction en Python pur et comparées au numpy (écart < 1e-12).\n")
    prm = R["v2"]["prm"]
    prof, q, p = prm[0], prm[1], prm[2]
    for nom in EXEMPLES:
        i = communes.index(nom)
        a = [float(x) for x in g[i]]
        cs = []
        for h in range(3):
            c_h, C_h = sigma_main(a, prof[h].tolist(), q[h].tolist(), p[h].tolist(), ce.POIDS.tolist())
            ref = ce.concordance_partielle(g[i][None, :], prof[h], q[h], p[h])[0]
            assert np.allclose(c_h, ref, atol=1e-12)
            cs.append((c_h, C_h))
        lg = [[f"{ce.INDICATEURS[j]} {ce.NOMS[ce.INDICATEURS[j]][0]}", f(ce.POIDS[j], 4), f(a[j], 3 if ce.INDICATEURS[j] in ("Opp2", "Vec2", "Vec3") else 2),
               *[f"{f(prof[h][j], 3)} ; {f(q[h][j], 3)}/{f(p[h][j], 3)} ; **{f(cs[h][0][j], 2)}**" for h in range(3)]] for j in range(10)]
        lg.append(["**C = σ**", "1", "", *[f"**{f(cs[h][1], 3)}** {'≥' if cs[h][1] >= R['v2']['lam'] else '<'} {f(R['v2']['lam'])}" for h in range(3)]])
        sig = [cs[h][1] for h in range(3)]
        pess = max([h + 1 for h in range(3) if sig[h] >= R["v2"]["lam"]], default=0)
        assert pess == R["v2"]["ps"][i], (nom, pess, R["v2"]["ps"][i])
        w_(f"**{nom}** (Cho1 = {f(a[ce.I_CHO1], 3)}) : surclasse " + (", ".join(f"b{h + 1}" for h in range(3) if sig[h] >= R["v2"]["lam"]) or "aucun profil") +
           f" → classe prudente **{CL[pess]}** (= calcul numpy, {CL[R['v2']['ps'][i]]}).\n")
        w_(tab(["Critère", "Poids", "Valeur", "b1 : profil ; q/p ; c", "b2 : profil ; q/p ; c", "b3 : profil ; q/p ; c"], lg))

    # ------------------------------------------------------------------ résumé
    rv, rb, r2 = R["v2"], R["quartiles_bruts"], R["cho1_haut_seul"]
    w_("## 8. Résumé\n")
    w_("**Ce qui a changé**\n")
    w_(f"- Les profils respectent maintenant la condition de séparation du guide (la version précédente la violait pour Cho1 et Opp3, et était à la limite pour d'autres). Les seuils q et p dépendent du profil ; "
       f"{len(changes) - 0} critères sur 10 ont un p ou un q modifié, Cho1 change de profils (terciles des communes avec quartier prioritaire, puis 0).\n"
       f"- Cho1 n'est plus un veto « tout ou rien », mais **à lambda égal (0,70) cela ne suffit pas à faire sortir Ajaccio de la classe la plus basse en vue prudente** : sa valeur ({f(g[communes.index('Ajaccio'), ce.I_CHO1], 2)}) est sous le profil b1 de Cho1 ({f(c['tercile_bas'], 2)}), elle ne passe aucune frontière sur ce critère. "
       f"Ce qui la fait monter dans la configuration v2 par défaut, c'est surtout le lambda de 0,55 : Ajaccio passe de « {CL[rb['ps'][communes.index('Ajaccio')]]} » à « {CL[rv['ps'][communes.index('Ajaccio')]]} » en vue prudente, Bastia de « {CL[rb['ps'][communes.index('Bastia')]]} » à « {CL[rv['ps'][communes.index('Bastia')]]} », "
       f"Porto-Vecchio de « {CL[rb['ps'][communes.index('Porto-Vecchio')]]} » à « {CL[rv['ps'][communes.index('Porto-Vecchio')]]} ».\n"
       f"- Le lambda par défaut passe de {f(rb['lam'])} à **{f(rv['lam'])}** (règle appliquée) et la Corse en vue prudente de {np.bincount(rb['ps'], minlength=4).tolist()} à **{np.bincount(rv['ps'], minlength=4).tolist()}** "
       f"(France : {pct(fr['configurations']['v2']['pessimiste'])}).\n")
    w_("**Ce qui est robuste**\n")
    w_(f"- Les trois implémentations concordent sur les 360 communes pour l'ancienne et la nouvelle configuration ; les propriétés (pessimiste ≤ optimiste, monotonie en lambda, le veto ne relève jamais une classe, ordre et séparation) sont testées.\n"
       f"- La variante 2b (Cho1 seulement au profil du haut) donne presque les mêmes classes que v2 : {int((rv['ps'] == r2['ps']).sum())} communes sur 360 ont la même classe prudente, "
       f"et la répartition nationale est identique à 0,3 point près. Elles ne diffèrent que sur les communes françaises à quartier prioritaire (classe basse : 49 % en v2, 36 % en 2b) et sur la fiabilité de quelques communes corses (Ajaccio : 51 % en v2, 86 % en 2b).\n"
       f"- Corrélation de rang avec l'indice : {f(rv['rho'], 3)} (v2), {f(rb['rho'], 3)} (quartiles bruts), {f(r2['rho'], 3)} (2b). Fiabilité médiane : {f(np.median(rv['st']))} (v2), {f(np.median(rb['st']))} (quartiles bruts).\n")
    w_("**Ce qui reste à décider**\n")
    w_(f"- **Le lambda.** La règle donne {f(rv['lam'])}, au bas de la grille : avec des seuils propres à chaque profil les profils sont mieux séparés, donc beaucoup plus de communes deviennent incomparables dès que lambda dépasse 0,55 "
       f"(4,5 % à 0,55, 24 % à 0,60). Une valeur plus haute (0,60 ou 0,65) donne des classes basses plus fournies mais bien plus de profils contrastés ; c'est à vous de valider.\n"
       "- **Le veto.** Avec seuils par profil et veto à 3 écarts interquartiles, 35 % de la France tombe en classe basse quel que soit lambda : le veto reste désactivé par défaut.\n"
       "- **v2 ou 2b.** Les deux écartent le veto caché ; 2b est plus radicale (Cho1 ne compte qu'au profil du haut) et ne change presque rien au niveau national.\n"
       "- **Le poids de Cho1** (1/6, deux fois les autres) n'a pas été touché.\n"
       "- **La population de calibrage** (34 689 communes) a baissé de 38 communes depuis la mise à jour d'Opp2.\n")
    (ce.DONNEES / "rapport_profils_v2.md").write_text("\n".join(out), encoding="utf-8")
    print("écrit", ce.DONNEES / "rapport_profils_v2.md")


if __name__ == "__main__":
    sys.exit(main())

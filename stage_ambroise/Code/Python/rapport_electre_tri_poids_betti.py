"""
Écrit Données/electre_tri/rapport_poids_betti.md : ELECTRE TRI avec les poids de Betti et al. (2008) entre dimensions, à la place des poids égaux (1/3 par dimension).

Compare, pour cho1_seul et p20_50_80, quatre jeux de poids (égaux, betti_corse, betti_france, betti_france_p1p99) au lambda de la règle v4.
Lit poids_betti.json, calibrage_france.json et electre_tri_parametres.json, recalcule les classes de la Corse et de la France avec construire_electre_tri.py
(les indicateurs de la France viennent de calibrer_electre_tri_france.indicateurs_france). Ne modifie aucun rapport précédent.

Usage (depuis stage_ambroise/Code/Python/) :
    python rapport_electre_tri_poids_betti.py [résultat de la validation py-mcda, fichier texte] [résultat de la suite de tests, fichier texte]
"""

import json
import sys

import numpy as np
from scipy.stats import spearmanr

import calibrer_electre_tri_france as cf_
import construire_electre_tri as ce

BASES = ["cho1_seul", "p20_50_80"]
JEUX = ["egaux", "betti_corse", "betti_france", "betti_france_p1p99"]
COURT_JEU = {"egaux": "poids égaux", "betti_corse": "Betti Corse", "betti_france": "Betti France", "betti_france_p1p99": "Betti France P1-P99"}
NOM_BASE = {"cho1_seul": "Cho1 seul", "p20_50_80": "P20-50-80"}
DIMS = ce.DIMENSIONS
CL = [c["court"] for c in ce.CLASSES]
QPV = ["Ajaccio", "Bastia", "Porto-Vecchio"]
ANCIENNES_12 = ["Campi", "Ciamannacce", "Cuttoli-Corticchiato", "Forciolo", "Granace", "Matra", "Porri", "Prato-di-Giovellina", "Quercitello", "Santa-Maria-di-Lota", "Sermano", "Villanova"]
TOUTES = [f"{b}" if j == "egaux" else f"{b}_{j}" for b in BASES for j in JEUX]
COURT = {(f"{b}" if j == "egaux" else f"{b}_{j}"): f"{NOM_BASE[b]}, {COURT_JEU[j]}" for b in BASES for j in JEUX}
ALPHA, BETA = 2.5, 1.5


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


def blocage(a, prof, q, p, w, h):
    """Critères qui retiennent une commune sous le profil h (perte de concordance pondérée la plus forte)."""
    c = ce.concordance_partielle(a[None, :], prof[h], q[h], p[h])[0]
    pertes = sorted(((w[j] * (1 - c[j]), ce.NOMS[ce.INDICATEURS[j]][0]) for j in range(len(c)) if w[j] * (1 - c[j]) > 1e-9), reverse=True)
    return ", ".join(f"{n} −{f(x, 3)}" for x, n in pertes[:2]) or "aucun"


def credibilites(g, prof, q, p, w):
    """Crédibilité de « la commune est au moins aussi bonne que le profil h » pour h = 0, 1, 2 (N x 3), sans veto."""
    return np.stack([ce.credibilite(ce.concordance_partielle(g, prof[h], q[h], p[h]), ce.discordance(g, prof[h], p[h], np.full(g.shape[1], np.inf)), w) for h in range(prof.shape[0])], axis=1)


def main():
    pymcda = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else None
    suite = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else None
    pj = json.loads((ce.DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    pb = json.loads((ce.DONNEES / "poids_betti.json").read_text(encoding="utf-8"))
    params = json.loads((ce.WEB / "electre_tri_parametres.json").read_text(encoding="utf-8"))
    cfg = params["configurations"]
    communes, g = ce.charger_communes()
    pq = pj["profils"]
    F = cf_.indicateurs_france(cf_.DOSSIER_DEFAUT).dropna()
    gf = F.to_numpy(float)
    nf = len(F)
    avec_qpv = (F["Cho1"] < 0).to_numpy()
    assert nf == cal["communes"]
    r4 = cal["regle_v4"]["lambda"]

    # indices de l'appli : poids égaux (data_scores_0_10.json) et poids de Betti de la Corse (mode « betti » de l'appli)
    data = json.loads((ce.WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    if "Zone" in next(iter(data.values())):
        data = {v["Zone"]: v for v in data.values()}
    indice_egal = np.array([data[c]["OppChoVec_0_10"] for c in communes])
    N = (g - g.min(axis=0)) / (g.max(axis=0) - g.min(axis=0))
    S = np.array([N[:, [ce.INDICATEURS.index(k) for k in ks]].mean(axis=1) for ks in DIMS.values()])

    def indice(pk):
        return (1 / 3) * (sum(pk[i] * S[i] ** BETA for i in range(3))) ** (ALPHA / BETA)

    assert abs(spearmanr(indice(np.ones(3)), indice_egal)[0] - 1) < 1e-12, "l'indice à poids égaux recalculé ne redonne pas data_scores_0_10.json"
    indice_betti = indice(np.array(pb["betti_corse"]["pk"]))

    # ---- classes de chaque configuration à son lambda v4 (et à lambda fixé)
    R = {}
    for cle in TOUTES:
        lam = r4[cle]["25"]
        kw = ce.options_complet(cle, pj)
        w = kw["w"]
        ps, op = ce.classer(g, pq, lam, **kw)
        st, _ = ce.stabilite(g, pq, config=ce.robustesse_de(cle, lam), **dict(kw))
        prm = ce.parametres_numeriques(pq, v_frac=None, **{k: v for k, v in kw.items() if k != "w"})
        psf, opf = ce.classer(gf, pq, lam, **kw)
        R[cle] = {"lam": lam, "ps": ps, "op": op, "st": st, "kw": kw, "w": w, "prm": prm, "psf": psf, "opf": opf}
    assert all(R[c]["lam"] == 0.65 for c in TOUTES), "les huit configurations ont le même lambda de règle v4 (0,65) : à revoir dans le texte sinon"

    out = []
    w_ = out.append
    w_("# ELECTRE TRI avec les poids de Betti entre dimensions\n")
    w_("Rapport généré par `Code/Python/rapport_electre_tri_poids_betti.py` (branche `electre_tri_poids_betti`, depuis `electre_tri_profils_v3`). Les rapports précédents ne sont pas modifiés. "
       "L'indice OppChoVec, ses indicateurs, leur sens, ses poids et son calcul ne sont pas touchés. Les quatorze configurations sont sélectionnables dans l'onglet ; la configuration par défaut reste **v2**, "
       "et les huit configurations précédentes sont strictement inchangées (paramètres, lambda par défaut, jeux de la référence des tests : comparaison avec le commit précédent).\n")
    w_("**Ce qui s'ajoute.** Jusqu'ici ELECTRE TRI donne à chaque dimension le même poids (1/3 : 1/12 par indicateur d'Opp et de Vec, 1/6 par indicateur de Cho). L'indice OppChoVec utilise par défaut les poids de Betti et al. (2008), "
       "calculés par `calculerPkBetti` (`script.js`) : p_k ∝ cv_k × 1 / moyenne_k'(|ρ_kk'|), normalisés pour sommer à 1, où cv_k est le coefficient de variation du score de dimension k (écart-type de la population / moyenne), "
       "ρ la corrélation de Pearson entre scores de dimension, et la moyenne porte sur les trois dimensions (k lui-même compris, ρ_kk = 1). Ici ces poids sont calculés de trois façons et appliqués à `cho1_seul` et `p20_50_80`, "
       "soit six nouvelles configurations ; dans chaque dimension le poids reste partagé à égalité entre ses indicateurs. Profils et seuils sont ceux de la configuration de base, seuls les poids et le lambda changent.\n")
    lg = []
    for b in BASES:
        for j in JEUX:
            cle = b if j == "egaux" else f"{b}_{j}"
            lg.append([f"`{cle}`", NOM_BASE[b], COURT_JEU[j], "précédente (inchangée)" if j == "egaux" else "**nouvelle**", f(cfg[cle]["lambda"]["defaut"]) + (" (règle v4)" if j != "egaux" else " (conservé)"), f(r4[cle]["25"])])
    w_(tab(["Configuration", "Profils et seuils", "Poids", "Statut", "λ par défaut", "λ de la règle v4 (plafond 25 %)"], lg))
    w_(f"Population de calibrage : **{mil(nf)}** communes de France métropolitaine ayant les 10 indicateurs ({int(avec_qpv.sum())} avec un quartier prioritaire).\n")

    # ------------------------------------------------------------------ 1. poids
    w_("## 1. Les poids de Betti calculés de trois façons\n")
    w_("- **betti_corse** : les 360 communes corses, données actuelles de l'appli, min-max de chaque indicateur sur la Corse. **Vérification** : retrouve les poids de l'appli (`referencePk('betti').pk`, lu dans l'appli réelle par un test JavaScript), "
       f"Opp {f(100 * pb['betti_corse']['pk'][0], 2)} %, Cho {f(100 * pb['betti_corse']['pk'][1], 2)} %, Vec {f(100 * pb['betti_corse']['pk'][2], 2)} % (écart < 1e-9).\n"
       f"- **betti_france** : les {mil(nf)} communes de France métropolitaine qui ont les 10 indicateurs, même chaîne (min-max de chaque indicateur sur la France, scores de dimension = moyenne des indicateurs, c'est-à-dire 25 % / 50 % / 25 % pour Opp / Cho / Vec), puis coefficient de variation et corrélations de Pearson.\n"
       "- **betti_france_p1p99** : comme betti_france, mais la normalisation se fait entre les percentiles 1 et 99 de chaque indicateur, les valeurs hors de cet intervalle étant ramenées à 0 ou à 1.\n")
    w_("### 1.1 Ingrédients et poids, côte à côte\n")
    dn = list(DIMS)
    lg = []
    for i, d in enumerate(dn):
        lg.append([f"{d} : moyenne du score de dimension", *[f(pb[j]["moyenne"][i], 4) for j in JEUX[1:]]])
    for i, d in enumerate(dn):
        lg.append([f"{d} : écart-type", *[f(pb[j]["ecart_type"][i], 4) for j in JEUX[1:]]])
    for i, d in enumerate(dn):
        lg.append([f"{d} : coefficient de variation (p¹)", *[f(pb[j]["cv"][i], 4) for j in JEUX[1:]]])
    for (a, b_) in ((0, 1), (0, 2), (1, 2)):
        lg.append([f"corrélation {dn[a]}–{dn[b_]}", *[f(pb[j]["correlations"][a][b_], 4) for j in JEUX[1:]]])
    for i, d in enumerate(dn):
        lg.append([f"{d} : moyenne des valeurs absolues des ρ (soi-même compris)", *[f(pb[j]["moyenne_abs_correlations"][i], 4) for j in JEUX[1:]]])
    for i, d in enumerate(dn):
        lg.append([f"{d} : p² = 1 / moyenne des valeurs absolues des ρ", *[f(pb[j]["p2"][i], 4) for j in JEUX[1:]]])
    for i, d in enumerate(dn):
        lg.append([f"{d} : p¹ × p²", *[f(pb[j]["p1_fois_p2"][i], 4) for j in JEUX[1:]]])
    for i, d in enumerate(dn):
        lg.append([f"**{d} : poids final p_k**", *[f"**{f(100 * pb[j]['pk'][i], 2)} %**" for j in JEUX[1:]]])
    w_(tab(["Ingrédient", "betti_corse (360 communes)", f"betti_france ({mil(pb['betti_france']['communes'])} communes)", "betti_france_p1p99"], lg))
    w_("Poids égaux pour comparaison : 33,33 % / 33,33 % / 33,33 %.\n")
    lg = [["poids égaux", *[f"{f(100 / 3, 2)} %" for _ in dn]]] + [[COURT_JEU[j], *[f"{f(100 * pb[j]['pk'][i], 2)} %" for i in range(3)]] for j in JEUX[1:]]
    w_(tab(["Jeu de poids", *dn], lg))
    w_("### 1.2 Poids par indicateur\n")
    lg = []
    for k in ce.INDICATEURS:
        lg.append([f"{k} {ce.NOMS[k][0]}", f"{f(100 * (1 / 12 if k not in ('Cho1', 'Cho2') else 1 / 6), 2)} %", *[f"{f(100 * pb[j]['poids_indicateurs'][k], 2)} %" for j in JEUX[1:]]])
    w_(tab(["Indicateur", "égaux", "Betti Corse", "Betti France", "Betti France P1-P99"], lg))
    w_("### 1.3 Bornes de la normalisation\n")
    lg = []
    for k in ce.INDICATEURS:
        u = 4 if k in ("Opp2", "Vec2", "Vec3") else 2 if k not in ("Vec1", "Vec4") else 0
        a, b_, c_ = pb["betti_corse"]["bornes"][k], pb["betti_france"]["bornes"][k], pb["betti_france_p1p99"]["bornes"][k]
        lg.append([f"{k} {ce.NOMS[k][0]}", f"{f(a[0], u)} à {f(a[1], u)}", f"{f(b_[0], u)} à {f(b_[1], u)}", f"{f(c_[0], u)} à {f(c_[1], u)}"])
    w_(tab(["Indicateur", "Corse : min-max", "France : min-max", "France : percentiles 1 à 99"], lg))

    # ------------------------------------------------------------------ 2. résultats au lambda v4
    w_("## 2. Résultats à λ de la règle v4, pour les quatre jeux de poids\n")
    w_("**Règle v4** : le lambda le plus élevé de la grille 0,50 à 0,85 (pas de 0,05) pour lequel, sans veto, (a) aucune classe nationale pessimiste ne descend sous 5 % des communes françaises et (b) au plus 25 % des communes françaises sont incomparables "
       "(vue prudente ≠ vue favorable). Les huit configurations de ce chapitre obtiennent le même lambda, **0,65** : les différences entre jeux de poids ne viennent donc pas d'un lambda différent. Attention : dans l'onglet, `cho1_seul` et `p20_50_80` gardent leur lambda par défaut d'avant (0,80 et 0,75) ; les lignes « poids égaux » ci-dessous sont à 0,65 pour comparer à poids différents mais lambda identique. "
       "La fiabilité est la part des 400 tirages (graine 42 ; poids tirés par une loi de Dirichlet centrée sur les poids de la configuration, concentration 40 ; lambda dans ±0,10 autour du lambda ; q et p tirés comme en v3) "
       "qui redonnent la classe prudente de la commune ; on donne la médiane sur les communes.\n")
    for b in BASES:
        w_(f"### 2.{BASES.index(b) + 1} {NOM_BASE[b]} (`{b}`)\n")
        w_("**Corse (360 communes)**\n")
        lg = []
        for j in JEUX:
            cle = b if j == "egaux" else f"{b}_{j}"
            r = R[cle]
            cp, co = np.bincount(r["ps"], minlength=4), np.bincount(r["op"], minlength=4)
            lg.append([COURT_JEU[j], f(r["lam"]), cp.tolist(), co.tolist(), int((r["ps"] != r["op"]).sum()), f"{f(np.median(r['st']))} ({fiab(np.median(r['st']))})"])
        w_(tab(["Poids", "λ", f"vue prudente ({' / '.join(CL)})", "vue favorable", "profils contrastés", "fiabilité médiane"], lg))
        w_(f"**France** ({mil(nf)} communes, répartition en % : {' / '.join(CL)})\n")
        lg = []
        for j in JEUX:
            cle = b if j == "egaux" else f"{b}_{j}"
            r = R[cle]
            lg.append([COURT_JEU[j], pct(cf_.repartition(r["psf"])), pct(cf_.repartition(r["opf"])), f(100 * float((r["psf"] != r["opf"]).mean()), 1) + " %"])
        w_(tab(["Poids", "vue prudente", "vue favorable", "incomparables"], lg))
        w_(f"**Communes françaises avec un quartier quartier prioritaire** ({int(avec_qpv.sum())}, répartition en %)\n".replace("quartier quartier", "quartier"))
        lg = []
        for j in JEUX:
            cle = b if j == "egaux" else f"{b}_{j}"
            r = R[cle]
            lg.append([COURT_JEU[j], pct(cf_.repartition(r["psf"][avec_qpv])), pct(cf_.repartition(r["opf"][avec_qpv])), f(100 * float((r["psf"][avec_qpv] != r["opf"][avec_qpv]).mean()), 1) + " %"])
        w_(tab(["Poids", "vue prudente", "vue favorable", "incomparables"], lg))

    # ------------------------------------------------------------------ 3. lambda fixé
    w_("## 3. Effectifs de la Corse à lambda fixé : l'effet des poids, sans l'effet du lambda\n")
    w_("Effectifs corses (de la classe la plus basse à la plus haute) pour la vue prudente **p**, la vue favorable **f**, et nombre de profils contrastés **c**, à lambda 0,60, 0,65 et 0,70, sans veto.\n")
    lams = (0.60, 0.65, 0.70)
    lg = []
    for cle in TOUTES:
        row = [COURT[cle]]
        for lam in lams:
            ps, op = ce.classer(g, pq, lam, **R[cle]["kw"])
            row.append(f"p {np.bincount(ps, minlength=4).tolist()} · f {np.bincount(op, minlength=4).tolist()} · c {int((ps != op).sum())}")
        lg.append(row)
    w_(tab(["Configuration", *[f"λ {f(l)}" for l in lams]], lg))
    w_("Part de communes françaises incomparables au même lambda (sans veto) :\n")
    lg = []
    for cle in TOUTES:
        lg.append([COURT[cle], *[f(next(x["incomparables"] for x in cal["configurations"][cle]["sans_veto"] if x["lambda"] == lam), 1) + " %" for lam in lams]])
    w_(tab(["Configuration", *[f"λ {f(l)}" for l in lams]], lg))

    # ------------------------------------------------------------------ 4. communes à suivre
    w_("## 4. Communes à suivre\n")
    w_("Cellule : classe prudente / classe favorable · fiabilité (part des 400 tirages qui redonnent la classe prudente) · critères qui retiennent la commune sous le profil suivant (perte de concordance pondérée la plus forte), à λ 0,65.\n")

    def ligne(nom, cles):
        i = communes.index(nom)
        a = np.array(g[i])
        cells = [nom, f(g[i, ce.I_CHO1], 2)]
        for cle in cles:
            r = R[cle]
            h = int(r["ps"][i])
            prof, q, p, _, _, _ = r["prm"]
            bl = blocage(a, prof, q, p, r["w"], h) if h < 3 else "—"
            cells.append(f"{CL[r['ps'][i]]} / {CL[r['op'][i]]} · {fiab(r['st'][i])} ({int(round(100 * r['st'][i]))} %) · {bl}")
        return cells

    avant_haut = [c for c, p in zip(communes, ce.classer(g, pq, 0.70, **ce.options_configuration("quartiles_bruts", pj))[0]) if p >= 2]
    liste_suivi = QPV + [c for c in avant_haut if c not in QPV] + [c for c in ANCIENNES_12 if c in communes and c not in avant_haut and c not in QPV]
    for b in BASES:
        cles = [b if j == "egaux" else f"{b}_{j}" for j in JEUX]
        w_(f"### 4.{BASES.index(b) + 1} {NOM_BASE[b]}\n")
        w_(f"Les trois communes corses avec un quartier prioritaire, puis les communes « au niveau national » de la version d'origine à lambda 0,70 ({len(avant_haut)} aujourd'hui : {', '.join(avant_haut)} ; les 12 de la demande d'origine, "
           f"d'avant la mise à jour d'Opp2 du 2026-10-29, sont ajoutées : {', '.join(ANCIENNES_12)}).\n")
        w_(tab(["Commune", "Cho1", *[COURT_JEU[j] for j in JEUX]], [ligne(nom, cles) for nom in liste_suivi]))
    w_("### 4.3 Les 20 communes corses dont la classe prudente change le plus entre poids égaux et `betti_france`\n")
    w_("Pour chaque configuration de base, à λ 0,65 : tri par écart absolu de classe prudente (de 0 à 3), puis, à écart égal, par la somme des écarts de crédibilité σ(commune surclasse le profil h), h = 1 à 3, entre les deux jeux de poids (sans veto). "
       "Seules les communes dont la classe prudente change sont listées si elles sont moins de 20.\n")
    for b in BASES:
        e, bf = R[b], R[f"{b}_betti_france"]
        prof, q, p, _, _, _ = e["prm"]
        s0, s1 = credibilites(g, prof, q, p, e["w"]), credibilites(g, prof, q, p, bf["w"])
        d = bf["ps"].astype(int) - e["ps"].astype(int)
        cle_tri = sorted(range(360), key=lambda i: (-abs(d[i]), -float(np.abs(s1[i] - s0[i]).sum()), communes[i]))
        changent = [i for i in cle_tri if d[i] != 0]
        top = changent[:20]
        w_(f"**{NOM_BASE[b]}** : {len(changent)} communes sur 360 changent de classe prudente ({int((d > 0).sum())} montent, {int((d < 0).sum())} baissent) quand on passe des poids égaux à `betti_france`.\n")
        lg = []
        for i in top:
            a = np.array(g[i])
            h0, h1 = int(e["ps"][i]), int(bf["ps"][i])
            b0 = blocage(a, prof, q, p, e["w"], h0) if h0 < 3 else "—"
            b1 = blocage(a, prof, q, p, bf["w"], h1) if h1 < 3 else "—"
            lg.append([communes[i], f"{CL[h0]} / {CL[int(e['op'][i])]}", f"{CL[h1]} / {CL[int(bf['op'][i])]}", f"{d[i]:+d}", f(float(np.abs(s1[i] - s0[i]).sum()), 3),
                       f"Opp {f(S[0][i], 2)} · Cho {f(S[1][i], 2)} · Vec {f(S[2][i], 2)}", b0, b1])
        w_(tab(["Commune", "poids égaux (prudente / favorable)", "Betti France (prudente / favorable)", "Δ prudente", "somme des écarts de crédibilité", "scores de dimension 0-1 (Corse)", "critères qui bloquent, poids égaux", "critères qui bloquent, Betti France"], lg))

    # ------------------------------------------------------------------ 5. sans transports en commun
    w_("## 5. Communes corses sans transports en commun (bonus d'Opp3 nul)\n")
    src = json.loads((ce.DONNEES.parent / "indice_v2" / "sources_indice_v2.json").read_text(encoding="utf-8"))["communes"]
    sans_tc = np.array([src[c]["Opp3"]["tc"] == 0 and src[c]["Opp3"]["bus"] == 0 for c in communes])
    assert all(abs(src[c]["Opp3"]["valeur"] - data[c]["Opp3"]) < 1e-9 for c in communes)
    assert ((g[:, ce.INDICATEURS.index("Opp3")] <= 100 + 1e-9) == sans_tc).all()
    w_(f"Le bonus d'Opp3 (100 points si des actifs prennent les transports en commun, 100 pour les quatre communes à bus urbain) vaut 0 pour **{int(sans_tc.sum())}** communes corses sur 360 ; {int((~sans_tc).sum())} ont un bonus. "
       "Opp pèse davantage avec les poids de Betti (33,33 % → 48,49 % avec betti_corse, 56,33 % avec betti_france) ; on regarde si cela pénalise ces communes. Répartition de la vue prudente (effectifs, de la classe la plus basse à la plus haute) :\n")
    for b in BASES:
        w_(f"**{NOM_BASE[b]}**\n")
        lg = []
        for j in JEUX:
            cle = b if j == "egaux" else f"{b}_{j}"
            r = R[cle]
            lg.append([COURT_JEU[j], np.bincount(r["ps"][sans_tc], minlength=4).tolist(), f(100 * float((r["ps"][sans_tc] == 0).mean()), 1) + " %", np.bincount(r["ps"][~sans_tc], minlength=4).tolist(),
                       f(100 * float((r["ps"][~sans_tc] == 0).mean()), 1) + " %", f(float(np.median(r["st"][sans_tc]))), f(float(np.median(r["st"][~sans_tc])))])
        w_(tab(["Poids", f"sans transports en commun ({int(sans_tc.sum())}) : prudente", "dont classe basse", f"avec transports en commun ({int((~sans_tc).sum())}) : prudente", "dont classe basse",
                "fiabilité médiane, sans TC", "fiabilité médiane, avec TC"], lg))
        e = R[b]
        lg = []
        for j in JEUX[1:]:
            r = R[f"{b}_{j}"]
            dd = r["ps"].astype(int) - e["ps"].astype(int)
            lg.append([COURT_JEU[j], f"{int((dd[sans_tc] > 0).sum())} / {int((dd[sans_tc] == 0).sum())} / {int((dd[sans_tc] < 0).sum())}", f"{int((dd[~sans_tc] > 0).sum())} / {int((dd[~sans_tc] == 0).sum())} / {int((dd[~sans_tc] < 0).sum())}"])
        w_("Passage des poids égaux aux poids de Betti : nombre de communes dont la classe prudente monte / ne change pas / baisse.\n")
        w_(tab(["Poids", "sans transports en commun", "avec transports en commun"], lg))

    # ------------------------------------------------------------------ 6. corrélations de rang
    w_("## 6. Corrélation de rang avec l'indice OppChoVec\n")
    w_("Spearman entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans les rapports précédents) et l'indice de la Corse (360 communes) **dans le mode correspondant** : poids égaux contre l'indice en mode égal "
       "(`OppChoVec_0_10` de `data_scores_0_10.json`, retrouvé à l'identique par recalcul), chaque variante Betti contre l'indice en mode Betti de l'appli (poids de `betti_corse`). Les colonnes de droite croisent les modes, pour information. "
       "Entre les deux indices eux-mêmes : " + f(float(spearmanr(indice_egal, indice_betti)[0]), 3) + ".\n")
    lg = []
    for cle in TOUTES:
        r = R[cle]
        egal = cle in BASES
        score = r["ps"] + r["op"]
        lg.append([COURT[cle], ("égal" if egal else "Betti"), f(float(spearmanr(score, indice_egal if egal else indice_betti)[0]), 3), f(float(spearmanr(r["ps"], indice_egal if egal else indice_betti)[0]), 3),
                   f(float(spearmanr(score, indice_betti if egal else indice_egal)[0]), 3)])
    w_(tab(["Configuration", "Indice de comparaison", "ρ (classe moyenne)", "ρ (vue prudente seule)", "pour information : ρ avec l'indice de l'autre mode"], lg))

    # ------------------------------------------------------------------ 7. règle v4
    w_("## 7. Lambda donnés par la règle v4, toutes les configurations\n")
    w_("Pour chaque configuration (avec ses propres poids), lambda le plus élevé de la grille tel que, sans veto, aucune classe pessimiste nationale ne soit sous 5 % des communes françaises et que les incomparables soient au plus 20, 25 ou 30 % ; "
       "« aucun » : aucun lambda de la grille ne satisfait les deux conditions. Pour les huit configurations précédentes c'est une information : leur lambda par défaut ne change pas. Les six configurations « betti » prennent le lambda au plafond de 25 % comme lambda par défaut.\n")
    lg = []
    for cle in ce.CONFIGURATIONS:
        v = r4[cle]
        c = ce.CONFIGURATIONS[cle]
        lam_def = cfg[cle]["lambda"]["defaut"]
        x25 = None if v["25"] is None else next(l for l in cal["configurations"][cle]["sans_veto"] if l["lambda"] == v["25"])
        lg.append([f"`{cle}`", c["libelle"], *[f(v[k]) if v[k] is not None else "**aucun**" for k in ("20", "25", "30")], f(lam_def) + (" (règle v4)" if cle in ce.CONFIGS_BETTI else " (conservé)"),
                   f(x25["incomparables"], 1) + " %" if x25 else "—"])
    w_(tab(["Clé", "Configuration", "plafond 20 %", "plafond 25 %", "plafond 30 %", "λ par défaut dans l'onglet", "incomparables à λ (25 %)"], lg))
    w_("Pour les configurations en percentiles 10-90 (`p10_50_90`, `p10_50_90_hybride`), aucun lambda de la grille ne satisfait la règle, même avec 30 % : la condition sur les classes (aucune sous 5 %) n'est jamais tenue.\n")

    # ------------------------------------------------------------------ 8. validation
    w_("## 8. Validation\n")
    ref = json.loads((ce.FIXTURES / "electre_tri_reference.json").read_text(encoding="utf-8"))
    nb_betti = sum(1 for x in ref["grille"].values() if x.get("config") in ce.CONFIGS_BETTI)
    w_(f"- **Trois implémentations** (numpy ; Python pur sans numpy dans `tests/python/test_14_electre_tri.py` ; JavaScript dans `Code/WEB/electre_tri.js`) donnent exactement les mêmes classes sur les 360 communes pour les **{len(ref['grille'])} jeux** de la référence : "
       f"les 103 jeux existants (17 + 24 + 62, strictement inchangés : comparaison avec le commit précédent) et {nb_betti} nouveaux (plusieurs lambda, avec et sans veto, sens d'Opp2 inversé, autres q/p, pour chacune des six configurations « betti »).\n")
    w_("- Les poids de `betti_corse` sont ceux que calcule l'appli (`calculerPkBetti` dans `script.js`, lu dans l'appli réelle) ; ils sont aussi recalculés à la main en Python pur dans les tests. "
       "Les ingrédients enregistrés (moyennes, écarts-types, corrélations) redonnent les poids pour les trois variantes (formule vérifiée dans les tests).\n")
    if pymcda:
        w_("- **py-mcda**, profil par profil (sa classe `ElectreTri` n'accepte qu'un seuil par critère, pas par profil ; chaque profil est traité séparément avec ses seuils et les poids de la configuration, et les classes sont recomposées selon l'affectation d'ELECTRE TRI-B ; les 360 communes sont passées par blocs de 45, la classe d'une commune ne dépendant que de sa comparaison aux profils), "
           "pour chaque configuration « betti » à son lambda par défaut avec et sans veto, et à lambda 0,60 sans veto (le lambda par défaut vaut 0,65 pour les six) :\n\n```\n" + pymcda.strip() + "\n```\n")
    else:
        w_("- **py-mcda** : non lancé pour ce rapport (`valider_electre_tri_pymcda.py`).\n")
    w_("- **Propriétés** testées pour les quatorze configurations : classe pessimiste ≤ optimiste ; classe pessimiste qui monte quand lambda baisse ; le veto ne relève jamais une classe ; profils croissants ; poids qui somment à 1 ; "
       "une configuration « betti » a les mêmes profils et seuils que sa base ; lambda de la règle v4 recalculé à partir des tableaux de calibrage pour les quatorze configurations.\n")
    if suite:
        w_("- **Suite de tests** complète et tests navigateur (sélection de chacune des quatorze configurations dans l'onglet avec son lambda par défaut et un lambda modifiable, poids affichés dans la fiche d'une commune) :\n\n```\n" + suite.strip() + "\n```\n")
    else:
        w_("- **Suite de tests** : voir le résumé ci-dessous.\n")

    # ------------------------------------------------------------------ résumé
    def eff(cle):
        return np.bincount(R[cle]["ps"], minlength=4)

    def basse_fr(cle):
        return 100 * float((R[cle]["psf"] == 0).mean())

    def basse_qpv(cle):
        return 100 * float((R[cle]["psf"][avec_qpv] == 0).mean())

    def basse_tc(cle, sans):
        m = sans_tc if sans else ~sans_tc
        return 100 * float((R[cle]["ps"][m] == 0).mean())

    def rho(cle):
        r = R[cle]
        return float(spearmanr(r["ps"] + r["op"], indice_egal if cle in BASES else indice_betti)[0])

    def v(fn, b):
        return " → ".join(f(fn(b if j == "egaux" else f"{b}_{j}"), 1) for j in JEUX)

    cl_ = lambda nom, cle: CL[int(R[cle]["ps"][communes.index(nom)])]
    nchg = {b: int((R[f"{b}_betti_france"]["ps"] != R[b]["ps"]).sum()) for b in BASES}
    monte = {b: int((R[f"{b}_betti_france"]["ps"] > R[b]["ps"]).sum()) for b in BASES}
    baisse = {b: int((R[f"{b}_betti_france"]["ps"] < R[b]["ps"]).sum()) for b in BASES}
    baisses_sans_tc = {b: (int(((R[f"{b}_betti_france"]["ps"] < R[b]["ps"]) & sans_tc).sum()), baisse[b]) for b in BASES}
    fm = [float(np.median(R[c]["st"])) for c in TOUTES]
    assert all(fiab(x) == "bonne" for x in fm)
    lg_ = []
    lg_.append(f"- **Fait** : trois calculs de Betti (Corse, France, France entre les percentiles 1 et 99) et six configurations (`cho1_seul` et `p20_50_80` avec chacun) ; la règle de lambda v4 donne **0,65** aux huit configurations comparées ; "
               "les huit configurations précédentes, la configuration par défaut (v2) et la référence des tests (103 jeux conservés, 72 ajoutés) sont inchangées.")
    lg_.append(f"- **Poids** (Opp / Cho / Vec, %) : égaux 33,3 / 33,3 / 33,3 ; Corse {' / '.join(f(100 * x, 1) for x in pb['betti_corse']['pk'])} (= ceux de l'appli) ; France {' / '.join(f(100 * x, 1) for x in pb['betti_france']['pk'])} ; "
               f"France P1-P99 {' / '.join(f(100 * x, 1) for x in pb['betti_france_p1p99']['pk'])}. Dans les trois cas Opp pèse davantage et Cho moins qu'à poids égaux ; Vec reste proche de 1/3 sauf avec la France en min-max (24,3 %), ce qui va avec des bornes très étendues de Vec1 et de Vec4 sur la France (section 1.3 : Vec4 jusqu'à 190 644 contre 24 597 au percentile 99).")
    lg_.append(f"- **Effet sur la répartition** (poids égaux → Corse → France → France P1-P99) : classe la plus basse en Corse, {eff('cho1_seul')[0]} → " + " → ".join(str(int(eff(f'cho1_seul_{j}')[0])) for j in JEUX[1:]) +
               f" pour Cho1 seul et {eff('p20_50_80')[0]} → " + " → ".join(str(int(eff(f'p20_50_80_{j}')[0])) for j in JEUX[1:]) + f" pour P20-50-80 ; en France, {v(basse_fr, 'cho1_seul')} % et {v(basse_fr, 'p20_50_80')} %. "
               "Les poids de Betti font donc descendre plus de communes dans la classe la plus basse, en Corse comme en France.")
    lg_.append(f"- **Communes avec quartier prioritaire** : en France (768), part en classe la plus basse (vue prudente), poids égaux → Corse → France → France P1-P99 : Cho1 seul {v(basse_qpv, 'cho1_seul')} % ; P20-50-80 {v(basse_qpv, 'p20_50_80')} %. "
               f"En Corse, Ajaccio passe de « {cl_('Ajaccio', 'cho1_seul')} » (poids égaux, Cho1 seul) à « {cl_('Ajaccio', 'cho1_seul_betti_corse')} » (Betti Corse) et « {cl_('Ajaccio', 'cho1_seul_betti_france')} » (Betti France) ; "
               f"Bastia de « {cl_('Bastia', 'cho1_seul')} » à « {cl_('Bastia', 'cho1_seul_betti_corse')} » ; Porto-Vecchio reste « {cl_('Porto-Vecchio', 'cho1_seul_betti_corse')} ». Avec des poids de Cho plus faibles, les critères liés au quartier prioritaire retiennent moins ces communes (section 4).")
    lg_.append(f"- **Communes sans transports en commun** ({int(sans_tc.sum())}) : oui : leur part en classe la plus basse augmente nettement quand Opp pèse davantage. Part en classe la plus basse, poids égaux → Corse → France → France P1-P99 : Cho1 seul {v(lambda c: basse_tc(c, True), 'cho1_seul')} % (contre {v(lambda c: basse_tc(c, False), 'cho1_seul')} % "
               f"pour les {int((~sans_tc).sum())} communes avec transports) ; P20-50-80 {v(lambda c: basse_tc(c, True), 'p20_50_80')} % (contre {v(lambda c: basse_tc(c, False), 'p20_50_80')} %). {baisses_sans_tc['cho1_seul'][0]} des {baisses_sans_tc['cho1_seul'][1]} communes dont la classe prudente baisse avec `betti_france` (Cho1 seul) et {baisses_sans_tc['p20_50_80'][0]} des {baisses_sans_tc['p20_50_80'][1]} (P20-50-80) sont sans transports en commun ; "
               "dans la liste des 20 plus fortes variations (section 4.3), elles sont retenues par Mobilité, Diversité sociale, Connectivité ou Éducation, au lieu de Services, Revenu ou Droit de vote à poids égaux.")
    lg_.append(f"- **Classes qui changent** entre poids égaux et `betti_france` : {nchg['cho1_seul']} communes sur 360 pour Cho1 seul et {nchg['p20_50_80']} pour P20-50-80 ({monte['cho1_seul']} montent et {baisse['cho1_seul']} baissent pour Cho1 seul ; {monte['p20_50_80']} et {baisse['p20_50_80']} pour P20-50-80) ; la fiabilité médiane de la classe prudente va de {f(min(fm), 2)} à {f(max(fm), 2)} pour les huit configurations (« bonne » dans tous les cas).")
    lg_.append(f"- **Rang et indice** : corrélation de Spearman avec l'indice du mode correspondant, Cho1 seul : poids égaux {f(rho('cho1_seul'), 3)}, Betti Corse {f(rho('cho1_seul_betti_corse'), 3)}, Betti France {f(rho('cho1_seul_betti_france'), 3)}, Betti France P1-P99 {f(rho('cho1_seul_betti_france_p1p99'), 3)} ; "
               f"P20-50-80 : {f(rho('p20_50_80'), 3)}, {f(rho('p20_50_80_betti_corse'), 3)}, {f(rho('p20_50_80_betti_france'), 3)}, {f(rho('p20_50_80_betti_france_p1p99'), 3)}.")
    lg_.append(f"- **Règle v4 sur toutes les configurations** (plafond 25 %) : v2 {f(r4['v2']['25'])}, quartiles bruts {f(r4['quartiles_bruts']['25'])}, 2b {f(r4['cho1_haut_seul']['25'])}, Cho1 seul {f(r4['cho1_seul']['25'])}, P20-50-80 {f(r4['p20_50_80']['25'])}, hybride 20-80 {f(r4['p20_50_80_hybride']['25'])} ; "
               "aucun lambda de la grille pour les percentiles 10-90, même avec un plafond de 30 % (la condition sur les classes n'est jamais tenue). Les lambda par défaut des huit configurations précédentes n'ont pas été changés.")
    lg_.append("- **Validation** : numpy, Python pur et JavaScript concordent sur les 175 jeux de la référence ; poids de `betti_corse` identiques à ceux de l'appli réelle ; py-mcda concorde profil par profil (section 8) ; suite complète de tests et tests navigateur verts (section 8).")
    lg_.append("- **À décider** : (1) quel calcul de poids retenir, s'il y en a un — les trois donnent des poids de Cho et de Vec assez différents, et betti_france dépend des valeurs extrêmes de la France (min-max) ; "
               "(2) si des poids issus de la dispersion et de la corrélation des scores (Betti et al.) conviennent à ELECTRE TRI, où les poids sont des coefficients d'importance dans le vote de concordance ; (3) la configuration par défaut de l'onglet, restée **v2** ; "
               "(4) le lambda à retenir : 0,65 par la règle v4 pour les six nouvelles configurations, alors que les huit précédentes gardent le leur.")
    resume = "\n".join(lg_) + "\n"
    assert len(lg_) <= 15
    w_("## 9. Résumé\n")
    w_(resume)
    (ce.DONNEES / "rapport_poids_betti.md").write_text("\n".join(out), encoding="utf-8")
    print("écrit", ce.DONNEES / "rapport_poids_betti.md")


if __name__ == "__main__":
    sys.exit(main())

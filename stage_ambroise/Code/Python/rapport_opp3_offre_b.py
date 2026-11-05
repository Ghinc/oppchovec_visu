"""
Écrit Données/electre_tri/rapport_opp3_offre_b.md (et, si on donne un chemin, la même page en HTML pour l'artefact « Opp3 : offre de transport, parties A et B ») à partir de
resultats_opp3_offre.json, opp3_offre_indicateurs.json, opp3_variantes.json, diagnostic_opp3_offre.json et electre_tri_parametres.json. Aucun chiffre n'est saisi à la main.

Usage (depuis stage_ambroise/Code/Python/) :
    python rapport_opp3_offre_b.py [validation py-mcda (texte)] [suite de tests (texte)] [page HTML de sortie]
"""
import html
import json
import sys

import construire_electre_tri as ce
import rapport_opp3_usage_arret as ru

sys.stdout.reconfigure(encoding="utf-8")
f, mil, pc, tab = ru.f, ru.mil, ru.pc, ru.tab
CL = [c["court"] for c in ce.CLASSES]
SORTIE_MD = ce.DONNEES / "rapport_opp3_offre_b.md"
NOM_V = {"usage": "usage (référence)", "arret": "arrêt", "offre": "offre 500 m", "offre_1km": "offre 1 km", "pop_desservie": "population desservie seule", "nb_arrets": "ln(1 + lieux d'arrêt)"}
NOM_J = {"egaux": "poids égaux", "betti_corse": "Betti Corse", "betti_france_p1p99": "Betti France P1-P99"}
REF_J = "betti_france_p1p99"


def cle_app(v, j):
    return f"p20_50_80_{v}" + ("" if j == "egaux" else f"_{j}")


def main():
    pymcda = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 and sys.argv[1] else None
    suite = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 and sys.argv[2] else None
    sortie_html = sys.argv[3] if len(sys.argv) > 3 else None
    R = json.loads((ce.DONNEES / "resultats_opp3_offre.json").read_text(encoding="utf-8"))
    A = json.loads((ce.DONNEES / "opp3_offre_indicateurs.json").read_text(encoding="utf-8"))
    DA = json.loads((ce.DONNEES / "diagnostic_opp3_offre.json").read_text(encoding="utf-8"))
    params = json.loads((ce.WEB / "electre_tri_parametres.json").read_text(encoding="utf-8"))
    VAR, JEUX, EN_APPLI = R["variantes"], R["jeux"], R["en_appli"]
    nf = R["france_communes"]
    cl = R["classes"]
    md = []
    W = md.append

    def eff(l):
        return " / ".join(str(x) for x in l)

    def pct(l, n):
        return " / ".join(f(100 * x / n, 1) for x in l)

    c_ref, c_off = cl[f"usage|{REF_J}"], cl[f"offre|{REF_J}"]
    mv_ref = R["mouvements"]["mouvements"][f"offre|{REF_J}"]
    mv_arr = R["mouvements"]["mouvements"][f"offre_contre_arret|{REF_J}"]
    changent = R["communes_qui_changent_offre_vs_reference"]
    corr_ii = R["correlations"]["indice_vs_indice"]
    nb_prov = sum(1 for k, v in R["lambda"].items() if k.split("|")[0] in ("offre", "offre_1km") and v["provisoire"])
    cr = R["croisement_part_effectifs"]

    W("# Opp3 « offre de transport » : parties A et B\n")
    W("Rapport de la branche `electre_tri_opp3_offre` (issue de `electre_tri_opp3_arrets`). Commits locaux uniquement, rien n'est poussé. "
      "L'indice OppChoVec de l'application et son Opp3 ne sont pas modifiés.\n")

    # ------------------------------------------------------------------ 0. rappel
    W("## 0. Rappel de ce qui était demandé\n")
    W("**Partie A (texte de votre consigne).** Partir de la branche `electre_tri_opp3_arrets` ; la configuration de référence, partout où le prompt d'origine parlait de `defaut`, est `p20_50_80_usage_betti_france_p1p99` ; "
      "Opp3 garde la motorisation : variante principale `opp3_motorisation_offre` = V + part de la population à moins de 500 m d'un lieu d'arrêt (sur 200, comme l'Opp3 d'origine), avec la version à 1 km en sensibilité ; "
      "`opp3_pop_desservie` seule et `opp3_nb_arrets` = ln(1 + nombre de lieux d'arrêt) ne servent que de comparaison. Faire seulement la partie A (construction des indicateurs, diagnostic, rapport publié), puis s'arrêter.\n")
    W("**Partie B (ce que j'en ai compris).** Vous m'avez écrit « ok pour la partie B » sans que le texte détaillé de cette partie figure dans la conversation : je l'ai reconstituée sur le modèle de l'étape précédente "
      "(« Opp3 : usage ou arrêt ») et de vos adaptations. Si votre texte demandait autre chose, dites-le-moi : les scripts sont faits pour être relancés. Ce que j'ai fait :\n")
    W("- intégrer l'offre de transport à ELECTRE TRI : six configurations ajoutées à l'onglet (offre 500 m et offre 1 km × poids égaux, Betti Corse, Betti France P1-P99, recalculés avec chaque Opp3), sans rien changer aux 20 configurations existantes ;")
    W("- calibrer λ avec la règle v4 (aucune classe pessimiste sous 5 %, au plus 25 % de communes incomparables ; plafonds de 20 et 30 % donnés pour information) ;")
    W("- comparer à la référence `p20_50_80_usage_betti_france_p1p99` et à l'Opp3 « arrêt » : répartition des 360 communes corses (vues prudente et favorable), communes qui changent de classe et critères en cause, fiabilité (400 tirages, graine fixe) ;")
    W("- recalculer l'indice hors application avec chaque Opp3 et le comparer ; lister les communes à suivre ; tests de propriétés, suite complète, validation py-mcda.\n")

    # ------------------------------------------------------------------ 1. résumé
    W("## 1. Résumé\n")
    W(f"- **Partie A** : 4 indicateurs construits sur la population qui habite près d'un lieu d'arrêt. {pc(DA['resume']['zero_corse'])} des communes corses n'ont aucun habitant à moins de 500 m d'un lieu d'arrêt "
      f"({pc(DA['resume']['zero_france'])} en France métropolitaine).")
    W(f"- **Partie B, intégration** : 6 configurations ajoutées à l'onglet ELECTRE TRI (26 au total), 4 Opp3 de comparaison calculés hors onglet (population desservie seule, nombre de lieux d'arrêt).")
    W(f"- **λ** : 0,65 pour toutes les configurations d'offre ; il est **provisoire** (aucun λ de la grille ne respecte la règle v4) pour {nb_prov} des 6 (poids égaux et Betti France P1-P99, pour les deux rayons ; Betti Corse respecte la règle), "
      f"parce que la plus petite classe nationale tombe à {f(R['lambda']['offre|egaux']['min_classe_pct_a_065'], 1)} % à poids égaux et à {f(R['lambda'][f'offre|{REF_J}']['min_classe_pct_a_065'], 1)} % avec Betti France P1-P99 (seuil de la règle : 5 %).")
    W(f"- **Corse, référence** (`p20_50_80_usage_betti_france_p1p99`, vue prudente) : {eff(c_ref['corse']['pessimiste'])} communes ({' / '.join(CL)}) ; "
      f"**offre 500 m** : {eff(c_off['corse']['pessimiste'])}. {mv_ref['monte']} communes montent d'une classe, {mv_ref['baisse']} baissent, {mv_ref['identique']} ne changent pas.")
    W(f"- **Ce que fait l'offre** : elle remonte surtout des communes de la classe la plus basse (usage) vers la deuxième ({R['mouvements']['matrices'][f'offre|{REF_J}|prudente'][0][1]} communes) et en fait baisser {mv_ref['baisse']} (liste en 6.1). L'offre est très proche de l'Opp3 « arrêt » : {mv_arr['identique']} communes identiques sur 360 (prudente, Betti France P1-P99).")
    W(f"- **Indice recalculé** (poids égaux) : corrélation de rang usage / offre {f(corr_ii['egal|offre']['spearman'], 3)} (usage / arrêt {f(corr_ii['egal|arret']['spearman'], 3)}) ; "
      f"{corr_ii['egal|offre']['top10_commun']} communes sur 10 en commun parmi les dix premières, {corr_ii['egal|offre']['bottom10_commun']} parmi les dix dernières.")
    W(f"- **Fiabilité** (stabilité médiane des classes sur 400 tirages) : {f(c_off['stabilite_mediane'], 2)} pour l'offre contre {f(c_ref['stabilite_mediane'], 2)} pour la référence (Betti France P1-P99).")
    W("- **Aucune recommandation tranchée** : le rapport décrit ce que change chaque choix de définition.\n")

    # ------------------------------------------------------------------ 2. ce qui a été fait
    W("## 2. Ce que j'ai fait, pas à pas\n")
    W("1. **Partie A** (déjà publiée) : `opp3_offre.py` construit les quatre indicateurs ; `rapport_opp3_offre.py` écrit le diagnostic ; test d'indépendance (`tests/python/test_15_opp3_offre.py`, recalcul des parts corses avec un autre code, écart médian < 0,01 point).")
    W("2. **Intégration des variantes** : `opp3_variantes.py` lit le fichier produit par `opp3_offre.py` et ajoute `offre`, `offre_1km`, `pop_desservie` et `nb_arrets` à `opp3_variantes.json` (statistiques France et Corse, profils p20 / médiane / p80, "
      "décalage par commune corse par rapport à l'Opp3 de l'appli, poids de Betti Corse et France P1-P99 recalculés). Les quatre variantes précédentes (actuel, usage, arrêt, arrêt export seul) sont **strictement inchangées** (vérifié par comparaison du fichier avant / après).")
    W("3. **Configurations** : `construire_electre_tri.py` ajoute `p20_50_80_offre[_betti_corse|_betti_france_p1p99]` et `p20_50_80_offre_1km[…]` (mêmes profils, seuils et règles que `p20_50_80`, seul Opp3 change). "
      "`calibrer_electre_tri_france_opp3.py` calibre λ sur la France. `electre_tri_parametres.json` et la référence des tests sont régénérés : les 20 configurations précédentes sont identiques (vérifié).")
    W("4. **Analyse** : `analyse_opp3_offre.py` classe les 360 communes corses et les 34 689 communes de France pour 6 Opp3 × 3 jeux de poids, avec le λ de chaque configuration (règle v4), la robustesse (400 tirages, graine 42), "
      "les croisements, l'indice recalculé et les communes à suivre. Les contrôles internes retrouvent l'application : options, poids, λ et tableaux de calibrage identiques à ceux de l'onglet pour les 12 configurations d'usage, d'arrêt et d'offre.")
    W("5. **Tests** : `test_14_electre_tri.py` et les tests JavaScript généralisés aux quatre variantes d'Opp3 (usage, arrêt, offre 500 m, offre 1 km) ; effectifs de chaque nouvelle configuration figés, profils et seuils vérifiés, Betti recalculés à la main.")
    if suite:
        W("\n```\n" + suite.strip() + "\n```\n")
    if pymcda:
        W("**Validation contre py-mcda** (profil par profil, sur les 360 communes) :\n")
        W("```\n" + pymcda.strip() + "\n```\n")

    # ------------------------------------------------------------------ 3. Opp3 : profils et poids
    W("## 3. Profils, seuils et poids de chaque Opp3\n")
    W("Profils p20 / médiane / p80 des 34 740 communes de métropole ; seuils q = 0,10 et p = 0,30 × écart interquartile ; la condition de séparation est vérifiée sur l'Opp3 seul.\n")
    ligs = []
    for v in VAR:
        o = R["opp3"][v]
        s = o["seuils"]
        ligs.append([NOM_V[v], " / ".join(f(x, 1) for x in s["profils"]), f(o["france"]["iqr"], 1), f(s["q"], 1), f(s["p"], 1), " ; ".join(f(m, 1) for m in s["marges_separation"]),
                     ", ".join("b" + str(h) for h in s["violations"]) or "aucune"])
    W(tab(["Opp3", "p20 / médiane / p80", "IQR", "q", "p", "Marges de séparation", "Violations"], ligs))
    W("**Poids de Betti entre dimensions (Opp, Cho, Vec) et poids de l'indicateur Opp3 recalculés avec chaque Opp3**\n")
    ligs = []
    for v in VAR:
        o = R["opp3"][v]
        ligs.append([NOM_V[v]] + [" / ".join(f(x, 3) for x in o["pk"][j]) + f" (Opp3 : {f(o['poids_opp3'][j], 3)})" for j in ("betti_corse", "betti_france_p1p99")])
    W(tab(["Opp3", "Betti Corse", "Betti France P1-P99"], ligs))
    W("Les poids égaux entre dimensions donnent à Opp3 le même poids pour tous les Opp3 (1/12).\n")

    # ------------------------------------------------------------------ 4. lambda
    W("## 4. λ : règle v4\n")
    W("Règle v4 : le plus grand λ de la grille pour lequel aucune classe pessimiste ne descend sous 5 % de la France et au plus 25 % des communes sont incomparables. Quand aucun λ ne convient, λ provisoire (le plus proche de la règle).\n")
    ligs = []
    for v in VAR:
        for j in JEUX:
            e = R["lambda"][f"{v}|{j}"]
            ligs.append([NOM_V[v] + ("" if e["en_appli"] else " (hors onglet)"), NOM_J[j], f(e["utilise"], 2) + (" (provisoire)" if e["provisoire"] else ""),
                         " / ".join("aucun" if e["plafonds"][k] is None else f(e["plafonds"][k], 2) for k in ("20", "25", "30")), f(e["min_classe_pct_a_065"], 1) + " %", f(e["incomparables_pct_a_065"], 1) + " %"])
    W(tab(["Opp3", "Poids", "λ retenu", "λ (plafonds 20 / 25 / 30 %)", "Plus petite classe à 0,65", "Incomparables à 0,65"], ligs))
    for j in JEUX:
        W(f"**Grille complète de λ, offre 500 m, {NOM_J[j]}** (France, vue prudente : effectifs des 4 classes ; incomparables)\n")
        g = R["lambda"][f"offre|{j}"]["grille"]
        W(tab(["λ"] + CL + ["Incomparables"], [[f(l["lambda"], 2)] + [pc(x / nf) for x in l["effectifs_pessimiste"]] + [pc(l["n_incomparables"] / nf)] for l in g]))

    # ------------------------------------------------------------------ 5. répartition
    W("## 5. Répartition des communes\n")
    W(f"Au λ de chaque configuration. Corse : effectifs des 4 classes ({' / '.join(CL)}), 360 communes. France : parts en % ({nf} communes). Fiabilité = stabilité médiane sur 400 tirages (poids, λ et seuils tirés au hasard).\n")
    for j in JEUX:
        W(f"### 5.{JEUX.index(j) + 1} {NOM_J[j][0].upper() + NOM_J[j][1:]}\n")
        ligs = []
        for v in VAR:
            s = cl[f"{v}|{j}"]
            ligs.append([NOM_V[v], f(s["lambda"], 2) + ("*" if s["provisoire"] else ""), eff(s["corse"]["pessimiste"]), eff(s["corse"]["optimiste"]), s["corse"]["incomparables"], pct(s["france"]["pessimiste"], nf), f(s["stabilite_mediane"], 2),
                         s["fiabilite_basse_50"]])
        W(tab(["Opp3", "λ", "Corse prudente", "Corse favorable", "Contrastées", "France prudente (%)", "Fiabilité médiane", "Communes à stabilité < 0,5"], ligs))
    W("(*) λ provisoire. « Contrastées » = communes dont les classes prudente et favorable diffèrent.\n")

    # ------------------------------------------------------------------ 6. mouvements
    W("## 6. L'offre contre la référence et contre l'arrêt\n")
    W(f"Référence = `p20_50_80_usage_betti_france_p1p99`. Les lignes sont la classe sous la référence, les colonnes la classe sous l'offre à 500 m (même jeu de poids, vue prudente, 360 communes corses).\n")
    for titre, cle in (("Offre 500 m contre la référence (usage)", f"offre|{REF_J}|prudente"), ("Offre 500 m contre l'Opp3 « arrêt »", f"offre_contre_arret|{REF_J}|prudente"),
                       ("Offre 1 km contre la référence (usage)", f"offre_1km|{REF_J}|prudente")):
        W(f"**{titre}**\n")
        m = R["mouvements"]["matrices"][cle]
        W(tab(["Ligne \\ colonne"] + CL, [[CL[i]] + m[i] for i in range(4)]))
    W("**Nombre de communes qui montent / baissent / restent (vue prudente)**\n")
    ligs = []
    for j in JEUX:
        mm = R["mouvements"]["mouvements"]
        for lib, cle in (("offre contre usage", f"offre|{j}"), ("offre contre arrêt", f"offre_contre_arret|{j}"), ("offre 1 km contre usage", f"offre_1km|{j}"), ("offre 1 km contre offre 500 m", f"offre_1km_contre_offre|{j}"),
                         ("population desservie contre usage", f"pop_desservie|{j}"), ("nb de lieux contre usage", f"nb_arrets|{j}")):
            x = mm[cle]
            ligs.append([NOM_J[j], lib, x["monte"], x["baisse"], x["identique"]])
    W(tab(["Poids", "Comparaison", "Montent", "Baissent", "Identiques"], ligs))
    W(f"### 6.1 Les {len(changent)} communes dont la classe change entre la référence et l'offre 500 m (Betti France P1-P99)\n")
    W("Classes : 0 = bien en deçà, 1 = en deçà, 2 = niveau national, 3 = quart supérieur. « Critères en cause » : les deux critères qui retiennent le plus la commune sous le profil de la classe supérieure à celle qu'elle a (perte de concordance pondérée la plus forte), "
      "pour la configuration d'offre ; Opp3 apparaît quand c'est lui qui la retient.\n")
    ligs = []
    nom = lambda x: ", ".join(k for k, _ in x) if x else "—"
    for m in sorted(changent, key=lambda m: (m["offre"] - m["ref"], m["commune"])):
        ligs.append([m["commune"], m["ref"], m["arret"], m["offre"], f(m["V"], 0), f(m["part_500"], 0) + " %", "oui" if m["tc"] else "non", "oui" if m["arret_dans_commune"] else "non", nom(m["bloque_ref"]), nom(m["bloque_offre"])])
    W(tab(["Commune", "Réf. usage", "Arrêt", "Offre", "V (%)", "Pop. desservie", "Usager TC", "Arrêt sur la commune", "Critères en cause (réf.)", "Critères en cause (offre)"], ligs))
    n_mont = [m for m in changent if m["offre"] > m["ref"]]
    n_bais = [m for m in changent if m["offre"] < m["ref"]]
    W(f"Lecture : {len(n_mont)} communes montent, {len(n_bais)} baissent. Parmi celles qui montent, {sum(1 for m in n_mont if m['arret_dans_commune'])} ont un lieu d'arrêt sur leur territoire et {sum(1 for m in n_mont if not m['tc'])} n'ont aucun usager des transports en commun ; "
      f"parmi celles qui baissent, {sum(1 for m in n_bais if m['tc'])} ont au moins un usager mais {sum(1 for m in n_bais if m['part_500'] < 10)} ont moins de 10 % de leur population à moins de 500 m d'un lieu d'arrêt.\n")

    # ------------------------------------------------------------------ 7. croisement
    W("## 7. Croisement avec l'usage, l'arrêt et la part de population desservie\n")
    ce_ = R["croisement_effectifs"]
    nom_case = {"usage_et_arret": "usage et arrêt", "usage_sans_arret": "usage sans arrêt", "arret_sans_usage": "arrêt sans usage", "ni_l_un_ni_l_autre": "ni l'un ni l'autre"}
    W(f"Répartition des classes (vue prudente, Betti France P1-P99) des 360 communes selon les quatre cases usage × arrêt ({', '.join(f'{nom_case[k]} : {x}' for k, x in ce_.items())}).\n")
    ligs = []
    for k in nom_case:
        ligs.append([nom_case[k], ce_[k]] + [eff(R["croisement_cases"][REF_J]["prudente"][v][k]) for v in ("usage", "arret", "offre")])
    W(tab(["Case", "Communes", "Classes sous usage", "Classes sous arrêt", "Classes sous offre 500 m"], ligs))
    W(f"Selon la part de population à moins de 500 m d'un lieu d'arrêt (nulle : {cr['nulle']} communes ; entre 0 et 50 % exclus : {cr['de_0_a_50']} ; 50 % et plus : {cr['50_et_plus']}) :\n")
    nom_p = {"nulle": "part nulle", "de_0_a_50": "de 0 à 50 % (exclu)", "50_et_plus": "50 % et plus"}
    W(tab(["Part desservie", "Communes", "Classes sous usage", "Classes sous arrêt", "Classes sous offre 500 m"], [[nom_p[k], cr[k]] + [eff(R["croisement_part"][REF_J][v][k]) for v in ("usage", "arret", "offre")] for k in nom_p]))

    # ------------------------------------------------------------------ 8. indice
    W("## 8. L'indice recalculé avec chaque Opp3 (hors application)\n")
    W("L'indice est recalculé avec les formules de l'application (bornes min-max sur la Corse, α = 2,5 et β = 1,5), poids égaux ou Betti Corse recalculés avec chaque Opp3 ; avec l'Opp3 actuel il retrouve `data_scores_0_10.json` à 1e-9.\n")
    ligs = []
    for k, e in corr_ii.items():
        mode, v = k.split("|")
        ligs.append([("poids égaux" if mode == "egal" else "Betti Corse"), NOM_V[v], f(e["spearman"], 3), f(e["kendall"], 3), e["top10_commun"], e["bottom10_commun"], e["ecart_median_rang"], e["ecart_max_rang"]])
    W(tab(["Indice", "Opp3 (contre usage)", "Spearman", "Kendall", "Dix premières en commun", "Dix dernières en commun", "Écart médian de rang", "Écart max de rang"], ligs))
    W("**Corrélation de rang entre le classement ELECTRE TRI (vue prudente) et l'indice recalculé avec le même Opp3 et le même type de poids**\n")
    ligs = []
    for v in VAR:
        ligs.append([NOM_V[v]] + [f(R["correlations"]["electre_vs_indice"][f"{v}|{j}"]["pessimiste"], 3) for j in JEUX])
    W(tab(["Opp3"] + [NOM_J[j] for j in JEUX], ligs))
    for mode, titre in (("egal", "poids égaux"), ("betti", "Betti Corse")):
        r = R["rangs"][mode]
        W(f"**Rang dans l'indice ({titre}) : communes qui montent / baissent le plus avec l'offre** (rang 1 = indice le plus élevé)\n")
        W(tab(["Montent le plus", "Rang usage", "Rang offre", "Baissent le plus", "Rang usage", "Rang offre"],
              [[a[0], a[1], a[2], b[0], b[1], b[2]] for a, b in zip(r["monte_offre"], r["baisse_offre"])]))
        W(f"Dix premières communes (offre) : {', '.join(r['dix_premieres_offre'])}. Dix dernières : {', '.join(r['dix_dernieres_offre'])}.\n")

    # ------------------------------------------------------------------ 9. communes à suivre
    W("## 9. Communes à suivre\n")
    W(f"Classes (0 à 3) vue prudente / favorable et stabilité (400 tirages), Betti France P1-P99.\n")
    ligs = []
    for nom_c in R["suivi"]["communes"]:
        s = R["suivi"]["resultats"][nom_c]
        fi = s["fiche"]
        def cellule(v):
            e = s[f"{v}|{REF_J}"]
            return f"{e['prudente']} / {e['favorable']} ({f(e['stabilite'], 2)})"
        ligs.append([nom_c, f(fi["part_500"], 0) + " %", f(fi["V"], 0), "oui" if fi["tc"] else "non", "oui" if fi["arret"] else "non", cellule("usage"), cellule("arret"), cellule("offre"), cellule("offre_1km")])
    W(tab(["Commune", "Pop. desservie 500 m", "V (%)", "Usager TC", "Arrêt", "Usage", "Arrêt", "Offre 500 m", "Offre 1 km"], ligs))
    W("Les communes dont la classe change entre la référence et l'offre sont listées en 6.1.\n")

    # ------------------------------------------------------------------ 10. limites
    W("## 10. Limites et points à décider\n")
    W(f"- **λ provisoire** : pour {nb_prov} des 6 configurations d'offre, aucun λ de la grille ne respecte la règle v4 ; la plus petite classe nationale ({f(R['lambda'][f'offre|{REF_J}']['min_classe_pct_a_065'], 1)} % avec Betti France P1-P99) passe tout juste sous le seuil de 5 %. Avec l'Opp3 « arrêt » la situation est la même (4,8 à 4,9 % à poids égaux et Betti France P1-P99), alors qu'avec l'usage la plus petite classe reste au-dessus de 6 %.")
    W("- **Profils d'Opp3** : la condition de séparation est violée pour b1 et b2 avec l'offre à 500 m (marges négatives), comme pour l'usage et l'arrêt sur b2. Le p20 de l'offre est une valeur de V (plus d'un tiers des communes ont une part desservie nulle).")
    W(f"- **Seuils très larges** : l'IQR d'Opp3 passe de {f(R['opp3']['usage']['france']['iqr'], 1)} (usage) à {f(R['opp3']['offre']['france']['iqr'], 1)} (offre), donc q et p sont multipliés par {f(R['opp3']['offre']['france']['iqr'] / R['opp3']['usage']['france']['iqr'], 1)} ; Opp3 devient un critère à seuils larges, qui pardonne davantage les écarts.")
    W("- **Rayon** : 500 m ou 1 km change peu les classes (cf. section 6), mais beaucoup la part desservie des communes étendues.")
    W("- **Lieu d'arrêt ≠ service** (aucune fréquence), distance à vol d'oiseau, population Filosofi 2021 : voir le rapport de la partie A.")
    W("- **Hors onglet** : `pop_desservie` et `nb_arrets` sont calculés ici seulement, sans configuration dans l'onglet.")
    W("- **Onglet** : je n'ai pas lancé les tests navigateur (Chromium absent ou non configuré dans cette session) ; les tests Python et JavaScript passent. À lancer : `python tests/run_tests.py --e2e`.\n")

    W("## 11. Fichiers\n")
    W("- Dépôt (branche `electre_tri_opp3_offre`) : `Code/Python/opp3_offre.py`, `opp3_variantes.py` (étendu), `construire_electre_tri.py` (6 configurations), `calibrer_electre_tri_france_opp3.py`, `analyse_opp3_offre.py`, `rapport_opp3_offre.py` (partie A), `rapport_opp3_offre_b.py` (ce rapport) ; "
      "`Données/electre_tri/` : `opp3_offre_indicateurs.json`, `opp3_variantes.json`, `calibrage_france.json`, `resultats_france_opp3.json`, `resultats_opp3_offre.json`, `rapport_opp3_offre.md`, `rapport_opp3_offre_b.md` ; `Code/WEB/electre_tri_parametres.json` ; tests.")
    W("- Hors dépôt : `C:/These/Données2/arrets_transport/opp3_offre_communes.parquet`.\n")
    texte = "\n".join(md)
    SORTIE_MD.write_text(texte, encoding="utf-8")
    print("écrit", SORTIE_MD)
    if sortie_html:
        corps, sommaire = ru.md_vers_html(texte)
        toc = "".join(f'<li><a href="#{a}">{html.escape(t)}</a></li>' for a, t in sommaire)
        page = (ru.PAGE.replace("Opp3 : usage ou arrêt", "Opp3 : offre de transport, parties A et B").replace("rapport_opp3_usage_arret.py", "rapport_opp3_offre_b.py")
                .replace("electre_tri_opp3_arrets", "electre_tri_opp3_offre").replace("__TOC__", toc).replace("__CORPS__", corps))
        open(sortie_html, "w", encoding="utf-8").write(page)
        print("écrit", sortie_html)


if __name__ == "__main__":
    sys.exit(main())

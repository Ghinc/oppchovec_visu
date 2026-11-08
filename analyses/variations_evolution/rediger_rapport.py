"""Écrit stage_ambroise/Code/RAPPORT_VARIATIONS_EVOLUTION.md et .html à partir de chiffres.json (calculer_variations.py).

Usage (racine du dépôt) :
    python3 analyses/variations_evolution/calculer_variations.py
    python3 analyses/variations_evolution/rediger_rapport.py
"""
import html
import json
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
CODE = RACINE / "stage_ambroise" / "Code"
R = json.loads((ICI / "chiffres.json").read_text(encoding="utf-8"))
DATE = "8 novembre 2026"


def f(x, d=2, signe=False):
    if round(x, d) == 0:
        x = 0.0                                  # pas de « −0,00 »
    s = f"{x:+.{d}f}" if signe else f"{x:.{d}f}"
    if signe and round(x, d) == 0:
        s = s[1:]
    s = s.replace("-", "−").replace(".", ",")
    if d == 0 or abs(x) >= 1000:
        entier, _, dec = s.partition(",")
        neg = entier[:1] if entier[:1] in "+−" else ""
        chiffres = entier[len(neg):]
        groupes = []
        while len(chiffres) > 3:
            groupes.insert(0, chiffres[-3:])
            chiffres = chiffres[:-3]
        groupes.insert(0, chiffres)
        s = neg + " ".join(groupes) + ("," + dec if dec else "")
    return s


def pct(x, d=0):
    return f(100 * x, d) + " %"


IND = {l["indicateur"]: l for l in R["indicateurs"]}
LIB = {
    "Opp1": "Opp1 niveau de diplôme (1-4)", "Opp2": "Opp2 diversité sociale (nuit et jour, 0-1)", "Opp3": "Opp3 mobilité",
    "Opp4": "Opp4 connectivité (4G, débit, fibre, %)", "Cho1": "Cho1 quartiers prioritaires (−log)", "Cho2": "Cho2 Français 18+ / population 16+ (%)",
    "Vec1": "Vec1 revenu fiscal moyen (€)", "Vec2": "Vec2 logement", "Vec3": "Vec3 stabilité de l'emploi", "Vec4": "Vec4 services à 20 min",
}
DEC = {"Opp1": 3, "Opp2": 3, "Opp3": 2, "Opp4": 1, "Cho1": 2, "Cho2": 2, "Vec1": 0, "Vec2": 3, "Vec3": 3, "Vec4": 0}
moy = R["moyennes"]
var_moy = R["variation_moyenne_indice"]
o4 = R["opp4_composantes"]
pr = R["progression_stable_recul_seuil_0_5"]
tri_var = sorted(R["indicateurs"], key=lambda l: -l["part_variance"])
tri_eff = sorted(R["indicateurs"], key=lambda l: -abs(l["effet_moyen"]))
t = {x["classe"]: x for x in R["tailles"]}
ctl = R["controles"]
d3 = R["opp3_drapeau"]
part_opp4 = IND["Opp4"]["effet_moyen"] / var_moy
epci_hausse = sum(e["variation"]["OppChoVec"] > 0 for e in R["epci"])
epci_cho_baisse = sum(e["variation"]["Cho"] < 0 for e in R["epci"])
s10 = R["effet_10pct_etendue"]


def tableau(entetes, lignes):
    out = ["| " + " | ".join(entetes) + " |", "|" + "|".join("---" for _ in entetes) + "|"]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in lignes]
    return "\n".join(out)


md = []
A = md.append
A("# Pourquoi l'indice varie entre 2016 et 2021 : décomposition des variations")
A("")
A(f"Rapport du {DATE}, recalculé sur la série actuelle de l'onglet Évolution : Cho2 = Français de 18 ans et plus ÷ population de 16 ans et plus (guide BRRISE 2020), "
  "Opp2 = moyenne des diversités de nuit et de jour (plus diversifié = mieux). Il remplace la version du 19 octobre 2026, calculée avec l'ancien Cho2 (100 − étrangers de 18 ans et plus) "
  "et l'ancien Opp2 (diversité de nuit seule, sens inverse). Objet : savoir si l'indice comparable est **cohérent**, en expliquant d'où viennent ses variations. "
  "Rien n'est modifié dans l'indice : c'est une analyse de la série existante (10 indicateurs, 360 communes). Chiffres produits par `analyses/variations_evolution/calculer_variations.py` "
  "(sortie `chiffres.json`), texte par `rediger_rapport.py`.")
A("")
A("## En bref")
A("")
A(f"- **La hausse moyenne de l'indice ({f(moy['OppChoVec'][0])} → {f(moy['OppChoVec'][1])}, soit {f(var_moy, 2, True)}) vient pour {pct(part_opp4)} d'Opp4**, la connectivité : effet moyen "
  f"{f(IND['Opp4']['effet_moyen'], 2, True)} point d'indice. La 4G (au moins un opérateur : {f(o4['g4'][0], 1)} % → {f(o4['g4'][1], 1)} % en moyenne des communes), le débit de 30 Mbit/s "
  f"({f(o4['debit'][0], 1)} % → {f(o4['debit'][1], 1)} %) et la fibre ({f(o4['fibre'][0], 1)} % → {f(o4['fibre'][1], 1)} %) progressent partout. "
  f"Opp1 (niveau de diplôme, {f(IND['Opp1']['effet_moyen'], 2, True)}) et Vec1 (revenu fiscal moyen, {f(IND['Vec1']['effet_moyen'], 2, True)}, en euros courants) suivent de loin.")
A(f"- **{pr[0]} communes progressent de plus de 0,5 point, {pr[1]} restent à moins de 0,5 point, {pr[2]} reculent de plus de 0,5 point.**")
top3 = tri_var[:3]
A(f"- **Les écarts entre communes viennent surtout de trois indicateurs :** " + ", ".join(f"{l['indicateur']} ({pct(l['part_variance'])}{' de la variance des variations' if j == 0 else ''})" for j, l in enumerate(top3)) + ". "
  f"Le drapeau « transports en commun » d'Opp3 repose sur une personne dans la plupart des petites communes ; Cho2 ne bouge pas en moyenne ({f(IND['Cho2']['moyenne'][0])} → {f(IND['Cho2']['moyenne'][1])}) "
  f"mais pèse dans les écarts entre communes, moins qu'avec l'ancienne définition (24 % de la variance en octobre).")
A(f"- **Opp4 rebat les cartes du classement :** sa corrélation entre 2016 et 2021 n'est que de {f(IND['Opp4']['correlation_2016_2021'])}. La 4G rattrape dans les petites communes "
  f"(sous 50 % dans {R['opp4_g4_sous_50'][0]} communes en 2017, {R['opp4_g4_sous_50'][1] or 'aucune'} en 2021) et le débit comme la fibre progressent surtout dans les bourgs et les villes.")
A(f"- **Le bruit des petits effectifs reste présent** : corrélation de l'indice entre 2016 et 2021 de {f(t['1 000 et plus']['correlation_indice_2016_2021'])} pour les communes de 1 000 habitants et plus, "
  f"de {f(t['moins de 100']['correlation_indice_2016_2021'])} sous 100 habitants ; écart-type de la variation de l'indice : {f(t['moins de 100']['ecart_type'])} point sous 100 habitants, "
  f"{f(t['100 à 999']['ecart_type'])} de 100 à 999, {f(t['1 000 et plus']['ecart_type'])} à partir de 1 000.")
A("- **Verdict de cohérence :** la série est cohérente pour les communes d'au moins 1 000 habitants et pour les EPCI. Pour les communes de moins de 100 habitants, une évolution individuelle "
  "ne dit presque rien. Aucune erreur de calcul n'a été trouvée : les scores recalculés par le script sont ceux du fichier (écart maximal "
  "inférieur à 10⁻¹⁴)." if R['controle_recalcul_ecart_max'] < 1e-14 else f"{R['controle_recalcul_ecart_max']:.0e}).")
A("")
A("## Méthode")
A("")
A("Pour chaque commune, j'isole l'effet de chaque indicateur par un calcul « toutes choses égales par ailleurs » : je garde sa valeur de 2016, je laisse les autres indicateurs à leur valeur de 2021, "
  "je recalcule l'indice 2021 avec la même échelle (mêmes bornes, mêmes p_k, même passage à 0-10), et la différence est l'effet de cet indicateur (en points d'indice sur 10). "
  f"L'indice n'est pas additif : la somme des dix effets s'écarte de la variation d'une « interaction » dont la moyenne est de {f(R['interaction']['moyenne'], 2, True)} point. "
  "La part de variance est la covariance entre l'effet d'un indicateur et la variation totale, divisée par la variance de la variation.")
A("")
A(f"## 1. Pourquoi la moyenne monte de {f(var_moy, 2, True)}")
A("")
A(tableau(["Dimension (0-10)", "2016", "2021", "Variation"],
          [[n, f(moy[k][0]), f(moy[k][1]), f"**{f(moy[k][1] - moy[k][0], 2, True)}**"] for k, n in (("Opp", "Opp (opportunités)"), ("Cho", "Cho (choix)"), ("Vec", "Vec (vécu)"))]
          + [["Indice OppChoVec", f(moy["OppChoVec"][0]), f(moy["OppChoVec"][1]), f"**{f(var_moy, 2, True)}**"]]))
A("")
A(tableau(["Indicateur", "Moyenne 2016 → 2021", "Variation moyenne (échelle 0-1)", "Communes en hausse / en baisse", "Effet moyen sur l'indice"],
          [[LIB[l["indicateur"]], f"{f(l['moyenne'][0], DEC[l['indicateur']])} → {f(l['moyenne'][1], DEC[l['indicateur']])}", f(l["variation_normalisee"], 3, True),
            f"{l['hausse_baisse_0_02'][0]} / {l['hausse_baisse_0_02'][1]}", f"**{f(l['effet_moyen'], 2, True)}**" if abs(l["effet_moyen"]) >= 0.1 else f(l["effet_moyen"], 2, True)]
           for l in tri_eff]))
A("")
A("(« en hausse / en baisse » : variation de plus de 0,02 sur l'échelle 0-1.)")
A("")
A(f"- **Opp4 monte dans {IND['Opp4']['hausse_baisse_0_02'][0]} communes sur 360.** C'est la moyenne de trois composantes qui progressent toutes. Deux réserves : le débit change de producteur entre les deux dates "
  "(Agence du numérique puis ARCEP, base de locaux modifiée en 2020), et la 4G de 2016 s'appuie sur des cartes de mars 2017.")
A(f"- **Vec1** (revenu fiscal moyen par foyer, euros courants) monte dans {IND['Vec1']['hausse_baisse_0_02'][0]} communes : une hausse générale, non corrigée de l'inflation. Son effet sur l'indice reste modeste "
  f"({f(IND['Vec1']['effet_moyen'], 2, True)}) parce que son échelle est très étendue ({f(R['echelle']['Vec1'][0], 0)} à {f(R['echelle']['Vec1'][1], 0)} euros).")
A("- **Sensibilité à l'inflation** (Vec1 2021 divisé par 1 + x, le reste et l'échelle inchangés) :")
A("")
A(tableau(["Hypothèse", "Variation moyenne de l'indice", "Variation moyenne de Vec", "Communes en progression / en recul de plus de 0,5 point"],
          [["Sans correction (série actuelle)" if x["inflation"] == 0 else f"Inflation de {f(100 * x['inflation'], 0)} %", f(x["variation_indice"], 2, True), f(x["variation_vec"], 2, True),
            f"{x['progression_recul_0_5'][0]} / {x['progression_recul_0_5'][1]}"] for x in R["inflation"]]))
A("")
A("Le chiffre de +6 % repose sur des moyennes annuelles de l'INSEE dont une (2018) n'est pas confirmée. Corriger l'inflation réduirait la hausse de Vec, mais peu l'indice complet.")
A("")
on = R["opp2_nuit_jour"]
A(f"- **Opp1** augmente dans {IND['Opp1']['hausse_baisse_0_02'][0]} communes : le niveau de diplôme des 18 ans et plus monte, ce qui est attendu.")
A(f"- **Opp2** (diversité sociale) monte légèrement en moyenne : diversité de nuit {f(on['nuit'][0], 3)} → {f(on['nuit'][1], 3)}, de jour {f(on['jour'][0], 3)} → {f(on['jour'][1], 3)} ; "
  f"{IND['Opp2']['hausse_baisse_0_02'][0]} communes montent et {IND['Opp2']['hausse_baisse_0_02'][1]} baissent.")
A("- **Cho1, Cho2, Opp3, Vec4** : variations moyennes nulles ou très faibles. Cho1 et Vec4 ne bougent presque pas (trois communes ont un quartier prioritaire, et les équipements à 20 minutes sont presque stables). "
  "Les changements individuels de Cho2 et d'Opp3 sont de signes opposés et se compensent.")
A("")
A("## 2. Pourquoi les communes diffèrent entre elles")
A("")
A("Part de la variance de la variation de l'indice, par indicateur :")
A("")
A(tableau(["Indicateur", "Part de la variance", "Écart-type de son effet (points d'indice)"],
          [[f"**{l['indicateur']}**" if i < 3 else l["indicateur"], f"**{pct(l['part_variance'])}**" if i < 3 else pct(l["part_variance"]), f(l["ecart_type_effet"])] for i, l in enumerate(tri_var)]
          + [["interaction", pct(R["interaction"]["part_variance"]), ""]]))
A("")
A("### Opp4 : un progrès réel, très inégal entre communes")
A("")
A("Moyennes par classe de taille (population 2021), en % :")
A("")
A(tableau(["Habitants (2021)", "4G 2016 → 2021", "Débit 30 Mbit/s 2016 → 2021", "Fibre 2016 → 2021"],
          [[x["classe"], f"{f(x['opp4']['g4'][0], 0)} → {f(x['opp4']['g4'][1], 0)}", f"{f(x['opp4']['debit'][0], 0)} → {f(x['opp4']['debit'][1], 0)}", f"{f(x['opp4']['fibre'][0], 0)} → {f(x['opp4']['fibre'][1], 0)}"] for x in R["tailles"]]))
A("")
A(f"La 4G rattrape surtout dans les petites communes, alors que le débit et la fibre progressent surtout dans les communes les plus peuplées. D'où une corrélation de seulement {f(IND['Opp4']['correlation_2016_2021'])} "
  f"entre les deux dates pour Opp4. Une variation de 10 % de l'étendue d'un indicateur d'Opp déplace l'indice de {f(s10['Opp4'])} point en moyenne.")
A("")
A("### Cho2 : une part des écarts plus faible qu'en octobre, un indicateur toujours sensible")
A("")
A(f"Avec la nouvelle définition, Cho2 explique {pct(IND['Cho2']['part_variance'])} de la variance des variations, contre 24 % avec l'ancienne. Il reste sensible et bruité dans les petites communes :")
A("")
A(f"- **Une dimension presque réduite à Cho2.** Cho1 ne change que pour 3 communes. Variation de 10 % de l'étendue d'un indicateur : **{f(s10['Cho2'], 2, True)} point d'indice pour Cho2**, "
  f"contre {f(s10['Opp1'])} pour un indicateur d'Opp et {f(s10['Vec1'])} pour un indicateur de Vec.")
A(f"- **Une étendue étroite :** Cho2 varie de {f(R['echelle']['Cho2'][0], 1)} à {f(R['echelle']['Cho2'][1], 1)} %, donc **1 point de pourcentage de Cho2 déplace l'indice de {f(R['cho2_un_point'])} point**.")
A(f"- **Des petits effectifs.** Écart-type de la variation de Cho2 : {f(t['moins de 100']['ecart_type_variation_cho2'], 1)} points sous 100 habitants, {f(t['100 à 999']['ecart_type_variation_cho2'], 1)} de 100 à 999, "
  f"{f(t['1 000 et plus']['ecart_type_variation_cho2'], 1)} à partir de 1 000. Les étrangers de 18 à 24 ans sont estimés selon la structure d'âge de la commune (et non plus avec un facteur de 0,7) ; "
  "l'estimation reste dans l'encadrement exact tiré des tables NAT1 et POP1B, et le plafond à 100 % ne sert jamais (tests automatiques).")
A(f"- **Aucune tendance de fond :** {IND['Cho2']['hausse_baisse_0_02'][0]} communes montent et {IND['Cho2']['hausse_baisse_0_02'][1]} baissent ; la part d'étrangers parmi les 18 ans et plus, pour toute la Corse, "
  f"est de {f(R['cho2_etrangers_adultes_corse_pct'][0])} % en 2016 et de {f(R['cho2_etrangers_adultes_corse_pct'][1])} % en 2021.")
A("")
A("### Le drapeau « transports en commun » d'Opp3")
A("")
A(f"Il vaut ±100 points d'Opp3 et change de statut pour {d3['changements']} communes ; {d3['perdent']} le perdent ({f(d3['effet_perdent'], 2, True)} point d'indice en moyenne) et {d3['gagnent']} le gagnent "
  f"({f(d3['effet_gagnent'], 2, True)}). Voir `RAPPORT_AUDIT_EVOLUTION` pour le détail et la variante « robuste ».")
A("")
A("### Par taille de commune")
A("")
A(tableau(["Habitants (2021)", "Communes", "Variation moyenne de l'indice", "Écart-type", "Corrélation 2016-2021 de l'indice", "Part de variance d'Opp4", "Part de variance de Cho2"],
          [[x["classe"], x["communes"], f(x["variation_moyenne"], 2, True), f(x["ecart_type"]), f(x["correlation_indice_2016_2021"]), pct(x["part_variance_opp4"]), pct(x["part_variance_cho2"])] for x in R["tailles"]]))
A("")
A("Corrélation 2016-2021 par indicateur (toutes communes) : " + ", ".join(f"{l['indicateur']} {f(l['correlation_2016_2021'])}" for l in sorted(R["indicateurs"], key=lambda l: -l["correlation_2016_2021"])) + ".")
A("")
A("## 3. Les plus grandes communes : une lecture plus fiable")
A("")
A(tableau(["Commune", "Habitants 2021", "Indice 2016 → 2021", "Variation", "Ce qui l'explique (points d'indice)"],
          [[g["commune"], f(g["population_2021"], 0), f"{f(g['indice'][0])} → {f(g['indice'][1])}", f"**{f(g['variation'], 2, True)}**", ", ".join(f"{k} {f(v, 2, True)}" for k, v in g["effets_principaux"])]
           for g in R["grandes_communes"]]))
A("")
A("## 4. Par EPCI (pro rata de la population de chaque année)")
A("")
A(f"À l'échelle des EPCI, le bruit disparaît largement : {epci_hausse} EPCI sur 19 progressent. Scores des dimensions sur la même échelle 0-10 que les communes, comme dans l'onglet.")
A("")
A(tableau(["EPCI", "Indice 2016 → 2021", "Variation", "Opp", "Cho", "Vec"],
          [[e["epci"], f"{f(e['indice'][0])} → {f(e['indice'][1])}", f(e["variation"]["OppChoVec"], 2, True), f(e["variation"]["Opp"], 1, True), f(e["variation"]["Cho"], 1, True), f(e["variation"]["Vec"], 1, True)] for e in R["epci"]]))
A("")
A(f"{epci_cho_baisse} EPCI sur 19 ont une dimension Cho en baisse, de {f(-min(e['variation']['Cho'] for e in R['epci']), 1)} point au plus. Les différences d'Opp entre EPCI reflètent le rattrapage en connectivité.")
A("")
A("## 5. Contrôles de cohérence")
A("")
A(tableau(["Contrôle", "Résultat"], [
    ["Les populations utilisées sont celles du recensement", "égales à la population municipale officielle pour les 360 communes, aux deux dates (test automatique)"],
    ["Aucune variation due à un changement de géographie", f"360 communes aux mêmes codes dans tous les fichiers ; Vec1 provient de l'IRCOM ({ctl['secret_statistique_vec1'][0]} communes sous secret statistique en 2016, {ctl['secret_statistique_vec1'][1]} en 2021, valeur du département)"],
    ["L'évolution de l'indice suit-elle la croissance démographique ?", f"non, et c'est normal : corrélation de {f(ctl['correlation_croissance_pop_variation_300_plus'])} pour les {ctl['communes_300_plus']} communes de 300 habitants et plus (population de la Corse : {f(ctl['croissance_population_corse_pct'], 1, True)} %)"],
    ["Stabilité du classement des communes entre les deux dates", f"corrélation de l'indice {f(ctl['correlation_indice_2016_2021'])} en général ({f(t['1 000 et plus']['correlation_indice_2016_2021'])} pour les communes d'au moins 1 000 habitants)"],
    ["Recalcul indépendant des scores", "identique au fichier (script de ce rapport et tests automatiques : p_k de Betti, échelle 0-10, seuils de Jenks)"],
    ["Cohérence de Vec1, Opp4, Cho1, Cho2 et Vec4 avec leurs fichiers sources", "tests automatiques sur chaque composante"],
]))
A("")
A("## 6. Ce qui reste incertain")
A("")
A("- **Opp4** : la 4G de 2016 vient de cartes de mars 2017, le débit et la fibre changent de producteur (rupture de la base de locaux en 2020). Détail dans `RAPPORT_SOURCES_2016_2021_PAR_INDICATEUR`.")
A("- **Corriger Vec1 de l'inflation** : le chiffre de +6 % repose sur des moyennes annuelles de l'INSEE dont une (2018) n'est pas confirmée.")
A(f"- **Vec3** est l'un des indicateurs les plus instables (corrélation {f(IND['Vec3']['correlation_2016_2021'])} entre les deux dates) : estimations sur de petits effectifs d'actifs.")
A("- **Opp1** n'a que 4 niveaux de diplôme en 2016 : la hausse est mesurée sur une échelle grossière.")
A("- **Opp2** de jour repose sur le fichier détail « Mobilités professionnelles » (échantillon pondéré), bruité dans les petites communes.")
A("- **Cho1** est calculé sur la géographie des quartiers prioritaires de 2015 aux deux dates, avec des populations de 2013 et 2018 : il ne se compare pas au Cho1 de l'appli (géographie 2024).")
A("- Les EPCI utilisent la population de chaque année : une commune qui grossit pèse plus en 2021 qu'en 2016.")
A("")
A("## Fichiers")
A("")
A("Calcul : `serie_temporelle.json` (série standard), `analyses/variations_evolution/calculer_variations.py` et `chiffres.json`. Rapports liés : `RAPPORT_AUDIT_EVOLUTION` (écarts aberrants), "
  "`RAPPORT_DONNEES_SERIE_TEMPORELLE` (sources 2016 et 2021), `RAPPORT_SOURCES_2016_2021_PAR_INDICATEUR` (sources et différences variable par variable).")
texte = "\n".join(md) + "\n"
(CODE / "RAPPORT_VARIATIONS_EVOLUTION.md").write_bytes(texte.replace(chr(10), chr(13) + chr(10)).encode("utf-8"))   # CRLF, comme la version précédente


# ---- HTML : même contenu, mise en forme de la version précédente
def en_ligne(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


corps, i, lignes = [], 0, texte.splitlines()
while i < len(lignes):
    l = lignes[i]
    if l.startswith("# "):
        corps.append(f"<h1>{en_ligne(l[2:])}</h1>")
    elif l.startswith("## "):
        corps.append(f"<h2>{en_ligne(l[3:])}</h2>")
    elif l.startswith("### "):
        corps.append(f"<h3>{en_ligne(l[4:])}</h3>")
    elif l.startswith("| "):
        bloc = []
        while i < len(lignes) and lignes[i].startswith("|"):
            bloc.append(lignes[i])
            i += 1
        cel = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
        tete = "".join(f"<th>{en_ligne(c)}</th>" for c in cel(bloc[0]))
        rangs = "".join("<tr>" + "".join(f"<td>{en_ligne(c)}</td>" for c in cel(r)) + "</tr>" for r in bloc[2:])
        corps.append(f"<div class='tableau'><table><thead><tr>{tete}</tr></thead><tbody>{rangs}</tbody></table></div>")
        continue
    elif l.startswith("- "):
        items = []
        while i < len(lignes) and lignes[i].startswith("- "):
            items.append(f"<li>{en_ligne(lignes[i][2:])}</li>")
            i += 1
        corps.append("<ul>" + "".join(items) + "</ul>")
        continue
    elif l.strip():
        corps.append(f"<p>{en_ligne(l)}</p>")
    i += 1

STYLE = """:root { --fond:#ffffff; --texte:#1f2933; --discret:#52606d; --trait:#d9e2ec; --entete:#f0f4f8; --code:#f0f4f8; --lien:#0b5ea8; --accent:#0b5ea8; }
@media (prefers-color-scheme: dark) {
  :root { --fond:#12181f; --texte:#e4ebf1; --discret:#9fb0bf; --trait:#2d3a47; --entete:#1c2630; --code:#1c2630; --lien:#6cb4f0; --accent:#6cb4f0; }
}
* { box-sizing: border-box; }
body { margin:0; background:var(--fond); color:var(--texte); font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }
main { max-width: 1060px; margin:0 auto; padding: 28px 20px 64px; }
h1 { font-size:1.7rem; line-height:1.25; margin:0 0 .6em; }
h2 { font-size:1.3rem; margin:2em 0 .5em; padding-bottom:.25em; border-bottom:2px solid var(--trait); }
h3 { font-size:1.08rem; margin:1.6em 0 .4em; color:var(--accent); }
p { margin:.7em 0; }
ul { padding-left:1.3em; margin:.6em 0; } li { margin:.35em 0; }
a { color:var(--lien); }
code { background:var(--code); padding:.1em .35em; border-radius:4px; font:.88em ui-monospace,Consolas,monospace; word-break:break-word; }
.tableau { overflow-x:auto; margin:1em 0; }
table { border-collapse:collapse; width:100%; font-size:.9rem; }
th, td { border:1px solid var(--trait); padding:.45em .65em; text-align:left; vertical-align:top; }
th { background:var(--entete); font-weight:600; }
@media (max-width: 640px) { main { padding:18px 14px 48px; } }
@media print { body { background:#fff; color:#000; } main { max-width:none; } }"""
page = ("<!doctype html>\n<html lang=\"fr\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>Pourquoi l&#x27;indice varie entre 2016 et 2021 : décomposition des variations</title>\n<style>\n" + STYLE + "\n</style>\n</head>\n<body>\n<main>\n"
        + "\n".join(corps) + "\n</main>\n</body>\n</html>\n")
(CODE / "RAPPORT_VARIATIONS_EVOLUTION.html").write_bytes(page.encode("utf-8"))   # LF, comme la version précédente
print("écrit :", CODE / "RAPPORT_VARIATIONS_EVOLUTION.md", "et .html")

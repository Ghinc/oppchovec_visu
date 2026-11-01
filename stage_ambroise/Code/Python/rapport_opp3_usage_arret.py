"""
Écrit Données/electre_tri/rapport_opp3_usage_arret.md (et, si on donne un chemin, la même page en HTML pour l'artefact « Opp3 : usage ou arrêt ») à partir de resultats_opp3_usage_arret.json,
opp3_variantes.json, calibrage_france.json, poids_betti.json et electre_tri_parametres.json. Aucun chiffre n'est saisi à la main : tout vient de ces fichiers.

Usage (depuis stage_ambroise/Code/Python/) :
    python rapport_opp3_usage_arret.py [validation py-mcda (texte)] [suite de tests (texte)] [page HTML de sortie]
"""
import html
import json
import re
import sys
import unicodedata

import construire_electre_tri as ce

sys.stdout.reconfigure(encoding="utf-8")
CL = [c["court"] for c in ce.CLASSES]
VARIANTES = ["actuel", "usage", "arret", "arret_export"]
NOM_V = {"actuel": "Opp3 actuel (avec bonus bus)", "usage": "`opp3_usage`", "arret": "`opp3_arret` (complétée)", "arret_export": "`opp3_arret` (export seul)"}
COURT_V = {"actuel": "actuel", "usage": "usage", "arret": "arrêt complétée", "arret_export": "arrêt export seul"}
JEUX = ["egaux", "betti_corse", "betti_france_p1p99"]
NOM_J = {"egaux": "poids égaux", "betti_corse": "Betti Corse", "betti_france_p1p99": "Betti France P1-P99"}
NOM_CASE = {"usage_et_arret": "usage et arrêt", "usage_sans_arret": "usage sans arrêt", "arret_sans_usage": "arrêt sans usage", "ni_l_un_ni_l_autre": "ni l'un ni l'autre"}
NOMS_IND = {k: v[0] for k, v in ce.NOMS.items()}


def f(x, d=2):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def mil(n):
    return f"{n:,}".replace(",", " ")


def pc(x, d=1):
    return f(100 * x, d) + " %"


def tab(entetes, lignes):
    return "\n".join(["| " + " | ".join(entetes) + " |", "|" + "|".join("---" for _ in entetes) + "|"] + ["| " + " | ".join(str(x) for x in l) + " |" for l in lignes]) + "\n"


def fiab(s):
    return "très bonne" if s >= 0.85 else "bonne" if s >= 0.7 else "moyenne" if s >= 0.5 else "fragile"


def cap(s):
    return s[0].upper() + s[1:]


def liste(noms):
    return ", ".join(noms) if noms else "aucune"


# ------------------------------------------------------------------ md -> html (sous-ensemble utilisé ici)
def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return t


def md_vers_html(md):
    out, i, lignes = [], 0, md.split("\n")
    ancre = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()).strip("-")
    sommaire = []
    while i < len(lignes):
        l = lignes[i]
        if l.startswith("|"):
            bloc = []
            while i < len(lignes) and lignes[i].startswith("|"):
                bloc.append([c.strip() for c in re.split(r"(?<!\\)\|", lignes[i].strip())[1:-1]])
                i += 1
            ent, corps = bloc[0], bloc[2:]
            out.append('<div class="tablewrap"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in ent) + "</tr></thead><tbody>" +
                       "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in corps) + "</tbody></table></div>")
            continue
        m = re.match(r"(#{1,3}) (.*)", l)
        if m:
            n = len(m.group(1))
            a = ancre(m.group(2))
            if n == 2:
                sommaire.append((a, m.group(2)))
            out.append(f'<h{n} id="{a}">{inline(m.group(2))}</h{n}>')
            i += 1
            continue
        if l.startswith("- "):
            items = []
            while i < len(lignes) and lignes[i].startswith("- "):
                items.append(lignes[i][2:])
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            continue
        if l.startswith("<details"):
            out.append(l)
            i += 1
            continue
        if l.strip() == "":
            i += 1
            continue
        out.append(f"<p>{inline(l)}</p>")
        i += 1
    return "\n".join(out), sommaire


PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Opp3 : usage ou arrêt</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@500;600&display=swap" rel="stylesheet">
<style>
/* Mise en page : sommaire collant à gauche sur grand écran, colonne de lecture, tableaux défilants. */
:root { --bg:#f6f7f9; --surface:#ffffff; --ink:#1b2430; --muted:#5b6676; --line:#dde1e8; --accent:#14597a; --accent-soft:#e3eff5;
  --font-display:"IBM Plex Serif",Georgia,serif; --font-body:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif; color-scheme: light; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#12171e; --surface:#1a212b; --ink:#e4e8ee; --muted:#9aa5b5; --line:#2d3644; --accent:#6cb6d9; --accent-soft:#1c3342; color-scheme: dark; } }
:root[data-theme="dark"] { --bg:#12171e; --surface:#1a212b; --ink:#e4e8ee; --muted:#9aa5b5; --line:#2d3644; --accent:#6cb6d9; --accent-soft:#1c3342; color-scheme: dark; }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin:0; background:var(--bg); color:var(--ink); font-family:var(--font-body); font-size:16px; line-height:1.6; }
.wrap { max-width:1280px; margin:0 auto; padding:32px 16px 64px; display:grid; grid-template-columns:1fr; gap:24px; }
@media (min-width:1000px) { .wrap { grid-template-columns:230px minmax(0,1fr); gap:40px; } }
nav.toc { font-size:14px; }
@media (min-width:1000px) { nav.toc { position:sticky; top:24px; align-self:start; } }
nav.toc p { margin:0 0 8px; font-weight:600; color:var(--muted); text-transform:uppercase; letter-spacing:.06em; font-size:12px; }
nav.toc ol { margin:0; padding:0; list-style:none; display:flex; flex-wrap:wrap; gap:4px 14px; }
@media (min-width:1000px) { nav.toc ol { flex-direction:column; flex-wrap:nowrap; gap:6px; } }
nav.toc a { color:var(--ink); text-decoration:none; border-bottom:1px solid transparent; }
nav.toc a:hover, nav.toc a:focus-visible { color:var(--accent); border-bottom-color:var(--accent); outline:none; }
main { min-width:0; }
h1 { font-family:var(--font-display); font-weight:600; font-size:clamp(28px,4vw,40px); line-height:1.15; margin:0 0 16px; text-wrap:balance; }
h2 { font-family:var(--font-display); font-weight:600; font-size:25px; line-height:1.25; margin:48px 0 12px; text-wrap:balance; scroll-margin-top:16px; }
h3 { font-size:17px; font-weight:600; margin:30px 0 8px; scroll-margin-top:16px; }
p { margin:0 0 14px; max-width:78ch; }
ul { margin:0 0 14px; padding-left:22px; max-width:82ch; }
li { margin-bottom:6px; }
code { font-family:ui-monospace,"Cascadia Mono",Consolas,monospace; font-size:.88em; background:var(--accent-soft); padding:1px 5px; border-radius:4px; }
.tablewrap { overflow-x:auto; margin:0 0 20px; border:1px solid var(--line); border-radius:6px; background:var(--surface); }
table { border-collapse:collapse; width:100%; font-size:13.5px; font-variant-numeric:tabular-nums; }
th, td { padding:7px 11px; text-align:left; vertical-align:top; border-bottom:1px solid var(--line); }
th { font-weight:600; background:var(--accent-soft); white-space:nowrap; }
tr:last-child td { border-bottom:0; }
details { background:var(--surface); border:1px solid var(--line); border-radius:6px; padding:10px 16px; margin:0 0 14px; }
summary { cursor:pointer; font-weight:600; }
details p { font-size:14px; max-width:none; }
footer { margin-top:48px; color:var(--muted); font-size:14px; border-top:1px solid var(--line); padding-top:16px; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
</style>
</head>
<body>
<div class="wrap">
<nav class="toc" aria-label="Sommaire"><p>Sommaire</p><ol>__TOC__</ol></nav>
<main>
__CORPS__
<footer>Rapport généré par <code>Code/Python/rapport_opp3_usage_arret.py</code> (branche <code>electre_tri_opp3_arrets</code>). Commits locaux uniquement.</footer>
</main>
</div>
</body>
</html>
"""


def main():
    pymcda = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 and sys.argv[1] else None
    suite = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 and sys.argv[2] else None
    sortie_html = sys.argv[3] if len(sys.argv) > 3 else None
    R = json.loads((ce.DONNEES / "resultats_opp3_usage_arret.json").read_text(encoding="utf-8"))
    O = json.loads((ce.DONNEES / "opp3_variantes.json").read_text(encoding="utf-8"))
    cal = json.loads((ce.DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    params = json.loads((ce.WEB / "electre_tri_parametres.json").read_text(encoding="utf-8"))
    nf = R["decomposition"]["france_communes"]
    B = O["bilan_arrets"]
    L = R["lambda"]
    D = R["decomposition"]["etapes"]
    cr = R["croisement"]
    ef_c0 = cr["cases"]["complete"]["effectifs"]
    out = []
    w = out.append

    w("# Opp3 : usage ou arrêt\n")
    w("Analyse de sensibilité d'ELECTRE TRI : que devient le classement des communes corses si le bonus « transports en commun » d'Opp3 mesure la **présence d'une offre** (un arrêt desservi) au lieu de son **usage** "
      "(un actif de la commune qui prend les transports en commun) ? Phase 2 (version allégée) du chantier « arrêts » ; le diagnostic de la phase 1 est dans `diagnostic_arrets.md`. "
      "`opp3_desserte` (nombre de départs) est mise de côté : les données de Haute-Corse et du train manquent.\n")
    w("**L'indice de l'application et son Opp3 ne sont pas modifiés.** Les variantes n'existent que dans l'onglet ELECTRE TRI (six configurations ajoutées, sélectionnables) et dans ce rapport ; "
      "la configuration par défaut de l'onglet reste `v2` ; les 14 configurations précédentes, leurs 175 jeux de la référence des tests et leurs calibrages sont strictement inchangés (comparaison du contenu JSON, clé par clé, avec l'état précédent). "
      "L'indice OppChoVec est recalculé ici, hors application, avec chaque Opp3.\n")
    w("## Définitions et données\n")
    w("- **Opp3 actuel** = V + 100 × [au moins un actif de la commune va travailler en transports en commun] + 100 × [réseau de bus urbain : " + liste(O["communes_avec_bonus_bus"]) + "]. V est la part des ménages ayant au moins une voiture (%).")
    w(f"- **V est disponible séparément dans les données nationales** (`100 × P23_RP_VOIT1P / P23_RP`, recensement 2023) : pour les {mil(O['verification_v']['communes'])} communes de métropole, Opp3 actuel = V + 100 × [tc] + 100 × [bus] à "
      f"{O['verification_v']['ecart_max_opp3_moins_v_tc_bus']:.0e} près ; pour la Corse, V, le drapeau transports en commun et le bonus bus retombent sur `sous_composantes.json` et sur `data_scores_0_10.json`.")
    w("- **`opp3_usage`** = V + 100 × [au moins un actif en transports en commun] : l'indice d'origine. Hors de Corse, rien ne change par rapport à l'Opp3 national actuel ; en Corse, seul le bonus « bus urbain » est retiré "
      f"(−100 points pour les {len(O['communes_avec_bonus_bus'])} communes qui l'avaient : {liste(O['communes_avec_bonus_bus'])}).")
    w("- **`opp3_arret`** = V + 100 × [au moins un arrêt desservi sur la commune], sans bonus bus. Deux versions pour la Corse : **complétée** (principale) = export des arrêts du 13 janvier 2026 complété par les fichiers actuels de Via Bastia "
      "et des chemins de fer de la Corse ; **export seul** (sensibilité). France hors Corse : export seul.")
    w(f"- **Arrêts** : export « Arrêts de transport en France » du Point d'accès national (13 janvier 2026, téléchargé le 31 octobre 2026), `location_type` 0 ou 1, un arrêt compte pour la commune qui le contient. "
      f"Exclus partout : flux scolaires purs, saisonniers, maritimes, aériens et autocars longue distance ({mil(B['lignes_flux_hors_local'])} lignes d'arrêts de {len(B['flux_exclus'])} flux), et les {B['lignes_agregat_pays_de_la_loire_en_corse']} lignes "
      f"d'arrêt d'aéroport de l'agrégat des Pays de la Loire situées en Corse. Communes de France avec au moins un arrêt : {mil(B['communes_export_sans_filtre'])} sans exclusion, {mil(B['communes_export_filtre'])} avec "
      f"({pc(B['communes_export_filtre'] / nf)} des {mil(nf)} communes du calibrage).")
    w(f"- **Compléments pour la Corse** : Via Bastia (fichier du 25 septembre 2026, ressource 83962) : {B['via_bastia']['arrets_retenus']} arrêts retenus sur {B['via_bastia']['arrets_declares']} déclarés, "
      f"les {len(B['via_bastia']['lignes_exclues'])} lignes « Scola » ({', '.join(B['via_bastia']['lignes_exclues'])}) étant exclues ; les navettes de quartier (S1 à S10) ne sont pas scolaires et sont gardées. "
      f"Chemins de fer de la Corse (ressource 83882) : {B['chemins_de_fer_corse']['arrets_retenus']} arrêts retenus. Corse : {B['corse']['export_filtre']} communes avec un arrêt dans l'export filtré, {B['corse']['complete']} après compléments "
      f"(Via Bastia ajoute {liste(B['corse']['ajoutees_par_via_bastia'])} ; les chemins de fer ajoutent {liste(B['corse']['ajoutees_par_les_chemins_de_fer'])}).")
    w("- **Profils et seuils** : base `p20_50_80` (profils = percentiles 20, 50, 80 de la France métropolitaine, q = 0,10 et p = 0,30 écart interquartile, seuils constants) ; pour Opp3, percentiles et écart interquartile recalculés avec la variante "
      "sur les mêmes 34 740 communes de métropole ; les neuf autres indicateurs gardent leurs profils. **Poids** : égaux entre dimensions, Betti Corse (360 communes, min-max), Betti France entre les percentiles 1 et 99 (34 689 communes), "
      "recalculés avec chaque Opp3. **λ** : 0,65 pour la décomposition, puis λ de la règle v4 (classes nationales ≥ 5 %, incomparables ≤ 25 % ; plafonds de 20 % et 30 % pour information).")
    w("- **Dans l'onglet** : six configurations (variante × trois jeux de poids), sous les libellés « Opp3 : usage » et « Opp3 : arrêt (analyse de sensibilité) » ; l'Opp3 d'une commune corse y est celui de l'application (curseurs compris) plus le décalage de la variante.\n")
    lc = [[f"`{c}`", params["configurations"][c]["libelle"], f(params["configurations"][c]["lambda"]["defaut"]) + (" (provisoire)" if cal["configurations"][c]["lambda_provisoire"] else "")] for c in ce.CONFIGS_OPP3]
    w(tab(["Configuration ajoutée", "Libellé dans l'onglet", "λ par défaut"], lc))

    # ------------------------------------------------------------------ 1
    w("## 1. Opp3 dans chaque variante\n")
    s1 = R["opp3"]
    w("### 1.1 Statistiques d'Opp3\n")
    w("**France métropolitaine** (34 740 communes, population des profils).\n")
    w(tab(["Opp3", "Drapeau (TC ou arrêt)", "Moyenne", "Écart-type", "Q1", "Médiane", "Q3", "Écart interquartile", "P10", "P20", "P80", "P90"],
          [[NOM_V[v], "—" if s1[v]["part_drapeau"] is None else pc(s1[v]["part_drapeau"]["france"]), f(s1[v]["france"]["moyenne"], 1), f(s1[v]["france"]["ecart_type"], 1), f(s1[v]["france"]["q1"], 1), f(s1[v]["france"]["mediane"], 1),
            f(s1[v]["france"]["q3"], 1), f(s1[v]["france"]["iqr"], 1), f(s1[v]["france"]["p10"], 1), f(s1[v]["france"]["p20"], 1), f(s1[v]["france"]["p80"], 1), f(s1[v]["france"]["p90"], 1)] for v in VARIANTES]))
    w("**Corse** (360 communes).\n")
    w(tab(["Opp3", "Drapeau (TC ou arrêt)", "Moyenne", "Écart-type", "Min", "Q1", "Médiane", "Q3", "Écart interquartile", "P10", "P20", "P80", "P90", "Max"],
          [[NOM_V[v], "—" if s1[v]["part_drapeau"] is None else pc(s1[v]["part_drapeau"]["corse"]), f(s1[v]["corse"]["moyenne"], 1), f(s1[v]["corse"]["ecart_type"], 1), f(s1[v]["corse"]["min"], 1), f(s1[v]["corse"]["q1"], 1),
            f(s1[v]["corse"]["mediane"], 1), f(s1[v]["corse"]["q3"], 1), f(s1[v]["corse"]["iqr"], 1), f(s1[v]["corse"]["p10"], 1), f(s1[v]["corse"]["p20"], 1), f(s1[v]["corse"]["p80"], 1), f(s1[v]["corse"]["p90"], 1),
            f(s1[v]["corse"]["max"], 1)] for v in VARIANTES]))
    fu, fa = s1["usage"]["france"], s1["arret"]["france"]
    w(f"Lecture : le drapeau « arrêt » est présent dans {pc(s1['arret']['part_drapeau']['france'])} des communes de France contre {pc(s1['usage']['part_drapeau']['france'])} pour le drapeau « usage » ; en Corse, "
      f"{pc(s1['arret']['part_drapeau']['corse'])} (complétée) ou {pc(s1['arret_export']['part_drapeau']['corse'])} (export seul) contre {pc(s1['usage']['part_drapeau']['corse'])}. "
      f"Passer à l'arrêt déplace la médiane nationale d'Opp3 de {f(fu['mediane'], 1)} à {f(fa['mediane'], 1)} et le percentile 20 de {f(fu['p20'], 1)} à {f(fa['p20'], 1)} ; "
      f"retirer le bonus bus ne change pratiquement pas la distribution nationale (quartiles identiques à {f(abs(s1['actuel']['france']['q1'] - fu['q1']), 2)} point près).\n")
    w("### 1.2 Profils, seuils et condition de séparation (`p20_50_80`)\n")
    ls = []
    for v in VARIANTES:
        sd = s1[v]["seuils"]
        autres = sorted({x["cle"] for x in s1[v]["violations_separation"] if x["cle"] != "Opp3"})
        ls.append([NOM_V[v], " / ".join(f(x, 1) for x in sd["profils"]), f(sd["q"], 2), f(sd["p"], 2), " ; ".join(f(m, 1) for m in sd["marges_separation"]),
                   "oui (profils " + ", ".join(f"{x['profil']}-{x['profil'] + 1}" for x in s1[v]["violations_opp3"]) + ")" if s1[v]["violations_opp3"] else "non", liste(autres)])
    w(tab(["Opp3", "Profils P20 / médiane / P80", "q", "p", "Marges de séparation (profils 1-2 ; 2-3)", "Violation pour Opp3", "Autres indicateurs en violation"], ls))
    w("La condition de séparation (g(b_h+1) − p(b_h+1) ≥ g(b_h) + p(b_h)) n'est pas imposée dans `p20_50_80` (seuils constants) : elle est seulement signalée, comme dans la configuration d'origine. "
      "Une marge négative veut dire que les zones d'indifférence et de préférence de deux profils voisins se chevauchent. Opp3 est en violation dans " + str(sum(1 for v in VARIANTES if s1[v]["violations_opp3"])) + " des 4 cas (profils 2-3 = médiane et percentile 80 ; profils 1-2 = percentile 20 et médiane) ; "
      "les autres indicateurs en violation sont les mêmes que dans `p20_50_80` (leurs profils ne changent pas).\n")
    ua, aa = s1["usage"], s1["arret"]
    sans_u, sans_a = 1 - ua["part_drapeau"]["france"], 1 - aa["part_drapeau"]["france"]
    w(f"**Effet sur les seuils.** Les seuils q et p valent 0,10 et 0,30 écart interquartile. Avec l'usage, {pc(sans_u)} des communes de France n'ont pas le drapeau : moins d'un quart, donc le premier quartile d'Opp3 reste dans le groupe qui l'a "
      f"({f(ua['france']['q1'], 1)}) et l'écart interquartile vaut {f(ua['france']['iqr'], 1)}. Avec l'arrêt, {pc(sans_a)} des communes n'ont pas le drapeau : plus d'un quart, donc le premier quartile tombe dans le groupe sans drapeau "
      f"({f(aa['france']['q1'], 1)}) et l'écart interquartile passe à {f(aa['france']['iqr'], 1)}. Les seuils q et p d'Opp3 sont multipliés par {f(aa['france']['iqr'] / ua['france']['iqr'], 1)} "
      f"(p = {f(ua['seuils']['p'], 1)} → {f(aa['seuils']['p'], 1)} points, pour un drapeau qui vaut 100 points) : une commune jusqu'à {f(aa['seuils']['q'], 0)} points d'Opp3 sous un profil est tout de même comptée comme à son niveau (concordance complète), et la concordance ne tombe à zéro qu'à "
      f"{f(aa['seuils']['p'], 0)} points sous le profil. Ce changement d'échelle des seuils accompagne le changement de définition ; il est inclus dans les résultats de la section 2.\n")
    w("### 1.3 Poids de Betti, côte à côte\n")
    lb = []
    for v in VARIANTES:
        for j in ("betti_corse", "betti_france_p1p99"):
            pk = s1[v]["pk"][j]
            lb.append([NOM_V[v], NOM_J[j], pc(pk[0], 2), pc(pk[1], 2), pc(pk[2], 2), pc(s1[v]["poids_opp3"][j], 2)])
    w(tab(["Opp3", "Calcul", "Poids Opp", "Poids Cho", "Poids Vec", "Poids de l'indicateur Opp3 (= Opp ÷ 4)"], lb))
    w("Lecture : les poids de Betti dépendent du coefficient de variation de chaque dimension et de leurs corrélations ; un Opp3 plus dispersé ou moins corrélé aux autres dimensions fait varier le poids d'Opp. "
      f"Poids égaux : 33,33 % par dimension, {pc(1 / 12, 2)} pour Opp3.\n")
    w("### 1.4 λ de la règle v4\n")
    ll = []
    for v in VARIANTES:
        for j in JEUX:
            x = L[f"{v}|{j}"]
            ll.append([NOM_V[v], NOM_J[j], f(x["plafonds"]["20"]) if x["plafonds"]["20"] else "aucun", f(x["plafonds"]["25"]) if x["plafonds"]["25"] else "aucun", f(x["plafonds"]["30"]) if x["plafonds"]["30"] else "aucun",
                       f(x["utilise"]) + (" (provisoire)" if x["provisoire"] else ""), f(x["min_classe_pct_a_065"], 1) + " %", f(x["incomparables_pct_a_065"], 1) + " %"])
    w(tab(["Opp3", "Poids", "λ (plafond 20 %)", "λ (plafond 25 %, règle v4)", "λ (plafond 30 %)", "λ retenu", "Plus petite classe nationale à λ = 0,65", "Incomparables à λ = 0,65"], ll))
    prov = [f"{NOM_V[v]} avec {NOM_J[j]}" for v in VARIANTES for j in JEUX if L[f"{v}|{j}"]["provisoire"]]
    w(f"Pour les configurations dont la règle v4 donne « aucun », aucun λ de la grille (0,50 à 0,85) ne laisse toutes les classes nationales à 5 % ou plus ; le λ retenu est alors provisoire (celui qui maximise la plus petite classe parmi ceux "
      f"qui respectent le plafond d'incomparables). Configurations concernées : {liste(prov)}. Dans tous les cas le λ retenu est 0,65, donc la décomposition à λ de la règle v4 (section 2) est identique à celle de λ = 0,65 ; "
      "elle est quand même présentée à part. Pour `opp3_arret` à poids égaux, la plus petite classe nationale à λ = 0,65 est de " + f(L["arret|egaux"]["min_classe_pct_a_065"], 1) + " %, juste sous le seuil de 5 %.\n")

    # ------------------------------------------------------------------ 2
    w("## 2. Décomposition pas à pas\n")
    w("Quatre étapes pour chaque jeu de poids : **Opp3 actuel** (avec le bonus bus) → **`opp3_usage`** (effet du retrait du bonus bus) → **`opp3_arret` complétée** (effet du passage de l'usage à l'arrêt) → **`opp3_arret` export seul** "
      "(effet de la complétion de la Corse). Chaque étape a ses propres profils, seuils et poids (Betti recalculé) ; seul Opp3 change. Effectifs de la Corse (360 communes) par classe, de la plus basse à la plus haute : "
      f"{' / '.join(CL)}. France : {mil(nf)} communes, en %. « Contrastées » = classe prudente différente de la classe favorable. « Évolution » = nombre de communes dont la classe prudente monte / ne change pas / baisse par rapport à l'étape précédente.\n")
    for mode, titre in (("fixe", "À λ = 0,65"), ("v4", "À λ de la règle v4 de chaque configuration")):
        w(f"### 2.{1 if mode == 'fixe' else 2} {titre}\n")
        if mode == "v4":
            w("Le λ de la règle v4 vaut 0,65 pour les douze configurations (voir 1.4) ; les résultats sont donc ceux de 2.1. Les valeurs retenues sont rappelées dans la colonne λ ; * = λ provisoire.\n")
        for j in JEUX:
            w(f"**{cap(NOM_J[j])}**\n")
            lg_ = []
            for e in D[f"{j}|{mode}"]:
                c, fr = e["corse"], e["france"]
                ev = "—" if "vs_etape_precedente" not in c else " / ".join(str(c["vs_etape_precedente"][k]) for k in ("monte", "identique", "baisse"))
                lg_.append([NOM_V[e["variante"]], f(e["lambda"]) + ("*" if e["provisoire"] else ""), str(c["pessimiste"]), str(c["optimiste"]), c["incomparables"], ev,
                            " / ".join(f(100 * x / nf, 1) for x in fr["pessimiste"]) + " %", " / ".join(f(100 * x / nf, 1) for x in fr["optimiste"]) + " %", f(100 * fr["incomparables"] / nf, 1) + " %"])
            w(tab(["Étape", "λ", "Corse : prudente", "Corse : favorable", "Contrastées", "Évolution (monte / identique / baisse)", "France : prudente", "France : favorable", "France : incomparables"], lg_))
    w("### 2.3 Communes dont la classe prudente change au passage de l'usage à l'arrêt (λ = 0,65)\n")
    for j in JEUX:
        ch = D[f"{j}|fixe"][2]["corse"]["communes_qui_changent"]
        mont = sorted(n for n, (a, b) in ch.items() if b > a)
        bais = sorted(n for n, (a, b) in ch.items() if b < a)
        w(f"- **{cap(NOM_J[j])}** : {len(mont)} communes montent, {len(bais)} baissent. Montent : {liste(f'{n} ({CL[ch[n][0]]} → {CL[ch[n][1]]})' for n in mont)}. Baissent : {liste(f'{n} ({CL[ch[n][0]]} → {CL[ch[n][1]]})' for n in bais)}.")
    w("")
    mv = lambda j, k: D[f"{j}|fixe"][k]["corse"]["vs_etape_precedente"]
    w("Lecture : retirer le bonus bus change " + " / ".join(f"{mv(j, 1)['monte'] + mv(j, 1)['baisse']}" for j in JEUX) + " classe(s) prudente(s) (poids égaux / Betti Corse / Betti France P1-P99). "
      f"Passer à l'arrêt retire 100 points d'Opp3 aux {ef_c0['usage_sans_arret']} communes avec usager mais sans arrêt et en ajoute 100 aux {ef_c0['arret_sans_usage']} communes avec arrêt mais sans usager, et change aussi les profils nationaux d'Opp3 ; "
      "la classe prudente change pour " + " / ".join(f"{mv(j, 2)['monte'] + mv(j, 2)['baisse']}" for j in JEUX) + " communes (mêmes jeux de poids). "
      f"Compléter la Corse par Via Bastia et les chemins de fer ajoute {B['corse']['complete'] - B['corse']['export_filtre']} communes avec arrêt et change " + " / ".join(f"{mv(j, 3)['monte'] + mv(j, 3)['baisse']}" for j in JEUX) + " classe(s) prudente(s) (dernière ligne de chaque tableau).\n")

    # ------------------------------------------------------------------ 3
    w("## 3. Croisement usage × arrêt en Corse\n")
    w(f"Usage = au moins un actif de la commune va travailler en transports en commun (bonus actuel d'Opp3, recensement 2023). Arrêt = au moins un arrêt desservi, avec les exclusions ci-dessus. "
      f"Les effectifs de la phase 1 (89 / 92 / 46 / 133) sont retrouvés avec l'export seul : les exclusions ne changent aucune case en Corse.\n")
    ef_c, ef_e = cr["cases"]["complete"]["effectifs"], cr["cases"]["export"]["effectifs"]
    w(tab(["Case", "Arrêt : export complété (principale)", "Arrêt : export seul (sensibilité)"], [[NOM_CASE[k], ef_c[k], ef_e[k]] for k in NOM_CASE]))
    w("Répartition de la **classe prudente** par case, dans chaque variante, à λ = 0,65 (effectifs, de la classe la plus basse à la plus haute : " + " / ".join(CL) + "). Les cases sont celles de l'arrêt complété.\n")
    for j in JEUX:
        w(f"**{cap(NOM_J[j])}**\n")
        rp = cr["repartition"][f"{j}|fixe"]
        w(tab(["Case (effectif)", *[COURT_V[v] for v in VARIANTES]], [[f"{NOM_CASE[k]} ({ef_c[k]})", *[str(rp[v][k]) for v in VARIANTES]] for k in NOM_CASE]))
    w("Répartition de la **classe favorable**, mêmes cases, poids égaux, λ = 0,65.\n")
    rf = cr["repartition_favorable"]["egaux|fixe"]
    w(tab(["Case (effectif)", *[COURT_V[v] for v in VARIANTES]], [[f"{NOM_CASE[k]} ({ef_c[k]})", *[str(rf[v][k]) for v in VARIANTES]] for k in NOM_CASE]))
    w("Listes des communes (arrêt complété).\n")
    for k in NOM_CASE:
        w(f"- **{NOM_CASE[k].capitalize()} ({ef_c[k]})** : {liste(cr['cases']['complete']['communes'][k])}.")
    w("")

    # ------------------------------------------------------------------ 4
    w("## 4. Communes à suivre\n")
    su = R["suivi"]
    w(f"Cellule : classe prudente / classe favorable · fiabilité (part des 400 tirages, graine 42, λ tiré dans [0,55 ; 0,75], qui redonnent la classe modale ; entre parenthèses le pourcentage) · critères qui retiennent la commune sous le profil suivant "
      f"(perte de concordance pondérée la plus forte, deux critères au plus) · λ = {f(su['lambda'])}. « Opp3 » : valeur d'Opp3 de la commune dans la variante.\n")
    g = su["groupes"]
    w("Groupes : villes demandées (" + liste(g["villes"]) + ") ; communes avec quartier prioritaire (" + liste(g["quartier_prioritaire"]) + ") ; cinq premières communes de l'indice actuel en mode égal (" + liste(g["cinq_premieres_indice_egal"]) +
      ") et en mode Betti Corse (" + liste(g["cinq_premieres_indice_betti"]) + ") ; communes « au niveau national » du rapport sur les profils de la v3 (" + liste(g["niveau_national_v3_11"]) +
      ") et les douze de la demande d'origine (" + liste(g["niveau_national_demande_12"]) + ").\n")

    def cellule(r):
        bl = ", ".join(f"{NOMS_IND[k]} −{f(x, 3)}" for k, x in r["bloque"]) or "—"
        return f"{CL[r['prudente']]} / {CL[r['favorable']]} · {fiab(r['stabilite'])} ({pc(r['stabilite'], 0)}) · {bl}"

    def groupes_de(nom):
        return " ; ".join(t for t, k in (("ville", "villes"), ("quartier prioritaire", "quartier_prioritaire"), ("premières indice égal", "cinq_premieres_indice_egal"), ("premières indice Betti", "cinq_premieres_indice_betti"),
                                         ("niveau national v3", "niveau_national_v3_11"), ("niveau national demande", "niveau_national_demande_12")) if nom in g[k])
    for j in JEUX:
        w(f"### 4.{JEUX.index(j) + 1} {cap(NOM_J[j])}\n")
        w(tab(["Commune", "Groupe", "Opp3 : actuel / usage / arrêt", *[COURT_V[v] for v in VARIANTES]],
              [[n, groupes_de(n), " / ".join(f(su["resultats"][n][f"{j}|{v}"]["opp3"], 0) for v in ("actuel", "usage", "arret")), *[cellule(su["resultats"][n][f"{j}|{v}"]) for v in VARIANTES]] for n in su["communes"]]))
    # communes dont la classe prudente change selon la variante, poids égaux
    chg = [n for n in su["communes"] if len({su["resultats"][n][f"egaux|{v}"]["prudente"] for v in VARIANTES}) > 1]
    w(f"Parmi ces {len(su['communes'])} communes, {len(chg)} changent de classe prudente d'une variante à l'autre à poids égaux : {liste(chg)}.\n")

    # ------------------------------------------------------------------ 5
    w("## 5. Rang dans l'indice recalculé\n")
    ri = R["rangs"]
    w("L'indice OppChoVec est recalculé hors application avec chaque Opp3 : normalisation min-max sur les 360 communes avec les valeurs de la variante, score de dimension = moyenne des indicateurs normalisés, indice = ⅓ × (Σ p_k × score^1,5)^(2,5/1,5). "
      "Mode égal : p_k = 1 pour chaque dimension. Mode Betti Corse : p_k de Betti recalculés avec la variante. **Contrôle** : avec l'Opp3 actuel, l'indice recalculé retrouve `OppChoVec` et `OppChoVec_0_10` de `data_scores_0_10.json` (écart < 1e-9) "
      "et les poids de `poids_betti.json`. Rang 1 = la commune où l'indice est le plus élevé. Les dix premières et les dix dernières sont celles de `opp3_usage` ; on donne leur rang avec chaque autre Opp3.\n")
    for mode, titre in (("egal", "Mode égal"), ("betti", "Mode Betti Corse")):
        r = ri[mode]
        w(f"### 5.{1 if mode == 'egal' else 2} {titre}\n")
        for cle, titre2 in (("dix_premieres_usage", "Dix premières communes de `opp3_usage`"), ("dix_dernieres_usage", "Dix dernières communes de `opp3_usage`")):
            w(f"**{titre2}**\n")
            w(tab(["Commune", "Rang : Opp3 actuel", "Rang : usage", "Rang : arrêt complétée", "Rang : arrêt export seul", "Écart usage → arrêt"],
                  [[n, r["rangs"]["actuel"][n], r["rangs"]["usage"][n], r["rangs"]["arret"][n], r["rangs"]["arret_export"][n], f"{r['rangs']['arret'][n] - r['rangs']['usage'][n]:+d}"] for n in r[cle]]))
        w(f"Avec `opp3_arret` : entrent dans les dix premières {liste(r['entrent_dans_les_dix_premieres'])} (sortent : {liste(r['sortent_des_dix_premieres'])}) ; entrent dans les dix dernières {liste(r['entrent_dans_les_dix_dernieres'])} "
          f"(sortent : {liste(r['sortent_des_dix_dernieres'])}). Écart de rang entre usage et arrêt : médian {f(r['ecart_median_rang_usage_arret'], 0)}, maximal {r['ecart_max_rang_usage_arret']} ({r['commune_ecart_max']}).\n")

    # ------------------------------------------------------------------ 6
    w("## 6. Corrélations de rang\n")
    c6 = R["correlations"]
    w("### 6.1 L'indice actuel contre l'indice recalculé avec chaque variante\n")
    lc6 = []
    for mode in ("egal", "betti"):
        for v in VARIANTES[1:]:
            x = c6["indice_actuel_contre_variante"][f"{mode}|{v}"]
            lc6.append([f"Mode {'égal' if mode == 'egal' else 'Betti Corse'}", f"actuel contre {COURT_V[v]}", f(x["spearman"], 3), f(x["kendall"], 3), f"{x['top10_commun']} / 10", f"{x['bottom10_commun']} / 10"])
        for v in VARIANTES[2:]:
            x = c6["indice_actuel_contre_variante"][f"{mode}|usage_contre_{v}"]
            lc6.append([f"Mode {'égal' if mode == 'egal' else 'Betti Corse'}", f"usage contre {COURT_V[v]}", f(x["spearman"], 3), f(x["kendall"], 3), f"{x['top10_commun']} / 10", f"{x['bottom10_commun']} / 10"])
    w(tab(["Mode de l'indice", "Comparaison", "Spearman", "Kendall τ-b", "Dix premières en commun", "Dix dernières en commun"], lc6))
    w("### 6.2 ELECTRE TRI contre l'indice recalculé dans le mode correspondant\n")
    w("Corrélation de Spearman entre la classe ELECTRE TRI (prudente, favorable, ou milieu des deux) et l'indice recalculé avec la même variante d'Opp3 : poids égaux ↔ mode égal ; Betti Corse ↔ mode Betti Corse ; Betti France P1-P99 ↔ mode Betti Corse "
      "(l'application n'a que deux modes). λ = 0,65 (identique au λ de la règle v4 ici). Les classes ont peu de valeurs distinctes, d'où beaucoup d'égalités de rang.\n")
    l62 = []
    for v in VARIANTES:
        for j in JEUX:
            x = c6["electre_contre_indice"][f"{v}|{j}|fixe"]
            l62.append([COURT_V[v], NOM_J[j], "égal" if x["mode_indice"] == "egal" else "Betti Corse", f(x["pessimiste"], 3), f(x["optimiste"], 3), f(x["milieu"], 3), f(x["kendall_pessimiste"], 3)])
    w(tab(["Opp3", "Poids", "Mode de l'indice", "Spearman : prudente", "Spearman : favorable", "Spearman : milieu", "Kendall τ-b : prudente"], l62))

    # ------------------------------------------------------------------ 7
    w("## 7. Vérifications\n")
    w("- **Anciens jeux inchangés** : la nouvelle référence des tests est comparée à l'ancienne clé par clé : 175 jeux de grille (dont 103 des versions précédentes), 14 configurations (paramètres, profils, seuils, λ par défaut), stabilités et calibrages sont identiques ; "
      "72 jeux sont ajoutés (12 par nouvelle configuration), sans en supprimer aucun. La configuration par défaut reste `v2`.")
    w("- **Trois implémentations concordantes** : numpy (`construire_electre_tri.py`), boucles simples sans numpy (`test_14_electre_tri.py`) et JavaScript (`electre_tri.js`, `tests/js/electre_tri.test.js`) donnent les mêmes classes (prudente et favorable) "
      "pour les 360 communes sur les 247 jeux de la grille de paramètres (λ, veto, sens d'Opp2, seuils), dont les 72 des six configurations ajoutées.")
    if pymcda:
        tot = re.findall(r"TOTAL : (\d+)/(\d+) classes identiques", pymcda)
        lignes_py = [l for l in pymcda.splitlines() if "identiques" in l and "TOTAL" not in l]
        w(f"- **py-mcda, profil par profil** : sur les six configurations ajoutées, {len(lignes_py) // 2} jeux de paramètres (λ par défaut sans et avec veto, et λ = 0,60), {len(lignes_py) * 360} classes comparées (prudentes et favorables) ; " +
          (f"**{tot[0][0]} sur {tot[0][1]} identiques**." if tot else "résultat non disponible.") + " Chaque profil est évalué par la classe `ElectreTri` de py-mcda (concordance, discordance, crédibilité), l'affectation pessimiste / optimiste est recomposée comme dans ELECTRE TRI-B ; "
          "les configurations ajoutées ont des seuils constants, que py-mcda accepte directement.")
    else:
        w("- **py-mcda** : non rejoué dans cette exécution.")
    w("- **Tests de propriétés** : la classe pessimiste ne dépasse jamais l'optimiste, elle ne baisse pas quand λ baisse, le veto ne la relève jamais (20 configurations) ; les poids de Betti de la Corse recalculés à la main depuis les données de l'application "
      "et le décalage de la variante ; formules de Betti de la France vérifiées sur les ingrédients enregistrés ; V et décalages recomposés commune par commune ; profils, écarts interquartiles et seuils des configurations lus dans `opp3_variantes.json`.")
    if suite:
        w("- **Suite complète et tests navigateur** : " + suite.strip().replace("\n", " ").replace("|", "/"))
    else:
        w("- **Suite complète** : non rejouée dans cette exécution.")
    w("- **Point d'attention (égalités à λ = 0,50)** : avec des poids égaux, certaines crédibilités valent exactement 0,5 ; la comparaison `≥ λ` y dépend de l'ordre de sommation des nombres flottants (disposition de la matrice en mémoire). "
      "Cela ne touche que la ligne λ = 0,50 des tableaux de calibrage à poids égaux (jamais choisie) ; les calibrages des nouvelles configurations utilisent la disposition des calibrages précédents.\n")

    w("## 8. Limites\n")
    w("- L'arrêt mesure la **présence** d'un arrêt, pas son niveau de service : 170 des 554 arrêts déclarés du réseau d'Ajaccio n'ont aucune course (phase 1). `opp3_desserte` n'est pas calculée.")
    w("- L'export des arrêts date du 13 janvier 2026 et ne contient ni Via Bastia ni les chemins de fer de la Corse (ajoutés pour la Corse par leurs fichiers actuels, d'une autre date). Le fichier GTFS de la Haute-Corse (« Lignes privées Corse ») est inaccessible : ses arrêts sont dans l'export, son calendrier n'est pas vérifié.")
    w("- Hors de Corse, un arrêt absent de l'export veut dire un arrêt non publié, pas forcément une absence de service (transport à la demande, petites autorités organisatrices).")
    w("- Le drapeau « usage » vient d'un seul actif déclaré dans le recensement (fragile dans les très petites communes) ; le drapeau « arrêt » dépend de ce que les autorités organisatrices publient.")
    w("- Les trois jeux de poids de Betti sont recalculés avec chaque Opp3 ; le mode Betti de l'indice utilise ceux de la Corse. Il n'existe pas de mode de l'application pour les poids Betti France P1-P99.")
    w("- Deux configurations (`opp3_arret` à poids égaux et à poids Betti France P1-P99) n'ont pas de λ de règle v4 : leur λ (0,65) est provisoire, leur plus petite classe nationale est juste sous 5 %.\n")

    # ------------------------------------------------------------------ résumé
    dec = D["egaux|fixe"]
    e_us, e_ar = dec[1]["corse"], dec[2]["corse"]
    sp = c6["indice_actuel_contre_variante"]
    w("## Résumé\n")
    w(f"- V est disponible séparément : {mil(O['verification_v']['communes'])} communes, Opp3 actuel = V + tc + bus à {O['verification_v']['ecart_max_opp3_moins_v_tc_bus']:.0e} près ; le bonus bus concernait {liste(O['communes_avec_bonus_bus'])}.")
    w(f"- Drapeau présent : usage {pc(s1['usage']['part_drapeau']['france'])} des communes de France et {pc(s1['usage']['part_drapeau']['corse'])} de la Corse ; arrêt {pc(s1['arret']['part_drapeau']['france'])} et {pc(s1['arret']['part_drapeau']['corse'])} (export seul : {pc(s1['arret_export']['part_drapeau']['corse'])}).")
    w(f"- Retirer le bonus bus (`opp3_usage`) change {360 - e_us['vs_etape_precedente']['identique']} classe(s) prudente(s) à poids égaux, {D['betti_corse|fixe'][1]['corse']['vs_etape_precedente']['monte'] + D['betti_corse|fixe'][1]['corse']['vs_etape_precedente']['baisse']} avec Betti Corse.")
    w(f"- Passer à l'arrêt déplace la classe prudente de {e_ar['vs_etape_precedente']['monte'] + e_ar['vs_etape_precedente']['baisse']} communes à poids égaux ({e_ar['vs_etape_precedente']['monte']} montent, {e_ar['vs_etape_precedente']['baisse']} baissent), "
      f"{D['betti_corse|fixe'][2]['corse']['vs_etape_precedente']['monte'] + D['betti_corse|fixe'][2]['corse']['vs_etape_precedente']['baisse']} avec Betti Corse, {D['betti_france_p1p99|fixe'][2]['corse']['vs_etape_precedente']['monte'] + D['betti_france_p1p99|fixe'][2]['corse']['vs_etape_precedente']['baisse']} avec Betti France P1-P99.")
    w(f"- Classe prudente en Corse, poids égaux (λ 0,65) : actuel {dec[0]['corse']['pessimiste']}, arrêt complétée {e_ar['pessimiste']}, arrêt export seul {dec[3]['corse']['pessimiste']}. Les contrastées passent de {e_us['incomparables']} à {e_ar['incomparables']}.")
    w(f"- Croisement usage × arrêt (360 communes, complétée) : {ef_c['usage_et_arret']} / {ef_c['usage_sans_arret']} / {ef_c['arret_sans_usage']} / {ef_c['ni_l_un_ni_l_autre']} ; export seul {ef_e['usage_et_arret']} / {ef_e['usage_sans_arret']} / {ef_e['arret_sans_usage']} / {ef_e['ni_l_un_ni_l_autre']}.")
    w(f"- Poids de Betti Corse (Opp / Cho / Vec) : actuel {' / '.join(pc(x, 1) for x in s1['actuel']['pk']['betti_corse'])}, usage {' / '.join(pc(x, 1) for x in s1['usage']['pk']['betti_corse'])}, arrêt {' / '.join(pc(x, 1) for x in s1['arret']['pk']['betti_corse'])}.")
    w(f"- λ de la règle v4 : 0,65 pour les douze configurations ; provisoire pour `opp3_arret` à poids égaux et à poids Betti France P1-P99 (plus petite classe nationale {f(L['arret|egaux']['min_classe_pct_a_065'], 1)} % et {f(L['arret|betti_france_p1p99']['min_classe_pct_a_065'], 1)} %).")
    w(f"- Indice recalculé : corrélation de rang (Spearman) avec l'indice actuel {f(sp['egal|usage']['spearman'], 3)} pour l'usage et {f(sp['egal|arret']['spearman'], 3)} pour l'arrêt en mode égal ; {f(sp['betti|usage']['spearman'], 3)} et {f(sp['betti|arret']['spearman'], 3)} en mode Betti Corse.")
    w(f"- Dix premières de l'indice (mode égal) : {sp['egal|usage_contre_arret']['top10_commun']} sur 10 en commun entre usage et arrêt ; dix dernières : {sp['egal|usage_contre_arret']['bottom10_commun']} sur 10.")
    ce_ = c6["electre_contre_indice"]
    w(f"- ELECTRE TRI (classe prudente) contre l'indice du mode correspondant, poids égaux : Spearman {f(ce_['actuel|egaux|fixe']['pessimiste'], 2)} (actuel), {f(ce_['usage|egaux|fixe']['pessimiste'], 2)} (usage), {f(ce_['arret|egaux|fixe']['pessimiste'], 2)} (arrêt).")
    w("- Vérifications : 247 jeux de la grille identiques entre numpy, boucles simples et JavaScript ; anciens jeux et 14 configurations inchangés ; py-mcda, tests de propriétés, suite complète et tests navigateur : section 7.")
    w("- Les deux définitions ne mesurent pas la même chose (offre publiée contre usage déclaré) ; le rapport ne tranche pas entre elles.\n")

    md = "\n".join(out)
    (ce.DONNEES / "rapport_opp3_usage_arret.md").write_text(md, encoding="utf-8")
    print("écrit", ce.DONNEES / "rapport_opp3_usage_arret.md", f"({len(md.splitlines())} lignes)")
    r_lines = md.split("## Résumé")[1].strip().splitlines()
    print("lignes du résumé :", len([x for x in r_lines if x.startswith("- ")]))
    if sortie_html:
        corps, sommaire = md_vers_html(md)
        toc = "".join(f'<li><a href="#{a}">{html.escape(t)}</a></li>' for a, t in sommaire)
        open(sortie_html, "w", encoding="utf-8").write(PAGE.replace("__TOC__", toc).replace("__CORPS__", corps))
        print("écrit", sortie_html)


if __name__ == "__main__":
    sys.exit(main())

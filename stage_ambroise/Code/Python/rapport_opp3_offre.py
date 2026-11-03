"""
Diagnostic de l'Opp3 « offre de transport » (partie A) : écrit Données/electre_tri/rapport_opp3_offre.md et, si on donne un chemin, la même page en HTML (artefact « Opp3 : offre de transport »).
Lit opp3_offre_communes.parquet (hors dépôt, produit par opp3_offre.py), opp3_offre_indicateurs.json et la grille de densité INSEE 2025. Aucun chiffre n'est saisi à la main.

Usage (depuis stage_ambroise/Code/Python/) :  python rapport_opp3_offre.py [page HTML de sortie]
"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import construire_electre_tri as ce
import diagnostic_arrets as da
import opp3_offre as oo
import opp3_variantes as ov
import rapport_opp3_usage_arret as ru

sys.stdout.reconfigure(encoding="utf-8")
f, mil, pc, tab, cap = ru.f, ru.mil, ru.pc, ru.tab, ru.cap
SORTIE_MD = ce.DONNEES / "rapport_opp3_offre.md"
SORTIE_JSON = ce.DONNEES / "diagnostic_opp3_offre.json"
IND = ["opp3_motorisation_offre", "opp3_motorisation_offre_1km", "opp3_pop_desservie", "opp3_nb_arrets", "opp3_usage", "opp3_arret"]
NOM = {"opp3_motorisation_offre": "`opp3_motorisation_offre` (500 m, principale)", "opp3_motorisation_offre_1km": "`opp3_motorisation_offre_1km` (1 km)",
       "opp3_pop_desservie": "`opp3_pop_desservie` (comparaison)", "opp3_nb_arrets": "`opp3_nb_arrets` (comparaison)", "opp3_usage": "`opp3_usage` (rappel)", "opp3_arret": "`opp3_arret` (rappel)"}
COURT = {"opp3_motorisation_offre": "offre 500 m", "opp3_motorisation_offre_1km": "offre 1 km", "opp3_pop_desservie": "pop. desservie", "opp3_nb_arrets": "ln(1+lieux)",
         "opp3_usage": "usage", "opp3_arret": "arrêt", "opp3_actuel": "Opp3 actuel", "V": "V"}


def rang_pct(s):
    return s.rank(method="average")


def main():
    sortie_html = sys.argv[1] if len(sys.argv) > 1 else None
    o = pd.read_parquet(oo.SORTIE_PARQUET)
    J = json.loads(oo.SORTIE.read_text(encoding="utf-8"))
    n = len(o)
    corse_idx = o.index.str.startswith(("2A", "2B"))
    co = o[corse_idx].copy()
    dens = pd.read_excel(da.D / "grille_densite_2025.xlsx", sheet_name="Maille communale", header=4, dtype={"CODGEO": str}).set_index("CODGEO")
    lib7 = dens.groupby("DENS7")[next(c for c in dens.columns if c.startswith("LIBDENS7") or ("7" in c and "Libell" in c))].first().to_dict()
    o["dens"] = dens["DENS7"].reindex(o.index)
    nom_de = json.loads((ce.RACINE / "Données" / "Commune_Corse.geojson").read_text(encoding="utf-8"))
    c360 = {ft["properties"]["code"]: ft["properties"]["nom"] for ft in nom_de["features"]}
    co["nom"] = [c360[c] for c in co.index]
    D = {}

    md = []
    A = md.append
    # ------------------------------------------------------------------ résumé (chiffres)
    st = {k: ov.statistiques(o[k]) for k in IND}
    stc = {k: ov.statistiques(co[k]) for k in IND}
    P = "opp3_motorisation_offre"
    sep = {k: ov.seuils_et_separation(st[k]) for k in IND}
    zero_fr, zero_co = float((o["part_500"] == 0).mean()), float((co["part_500"] == 0).mean())
    sd_v, sd_p = float(o["V"].std()), float(o["part_500"].std())
    sd_v_c, sd_p_c = float(co["V"].std()), float(co["part_500"].std())
    rho = lambda a, b, d: float(spearmanr(d[a], d[b]).correlation)
    D["resume"] = {"zero_france": zero_fr, "zero_corse": zero_co, "sd_V_france": sd_v, "sd_part_france": sd_p, "sd_V_corse": sd_v_c, "sd_part_corse": sd_p_c}

    sans_pop_f, sans_pop_c = int(o["sans_population"].sum()), int(co["sans_population"].sum())
    n_arret_sans_pop_co = int(((co["part_500"] == 0) & co["arret_dans_commune"]).sum())
    n_pas_arret_mais_pop_co = int(((co["part_500"] > 0) & ~co["arret_dans_commune"]).sum())
    n_arret_co = int(co["arret_dans_commune"].sum())
    n_arret_fr = int(o["arret_dans_commune"].sum())
    ok_corse = (co["part_500"] >= 50).sum()

    A("# Opp3 « offre de transport » : indicateurs et diagnostic (partie A)\n")
    A("Partie A du chantier « Opp3 offre de transport » (branche `electre_tri_opp3_offre`, issue de `electre_tri_opp3_arrets`). Quatre indicateurs d'accès au transport en commun construits sur la **population qui habite près d'un lieu d'arrêt**, "
      "plus le diagnostic de leur répartition. Aucune configuration d'ELECTRE TRI n'est ajoutée à ce stade, ni l'indice ni l'Opp3 de l'application ne sont modifiés.\n")
    A("## Résumé\n")
    A(f"- **Variante principale** `opp3_motorisation_offre` = V + 100 × (part de la population à moins de 500 m d'un lieu d'arrêt), sur 200 comme l'Opp3 d'origine ; sensibilité à 1 km ; `opp3_pop_desservie` (la part seule) et `opp3_nb_arrets` = ln(1 + nombre de lieux d'arrêt) pour comparaison.")
    A(f"- **Part de population desservie à 500 m** : médiane nationale {f(o['part_500'].median(), 1)} %, médiane corse {f(co['part_500'].median(), 1)} % ; {pc(zero_fr)} des communes de France et **{pc(zero_co)} des communes corses** n'ont aucun habitant à moins de 500 m d'un lieu d'arrêt ({int((co['part_500'] == 0).sum())} sur 360).")
    A(f"- **Un indicateur continu** : contrairement au drapeau « au moins un arrêt » (deux valeurs), la part prend toutes les valeurs de 0 à 100 ; en Corse {int(((co['part_500'] > 0) & (co['part_500'] < 100)).sum())} communes ont une part strictement comprise entre 0 et 100.")
    A(f"- **L'offre domine V** : écart-type de la part {f(sd_p, 1)} contre {f(sd_v, 1)} pour V en France ({f(sd_p_c, 1)} contre {f(sd_v_c, 1)} en Corse). Rang de l'offre et rang de V sont presque indépendants en France (ρ de Spearman {f(rho('opp3_motorisation_offre', 'V', o), 2)}), moyennement liés en Corse ({f(rho('opp3_motorisation_offre', 'V', co), 2)}).")
    A(f"- **Écart avec le drapeau d'usage** : l'offre ne ressemble presque pas à l'Opp3 d'usage en France (ρ = {f(rho('opp3_motorisation_offre', 'opp3_usage', o), 2)}) mais ressemble à l'Opp3 « arrêt » (ρ = {f(rho('opp3_motorisation_offre', 'opp3_arret', o), 2)}) ; en Corse ρ = {f(rho('opp3_motorisation_offre', 'opp3_usage', co), 2)} avec l'usage et {f(rho('opp3_motorisation_offre', 'opp3_arret', co), 2)} avec l'arrêt.")
    A(f"- **Corse** : {n_arret_co} communes ont un lieu d'arrêt sur leur territoire ; {n_arret_sans_pop_co} d'entre elles n'ont pourtant aucun habitant à moins de 500 m, et {n_pas_arret_mais_pop_co} communes sans lieu d'arrêt ont une partie de leur population à moins de 500 m de celui d'une commune voisine.")
    A(f"- **Seuils** : l'IQR national de l'offre à 500 m est {f(st[P]['iqr'], 1)} (contre {f(st['opp3_usage']['iqr'], 1)} pour l'usage) ; avec p20 / médiane / p80 = {f(sep[P]['profils'][0], 1)} / {f(sep[P]['profils'][1], 1)} / {f(sep[P]['profils'][2], 1)}, la condition de séparation est violée pour "
      f"{len(sep[P]['violations'])} profil(s) ({', '.join('b' + str(h) for h in sep[P]['violations']) or 'aucun'}) ; voir la section 3.")
    A(f"- **Limites** : le lieu d'arrêt n'est pas un service (aucune fréquence), les habitants sont repérés par le centre de leur carreau de 200 m (2021), et {sans_pop_f} communes de France n'ont aucun carreau habité diffusé (aucune en Corse).\n")

    # ------------------------------------------------------------------ 1. définitions
    A("## 1. Définitions, données et méthode\n")
    A(tab(["Indicateur", "Définition", "Échelle", "Rôle"], [
        ["`opp3_motorisation_offre`", "V + 100 × part de la population à moins de 500 m d'un lieu d'arrêt", "0 à 200", "variante principale"],
        ["`opp3_motorisation_offre_1km`", "V + 100 × part de la population à moins de 1 km d'un lieu d'arrêt", "0 à 200", "sensibilité"],
        ["`opp3_pop_desservie`", "100 × part de la population à moins de 500 m d'un lieu d'arrêt (sans V)", "0 à 100", "comparaison"],
        ["`opp3_nb_arrets`", "ln(1 + nombre de lieux d'arrêt de la commune)", "0 à ln(1 + max)", "comparaison"]]))
    A("- **V** : part des ménages ayant au moins une voiture (%), recensement 2023 (`P23_RP_VOIT1P / P23_RP`), comme dans `opp3_variantes.py` ; l'Opp3 d'origine est V + 100 × [au moins un actif en transports en commun] (+ 100 × bus urbain en Corse). Pas de bonus « bus urbain » dans ces variantes.")
    A(f"- **Lieux d'arrêt** : mêmes arrêts que `opp3_arret` : export « Arrêts de transport en France » du 13 janvier 2026 (location_type 0 ou 1) moins les flux scolaires purs, saisonniers, maritimes, aériens et d'autocars longue distance et l'arrêt d'aéroport de l'agrégat des Pays de la Loire en Corse ; "
      f"en Corse, ajout des fichiers actuels de Via Bastia (hors lignes « SCOLAIRE ») et des chemins de fer de la Corse. {mil(J['points_arrets']['points_total'])} points, regroupés à 30 m (composantes connexes) en **{mil(J['points_arrets']['lieux_distincts'])} lieux d'arrêt**.")
    A(f"- **Population** : grille Filosofi 2021 de l'INSEE à 200 m (colonne `ind`, individus des ménages fiscaux), {mil(J['grille']['carreaux_habites'])} carreaux habités, {mil(round(J['grille']['population_totale']))} personnes. Chaque carreau est rattaché à la commune qui contient son centre "
      f"({mil(J['grille']['centre_hors_contour'])} centres hors des contours à 100 m : {mil(J['grille']['rattaches_par_proximite'])} rattachés à la commune la plus proche à moins de 150 m, {J['grille']['ecartes']} écartés, soit {mil(round(J['grille']['population_ecartee']))} personnes) et compté « desservi » si son centre est à moins de 500 m (ou 1 km) du lieu d'arrêt le plus proche (distance à vol d'oiseau, Lambert 93).")
    A(f"- **Communes sans carreau habité** : {sans_pop_f} communes de métropole (aucune en Corse) n'ont aucune population dans la grille diffusée ; leur part prend 100 % si elles ont un lieu d'arrêt sur leur territoire, 0 % sinon.")
    A(f"- **Univers** : les {mil(n)} communes de métropole qui ont les 10 indicateurs, dont les 360 communes corses ; les profils nationaux se calculent sur ces communes, comme pour `opp3_usage` et `opp3_arret`.\n")

    # ------------------------------------------------------------------ 2. distributions
    A("## 2. Répartition des indicateurs\n")
    A("### 2.1 France métropolitaine\n")
    cols = ["min", "p10", "p20", "q1", "mediane", "q3", "p80", "p90", "max", "iqr", "moyenne"]
    ent = ["Indicateur", "p10", "p20", "Q1", "Médiane", "Q3", "p80", "p90", "Max", "IQR", "Moyenne"]
    def ligne(k, s):
        return [NOM[k]] + [f(s[c], 1 if k != "opp3_nb_arrets" else 2) for c in ("p10", "p20", "q1", "mediane", "q3", "p80", "p90", "max", "iqr", "moyenne")]
    A(tab(ent, [ligne(k, st[k]) for k in IND]))
    A("### 2.2 Corse (360 communes)\n")
    A(tab(ent, [ligne(k, stc[k]) for k in IND]))
    A(f"Lecture : en France, {pc(zero_fr)} des communes ont une part desservie nulle, ce qui fixe le percentile 20 et le Q1 de `opp3_pop_desservie` à 0 ; pour l'offre (V + part), ces communes ne se distinguent alors que par V. "
      f"En Corse la part est nulle pour {pc(zero_co)} des communes : le Q1 corse de l'offre ({f(stc[P]['q1'], 1)}) et son percentile 20 ({f(stc[P]['p20'], 1)}) sont donc, comme en France, des valeurs de V.\n")
    A("### 2.3 Part de population desservie, par niveau de densité (grille communale INSEE 2025)\n")
    lignes = []
    for k in sorted(o["dens"].dropna().unique()):
        m = o["dens"] == k
        lignes.append([int(k), lib7.get(k, ""), mil(int(m.sum())), f(o.loc[m, "part_500"].median(), 1) + " %", f(o.loc[m, "part_500"].mean(), 1) + " %", pc(float((o.loc[m, "part_500"] == 0).mean())),
                       pc(float((o.loc[m, "part_1000"] == 0).mean())), mil(int((m & corse_idx).sum()))])
    A(tab(["Niveau", "Libellé", "Communes", "Médiane (500 m)", "Moyenne (500 m)", "Part nulle à 500 m", "Part nulle à 1 km", "Dont Corse"], lignes))
    A("L'indicateur sépare, comme le drapeau d'arrêt, le rural dispersé du reste ; il ajoute à l'intérieur de chaque niveau une graduation (moyenne ≠ médiane) que le drapeau ne donne pas.\n")

    # ------------------------------------------------------------------ 3. seuils
    A("## 3. Profils et seuils si l'on applique la règle de `p20_50_80` (information pour la partie B)\n")
    A("Profils = percentiles 20, 50 et 80 des communes de France métropolitaine, seuils q = 0,10 et p = 0,30 × écart interquartile, condition de séparation g(b_{h+1}) − p ≥ g(b_h) + p. Rien n'est ajouté aux configurations à ce stade.\n")
    l = []
    for k in IND:
        s = sep[k]
        l.append([NOM[k], " / ".join(f(x, 1) for x in s["profils"]), f(st[k]["iqr"], 1), f(s["q"], 1), f(s["p"], 1), " ; ".join(f(m, 1) for m in s["marges_separation"]), ", ".join("b" + str(h) for h in s["violations"]) or "aucune"])
    A(tab(["Indicateur", "p20 / médiane / p80", "IQR", "q", "p", "Marges de séparation (b1-b2 ; b2-b3)", "Violations"], l))
    A("Une marge négative signifie que les zones d'indifférence/préférence faible de deux profils voisins se recouvrent. Les deux profils bas de l'offre sont proches (le p20 est, comme le Q1, une valeur de V : plus d'un tiers des communes y ont une part nulle).\n")

    # ------------------------------------------------------------------ 4. corrélations
    A("## 4. Liens entre les indicateurs (corrélation de rang de Spearman)\n")
    cc = ["opp3_motorisation_offre", "opp3_motorisation_offre_1km", "opp3_pop_desservie", "opp3_nb_arrets", "opp3_usage", "opp3_arret", "opp3_actuel", "V"]
    for titre, d in (("France métropolitaine", o), ("Corse (360 communes)", co)):
        A(f"**{titre}**\n")
        m = d[cc].corr("spearman")
        A(tab([""] + [COURT[c] for c in cc], [[COURT[a]] + [f(m.loc[a, b], 2) for b in cc] for a in cc]))
    A("Lecture : l'offre à 500 m et à 1 km se classent presque pareil ; l'offre garde de la ressemblance avec le nombre de lieux d'arrêt et avec l'Opp3 « arrêt », et peu avec l'Opp3 d'usage.\n")

    # ------------------------------------------------------------------ 5. Corse
    A("## 5. Les 360 communes corses\n")
    bins = [(-1, 0, "0 % (aucun habitant à moins de 500 m)"), (0, 25, "de 0 à 25 % (exclu)"), (25, 50, "de 25 à 50 % (exclu)"), (50, 90, "de 50 à 90 % (exclu)"), (90, 100.0001, "90 % et plus")]
    l = []
    for a, b, lib in bins:
        m = (co["part_500"] > a) & (co["part_500"] <= b) if a >= 0 else (co["part_500"] == 0)
        m1 = (co["part_1000"] > a) & (co["part_1000"] <= b) if a >= 0 else (co["part_1000"] == 0)
        l.append([lib, int(m.sum()), int(m1.sum()), int((m & co["arret_dans_commune"]).sum()), int((m & (co["opp3_usage"] - co["V"] > 50)).sum())])
    A(tab(["Part de la population desservie", "Communes (500 m)", "Communes (1 km)", "Dont avec un lieu d'arrêt sur la commune (500 m)", "Dont avec un usager des TC (500 m)"], l))
    cross = pd.crosstab(co["arret_dans_commune"].map({True: "lieu d'arrêt sur la commune", False: "pas de lieu d'arrêt sur la commune"}), pd.cut(co["part_500"], [-1, 0, 50, 100.0001], labels=["part nulle", "0 à 50 % (exclu)", "50 % et plus"]))
    A("**Lieu d'arrêt sur la commune × part desservie à 500 m**\n")
    A(tab([""] + list(cross.columns), [[i] + [int(x) for x in cross.loc[i]] for i in cross.index]))
    zero_arret = co[(co["part_500"] == 0) & co["arret_dans_commune"]].sort_values("nom")
    voisin = co[(co["part_500"] > 0) & ~co["arret_dans_commune"]].sort_values("part_500", ascending=False)
    A(f"- **{len(zero_arret)} communes ont un lieu d'arrêt mais aucun habitant à moins de 500 m** (l'arrêt est éloigné du village, sur la route) : {', '.join(zero_arret['nom'])}.")
    A(f"- **{len(voisin)} communes n'ont pas de lieu d'arrêt mais une partie de leur population est à moins de 500 m de celui d'une commune voisine** (les plus fortes parts : {', '.join(f'{r.nom} {f(r.part_500, 0)} %' for r in voisin.head(10).itertuples())}).\n")
    D["corse"] = {"arret_sans_pop": zero_arret["nom"].tolist(), "pop_sans_arret": voisin["nom"].tolist()}

    A("### 5.1 Les communes dont le rang bouge le plus\n")
    A("Rang parmi les 360 communes (1 = valeur la plus haute) de l'offre à 500 m, comparé à celui de l'Opp3 d'usage et de l'Opp3 « arrêt ». Un grand écart de rang signale une commune que le choix de la définition déplace beaucoup.\n")
    for ref, nomref in (("opp3_usage", "usage"), ("opp3_arret", "arrêt")):
        r_ref = co[ref].rank(ascending=False, method="min")
        r_off = co[P].rank(ascending=False, method="min")
        co["ecart_" + ref] = r_ref - r_off          # >0 : mieux classée avec l'offre
        d = co.sort_values("ecart_" + ref)
        mont = d.tail(8).iloc[::-1]
        desc = d.head(8)
        def lg(r):
            return [r.nom, int(r_ref[r.Index]), int(r_off[r.Index]), f(r.V, 0), f(r.part_500, 0) + " %", int(r.nb_lieux), "oui" if r.opp3_usage - r.V > 50 else "non"]
        A(f"**Mieux classées avec l'offre qu'avec l'Opp3 « {nomref} »** (écarts les plus forts)\n")
        A(tab(["Commune", f"Rang {nomref}", "Rang offre", "V (%)", "Part desservie 500 m", "Lieux d'arrêt", "Usager des TC"], [lg(r) for r in mont.itertuples()]))
        A(f"**Moins bien classées avec l'offre qu'avec l'Opp3 « {nomref} »**\n")
        A(tab(["Commune", f"Rang {nomref}", "Rang offre", "V (%)", "Part desservie 500 m", "Lieux d'arrêt", "Usager des TC"], [lg(r) for r in desc.itertuples()]))
        D["corse"]["rang_" + ref] = {"monte": mont["nom"].tolist(), "descend": desc["nom"].tolist()}
    A("(Les rangs sont des rangs « ex aequo au meilleur » : beaucoup de communes ont la même valeur d'usage ou d'arrêt, donc le même rang ; l'écart exagère un peu les mouvements.)\n")

    A("### 5.2 Les grandes communes et les communes à suivre\n")
    suivre = ["Ajaccio", "Bastia", "Porto-Vecchio", "Île-Rousse", "Corte", "Calvi", "Bonifacio", "Sartène", "Propriano", "Ghisonaccia", "Cervione", "Aléria"]
    sel = co[co["nom"].isin(suivre)].set_index("nom").reindex([s for s in suivre if s in set(co["nom"])])
    A(tab(["Commune", "Lieux d'arrêt", "Part 500 m", "Part 1 km", "V (%)", "Offre 500 m", "Usage", "Arrêt", "Pop. carreaux"],
          [[nm, int(r.nb_lieux), f(r.part_500, 1) + " %", f(r.part_1000, 1) + " %", f(r.V, 1), f(r[P], 1), f(r.opp3_usage, 1), f(r.opp3_arret, 1), mil(round(r.pop_carreaux))] for nm, r in sel.iterrows()]))

    A("### 5.3 500 m ou 1 km\n")
    d500, d1k = co["part_500"], co["part_1000"]
    A(f"Le rang corse de l'offre est quasi identique à 500 m et 1 km (ρ = {f(rho('opp3_motorisation_offre', 'opp3_motorisation_offre_1km', co), 3)}). Mais le seuil change la lecture : {int((d500 < 50).sum())} communes ont moins de 50 % de leur population desservie à 500 m, "
      f"{int((d1k < 50).sum())} à 1 km ; {int(((d500 == 0) & (d1k > 0)).sum())} communes passent d'une part nulle à une part positive en doublant le rayon, et {int((d1k == 0).sum())} restent à zéro.\n")

    # ------------------------------------------------------------------ 6. limites
    A("## 6. Limites\n")
    A("- **Un lieu d'arrêt n'est pas un service** : la part desservie est calculée sur la présence d'un arrêt, sans fréquence ni horaires. Les arrêts sans aucune course (170 des 554 arrêts déclarés à Ajaccio) comptent comme les autres. Le niveau de desserte est mis de côté (GTFS Haute-Corse inaccessible, train à calendrier par semaines isolées).")
    A("- **Distance à vol d'oiseau**, pas de distance à pied par le réseau routier ni de dénivelé : en Corse, un arrêt à 400 m à vol d'oiseau peut être à 15 minutes de marche.")
    A("- **Centre du carreau** : un carreau de 200 m est entier « desservi » ou non selon son centre ; l'erreur sur la distance est d'au plus 141 m. La population des carreaux de la grille est celle de 2021 (Filosofi) et couvre les ménages fiscaux ; les lieux d'arrêt datent de janvier 2026 (export) et 2026 (fichiers Corse).")
    A("- **Carreaux confidentiels** : la grille diffusée regroupe ou masque les carreaux très peu peuplés ; une très petite commune peut avoir une part calculée sur quelques habitants (le tableau 5.2 donne la population des carreaux).")
    A("- **Rattachement des carreaux** : le centre d'un carreau est affecté à la commune qui le contient (contours simplifiés à 100 m) ; un carreau à cheval sur deux communes est attribué en entier à l'une d'elles.")
    A("- **Lieux d'arrêt hors Corse** : les flux scolaires, saisonniers, maritimes, aériens et d'autocars sont retirés par le nom du flux (liste de `diagnostic_arrets.py`) ; les réseaux de transport à la demande et ceux qui ne publient pas de GTFS restent invisibles.")
    A(f"- **Sans population diffusée** : {sans_pop_f} communes de métropole (aucune en Corse).\n")

    A("## 7. Fichiers\n")
    A("- Dépôt (branche `electre_tri_opp3_offre`) : `Code/Python/opp3_offre.py` (construction), `Code/Python/rapport_opp3_offre.py` (ce rapport), `Données/electre_tri/opp3_offre_indicateurs.json` (statistiques et fiche par commune corse), `Données/electre_tri/diagnostic_opp3_offre.json`, `tests/python/test_15_opp3_offre.py`.")
    A("- Hors dépôt : `C:/These/Données2/arrets_transport/opp3_offre_communes.parquet` (les 34 740 communes de métropole). Sources : voir `PROVENANCE.txt` du même dossier et la grille Filosofi 200 m (`C:/These/Données2/medianes_france/4g/`).")
    A("- **Pas encore fait** (partie B) : configurations d'ELECTRE TRI avec ces variantes, poids de Betti recalculés, calibrage de λ, onglet.\n")

    texte = "\n".join(md)
    SORTIE_MD.write_text(texte, encoding="utf-8")
    SORTIE_JSON.write_text(json.dumps({"statistiques_france": st, "statistiques_corse": stc, "seuils_p20_50_80": sep, **D}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit", SORTIE_MD)
    if sortie_html:
        corps, sommaire = ru.md_vers_html(texte)
        toc = "".join(f'<li><a href="#{a}">{ru.html.escape(t)}</a></li>' for a, t in sommaire)
        page = (ru.PAGE.replace("Opp3 : usage ou arrêt", "Opp3 : offre de transport").replace("rapport_opp3_usage_arret.py", "rapport_opp3_offre.py").replace("electre_tri_opp3_arrets", "electre_tri_opp3_offre")
                .replace("__TOC__", toc).replace("__CORPS__", corps))
        open(sortie_html, "w", encoding="utf-8").write(page)
        print("écrit", sortie_html)


if __name__ == "__main__":
    sys.exit(main())

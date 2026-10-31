"""Écrit Données/electre_tri/diagnostic_arrets.md (phase 1 du chantier Opp3 « arrêts ») à partir de diagnostic_arrets.json, apercu_departs_corse.json et analyse_versions.json.

Usage : python rapport_diagnostic_arrets.py
"""
import json
import sys

import construire_electre_tri as ce

sys.stdout.reconfigure(encoding="utf-8")


def pct(x, d=1):
    return f"{100 * x:.{d}f}".replace(".", ",") + " %"


def n(x):
    return f"{x:,}".replace(",", " ")


def mo(x):
    return f"{x / 1e6:,.0f}".replace(",", " ") + " Mo"


def tableau(entetes, lignes):
    out = ["| " + " | ".join(entetes) + " |", "|" + "|".join("---" for _ in entetes) + "|"]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in lignes]
    return "\n".join(out) + "\n"


def main():
    R = json.loads((ce.DONNEES / "diagnostic_arrets.json").read_text(encoding="utf-8"))
    A = json.loads((ce.DONNEES / "apercu_departs_corse.json").read_text(encoding="utf-8"))
    V = R["versions_corse"]
    nat, cor, dens, usage = R["national"], R["corse"], R["densite"]["lignes"], R["usage_national"]
    b = R["export"]["bilan"]
    cx = R["croisement"]
    ex = cx["export"]["effectifs"]
    pl = cx["export_plus_flux_manquants"]["effectifs"]
    ds = cx["actuel_desservis"]["effectifs"]
    fz = R["faisabilite"]
    n_usagers = R["usagers_tc"]
    rural67 = sum(l["dont_corse"] for l in dens if l["niveau"] >= 6)
    rural67_arret = sum(l["corse_avec_arret"] for l in dens if l["niveau"] >= 6)
    flux_g = {g["flux"]: g for g in R["gtfs_corse_telecharges"]}
    muv = flux_g["muvitarra_capa"]
    non_locaux = len(nat["flux_non_locaux_titres"])
    w = []
    w.append("# Diagnostic : un bonus « au moins un arrêt » pour Opp3 (phase 1)\n")
    w.append("Phase 1 du chantier de variantes d'Opp3 (branche `electre_tri_opp3_arrets`). Rien n'a été modifié dans l'indice ni dans les configurations d'ELECTRE TRI ; "
             "aucune variante d'Opp3 n'est construite à ce stade. Chiffres produits par `Code/Python/diagnostic_arrets.py` (et les scripts cités), lisibles dans `diagnostic_arrets.json`.\n")

    # ------------------------------------------------------------------ résumé
    w.append("## Résumé\n")
    r = []
    r.append(f"- **Présence d'un arrêt, France** : {n(nat['toutes']['avec_arret'])} communes sur {n(nat['toutes']['communes'])} ({pct(nat['toutes']['part'])}) ont au moins un arrêt ou une gare dans l'export du 13 janvier 2026 "
             f"({pct(nat['hors_flux_non_locaux']['part'])} sans les flux scolaires purs, saisonniers, maritimes, aériens et d'autocars longue distance). C'est bien en dessous de 85 % : la variante **n'est pas quasi constante** au niveau national. "
             f"Le bonus actuel (au moins un actif en transports en commun) est plus répandu : {pct(usage['part'])}.")
    r.append(f"- **Mais la variation suit la densité** : de {pct(dens[0]['part'], 0)} dans les grands centres urbains à {pct(dens[-1]['part'], 0)} dans le rural à habitat très dispersé (grille de densité 2025, 7 niveaux).")
    r.append(f"- **Corse** : {cor['toutes']['avec_arret']} communes sur 360 ({pct(cor['toutes']['part'])}) ont un arrêt dans l'export, contre {n_usagers} ({pct(n_usagers / 360)}) avec au moins un usager. "
             f"L'export ne contient ni le réseau urbain de Bastia (Via Bastia) ni les chemins de fer de la Corse ; avec ces deux flux, {pl['usager_et_arret'] + pl['arret_sans_usager']} communes ({pct((pl['usager_et_arret'] + pl['arret_sans_usager']) / 360)}). "
             "Les bus urbains d'Ajaccio, de Porto-Vecchio et de l'Île-Rousse et les lignes interurbaines de Corse-du-Sud y sont ; les lignes de Haute-Corse y sont aussi, mais ce flux a disparu du Point d'accès national.")
    r.append(f"- **Croisement des 360 communes** (export) : {ex['usager_et_arret']} avec usager et arrêt ; {ex['usager_sans_arret']} avec usager sans arrêt ; {ex['arret_sans_usager']} avec arrêt sans usager ; {ex['ni_l_un_ni_l_autre']} ni l'un ni l'autre. "
             "Les deux définitions ne se recouvrent donc que pour moins d'un quart des communes corses ayant l'un ou l'autre.")
    r.append(f"- **Un arrêt n'est pas un service** : {muv['arrets_declares'] - muv['arrets_desservis']} des {muv['arrets_declares']} arrêts déclarés par le réseau d'Ajaccio n'ont aucune course ; une commune peut n'avoir qu'un arrêt desservi quelques fois par semaine.")
    r.append(f"- **Niveau de desserte** : faisable à l'échelle nationale (~{fz['ressources_gtfs_metropole']} flux GTFS, ~{mo(fz['taille_totale_connue_octets'])} pour ceux dont la taille est connue, quelques dizaines de minutes de calcul), "
             "à condition de remonter dans l'historique du Point d'accès national pour un jour de référence passé et de dédoublonner les flux qui se recouvrent. En Corse, sur les huit réseaux routiers ou ferrés dont on a le fichier, six ont un calendrier couvrant un mardi de mars 2026 (dont Via Bastia avec une version déposée après le jour) "
             "et sept un mardi de juillet 2026 (section 5) ; les chemins de fer de la Corse ne publient que des semaines isolées, et le fichier de la Haute-Corse est inaccessible.")
    r.append("- **Recommandation** (section 6) : garder « au moins un arrêt » comme variante de sensibilité, avec ses limites ; privilégier un seuil de départs (ordre de grandeur : 4 départs par jour ouvré, soit deux allers-retours), "
             "à tester avec 2 et 8, sur un mardi hors vacances ; décisions à valider listées en section 7.")
    w.append("\n".join(r) + "\n")

    # ------------------------------------------------------------------ 1
    w.append("## 1. Données et méthode\n")
    w.append(f"- **Fichier** : « Arrêts de transport en France », Point d'accès national (https://transport.data.gouv.fr/datasets/arrets-de-transport-en-france), dernier export disponible : **13 janvier 2026** "
             f"(ressource 81333, {n(b['lignes'])} lignes ; exports précédents : 4 octobre 2023, 1er février 2024, 9 septembre 2025). Téléchargé le 31 octobre 2026 ; stocké hors dépôt dans `C:/These/Données2/arrets_transport/` avec sa provenance (`PROVENANCE.txt`). "
             "Le fichier agrège les arrêts (stops.txt) de tous les flux GTFS référencés, sans dédoublonnage et sans horaires.")
    w.append(f"- **Arrêts gardés** : `location_type` 0 (arrêt) ou 1 (gare) : {n(b['gardees_type'])} lignes sur {n(b['lignes'])} ({n(b['par_location_type'].get('2', 0))} entrées/sorties écartées ; il n'y a ni nœud générique, ni valeur vide dans cet export). "
             f"Dans l'emprise de la France métropolitaine : {n(b['dans_emprise_metropole'])}.")
    w.append(f"- **Rattachement à la commune** : contours communaux déjà utilisés pour les indicateurs nationaux (`communes-100m.geojson.gz`, {n(b['communes_metropole'])} communes, métropole). Un arrêt hors de tous les contours (simplifiés à 100 m) est rattaché à la commune la plus proche s'il en est à moins de 150 m "
             f"({n(b['rattaches_par_proximite'])} arrêts) ; les {n(b['ecartes_hors_france'])} autres (étranger, mer, coordonnées aberrantes) sont écartés. Les parts sont calculées sur les **{n(nat['toutes']['communes'])} communes du calibrage** "
             f"(celles qui ont les 10 indicateurs), dont les 360 communes corses ; {n(b['communes_metropole'] - nat['toutes']['communes'])} contours communaux ne sont pas dans le calibrage (communes incomplètes ou fusionnées).")
    w.append(f"- **Dédoublonnage** : les arrêts à moins de 30 m l'un de l'autre sont regroupés (composantes connexes) : {n(b['groupes_30m'])} lieux distincts pour {n(b['dans_emprise_metropole'] - b['ecartes_hors_france'])} lignes rattachées à une commune (un même arrêt figure dans plusieurs flux et dans les deux sens). "
             "Ce regroupement sert aux comptages d'arrêts ; la présence d'« au moins un arrêt » n'en dépend pas.\n")

    # ------------------------------------------------------------------ 2
    w.append("## 2. Part des communes qui ont au moins un arrêt\n")
    w.append(tableau(["Ensemble", "Communes", "Avec au moins un arrêt", "Part"],
                     [["France métropolitaine (calibrage)", n(nat['toutes']['communes']), n(nat['toutes']['avec_arret']), pct(nat['toutes']['part'])],
                      ["  idem, sans flux scolaires purs / saisonniers / maritimes / aériens / longue distance", n(nat['toutes']['communes']), n(nat['hors_flux_non_locaux']['avec_arret']), pct(nat['hors_flux_non_locaux']['part'])],
                      ["Métropole hors Corse", n(R['metropole_hors_corse']['toutes']['communes']), n(R['metropole_hors_corse']['toutes']['avec_arret']), pct(R['metropole_hors_corse']['toutes']['part'])],
                      ["Corse", 360, cor['toutes']['avec_arret'], pct(cor['toutes']['part'])],
                      ["Pour comparaison : au moins un actif en transports en commun (bonus actuel), France", n(nat['toutes']['communes']), n(usage['avec_usager']), pct(usage['part'])],
                      ["  idem, Corse", 360, n_usagers, pct(n_usagers / 360)]]))
    w.append(f"Le critère est loin d'être constant : {pct(1 - nat['toutes']['part'])} des communes de métropole n'ont aucun arrêt dans l'export. Seuil sur le nombre de lieux distincts (regroupement à 30 m) : "
             + ", ".join(f"au moins {k} : {pct(nat['groupes_30m'][k], 0)}" for k in ("1", "2", "3", "5", "10", "20")) + f" des communes de France (Corse : " + ", ".join(f"{k} : {pct(cor['groupes_30m'][k], 0)}" for k in ("1", "2", "3", "5", "10")) + ").\n")
    w.append("### Par classe de densité (grille communale de densité INSEE 2025, 7 niveaux)\n")
    w.append("Fichier INSEE téléchargé le 31 octobre 2026 (https://www.insee.fr/fr/information/8571524, géographie au 1er janvier 2025, hors dépôt) ; toutes les communes du calibrage y ont une classe.\n")
    w.append(tableau(["Niveau", "Libellé", "Communes", "Avec un arrêt", "Part", "Avec un usager des TC", "Usager sans arrêt", "Arrêt sans usager", "Dont en Corse (avec arrêt)"],
                     [[l['niveau'], l['libelle'], n(l['communes']), n(l['avec_arret']), pct(l['part']), pct(l['part_usager']), n(l['usager_sans_arret']), n(l['arret_sans_usager']), f"{l['dont_corse']} ({l['corse_avec_arret']})"] for l in dens]))
    w.append(f"En 3 niveaux : " + " ; ".join(f"{l['libelle']} {pct(l['part'], 0)} ({n(l['avec_arret'])} / {n(l['communes'])})" for l in R['densite3']) + ".\n")
    w.append(f"Lecture : de 89 % à 99 % des communes ont un arrêt dans les niveaux 1 à 5, 60 % dans le niveau 6 et 28 % dans le niveau 7. La variable sépare donc surtout le rural dispersé du reste. "
             f"{rural67} des 360 communes corses ({pct(rural67 / 360, 0)}) sont dans les niveaux 6 et 7 (France : {pct((dens[-1]['communes'] + dens[-2]['communes']) / nat['toutes']['communes'], 0)}) ; "
             f"{rural67_arret} d'entre elles ont un arrêt ({pct(rural67_arret / rural67, 0)}).\n")

    # ------------------------------------------------------------------ 3
    w.append("## 3. Les flux GTFS qui ont des arrêts en Corse\n")
    w.append("### 3.1 Flux présents dans l'export du 13 janvier 2026\n")
    lignes = []
    for f in R["flux_corse_export"]:
        v = f["validite_pan_actuel"]
        etat = "en ligne (validité " + " → ".join(x or "?" for x in v) + ")" if f["dans_pan_actuel"] else "plus en ligne sous cet identifiant"
        lignes.append([f["reseau"], f["exploitant"] if len(f["exploitant"]) < 45 else "agrégat de plusieurs réseaux", f["resource_id"], f["arrets"], f["communes"], etat])
    w.append(tableau(["Réseau (jeu de données)", "Exploitant", "Ressource", "Arrêts (lignes)", "Communes corses", "État sur le PAN au 31/10/2026"], lignes))
    w.append("- Les deux lignes « Aéroport de Figari » viennent de l'agrégat des Pays de la Loire (un arrêt d'aéroport) ; les cinq arrêts BlaBlaCar Bus et les deux flux maritimes (Corsica Ferries, Vignola - Girolata) sont des arrêts de liaisons longue distance ou maritimes, pas de transport local.")
    w.append("- **Réseau urbain d'Ajaccio** (Muvitarra, CA du Pays Ajaccien) : présent (ressource 8645 de l'export, remplacée depuis par la ressource 83836 ; "
             f"la version actuelle déclare {muv['arrets_declares']} arrêts dont {muv['arrets_declares'] - muv['arrets_desservis']} sans aucune course).")
    w.append("- **Réseau urbain de Bastia** (Via Bastia, CA de Bastia, ressource 83962) : **absent de l'export** alors que le flux existe sur le PAN depuis octobre 2022. Bastia n'a dans l'export que "
             f"{R['communes_cles']['Bastia']['arrets']} arrêts (lignes interurbaines, un port, un arrêt BlaBlaCar). Avec le fichier actuel de Via Bastia, {flux_g['via_bastia']['communes_arrets']} communes du Bastiais ont des arrêts.")
    w.append(f"- **Chemins de fer de la Corse** (ressource 83882) : **absent de l'export** (jeu de données publié ou rafraîchi après janvier 2026). Son fichier actuel déclare {flux_g['chemins_de_fer_corse']['arrets_declares']} arrêts dans {flux_g['chemins_de_fer_corse']['communes_arrets']} communes.")
    w.append("- **Lignes interurbaines** : Via Strada (Corse-du-Sud, 76 communes) et « Lignes privées Corse » (Haute-Corse, 74 communes) sont dans l'export. Ce second flux n'existe plus dans l'API du PAN au 31 octobre 2026 "
             "(la ressource 82994 répond 404) : ses arrêts sont donc connus par l'export seulement, et son calendrier n'a pas pu être vérifié.")
    w.append("- Réseaux urbains périphériques présents : A Berlina (Sud Corse, 8 communes), A Balanina (Île-Rousse - Balagne, 20 communes), A Citadina (Porto-Vecchio, 1 commune).\n")
    w.append("### 3.2 Communes à suivre\n")
    cl = [[nom, v["code"], v["arrets"], v["groupes_30m"], "; ".join(f"{k.replace('Réseau ', '')} ({c})" for k, c in v["flux"].items())] for nom, v in R["communes_cles"].items()]
    w.append(tableau(["Commune", "Code", "Arrêts (lignes)", "Lieux à 30 m", "Flux (nombre de lignes d'arrêts)"], cl))
    w.append("### 3.3 Flux dont le nom évoque un transport scolaire ou saisonnier\n")
    sais = [f for f in R["flux_corse_export"] if f["nom_evoque_scolaire_saisonnier"]]
    w.append("- Dans l'export, aucun flux corse n'a de nom évoquant le scolaire ou le saisonnier." if not sais else "- " + ", ".join(f["reseau"] for f in sais))
    absents = R["flux_corse_pan_absents_export"]
    w.append("- Flux corses du PAN **absents de l'export** : " + " ; ".join(f"{a['reseau']} (validité {a['validite'][0]} → {a['validite'][1]})" for a in absents) + ". "
             "Le seul à nom saisonnier est la **navette estivale Corte - vallée de la Restonica** (1er mai - 30 septembre).")
    lig = flux_g["via_bastia"]["lignes_evoquant_scolaire_ou_saisonnier"]
    w.append(f"- Dans le fichier Via Bastia, {len(lig)} lignes portent un nom de navette ou de ligne « Scola » (lignes scolaires vers les collèges de Bastia, navettes de quartier), mêlées au réseau urbain. Un tri par nom de ligne serait donc nécessaire pour un indicateur de desserte.\n")

    # ------------------------------------------------------------------ 4
    w.append("## 4. Croisement usage / arrêt pour les 360 communes corses\n")
    w.append("« Usage » = au moins un actif de la commune va travailler en transports en commun (recensement 2023, bonus actuel d'Opp3, `sous_composantes.json`). « Arrêt » = au moins un arrêt ou une gare rattaché à la commune.\n")
    w.append(tableau(["", "Arrêt", "Pas d'arrêt", "Total"],
                     [["Usage", ex['usager_et_arret'], ex['usager_sans_arret'], n_usagers], ["Pas d'usage", ex['arret_sans_usager'], ex['ni_l_un_ni_l_autre'], 360 - n_usagers],
                      ["Total", ex['usager_et_arret'] + ex['arret_sans_usager'], ex['usager_sans_arret'] + ex['ni_l_un_ni_l_autre'], 360]]))
    w.append("Trois variantes de la colonne « arrêt » :\n")
    w.append(tableau(["Source des arrêts", "Communes avec arrêt", "Usage et arrêt", "Usage sans arrêt", "Arrêt sans usage", "Ni l'un ni l'autre"],
                     [["Export du 13 janvier 2026 (référence)", cx["export"]["avec_arret"], ex['usager_et_arret'], ex['usager_sans_arret'], ex['arret_sans_usager'], ex['ni_l_un_ni_l_autre']],
                      ["Export + fichiers actuels des 4 flux manquants (chemins de fer, Via Bastia, navette de Corte, Corsica Linea)", cx["export_plus_flux_manquants"]["avec_arret"], pl['usager_et_arret'], pl['usager_sans_arret'], pl['arret_sans_usager'], pl['ni_l_un_ni_l_autre']],
                      ["Fichiers actuels, arrêts réellement desservis seulement (+ arrêts de l'export pour la Haute-Corse)", cx["actuel_desservis"]["avec_arret"], ds['usager_et_arret'], ds['usager_sans_arret'], ds['arret_sans_usager'], ds['ni_l_un_ni_l_autre']]]))
    w.append(f"Dans la comparaison nationale (communes du calibrage), les quatre cases sont : usage et arrêt {n(usage['croisement']['usager_et_arret'])} ; usage sans arrêt {n(usage['croisement']['usager_sans_arret'])} ; arrêt sans usage {n(usage['croisement']['arret_sans_usager'])} ; ni l'un ni l'autre {n(usage['croisement']['ni_l_un_ni_l_autre'])}. "
             "Il y a donc en France 3,4 fois plus de communes « usage sans arrêt » que « arrêt sans usage » (deux fois plus en Corse).\n")
    c = cx["export"]["communes"]
    w.append(f"**Communes corses avec un arrêt mais sans usager ({len(c['arret_sans_usager'])})** : " + ", ".join(c["arret_sans_usager"]) + ".\n")
    flux_su = R["arret_sans_usager_flux"]
    seul_interurbain = sum(1 for v in flux_su.values() if all("interurbain" in x for x in v))
    w.append(f"Pour {seul_interurbain} de ces {len(flux_su)} communes, les arrêts viennent uniquement des lignes interurbaines (Via Strada, Haute-Corse) ; ce sont de petites communes sur un axe desservi par ces lignes.\n")
    w.append(f"**Communes corses avec un usager mais sans arrêt ({len(c['usager_sans_arret'])})** : " + ", ".join(c["usager_sans_arret"]) + ".\n")
    w.append("Ces dernières ont au moins un actif qui déclare aller travailler en transports en commun : il prend soit un arrêt de la commune voisine, soit un service qui n'est pas dans un flux GTFS publié (transport à la demande, ramassage scolaire ouvert, navette de l'employeur), soit "
             "le déclare sans que la commune ait d'arrêt. Dans le recensement, un seul actif suffit à déclencher le drapeau d'usage, ce qui le rend fragile dans les très petites communes.\n")
    w.append(f"Les {len(c['ni_l_un_ni_l_autre'])} communes sans usager ni arrêt sont listées dans `diagnostic_arrets.json` (clé `croisement.export.communes.ni_l_un_ni_l_autre`).\n")

    # ------------------------------------------------------------------ 5
    w.append("## 5. Faisabilité d'un indicateur de niveau de desserte (non calculé)\n")
    w.append("### 5.1 À l'échelle nationale\n")
    w.append(f"- **Flux** : {fz['ressources_gtfs']} ressources GTFS disponibles sur le Point d'accès national (jeux de données de type transport public), dont {fz['ressources_gtfs_metropole']} hors outre-mer, "
             f"réparties dans {fz['jeux_de_donnees_metropole']} jeux de données ; modes déclarés : bus {fz['modes']['bus']}, tramway {fz['modes']['tramway']}, rail {fz['modes']['rail']}, ferry {fz['modes']['ferry']}, autocar {fz['modes']['coach']}, métro {fz['modes']['subway']}, autres.")
    w.append(f"- **Volume** : {mo(fz['taille_totale_connue_octets'])} (compressé) pour les {fz['avec_taille_connue']} flux dont la taille est connue (API du PAN, complétée par des requêtes HEAD) ; {fz['sans_taille']} flux sans taille connue ; médiane {n(round(fz['taille_mediane_octets'] / 1e3))} ko, plus gros fichier {mo(fz['taille_max_octets'])}. "
             "Ordre de grandeur : 2 Go à télécharger.")
    w.append(f"- **Temps de traitement (estimation)** : sur les flux corses, un fichier compressé contient environ {fz['stop_times_par_mo_zip_corse'] / 1000:.0f} 000 passages (lignes de `stop_times.txt`) par Mo, soit de l'ordre de {fz['taille_totale_connue_octets'] / 1e6 * fz['stop_times_par_mo_zip_corse'] / 1e6:.0f} millions de lignes pour la France ; "
             f"la lecture brute de ces lignes se fait à {str(round(fz['lecture_lignes_par_s'] / 1e6, 1)).replace('.', ',')} million de lignes par seconde sur cette machine, et la lecture avec analyse (pandas) à quelques centaines de milliers. Compter les départs par arrêt un jour donné "
             "(calendriers, jointure course - arrêt, rattachement des ~600 000 arrêts aux communes, mesuré à 10 s) devrait prendre **quelques dizaines de minutes à une heure** une fois les fichiers téléchargés (téléchargement : quelques minutes). L'essentiel de l'effort n'est pas le calcul.")
    w.append("- **Difficultés réelles** : (1) le PAN ne garde en ligne que la version courante de chaque flux, valable en général de quelques semaines à un an ; pour un jour passé il faut passer par l'historique des ressources (disponible via l'API, "
             "versions horodatées) ; (2) la couverture dépend du jour choisi : parmi les flux métropolitains, "
             + ", ".join(f"{v} valides {k}" for k, v in fz['couverture_du_jour'].items()) + " (le PAN publie surtout le court terme) ; "
             "(3) les agrégats régionaux (Grand Est, Auvergne-Rhône-Alpes, Pays de la Loire, Centre-Val de Loire, Bretagne, Normandie) recoupent les flux de leurs réseaux d'origine : sans dédoublonnage des courses, les départs seraient comptés deux fois ; "
             "(4) les flux scolaires, saisonniers, maritimes et d'autocars longue distance doivent être triés ; (5) les territoires sans flux publié (transport à la demande, petites AOM) restent invisibles : l'absence de GTFS n'est pas l'absence de service.\n")
    w.append("### 5.2 Calendriers des flux corses\n")
    w.append("Jours de référence testés : **mardi 17 mars 2026** (hors vacances scolaires de toutes les zones, hors jour férié) et **mardi 21 juillet 2026** (été). Pour chaque flux, la version du fichier déposée sur le PAN la veille du jour ou avant (historique du PAN), "
             "puis, à défaut, les versions antérieures. Nombre de courses actives le jour, ou « non couvert ».\n")
    nom_aff = list(V)
    lignes = []
    for nom in nom_aff:
        v = V[nom]
        ligne = [nom]
        for j in ("mars 2026", "juillet 2026"):
            jj = v["jours"][j]
            if jj["version_qui_couvre"]:
                essai = next(e for e in jj["essais"] if e["version"] == jj["version_qui_couvre"])
                ligne.append(f"oui ({essai['courses_ce_jour']} courses ; version du {jj['version_qui_couvre']})")
            elif not jj["essais"]:
                ligne.append("aucune version déposée avant ce jour")
            else:
                ligne.append("**non couvert** (" + "; ".join(f"{e['version']} : {e['debut']} → {e['fin']}" for e in jj["essais"][:2]) + ")")
        lignes.append(ligne)
    w.append(tableau(["Flux", "Mardi 17 mars 2026", "Mardi 21 juillet 2026"], lignes))
    w.append("Lecture :\n")
    w.append("- Muvitarra (Ajaccio), Via Strada, A Berlina, A Balanina et A Citadina couvrent les deux jours. Via Mare et Corsica Ferries (maritimes) aussi, mais ne comptent pas comme transport local.")
    w.append("- **Via Bastia** : aucune version déposée avant le 17 mars 2026 ne couvre le jour (les fichiers de 2024-2025 s'arrêtent en août 2025) ; le fichier déposé le 27 mai 2026 a un calendrier commençant le 1er décembre 2025 et donne 525 courses ce mardi de mars : utilisable, mais déposé après le jour.")
    w.append("- **Chemins de fer de la Corse** : chaque version publie une semaine ou quelques semaines (3-9 mars 2026, 25 février - 2 mars, 4-16 novembre 2025…). Aucun calendrier publié ne couvre le 17 mars ni le 21 juillet 2026 : le calendrier du train n'est pas reconstituable sur le PAN pour ces jours.")
    w.append("- **Navette estivale Corte - Restonica** : couvre juillet, pas mars, comme son nom l'indique (1er mai - 30 septembre).")
    w.append("- **Lignes privées de Haute-Corse** : fichier inaccessible, calendrier non vérifié.")
    w.append("- **Corsica Linea** : historique commençant en septembre 2026.\n")
    w.append("### 5.3 Ordre de grandeur des départs en Corse (aperçu, pas l'indicateur)\n")
    w.append("Départs approximés par les passages de courses actives à chaque arrêt hors terminus, additionnés par commune, pour les réseaux routiers et ferrés dont un fichier couvre le jour ; liaisons maritimes écartées. "
             f"Mars : {', '.join(A['mars 2026']['reseaux_sans_fichier_ce_jour'])} non comptés ; la Haute-Corse n'est comptée ni en mars ni en juillet. Juillet : {', '.join(A['juillet 2026']['reseaux_sans_fichier_ce_jour'])} non compté.\n")
    s = ["1", "2", "4", "6", "10", "20"]
    w.append(tableau(["Jour", "Communes avec au moins 1", "2", "4", "6", "10", "20", "Médiane (communes desservies)", "Maximum"],
                     [[k.capitalize(), *[A[k]["communes_avec_au_moins"][x] for x in s], str(A[k]["mediane_parmi_communes_desservies"]).replace('.0', '').replace('.', ','), f"{A[k]['maximum']['commune']} ({A[k]['maximum']['departs']})"] for k in ("mars 2026", "juillet 2026")]))
    w.append("Ces nombres sont des planchers : les lignes de Haute-Corse (74 communes avec arrêt dans l'export) et le train manquent. Ils ne permettent donc pas encore de dire quelle part des 135 communes à arrêt est peu desservie ; ils montrent seulement que la médiane des communes desservies est de quelques départs par jour, et que le choix du seuil (2, 4, 10) change fortement le nombre de communes retenues.\n")

    # ------------------------------------------------------------------ 6
    w.append("## 6. Recommandation\n")
    w.append(f"**1. « Au moins un arrêt » discrimine assez au niveau national, mais mal en Corse.** Avec {pct(nat['toutes']['part'])} de communes dotées (et non plus de 85 %), la variable n'est pas quasi constante en France, "
             f"et elle sépare mieux que le bonus d'usage ({pct(usage['part'])}). Mais cette séparation est presque entièrement celle du rural dispersé : 89 à 99 % de communes dotées dans les cinq premiers niveaux de densité, 60 % puis 28 % dans les deux derniers. "
             f"En Corse, où {pct(rural67 / 360, 0)} des communes sont dans ces deux niveaux, elle donne {pct(cor['toutes']['part'], 0)} de communes dotées (jusqu'à {pct((pl['usager_et_arret'] + pl['arret_sans_usager']) / 360, 0)} si l'on ajoute Via Bastia et les chemins de fer), "
             "et le bonus d'Opp3 serait attribué principalement aux villes et aux axes routiers desservis par les lignes interurbaines.")
    w.append("\n**2. Elle dépend de ce que les AOM publient.** L'export manque deux flux majeurs en Corse (Bastia, train) et un autre a disparu (Haute-Corse) ; en France, 25 % des communes qui ont un usager des transports en commun n'ont aucun arrêt connu "
             f"({n(usage['croisement']['usager_sans_arret'])} communes). Pour une capabilité « avoir accès à un transport en commun », l'absence de donnée publiée est confondue avec l'absence d'offre.")
    w.append("\n**3. Un arrêt n'est pas un service.** 31 % des arrêts du réseau d'Ajaccio n'ont aucune course ; avec « au moins un arrêt », le bonus est le même quelle que soit la fréquence de passage. "
             "La notion de capabilité (une offre qu'on peut effectivement saisir) plaide pour un seuil de desserte plutôt que pour la seule présence.")
    w.append("\n**4. Seuil raisonnable : de l'ordre de 4 départs par jour ouvré** (somme des départs des arrêts de la commune, tous sens confondus), soit deux allers-retours : un déplacement aller-retour dans la journée est possible avec un seul aller-retour, "
             "mais il en faut deux pour avoir un choix d'horaire et une desserte hors des heures de pointe. À tester avec 2 (un aller-retour) et 8 (desserte plus étoffée). "
             f"En Corse, un mardi de mars, {A['mars 2026']['communes_avec_au_moins']['2']} communes ont au moins 2 départs, {A['mars 2026']['communes_avec_au_moins']['4']} au moins 4 et {A['mars 2026']['communes_avec_au_moins']['10']} au moins 10 "
             f"(juillet : {A['juillet 2026']['communes_avec_au_moins']['2']}, {A['juillet 2026']['communes_avec_au_moins']['4']}, {A['juillet 2026']['communes_avec_au_moins']['10']}), avec les réserves de la section 5.3. "
             "La valeur définitive devrait être fixée à partir de la distribution nationale (communes avec arrêt), ce qui exige le calcul de la phase 2.")
    w.append("\n**5. Jour de référence.** Un mardi hors vacances (mars ou novembre) pour la variable principale ; le même calcul sur un mardi de juillet en sensibilité. En Corse, l'été change nettement l'offre (A Balanina passe de 4 à 68 courses ; la navette de Corte n'existe qu'en été) : "
             f"le nombre de communes avec au moins 4 départs passe de {A['mars 2026']['communes_avec_au_moins']['4']} (mars) à {A['juillet 2026']['communes_avec_au_moins']['4']} (juillet), donc le choix du jour change les classes des communes touristiques.")
    w.append("\n**6. Proposition pour la phase 2** : `opp3_usage` (indice d'origine) en référence ; `opp3_arret` retenue comme variante de sensibilité (avec ses limites ci-dessus), pas comme variante principale ; `opp3_desserte` avec N = 4 en variante centrale, N = 2 et N = 8 en sensibilité, "
             "calculée d'abord en Corse (où tous les flux utiles sont petits) puis, si les résultats le justifient, étendue à la France pour recalculer les percentiles nationaux (cette extension est la seule partie lourde).\n")

    # ------------------------------------------------------------------ 7
    w.append("## 7. Limites et décisions à valider\n")
    w.append("- **Donnée inaccessible** : le fichier GTFS « Lignes privées Corse » (Haute-Corse, ressource 82994) n'est plus servi par le PAN (erreur 404, jeu de données retiré de l'API). Ses arrêts sont dans l'export, mais son calendrier est inconnu : "
             "la desserte de la Haute-Corse hors Bastia ne pourrait pas être calculée en phase 2 sans ce fichier. Si vous avez ce GTFS (ou son nouvel identifiant), merci de l'indiquer.")
    w.append("- **Âge de l'export** : le dernier export date du 13 janvier 2026, dix mois avant le téléchargement. Faut-il compléter la Corse avec les fichiers actuels (chemins de fer, Via Bastia) pour `opp3_arret`, ou s'en tenir à l'export seul pour l'homogénéité avec la France ? "
             f"Les chiffres de la section 4 donnent les deux : {cx['export']['avec_arret']} communes contre {cx['export_plus_flux_manquants']['avec_arret']}.")
    w.append("- **Flux à écarter** pour les comptages d'arrêts : scolaire pur, saisonnier, maritime, aérien, autocars longue distance ? L'écart est faible en France (de 61,9 % à 59,5 %) et nul en Corse sur l'export, mais il le serait plus pour les arrêts de la navette de Corte et de Via Bastia (lignes « Scola »).")
    w.append("- **Rattachement à la commune** : un arrêt compte pour la commune qui le contient ; un habitant dont l'arrêt le plus proche est dans la commune voisine n'est pas pris en compte (cohérent avec la définition de l'indice, à l'échelle communale).")
    w.append("- **Trois choix de la phase 2 à valider** : (a) retenir ou non `opp3_arret` ; (b) jour de référence (mardi de mars ou de novembre) ; (c) seuils N à tester (2, 4, 8 proposés).")
    w.append("- **Indice** : ni `script.js`, ni `data_scores_0_10.json`, ni les configurations d'ELECTRE TRI n'ont été touchés ; seuls des scripts et fichiers de diagnostic ont été ajoutés.\n")
    w.append("### Fichiers produits\n")
    w.append("- Dépôt (branche `electre_tri_opp3_arrets`) : `Code/Python/rattacher_arrets_communes.py`, `gtfs_corse.py`, `gtfs_corse_versions.py`, `taille_flux_gtfs_pan.py`, `diagnostic_arrets.py`, `apercu_departs_corse.py`, `rapport_diagnostic_arrets.py` ; "
             "`Données/electre_tri/diagnostic_arrets.json`, `apercu_departs_corse.json`, `diagnostic_arrets.md`.")
    w.append("- Hors dépôt (`C:/These/Données2/arrets_transport/`) : export des arrêts, grille de densité, liste des jeux de données du PAN, GTFS corses (actuels et versions historiques), `PROVENANCE.txt`, `gtfs_corse/SOURCES.txt`, `arrets_communes.parquet`.")
    (ce.DONNEES / "diagnostic_arrets.md").write_text("\n".join(w), encoding="utf-8")
    print("écrit diagnostic_arrets.md")


if __name__ == "__main__":
    main()

# Diagnostic : un bonus « au moins un arrêt » pour Opp3 (phase 1)

Phase 1 du chantier de variantes d'Opp3 (branche `electre_tri_opp3_arrets`). Rien n'a été modifié dans l'indice ni dans les configurations d'ELECTRE TRI ; aucune variante d'Opp3 n'est construite à ce stade. Chiffres produits par `Code/Python/diagnostic_arrets.py` (et les scripts cités), lisibles dans `diagnostic_arrets.json`.

## Résumé

- **Présence d'un arrêt, France** : 21 478 communes sur 34 689 (61,9 %) ont au moins un arrêt ou une gare dans l'export du 13 janvier 2026 (59,5 % sans les flux scolaires purs, saisonniers, maritimes, aériens et d'autocars longue distance). C'est bien en dessous de 85 % : la variante **n'est pas quasi constante** au niveau national. Le bonus actuel (au moins un actif en transports en commun) est plus répandu : 79,4 %.
- **Mais la variation suit la densité** : de 99 % dans les grands centres urbains à 28 % dans le rural à habitat très dispersé (grille de densité 2025, 7 niveaux).
- **Corse** : 135 communes sur 360 (37,5 %) ont un arrêt dans l'export, contre 181 (50,3 %) avec au moins un usager. L'export ne contient ni le réseau urbain de Bastia (Via Bastia) ni les chemins de fer de la Corse ; avec ces deux flux, 147 communes (40,8 %). Les bus urbains d'Ajaccio, de Porto-Vecchio et de l'Île-Rousse et les lignes interurbaines de Corse-du-Sud y sont ; les lignes de Haute-Corse y sont aussi, mais ce flux a disparu du Point d'accès national.
- **Croisement des 360 communes** (export) : 89 avec usager et arrêt ; 92 avec usager sans arrêt ; 46 avec arrêt sans usager ; 133 ni l'un ni l'autre. Les deux définitions ne se recouvrent donc que pour moins d'un quart des communes corses ayant l'un ou l'autre.
- **Un arrêt n'est pas un service** : 170 des 554 arrêts déclarés par le réseau d'Ajaccio n'ont aucune course ; une commune peut n'avoir qu'un arrêt desservi quelques fois par semaine.
- **Niveau de desserte** : faisable à l'échelle nationale (~561 flux GTFS, ~1 747 Mo pour ceux dont la taille est connue, quelques dizaines de minutes de calcul), à condition de remonter dans l'historique du Point d'accès national pour un jour de référence passé et de dédoublonner les flux qui se recouvrent. En Corse, sur les huit réseaux routiers ou ferrés dont on a le fichier, six ont un calendrier couvrant un mardi de mars 2026 (dont Via Bastia avec une version déposée après le jour) et sept un mardi de juillet 2026 (section 5) ; les chemins de fer de la Corse ne publient que des semaines isolées, et le fichier de la Haute-Corse est inaccessible.
- **Recommandation** (section 6) : garder « au moins un arrêt » comme variante de sensibilité, avec ses limites ; privilégier un seuil de départs (ordre de grandeur : 4 départs par jour ouvré, soit deux allers-retours), à tester avec 2 et 8, sur un mardi hors vacances ; décisions à valider listées en section 7.

## 1. Données et méthode

- **Fichier** : « Arrêts de transport en France », Point d'accès national (https://transport.data.gouv.fr/datasets/arrets-de-transport-en-france), dernier export disponible : **13 janvier 2026** (ressource 81333, 638 000 lignes ; exports précédents : 4 octobre 2023, 1er février 2024, 9 septembre 2025). Téléchargé le 31 octobre 2026 ; stocké hors dépôt dans `C:/These/Données2/arrets_transport/` avec sa provenance (`PROVENANCE.txt`). Le fichier agrège les arrêts (stops.txt) de tous les flux GTFS référencés, sans dédoublonnage et sans horaires.
- **Arrêts gardés** : `location_type` 0 (arrêt) ou 1 (gare) : 632 970 lignes sur 638 000 (5 030 entrées/sorties écartées ; il n'y a ni nœud générique, ni valeur vide dans cet export). Dans l'emprise de la France métropolitaine : 605 585.
- **Rattachement à la commune** : contours communaux déjà utilisés pour les indicateurs nationaux (`communes-100m.geojson.gz`, 34 941 communes, métropole). Un arrêt hors de tous les contours (simplifiés à 100 m) est rattaché à la commune la plus proche s'il en est à moins de 150 m (351 arrêts) ; les 1 819 autres (étranger, mer, coordonnées aberrantes) sont écartés. Les parts sont calculées sur les **34 689 communes du calibrage** (celles qui ont les 10 indicateurs), dont les 360 communes corses ; 252 contours communaux ne sont pas dans le calibrage (communes incomplètes ou fusionnées).
- **Dédoublonnage** : les arrêts à moins de 30 m l'un de l'autre sont regroupés (composantes connexes) : 196 773 lieux distincts pour 603 766 lignes rattachées à une commune (un même arrêt figure dans plusieurs flux et dans les deux sens). Ce regroupement sert aux comptages d'arrêts ; la présence d'« au moins un arrêt » n'en dépend pas.

## 2. Part des communes qui ont au moins un arrêt

| Ensemble | Communes | Avec au moins un arrêt | Part |
|---|---|---|---|
| France métropolitaine (calibrage) | 34 689 | 21 478 | 61,9 % |
|   idem, sans flux scolaires purs / saisonniers / maritimes / aériens / longue distance | 34 689 | 20 643 | 59,5 % |
| Métropole hors Corse | 34 329 | 21 343 | 62,2 % |
| Corse | 360 | 135 | 37,5 % |
| Pour comparaison : au moins un actif en transports en commun (bonus actuel), France | 34 689 | 27 557 | 79,4 % |
|   idem, Corse | 360 | 181 | 50,3 % |

Le critère est loin d'être constant : 38,1 % des communes de métropole n'ont aucun arrêt dans l'export. Seuil sur le nombre de lieux distincts (regroupement à 30 m) : au moins 1 : 62 %, au moins 2 : 44 %, au moins 3 : 34 %, au moins 5 : 22 %, au moins 10 : 11 %, au moins 20 : 6 % des communes de France (Corse : 1 : 38 %, 2 : 19 %, 3 : 11 %, 5 : 6 %, 10 : 2 %).

### Par classe de densité (grille communale de densité INSEE 2025, 7 niveaux)

Fichier INSEE téléchargé le 31 octobre 2026 (https://www.insee.fr/fr/information/8571524, géographie au 1er janvier 2025, hors dépôt) ; toutes les communes du calibrage y ont une classe.

| Niveau | Libellé | Communes | Avec un arrêt | Part | Avec un usager des TC | Usager sans arrêt | Arrêt sans usager | Dont en Corse (avec arrêt) |
|---|---|---|---|---|---|---|---|---|
| 1 | Grands centres urbains | 689 | 679 | 98,5 % | 100,0 % | 10 | 0 | 1 (1) |
| 2 | Centres urbains intermédiaires | 617 | 606 | 98,2 % | 100,0 % | 11 | 0 | 1 (1) |
| 3 | Petites villes | 932 | 870 | 93,3 % | 99,4 % | 59 | 3 | 6 (5) |
| 4 | Ceintures urbaines | 1 964 | 1 826 | 93,0 % | 99,8 % | 138 | 3 | 11 (6) |
| 5 | Bourgs ruraux | 5 036 | 4 483 | 89,0 % | 98,9 % | 537 | 37 | 25 (20) |
| 6 | Rural à habitat dispersé | 18 256 | 10 998 | 60,2 % | 79,6 % | 5 245 | 1 706 | 177 (79) |
| 7 | Rural à habitat très dispersé | 7 195 | 2 016 | 28,0 % | 53,4 % | 2 613 | 785 | 139 (23) |

En 3 niveaux : Urbain dense 99 % (679 / 689) ; Urbain intermédiaire 94 % (3 302 / 3 513) ; Rural 57 % (17 497 / 30 487).

Lecture : de 89 % à 99 % des communes ont un arrêt dans les niveaux 1 à 5, 60 % dans le niveau 6 et 28 % dans le niveau 7. La variable sépare donc surtout le rural dispersé du reste. 316 des 360 communes corses (88 %) sont dans les niveaux 6 et 7 (France : 73 %) ; 102 d'entre elles ont un arrêt (32 %).

## 3. Les flux GTFS qui ont des arrêts en Corse

### 3.1 Flux présents dans l'export du 13 janvier 2026

| Réseau (jeu de données) | Exploitant | Ressource | Arrêts (lignes) | Communes corses | État sur le PAN au 31/10/2026 |
|---|---|---|---|---|---|
| Réseau urbain Muvitarra | muvitarra | 8645 | 558 | 3 | plus en ligne sous cet identifiant |
| Réseau interurbain - Corse du Sud (2A) | Via Strada | 83200 | 321 | 76 | en ligne (validité 2024-10-19 → 2030-12-31) |
| Réseau interurbain - Haute Corse (2B) | Lignes privées Corse | 82994 | 206 | 74 | plus en ligne sous cet identifiant |
| Réseau urbain A Berlina | A Berlina | 82995 | 99 | 8 | en ligne (validité 2026-01-02 → 2030-12-31) |
| Réseau urbain A Balanina | A Balanina | 82997 | 99 | 20 | en ligne (validité 2024-09-11 → 2030-09-22) |
| Réseau urbain A Citadina | Transports Urbains Porto Vecchiais | 81252 | 51 | 1 | en ligne (validité 2026-10-01 → 2027-05-31) |
| Réseau maritime de Corse du Sud | Transport Maritime Vignola - Girolata | 82305 | 8 | 3 | en ligne (validité 2023-04-01 → 2026-09-30) |
| Réseau européen BlaBlaCar Bus | BlaBlaCar Bus | 52605 | 5 | 5 | en ligne (validité 2026-10-31 → 2027-01-06) |
| Réseau maritime Corsica Ferries | Corsica Ferries | 81996 | 3 | 3 | en ligne (validité 2026-01-01 → 2026-12-30) |
| Agrégat des réseaux urbains et interurbains des Pays de la Loire | agrégat de plusieurs réseaux | 79818 | 2 | 1 | en ligne (validité 2026-10-29 → 2027-10-28) |

- Les deux lignes « Aéroport de Figari » viennent de l'agrégat des Pays de la Loire (un arrêt d'aéroport) ; les cinq arrêts BlaBlaCar Bus et les deux flux maritimes (Corsica Ferries, Vignola - Girolata) sont des arrêts de liaisons longue distance ou maritimes, pas de transport local.
- **Réseau urbain d'Ajaccio** (Muvitarra, CA du Pays Ajaccien) : présent (ressource 8645 de l'export, remplacée depuis par la ressource 83836 ; la version actuelle déclare 554 arrêts dont 170 sans aucune course).
- **Réseau urbain de Bastia** (Via Bastia, CA de Bastia, ressource 83962) : **absent de l'export** alors que le flux existe sur le PAN depuis octobre 2022. Bastia n'a dans l'export que 23 arrêts (lignes interurbaines, un port, un arrêt BlaBlaCar). Avec le fichier actuel de Via Bastia, 8 communes du Bastiais ont des arrêts.
- **Chemins de fer de la Corse** (ressource 83882) : **absent de l'export** (jeu de données publié ou rafraîchi après janvier 2026). Son fichier actuel déclare 267 arrêts dans 33 communes.
- **Lignes interurbaines** : Via Strada (Corse-du-Sud, 76 communes) et « Lignes privées Corse » (Haute-Corse, 74 communes) sont dans l'export. Ce second flux n'existe plus dans l'API du PAN au 31 octobre 2026 (la ressource 82994 répond 404) : ses arrêts sont donc connus par l'export seulement, et son calendrier n'a pas pu être vérifié.
- Réseaux urbains périphériques présents : A Berlina (Sud Corse, 8 communes), A Balanina (Île-Rousse - Balagne, 20 communes), A Citadina (Porto-Vecchio, 1 commune).

### 3.2 Communes à suivre

| Commune | Code | Arrêts (lignes) | Lieux à 30 m | Flux (nombre de lignes d'arrêts) |
|---|---|---|---|---|
| Ajaccio | 2A004 | 528 | 171 | européen BlaBlaCar Bus (1); interurbain - Corse du Sud (2A) (2); interurbain - Haute Corse (2B) (2); urbain Muvitarra (523) |
| Bastia | 2B033 | 23 | 10 | européen BlaBlaCar Bus (1); interurbain - Corse du Sud (2A) (14); interurbain - Haute Corse (2B) (7); maritime Corsica Ferries (1) |
| Porto-Vecchio | 2A247 | 108 | 61 | européen BlaBlaCar Bus (1); interurbain - Corse du Sud (2A) (11); interurbain - Haute Corse (2B) (11); maritime Corsica Ferries (1); urbain A Berlina (33); urbain A Citadina (51) |
| L'Île-Rousse | 2B134 | 39 | 16 | interurbain - Corse du Sud (2A) (3); interurbain - Haute Corse (2B) (8); urbain A Balanina (28) |
| Corte | 2B096 | 13 | 5 | interurbain - Corse du Sud (2A) (12); interurbain - Haute Corse (2B) (1) |
| Calvi | 2B049 | 8 | 5 | interurbain - Haute Corse (2B) (8) |
| Bonifacio | 2A041 | 31 | 12 | européen BlaBlaCar Bus (1); interurbain - Corse du Sud (2A) (6); interurbain - Haute Corse (2B) (3); urbain A Berlina (21) |

### 3.3 Flux dont le nom évoque un transport scolaire ou saisonnier

- Dans l'export, aucun flux corse n'a de nom évoquant le scolaire ou le saisonnier.
- Flux corses du PAN **absents de l'export** : Réseau interurbain des Chemins de fer Corse (validité 2026-03-03 → 2026-03-09) ; Réseau maritime Corsica Linea (validité 2026-10-31 → 2027-09-12) ; Réseau urbain Via Bastia (validité 2026-06-01 → 2027-01-07) ; Navette estivale Corté - vallée de la Restonica (validité 2026-05-01 → 2026-09-30). Le seul à nom saisonnier est la **navette estivale Corte - vallée de la Restonica** (1er mai - 30 septembre).
- Dans le fichier Via Bastia, 13 lignes portent un nom de navette ou de ligne « Scola » (lignes scolaires vers les collèges de Bastia, navettes de quartier), mêlées au réseau urbain. Un tri par nom de ligne serait donc nécessaire pour un indicateur de desserte.

## 4. Croisement usage / arrêt pour les 360 communes corses

« Usage » = au moins un actif de la commune va travailler en transports en commun (recensement 2023, bonus actuel d'Opp3, `sous_composantes.json`). « Arrêt » = au moins un arrêt ou une gare rattaché à la commune.

|  | Arrêt | Pas d'arrêt | Total |
|---|---|---|---|
| Usage | 89 | 92 | 181 |
| Pas d'usage | 46 | 133 | 179 |
| Total | 135 | 225 | 360 |

Trois variantes de la colonne « arrêt » :

| Source des arrêts | Communes avec arrêt | Usage et arrêt | Usage sans arrêt | Arrêt sans usage | Ni l'un ni l'autre |
|---|---|---|---|---|---|
| Export du 13 janvier 2026 (référence) | 135 | 89 | 92 | 46 | 133 |
| Export + fichiers actuels des 4 flux manquants (chemins de fer, Via Bastia, navette de Corte, Corsica Linea) | 147 | 98 | 83 | 49 | 130 |
| Fichiers actuels, arrêts réellement desservis seulement (+ arrêts de l'export pour la Haute-Corse) | 146 | 97 | 84 | 49 | 130 |

Dans la comparaison nationale (communes du calibrage), les quatre cases sont : usage et arrêt 18 944 ; usage sans arrêt 8 613 ; arrêt sans usage 2 534 ; ni l'un ni l'autre 4 598. Il y a donc en France 3,4 fois plus de communes « usage sans arrêt » que « arrêt sans usage » (deux fois plus en Corse).

**Communes corses avec un arrêt mais sans usager (46)** : Aregno, Asco, Avapessa, Barbaggio, Barrettali, Cagnano, Campo, Cateri, Cognocoli-Monticchi, Corrano, Corscia, Costa, Cozzano, Cristinacce, Feliceto, Guitera-les-Bains, Lama, Levie, Manso, Marignana, Mausoléo, Meria, Monacia-d'Aullène, Montegrosso, Muro, Nessa, Olmi-Cappella, Osani, Ota, Partinello, Petreto-Bicchisano, Pianottoli-Caldarello, Pigna, Pino, San-Gavino-di-Fiumorbo, Santa-Maria-Siché, Santo-Pietro-di-Tenda, Serriera, Sorbo-Ocagnano, Sorbollano, Speloncato, Ville-di-Paraso, Zicavo, Zévaco, Érone, Évisa.

Pour 33 de ces 46 communes, les arrêts viennent uniquement des lignes interurbaines (Via Strada, Haute-Corse) ; ce sont de petites communes sur un axe desservi par ces lignes.

**Communes corses avec un usager mais sans arrêt (92)** : Aghione, Alata, Appietto, Arro, Azilone-Ampaza, Bastelicaccia, Bilia, Bisinchi, Bocognano, Campana, Campi, Canale-di-Verde, Canari, Carbuccia, Cargiaca, Casabianca, Casalta, Castellare-di-Casinca, Castineta, Centuri, Chiatra, Ciamannacce, Coti-Chiavari, Crocicchia, Cuttoli-Corticchiato, Eccica-Suarella, Farinole, Foce, Forciolo, Granace, Isolaccio-di-Fiumorbo, Lento, Letia, Matra, Moca-Croce, Moltifao, Moncale, Monte, Murato, Nonza, Novale, Ocana, Oletta, Olmeta-di-Tuda, Olmo, Pancheraccia, Peri, Piazzali, Piedicorte-di-Gaggio, Pietrosella, Piobetta, Piève, Poggio-Mezzana, Poggio-d'Oletta, Poggio-di-Venaco, Poggiolo, Porri, Prunelli-di-Casacconi, Pruno, Quercitello, Rapale, Rutali, San-Damiano, San-Martino-di-Lota, Sant'Andréa-di-Cotone, Santa-Lucia-di-Mercurio, Santa-Lucia-di-Moriani, Santa-Maria-Poggio, Santa-Maria-di-Lota, Santo-Pietro-di-Venaco, Sari-d'Orcino, Scolca, Sermano, Silvareccio, Soccia, Solaro, Sollacaro, Soveria, Tavaco, Tavera, Valle-di-Campoloro, Valle-di-Mezzana, Valle-di-Rostino, Vallecalle, Velone-Orneto, Venaco, Vero, Viggianello, Vignale, Ville-di-Pietrabugno, Vivario, Zigliara.

Ces dernières ont au moins un actif qui déclare aller travailler en transports en commun : il prend soit un arrêt de la commune voisine, soit un service qui n'est pas dans un flux GTFS publié (transport à la demande, ramassage scolaire ouvert, navette de l'employeur), soit le déclare sans que la commune ait d'arrêt. Dans le recensement, un seul actif suffit à déclencher le drapeau d'usage, ce qui le rend fragile dans les très petites communes.

Les 133 communes sans usager ni arrêt sont listées dans `diagnostic_arrets.json` (clé `croisement.export.communes.ni_l_un_ni_l_autre`).

## 5. Faisabilité d'un indicateur de niveau de desserte (non calculé)

### 5.1 À l'échelle nationale

- **Flux** : 562 ressources GTFS disponibles sur le Point d'accès national (jeux de données de type transport public), dont 561 hors outre-mer, réparties dans 485 jeux de données ; modes déclarés : bus 502, tramway 38, rail 20, ferry 37, autocar 30, métro 12, autres.
- **Volume** : 1 747 Mo (compressé) pour les 464 flux dont la taille est connue (API du PAN, complétée par des requêtes HEAD) ; 97 flux sans taille connue ; médiane 342 ko, plus gros fichier 233 Mo. Ordre de grandeur : 2 Go à télécharger.
- **Temps de traitement (estimation)** : sur les flux corses, un fichier compressé contient environ 54 000 passages (lignes de `stop_times.txt`) par Mo, soit de l'ordre de 95 millions de lignes pour la France ; la lecture brute de ces lignes se fait à 1,6 million de lignes par seconde sur cette machine, et la lecture avec analyse (pandas) à quelques centaines de milliers. Compter les départs par arrêt un jour donné (calendriers, jointure course - arrêt, rattachement des ~600 000 arrêts aux communes, mesuré à 10 s) devrait prendre **quelques dizaines de minutes à une heure** une fois les fichiers téléchargés (téléchargement : quelques minutes). L'essentiel de l'effort n'est pas le calcul.
- **Difficultés réelles** : (1) le PAN ne garde en ligne que la version courante de chaque flux, valable en général de quelques semaines à un an ; pour un jour passé il faut passer par l'historique des ressources (disponible via l'API, versions horodatées) ; (2) la couverture dépend du jour choisi : parmi les flux métropolitains, 487 valides mardi 17 novembre 2026, 295 valides mardi 16 mars 2027, 182 valides mardi 20 juillet 2027, 492 valides aujourd'hui (2026-10-31) (le PAN publie surtout le court terme) ; (3) les agrégats régionaux (Grand Est, Auvergne-Rhône-Alpes, Pays de la Loire, Centre-Val de Loire, Bretagne, Normandie) recoupent les flux de leurs réseaux d'origine : sans dédoublonnage des courses, les départs seraient comptés deux fois ; (4) les flux scolaires, saisonniers, maritimes et d'autocars longue distance doivent être triés ; (5) les territoires sans flux publié (transport à la demande, petites AOM) restent invisibles : l'absence de GTFS n'est pas l'absence de service.

### 5.2 Calendriers des flux corses

Jours de référence testés : **mardi 17 mars 2026** (hors vacances scolaires de toutes les zones, hors jour férié) et **mardi 21 juillet 2026** (été). Pour chaque flux, la version du fichier déposée sur le PAN la veille du jour ou avant (historique du PAN), puis, à défaut, les versions antérieures. Nombre de courses actives le jour, ou « non couvert ».

| Flux | Mardi 17 mars 2026 | Mardi 21 juillet 2026 |
|---|---|---|
| Muvitarra (Ajaccio) | oui (836 courses ; version du 2026-02-10) | oui (836 courses ; version du 2026-02-10) |
| Via Strada (interurbain 2A) | oui (18 courses ; version du 2025-06-21) | oui (30 courses ; version du 2026-07-07) |
| A Berlina | oui (12 courses ; version du 2025-07-02) | oui (20 courses ; version du 2026-07-07) |
| A Balanina | oui (4 courses ; version du 2025-06-27) | oui (68 courses ; version du 2025-06-27) |
| A Citadina (Porto-Vecchio) | oui (48 courses ; version du 2026-03-16) | oui (72 courses ; version du 2026-07-14) |
| Via Bastia | **non couvert** (2024-10-15 : 2024-07-01 → 2025-08-31; 2024-02-09 : 2023-07-01 → 2024-08-31) | oui (459 courses ; version du 2026-05-27) |
| Chemins de fer de la Corse | **non couvert** (2026-03-04 : 2026-03-03 → 2026-03-09; 2026-02-24 : 2026-02-25 → 2026-03-02) | **non couvert** (2026-03-04 : 2026-03-03 → 2026-03-09; 2026-02-24 : 2026-02-25 → 2026-03-02) |
| Navette estivale Corte-Restonica | **non couvert** (2025-04-22 : 2025-05-02 → 2025-09-30) | oui (48 courses ; version du 2026-07-07) |
| Via Mare (maritime 2A) | oui (11 courses ; version du 2024-10-02) | oui (20 courses ; version du 2026-07-07) |
| Corsica Ferries | oui (7 courses ; version du 2025-12-26) | oui (17 courses ; version du 2025-12-26) |
| Corsica Linea | aucune version déposée avant ce jour | aucune version déposée avant ce jour |

Lecture :

- Muvitarra (Ajaccio), Via Strada, A Berlina, A Balanina et A Citadina couvrent les deux jours. Via Mare et Corsica Ferries (maritimes) aussi, mais ne comptent pas comme transport local.
- **Via Bastia** : aucune version déposée avant le 17 mars 2026 ne couvre le jour (les fichiers de 2024-2025 s'arrêtent en août 2025) ; le fichier déposé le 27 mai 2026 a un calendrier commençant le 1er décembre 2025 et donne 525 courses ce mardi de mars : utilisable, mais déposé après le jour.
- **Chemins de fer de la Corse** : chaque version publie une semaine ou quelques semaines (3-9 mars 2026, 25 février - 2 mars, 4-16 novembre 2025…). Aucun calendrier publié ne couvre le 17 mars ni le 21 juillet 2026 : le calendrier du train n'est pas reconstituable sur le PAN pour ces jours.
- **Navette estivale Corte - Restonica** : couvre juillet, pas mars, comme son nom l'indique (1er mai - 30 septembre).
- **Lignes privées de Haute-Corse** : fichier inaccessible, calendrier non vérifié.
- **Corsica Linea** : historique commençant en septembre 2026.

### 5.3 Ordre de grandeur des départs en Corse (aperçu, pas l'indicateur)

Départs approximés par les passages de courses actives à chaque arrêt hors terminus, additionnés par commune, pour les réseaux routiers et ferrés dont un fichier couvre le jour ; liaisons maritimes écartées. Mars : Chemins de fer de la Corse, Navette estivale Corte-Restonica non comptés ; la Haute-Corse n'est comptée ni en mars ni en juillet. Juillet : Chemins de fer de la Corse non compté.

| Jour | Communes avec au moins 1 | 2 | 4 | 6 | 10 | 20 | Médiane (communes desservies) | Maximum |
|---|---|---|---|---|---|---|---|---|
| Mars 2026 | 56 | 54 | 31 | 26 | 20 | 14 | 4 | Ajaccio (12359) |
| Juillet 2026 | 71 | 69 | 50 | 38 | 30 | 22 | 6 | Ajaccio (12361) |

Ces nombres sont des planchers : les lignes de Haute-Corse (74 communes avec arrêt dans l'export) et le train manquent. Ils ne permettent donc pas encore de dire quelle part des 135 communes à arrêt est peu desservie ; ils montrent seulement que la médiane des communes desservies est de quelques départs par jour, et que le choix du seuil (2, 4, 10) change fortement le nombre de communes retenues.

## 6. Recommandation

**1. « Au moins un arrêt » discrimine assez au niveau national, mais mal en Corse.** Avec 61,9 % de communes dotées (et non plus de 85 %), la variable n'est pas quasi constante en France, et elle sépare mieux que le bonus d'usage (79,4 %). Mais cette séparation est presque entièrement celle du rural dispersé : 89 à 99 % de communes dotées dans les cinq premiers niveaux de densité, 60 % puis 28 % dans les deux derniers. En Corse, où 88 % des communes sont dans ces deux niveaux, elle donne 38 % de communes dotées (jusqu'à 41 % si l'on ajoute Via Bastia et les chemins de fer), et le bonus d'Opp3 serait attribué principalement aux villes et aux axes routiers desservis par les lignes interurbaines.

**2. Elle dépend de ce que les AOM publient.** L'export manque deux flux majeurs en Corse (Bastia, train) et un autre a disparu (Haute-Corse) ; en France, 25 % des communes qui ont un usager des transports en commun n'ont aucun arrêt connu (8 613 communes). Pour une capabilité « avoir accès à un transport en commun », l'absence de donnée publiée est confondue avec l'absence d'offre.

**3. Un arrêt n'est pas un service.** 31 % des arrêts du réseau d'Ajaccio n'ont aucune course ; avec « au moins un arrêt », le bonus est le même quelle que soit la fréquence de passage. La notion de capabilité (une offre qu'on peut effectivement saisir) plaide pour un seuil de desserte plutôt que pour la seule présence.

**4. Seuil raisonnable : de l'ordre de 4 départs par jour ouvré** (somme des départs des arrêts de la commune, tous sens confondus), soit deux allers-retours : un déplacement aller-retour dans la journée est possible avec un seul aller-retour, mais il en faut deux pour avoir un choix d'horaire et une desserte hors des heures de pointe. À tester avec 2 (un aller-retour) et 8 (desserte plus étoffée). En Corse, un mardi de mars, 54 communes ont au moins 2 départs, 31 au moins 4 et 20 au moins 10 (juillet : 69, 50, 30), avec les réserves de la section 5.3. La valeur définitive devrait être fixée à partir de la distribution nationale (communes avec arrêt), ce qui exige le calcul de la phase 2.

**5. Jour de référence.** Un mardi hors vacances (mars ou novembre) pour la variable principale ; le même calcul sur un mardi de juillet en sensibilité. En Corse, l'été change nettement l'offre (A Balanina passe de 4 à 68 courses ; la navette de Corte n'existe qu'en été) : le nombre de communes avec au moins 4 départs passe de 31 (mars) à 50 (juillet), donc le choix du jour change les classes des communes touristiques.

**6. Proposition pour la phase 2** : `opp3_usage` (indice d'origine) en référence ; `opp3_arret` retenue comme variante de sensibilité (avec ses limites ci-dessus), pas comme variante principale ; `opp3_desserte` avec N = 4 en variante centrale, N = 2 et N = 8 en sensibilité, calculée d'abord en Corse (où tous les flux utiles sont petits) puis, si les résultats le justifient, étendue à la France pour recalculer les percentiles nationaux (cette extension est la seule partie lourde).

## 7. Limites et décisions à valider

- **Donnée inaccessible** : le fichier GTFS « Lignes privées Corse » (Haute-Corse, ressource 82994) n'est plus servi par le PAN (erreur 404, jeu de données retiré de l'API). Ses arrêts sont dans l'export, mais son calendrier est inconnu : la desserte de la Haute-Corse hors Bastia ne pourrait pas être calculée en phase 2 sans ce fichier. Si vous avez ce GTFS (ou son nouvel identifiant), merci de l'indiquer.
- **Âge de l'export** : le dernier export date du 13 janvier 2026, dix mois avant le téléchargement. Faut-il compléter la Corse avec les fichiers actuels (chemins de fer, Via Bastia) pour `opp3_arret`, ou s'en tenir à l'export seul pour l'homogénéité avec la France ? Les chiffres de la section 4 donnent les deux : 135 communes contre 147.
- **Flux à écarter** pour les comptages d'arrêts : scolaire pur, saisonnier, maritime, aérien, autocars longue distance ? L'écart est faible en France (de 61,9 % à 59,5 %) et nul en Corse sur l'export, mais il le serait plus pour les arrêts de la navette de Corte et de Via Bastia (lignes « Scola »).
- **Rattachement à la commune** : un arrêt compte pour la commune qui le contient ; un habitant dont l'arrêt le plus proche est dans la commune voisine n'est pas pris en compte (cohérent avec la définition de l'indice, à l'échelle communale).
- **Trois choix de la phase 2 à valider** : (a) retenir ou non `opp3_arret` ; (b) jour de référence (mardi de mars ou de novembre) ; (c) seuils N à tester (2, 4, 8 proposés).
- **Indice** : ni `script.js`, ni `data_scores_0_10.json`, ni les configurations d'ELECTRE TRI n'ont été touchés ; seuls des scripts et fichiers de diagnostic ont été ajoutés.

### Fichiers produits

- Dépôt (branche `electre_tri_opp3_arrets`) : `Code/Python/rattacher_arrets_communes.py`, `gtfs_corse.py`, `gtfs_corse_versions.py`, `taille_flux_gtfs_pan.py`, `diagnostic_arrets.py`, `apercu_departs_corse.py`, `rapport_diagnostic_arrets.py` ; `Données/electre_tri/diagnostic_arrets.json`, `apercu_departs_corse.json`, `diagnostic_arrets.md`.
- Hors dépôt (`C:/These/Données2/arrets_transport/`) : export des arrêts, grille de densité, liste des jeux de données du PAN, GTFS corses (actuels et versions historiques), `PROVENANCE.txt`, `gtfs_corse/SOURCES.txt`, `arrets_communes.parquet`.
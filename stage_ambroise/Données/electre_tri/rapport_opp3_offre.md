# Opp3 « offre de transport » : indicateurs et diagnostic (partie A)

Partie A du chantier « Opp3 offre de transport » (branche `electre_tri_opp3_offre`, issue de `electre_tri_opp3_arrets`). Quatre indicateurs d'accès au transport en commun construits sur la **population qui habite près d'un lieu d'arrêt**, plus le diagnostic de leur répartition. Aucune configuration d'ELECTRE TRI n'est ajoutée à ce stade, ni l'indice ni l'Opp3 de l'application ne sont modifiés.

## Résumé

- **Variante principale** `opp3_motorisation_offre` = V + 100 × (part de la population à moins de 500 m d'un lieu d'arrêt), sur 200 comme l'Opp3 d'origine ; sensibilité à 1 km ; `opp3_pop_desservie` (la part seule) et `opp3_nb_arrets` = ln(1 + nombre de lieux d'arrêt) pour comparaison.
- **Part de population desservie à 500 m** : médiane nationale 40,9 %, médiane corse 0,0 % ; 38,0 % des communes de France et **55,6 % des communes corses** n'ont aucun habitant à moins de 500 m d'un lieu d'arrêt (200 sur 360).
- **Un indicateur continu** : contrairement au drapeau « au moins un arrêt » (deux valeurs), la part prend toutes les valeurs de 0 à 100 ; en Corse 157 communes ont une part strictement comprise entre 0 et 100.
- **L'offre domine V** : écart-type de la part 40,7 contre 4,9 pour V en France (32,6 contre 6,1 en Corse). Rang de l'offre et rang de V sont presque indépendants en France (ρ de Spearman 0,08), moyennement liés en Corse (0,44).
- **Écart avec le drapeau d'usage** : l'offre ne ressemble presque pas à l'Opp3 d'usage en France (ρ = 0,21) mais ressemble à l'Opp3 « arrêt » (ρ = 0,81) ; en Corse ρ = 0,46 avec l'usage et 0,90 avec l'arrêt.
- **Corse** : 147 communes ont un lieu d'arrêt sur leur territoire ; 3 d'entre elles n'ont pourtant aucun habitant à moins de 500 m, et 16 communes sans lieu d'arrêt ont une partie de leur population à moins de 500 m de celui d'une commune voisine.
- **Seuils** : l'IQR national de l'offre à 500 m est 81,9 (contre 11,4 pour l'usage) ; avec p20 / médiane / p80 = 95,4 / 134,2 / 183,3, la condition de séparation est violée pour 2 profil(s) (b1, b2) ; voir la section 3.
- **Limites** : le lieu d'arrêt n'est pas un service (aucune fréquence), les habitants sont repérés par le centre de leur carreau de 200 m (2021), et 13 communes de France n'ont aucun carreau habité diffusé (aucune en Corse).

## 1. Définitions, données et méthode

| Indicateur | Définition | Échelle | Rôle |
|---|---|---|---|
| `opp3_motorisation_offre` | V + 100 × part de la population à moins de 500 m d'un lieu d'arrêt | 0 à 200 | variante principale |
| `opp3_motorisation_offre_1km` | V + 100 × part de la population à moins de 1 km d'un lieu d'arrêt | 0 à 200 | sensibilité |
| `opp3_pop_desservie` | 100 × part de la population à moins de 500 m d'un lieu d'arrêt (sans V) | 0 à 100 | comparaison |
| `opp3_nb_arrets` | ln(1 + nombre de lieux d'arrêt de la commune) | 0 à ln(1 + max) | comparaison |

- **V** : part des ménages ayant au moins une voiture (%), recensement 2023 (`P23_RP_VOIT1P / P23_RP`), comme dans `opp3_variantes.py` ; l'Opp3 d'origine est V + 100 × [au moins un actif en transports en commun] (+ 100 × bus urbain en Corse). Pas de bonus « bus urbain » dans ces variantes.
- **Lieux d'arrêt** : mêmes arrêts que `opp3_arret` : export « Arrêts de transport en France » du 13 janvier 2026 (location_type 0 ou 1) moins les flux scolaires purs, saisonniers, maritimes, aériens et d'autocars longue distance et l'arrêt d'aéroport de l'agrégat des Pays de la Loire en Corse ; en Corse, ajout des fichiers actuels de Via Bastia (hors lignes « SCOLAIRE ») et des chemins de fer de la Corse. 581 746 points, regroupés à 30 m (composantes connexes) en **188 894 lieux d'arrêt**.
- **Population** : grille Filosofi 2021 de l'INSEE à 200 m (colonne `ind`, individus des ménages fiscaux), 2 298 582 carreaux habités, 62 592 659 personnes. Chaque carreau est rattaché à la commune qui contient son centre (2 400 centres hors des contours à 100 m : 2 314 rattachés à la commune la plus proche à moins de 150 m, 86 écartés, soit 1 246 personnes) et compté « desservi » si son centre est à moins de 500 m (ou 1 km) du lieu d'arrêt le plus proche (distance à vol d'oiseau, Lambert 93).
- **Communes sans carreau habité** : 13 communes de métropole (aucune en Corse) n'ont aucune population dans la grille diffusée ; leur part prend 100 % si elles ont un lieu d'arrêt sur leur territoire, 0 % sinon.
- **Univers** : les 34 740 communes de métropole qui ont les 10 indicateurs, dont les 360 communes corses ; les profils nationaux se calculent sur ces communes, comme pour `opp3_usage` et `opp3_arret`.

## 2. Répartition des indicateurs

### 2.1 France métropolitaine

| Indicateur | p10 | p20 | Q1 | Médiane | Q3 | p80 | p90 | Max | IQR | Moyenne |
|---|---|---|---|---|---|---|---|---|---|---|
| `opp3_motorisation_offre` (500 m, principale) | 93,2 | 95,4 | 96,3 | 134,2 | 178,2 | 183,3 | 190,5 | 200,0 | 81,9 | 136,7 |
| `opp3_motorisation_offre_1km` (1 km) | 93,5 | 95,8 | 96,7 | 161,1 | 190,2 | 192,2 | 195,2 | 200,0 | 93,5 | 146,1 |
| `opp3_pop_desservie` (comparaison) | 0,0 | 0,0 | 0,0 | 40,9 | 86,6 | 91,6 | 97,8 | 100,0 | 86,6 | 42,9 |
| `opp3_nb_arrets` (comparaison) | 0,00 | 0,00 | 0,00 | 0,69 | 1,39 | 1,79 | 2,40 | 7,88 | 1,39 | 0,94 |
| `opp3_usage` (rappel) | 94,7 | 100,0 | 184,8 | 193,7 | 196,2 | 196,6 | 197,6 | 200,0 | 11,4 | 173,1 |
| `opp3_arret` (rappel) | 93,1 | 95,3 | 96,2 | 189,2 | 195,1 | 195,8 | 197,1 | 200,0 | 98,9 | 153,2 |

### 2.2 Corse (360 communes)

| Indicateur | p10 | p20 | Q1 | Médiane | Q3 | p80 | p90 | Max | IQR | Moyenne |
|---|---|---|---|---|---|---|---|---|---|---|
| `opp3_motorisation_offre` (500 m, principale) | 82,5 | 86,9 | 89,0 | 95,7 | 132,4 | 144,9 | 170,2 | 193,8 | 43,4 | 111,5 |
| `opp3_motorisation_offre_1km` (1 km) | 82,9 | 87,3 | 89,2 | 97,7 | 163,4 | 174,9 | 185,2 | 200,0 | 74,2 | 121,1 |
| `opp3_pop_desservie` (comparaison) | 0,0 | 0,0 | 0,0 | 0,0 | 42,6 | 56,0 | 81,0 | 100,0 | 42,6 | 21,9 |
| `opp3_nb_arrets` (comparaison) | 0,00 | 0,00 | 0,00 | 0,00 | 0,69 | 1,10 | 1,61 | 5,18 | 0,69 | 0,52 |
| `opp3_usage` (rappel) | 82,9 | 87,6 | 89,4 | 173,1 | 191,9 | 192,8 | 194,9 | 200,0 | 102,4 | 139,8 |
| `opp3_arret` (rappel) | 82,7 | 87,3 | 89,0 | 95,8 | 189,7 | 191,3 | 193,3 | 200,0 | 100,7 | 130,4 |

Lecture : en France, 38,0 % des communes ont une part desservie nulle, ce qui fixe le percentile 20 et le Q1 de `opp3_pop_desservie` à 0 ; pour l'offre (V + part), ces communes ne se distinguent alors que par V. En Corse la part est nulle pour 55,6 % des communes : le Q1 corse de l'offre (89,0) et son percentile 20 (86,9) sont donc, comme en France, des valeurs de V.

### 2.3 Part de population desservie, par niveau de densité (grille communale INSEE 2025)

| Niveau | Libellé | Communes | Médiane (500 m) | Moyenne (500 m) | Part nulle à 500 m | Part nulle à 1 km | Dont Corse |
|---|---|---|---|---|---|---|---|
| 1 | Grands centres urbains | 692 | 99,7 % | 95,3 % | 0,9 % | 0,3 % | 1 |
| 2 | Centres urbains intermédiaires | 617 | 97,2 % | 88,8 % | 1,0 % | 0,5 % | 1 |
| 3 | Petites villes | 932 | 78,4 % | 70,2 % | 5,2 % | 3,0 % | 6 |
| 4 | Ceintures urbaines | 1 965 | 92,9 % | 80,8 % | 5,1 % | 2,7 % | 11 |
| 5 | Bourgs ruraux | 5 038 | 71,2 % | 63,7 % | 10,1 % | 8,3 % | 25 |
| 6 | Rural à habitat dispersé | 18 267 | 33,5 % | 40,1 % | 40,3 % | 35,4 % | 177 |
| 7 | Rural à habitat très dispersé | 7 229 | 0,0 % | 12,9 % | 71,6 % | 66,6 % | 139 |

L'indicateur sépare, comme le drapeau d'arrêt, le rural dispersé du reste ; il ajoute à l'intérieur de chaque niveau une graduation (moyenne ≠ médiane) que le drapeau ne donne pas.

## 3. Profils et seuils si l'on applique la règle de `p20_50_80` (information pour la partie B)

Profils = percentiles 20, 50 et 80 des communes de France métropolitaine, seuils q = 0,10 et p = 0,30 × écart interquartile, condition de séparation g(b_{h+1}) − p ≥ g(b_h) + p. Rien n'est ajouté aux configurations à ce stade.

| Indicateur | p20 / médiane / p80 | IQR | q | p | Marges de séparation (b1-b2 ; b2-b3) | Violations |
|---|---|---|---|---|---|---|
| `opp3_motorisation_offre` (500 m, principale) | 95,4 / 134,2 / 183,3 | 81,9 | 8,2 | 24,6 | -10,4 ; -0,0 | b1, b2 |
| `opp3_motorisation_offre_1km` (1 km) | 95,8 / 161,1 / 192,2 | 93,5 | 9,3 | 28,0 | 9,3 ; -25,0 | b2 |
| `opp3_pop_desservie` (comparaison) | 0,0 / 40,9 / 91,6 | 86,6 | 8,7 | 26,0 | -11,0 ; -1,3 | b1, b2 |
| `opp3_nb_arrets` (comparaison) | 0,0 / 0,7 / 1,8 | 1,4 | 0,1 | 0,4 | -0,1 ; 0,3 | b1 |
| `opp3_usage` (rappel) | 100,0 / 193,7 / 196,6 | 11,4 | 1,1 | 3,4 | 86,9 ; -3,9 | b2 |
| `opp3_arret` (rappel) | 95,3 / 189,2 / 195,8 | 98,9 | 9,9 | 29,7 | 34,6 ; -52,8 | b2 |

Une marge négative signifie que les zones d'indifférence/préférence faible de deux profils voisins se recouvrent. Les deux profils bas de l'offre sont proches (le p20 est, comme le Q1, une valeur de V : plus d'un tiers des communes y ont une part nulle).

## 4. Liens entre les indicateurs (corrélation de rang de Spearman)

**France métropolitaine**

|  | offre 500 m | offre 1 km | pop. desservie | ln(1+lieux) | usage | arrêt | Opp3 actuel | V |
|---|---|---|---|---|---|---|---|---|
| offre 500 m | 1,00 | 0,96 | 0,95 | 0,80 | 0,21 | 0,81 | 0,21 | 0,08 |
| offre 1 km | 0,96 | 1,00 | 0,90 | 0,77 | 0,26 | 0,84 | 0,26 | 0,13 |
| pop. desservie | 0,95 | 0,90 | 1,00 | 0,84 | 0,06 | 0,72 | 0,06 | -0,17 |
| ln(1+lieux) | 0,80 | 0,77 | 0,84 | 1,00 | 0,08 | 0,71 | 0,08 | -0,21 |
| usage | 0,21 | 0,26 | 0,06 | 0,08 | 1,00 | 0,43 | 1,00 | 0,64 |
| arrêt | 0,81 | 0,84 | 0,72 | 0,71 | 0,43 | 1,00 | 0,43 | 0,38 |
| Opp3 actuel | 0,21 | 0,26 | 0,06 | 0,08 | 1,00 | 0,43 | 1,00 | 0,64 |
| V | 0,08 | 0,13 | -0,17 | -0,21 | 0,64 | 0,38 | 0,64 | 1,00 |

**Corse (360 communes)**

|  | offre 500 m | offre 1 km | pop. desservie | ln(1+lieux) | usage | arrêt | Opp3 actuel | V |
|---|---|---|---|---|---|---|---|---|
| offre 500 m | 1,00 | 0,95 | 0,88 | 0,78 | 0,46 | 0,90 | 0,47 | 0,44 |
| offre 1 km | 0,95 | 1,00 | 0,88 | 0,78 | 0,42 | 0,88 | 0,44 | 0,39 |
| pop. desservie | 0,88 | 0,88 | 1,00 | 0,90 | 0,24 | 0,79 | 0,26 | 0,05 |
| ln(1+lieux) | 0,78 | 0,78 | 0,90 | 1,00 | 0,27 | 0,83 | 0,30 | 0,04 |
| usage | 0,46 | 0,42 | 0,24 | 0,27 | 1,00 | 0,52 | 0,99 | 0,65 |
| arrêt | 0,90 | 0,88 | 0,79 | 0,83 | 0,52 | 1,00 | 0,53 | 0,54 |
| Opp3 actuel | 0,47 | 0,44 | 0,26 | 0,30 | 0,99 | 0,53 | 1,00 | 0,63 |
| V | 0,44 | 0,39 | 0,05 | 0,04 | 0,65 | 0,54 | 0,63 | 1,00 |

Lecture : l'offre à 500 m et à 1 km se classent presque pareil ; l'offre garde de la ressemblance avec le nombre de lieux d'arrêt et avec l'Opp3 « arrêt », et peu avec l'Opp3 d'usage.

## 5. Les 360 communes corses

| Part de la population desservie | Communes (500 m) | Communes (1 km) | Dont avec un lieu d'arrêt sur la commune (500 m) | Dont avec un usager des TC (500 m) |
|---|---|---|---|---|
| 0 % (aucun habitant à moins de 500 m) | 200 | 182 | 3 | 71 |
| de 0 à 25 % (exclu) | 48 | 33 | 32 | 36 |
| de 25 à 50 % (exclu) | 32 | 30 | 32 | 25 |
| de 50 à 90 % (exclu) | 58 | 62 | 58 | 37 |
| 90 % et plus | 22 | 53 | 22 | 12 |

**Lieu d'arrêt sur la commune × part desservie à 500 m**

|  | part nulle | 0 à 50 % (exclu) | 50 % et plus |
|---|---|---|---|
| lieu d'arrêt sur la commune | 3 | 64 | 80 |
| pas de lieu d'arrêt sur la commune | 197 | 16 | 0 |

- **3 communes ont un lieu d'arrêt mais aucun habitant à moins de 500 m** (l'arrêt est éloigné du village, sur la route) : Aiti, Corscia, San-Gavino-di-Fiumorbo.
- **16 communes n'ont pas de lieu d'arrêt mais une partie de leur population est à moins de 500 m de celui d'une commune voisine** (les plus fortes parts : Campile 8 %, Tomino 7 %, Santa-Lucia-di-Moriani 7 %, Poggio-di-Venaco 5 %, Poggio-Mezzana 3 %, Monte 3 %, Valle-di-Campoloro 3 %, Olmo 3 %, Solaro 3 %, Eccica-Suarella 3 %).

### 5.1 Les communes dont le rang bouge le plus

Rang parmi les 360 communes (1 = valeur la plus haute) de l'offre à 500 m, comparé à celui de l'Opp3 d'usage et de l'Opp3 « arrêt ». Un grand écart de rang signale une commune que le choix de la définition déplace beaucoup.

**Mieux classées avec l'offre qu'avec l'Opp3 « usage »** (écarts les plus forts)

| Commune | Rang usage | Rang offre | V (%) | Part desservie 500 m | Lieux d'arrêt | Usager des TC |
|---|---|---|---|---|---|---|
| Avapessa | 327 | 43 | 82 | 81 % | 1 | non |
| Cozzano | 332 | 49 | 82 | 78 % | 1 | non |
| Zicavo | 319 | 41 | 85 | 81 % | 1 | non |
| Barrettali | 300 | 28 | 86 | 88 % | 3 | non |
| Pino | 312 | 42 | 85 | 80 % | 1 | non |
| Corrano | 282 | 18 | 88 | 94 % | 1 | non |
| Cateri | 270 | 11 | 89 | 97 % | 1 | non |
| Muro | 307 | 48 | 86 | 75 % | 1 | non |

**Moins bien classées avec l'offre qu'avec l'Opp3 « usage »**

| Commune | Rang usage | Rang offre | V (%) | Part desservie 500 m | Lieux d'arrêt | Usager des TC |
|---|---|---|---|---|---|---|
| Bisinchi | 180 | 351 | 77 | 0 % | 0 | oui |
| Poggiolo | 172 | 337 | 81 | 0 % | 0 | oui |
| Castineta | 176 | 340 | 80 | 0 % | 0 | oui |
| Isolaccio-di-Fiumorbo | 171 | 334 | 81 | 0 % | 0 | oui |
| Soccia | 169 | 329 | 82 | 0 % | 0 | oui |
| Appietto | 17 | 174 | 96 | 0 % | 0 | oui |
| Canari | 167 | 324 | 83 | 0 % | 0 | oui |
| Ocana | 32 | 189 | 95 | 0 % | 0 | oui |

**Mieux classées avec l'offre qu'avec l'Opp3 « arrêt »** (écarts les plus forts)

| Commune | Rang arrêt | Rang offre | V (%) | Part desservie 500 m | Lieux d'arrêt | Usager des TC |
|---|---|---|---|---|---|---|
| Campile | 275 | 158 | 89 | 8 % | 0 | non |
| Bastia | 140 | 23 | 80 | 99 % | 90 | oui |
| Île-Rousse | 138 | 22 | 80 | 100 % | 18 | oui |
| Frasseto | 139 | 29 | 80 | 93 % | 1 | oui |
| Tomino | 259 | 154 | 90 | 7 % | 0 | non |
| Serra-di-Scopamène | 137 | 39 | 82 | 86 % | 2 | oui |
| Venaco | 135 | 38 | 82 | 87 % | 3 | oui |
| Aullène | 119 | 26 | 86 | 90 % | 1 | oui |

**Moins bien classées avec l'offre qu'avec l'Opp3 « arrêt »**

| Commune | Rang arrêt | Rang offre | V (%) | Part desservie 500 m | Lieux d'arrêt | Usager des TC |
|---|---|---|---|---|---|---|
| San-Gavino-di-Fiumorbo | 145 | 355 | 74 | 0 % | 1 | non |
| Corscia | 142 | 346 | 79 | 0 % | 1 | non |
| Aiti | 65 | 235 | 92 | 0 % | 1 | oui |
| Castifao | 34 | 193 | 93 | 1 % | 1 | non |
| Serra-di-Fiumorbo | 64 | 206 | 92 | 2 % | 1 | oui |
| Albitreccia | 11 | 146 | 95 | 4 % | 1 | oui |
| Conca | 96 | 229 | 89 | 3 % | 2 | oui |
| Cagnano | 116 | 246 | 86 | 4 % | 1 | non |

(Les rangs sont des rangs « ex aequo au meilleur » : beaucoup de communes ont la même valeur d'usage ou d'arrêt, donc le même rang ; l'écart exagère un peu les mouvements.)

### 5.2 Les grandes communes et les communes à suivre

| Commune | Lieux d'arrêt | Part 500 m | Part 1 km | V (%) | Offre 500 m | Usage | Arrêt | Pop. carreaux |
|---|---|---|---|---|---|---|---|---|
| Ajaccio | 176 | 95,0 % | 98,8 % | 86,8 | 181,8 | 186,8 | 186,8 | 49 172 |
| Bastia | 90 | 99,3 % | 100,0 % | 80,3 | 179,6 | 180,3 | 180,3 | 29 820 |
| Porto-Vecchio | 60 | 53,5 % | 68,2 % | 94,3 | 147,8 | 194,3 | 194,3 | 12 269 |
| Île-Rousse | 18 | 99,9 % | 100,0 % | 80,3 | 180,2 | 180,3 | 180,3 | 2 971 |
| Corte | 7 | 74,9 % | 94,5 % | 77,6 | 152,5 | 177,6 | 177,6 | 4 564 |
| Calvi | 13 | 52,8 % | 78,1 % | 85,0 | 137,7 | 185,0 | 185,0 | 5 236 |
| Bonifacio | 12 | 44,4 % | 64,7 % | 89,7 | 134,1 | 189,7 | 189,7 | 3 035 |
| Sartène | 4 | 48,1 % | 70,9 % | 84,5 | 132,6 | 184,5 | 184,5 | 2 473 |
| Propriano | 1 | 57,9 % | 86,4 % | 85,7 | 143,6 | 185,7 | 185,7 | 2 688 |
| Ghisonaccia | 7 | 40,0 % | 59,4 % | 87,5 | 127,5 | 187,5 | 187,5 | 3 006 |
| Cervione | 2 | 18,4 % | 29,6 % | 90,0 | 108,4 | 190,0 | 190,0 | 1 274 |
| Aléria | 4 | 49,1 % | 59,1 % | 91,2 | 140,3 | 191,2 | 191,2 | 1 703 |

### 5.3 500 m ou 1 km

Le rang corse de l'offre est quasi identique à 500 m et 1 km (ρ = 0,952). Mais le seuil change la lecture : 280 communes ont moins de 50 % de leur population desservie à 500 m, 245 à 1 km ; 18 communes passent d'une part nulle à une part positive en doublant le rayon, et 182 restent à zéro.

## 6. Limites

- **Un lieu d'arrêt n'est pas un service** : la part desservie est calculée sur la présence d'un arrêt, sans fréquence ni horaires. Les arrêts sans aucune course (170 des 554 arrêts déclarés à Ajaccio) comptent comme les autres. Le niveau de desserte est mis de côté (GTFS Haute-Corse inaccessible, train à calendrier par semaines isolées).
- **Distance à vol d'oiseau**, pas de distance à pied par le réseau routier ni de dénivelé : en Corse, un arrêt à 400 m à vol d'oiseau peut être à 15 minutes de marche.
- **Centre du carreau** : un carreau de 200 m est entier « desservi » ou non selon son centre ; l'erreur sur la distance est d'au plus 141 m. La population des carreaux de la grille est celle de 2021 (Filosofi) et couvre les ménages fiscaux ; les lieux d'arrêt datent de janvier 2026 (export) et 2026 (fichiers Corse).
- **Carreaux confidentiels** : la grille diffusée regroupe ou masque les carreaux très peu peuplés ; une très petite commune peut avoir une part calculée sur quelques habitants (le tableau 5.2 donne la population des carreaux).
- **Rattachement des carreaux** : le centre d'un carreau est affecté à la commune qui le contient (contours simplifiés à 100 m) ; un carreau à cheval sur deux communes est attribué en entier à l'une d'elles.
- **Lieux d'arrêt hors Corse** : les flux scolaires, saisonniers, maritimes, aériens et d'autocars sont retirés par le nom du flux (liste de `diagnostic_arrets.py`) ; les réseaux de transport à la demande et ceux qui ne publient pas de GTFS restent invisibles.
- **Sans population diffusée** : 13 communes de métropole (aucune en Corse).

## 7. Fichiers

- Dépôt (branche `electre_tri_opp3_offre`) : `Code/Python/opp3_offre.py` (construction), `Code/Python/rapport_opp3_offre.py` (ce rapport), `Données/electre_tri/opp3_offre_indicateurs.json` (statistiques et fiche par commune corse), `Données/electre_tri/diagnostic_opp3_offre.json`, `tests/python/test_15_opp3_offre.py`.
- Hors dépôt : `C:/These/Données2/arrets_transport/opp3_offre_communes.parquet` (les 34 740 communes de métropole). Sources : voir `PROVENANCE.txt` du même dossier et la grille Filosofi 200 m (`C:/These/Données2/medianes_france/4g/`).
- **Pas encore fait** (partie B) : configurations d'ELECTRE TRI avec ces variantes, poids de Betti recalculés, calibrage de λ, onglet.

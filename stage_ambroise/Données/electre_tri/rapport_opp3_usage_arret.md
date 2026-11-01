# Opp3 : usage ou arrêt

Analyse de sensibilité d'ELECTRE TRI : que devient le classement des communes corses si le bonus « transports en commun » d'Opp3 mesure la **présence d'une offre** (un arrêt desservi) au lieu de son **usage** (un actif de la commune qui prend les transports en commun) ? Phase 2 (version allégée) du chantier « arrêts » ; le diagnostic de la phase 1 est dans `diagnostic_arrets.md`. `opp3_desserte` (nombre de départs) est mise de côté : les données de Haute-Corse et du train manquent.

**L'indice de l'application et son Opp3 ne sont pas modifiés.** Les variantes n'existent que dans l'onglet ELECTRE TRI (six configurations ajoutées, sélectionnables) et dans ce rapport ; la configuration par défaut de l'onglet reste `v2` ; les 14 configurations précédentes, leurs 175 jeux de la référence des tests et leurs calibrages sont strictement inchangés (comparaison du contenu JSON, clé par clé, avec l'état précédent). L'indice OppChoVec est recalculé ici, hors application, avec chaque Opp3.

## Définitions et données

- **Opp3 actuel** = V + 100 × [au moins un actif de la commune va travailler en transports en commun] + 100 × [réseau de bus urbain : Ajaccio, Bastia, Porto-Vecchio, Île-Rousse]. V est la part des ménages ayant au moins une voiture (%).
- **V est disponible séparément dans les données nationales** (`100 × P23_RP_VOIT1P / P23_RP`, recensement 2023) : pour les 34 740 communes de métropole, Opp3 actuel = V + 100 × [tc] + 100 × [bus] à 7e-14 près ; pour la Corse, V, le drapeau transports en commun et le bonus bus retombent sur `sous_composantes.json` et sur `data_scores_0_10.json`.
- **`opp3_usage`** = V + 100 × [au moins un actif en transports en commun] : l'indice d'origine. Hors de Corse, rien ne change par rapport à l'Opp3 national actuel ; en Corse, seul le bonus « bus urbain » est retiré (−100 points pour les 4 communes qui l'avaient : Ajaccio, Bastia, Porto-Vecchio, Île-Rousse).
- **`opp3_arret`** = V + 100 × [au moins un arrêt desservi sur la commune], sans bonus bus. Deux versions pour la Corse : **complétée** (principale) = export des arrêts du 13 janvier 2026 complété par les fichiers actuels de Via Bastia et des chemins de fer de la Corse ; **export seul** (sensibilité). France hors Corse : export seul.
- **Arrêts** : export « Arrêts de transport en France » du Point d'accès national (13 janvier 2026, téléchargé le 31 octobre 2026), `location_type` 0 ou 1, un arrêt compte pour la commune qui le contient. Exclus partout : flux scolaires purs, saisonniers, maritimes, aériens et autocars longue distance (22 582 lignes d'arrêts de 27 flux), et les 2 lignes d'arrêt d'aéroport de l'agrégat des Pays de la Loire situées en Corse. Communes de France avec au moins un arrêt : 21 499 sans exclusion, 20 658 avec (59,6 % des 34 689 communes du calibrage).
- **Compléments pour la Corse** : Via Bastia (fichier du 25 septembre 2026, ressource 83962) : 299 arrêts retenus sur 324 déclarés, les 5 lignes « Scola » (SCOLAIRE-LIGNE-23, SCOLAIRE-LIGNE-24, SCOLAIRE-LIGNE-41, SCOLAIRE-LIGNE-51, SCOLAIRE-LIGNE-71) étant exclues ; les navettes de quartier (S1 à S10) ne sont pas scolaires et sont gardées. Chemins de fer de la Corse (ressource 83882) : 265 arrêts retenus. Corse : 135 communes avec un arrêt dans l'export filtré, 147 après compléments (Via Bastia ajoute San-Martino-di-Lota, Santa-Maria-di-Lota, Ville-di-Pietrabugno ; les chemins de fer ajoutent Bocognano, Carbuccia, Castifao, Riventosa, Soveria, Tavera, Ucciani, Venaco, Vivario).
- **Profils et seuils** : base `p20_50_80` (profils = percentiles 20, 50, 80 de la France métropolitaine, q = 0,10 et p = 0,30 écart interquartile, seuils constants) ; pour Opp3, percentiles et écart interquartile recalculés avec la variante sur les mêmes 34 740 communes de métropole ; les neuf autres indicateurs gardent leurs profils. **Poids** : égaux entre dimensions, Betti Corse (360 communes, min-max), Betti France entre les percentiles 1 et 99 (34 689 communes), recalculés avec chaque Opp3. **λ** : 0,65 pour la décomposition, puis λ de la règle v4 (classes nationales ≥ 5 %, incomparables ≤ 25 % ; plafonds de 20 % et 30 % pour information).
- **Dans l'onglet** : six configurations (variante × trois jeux de poids), sous les libellés « Opp3 : usage » et « Opp3 : arrêt (analyse de sensibilité) » ; l'Opp3 d'une commune corse y est celui de l'application (curseurs compris) plus le décalage de la variante.

| Configuration ajoutée | Libellé dans l'onglet | λ par défaut |
|---|---|---|
| `p20_50_80_usage` | Percentiles 20-50-80, Opp3 : usage | 0,65 |
| `p20_50_80_usage_betti_corse` | Percentiles 20-50-80, Opp3 : usage, poids de Betti calculés sur la Corse | 0,65 |
| `p20_50_80_usage_betti_france_p1p99` | Percentiles 20-50-80, Opp3 : usage, poids de Betti calculés sur la France, percentiles 1-99 | 0,65 |
| `p20_50_80_arret` | Percentiles 20-50-80, Opp3 : arrêt (analyse de sensibilité) | 0,65 (provisoire) |
| `p20_50_80_arret_betti_corse` | Percentiles 20-50-80, Opp3 : arrêt (analyse de sensibilité), poids de Betti calculés sur la Corse | 0,65 |
| `p20_50_80_arret_betti_france_p1p99` | Percentiles 20-50-80, Opp3 : arrêt (analyse de sensibilité), poids de Betti calculés sur la France, percentiles 1-99 | 0,65 (provisoire) |

## 1. Opp3 dans chaque variante

### 1.1 Statistiques d'Opp3

**France métropolitaine** (34 740 communes, population des profils).

| Opp3 | Drapeau (TC ou arrêt) | Moyenne | Écart-type | Q1 | Médiane | Q3 | Écart interquartile | P10 | P20 | P80 | P90 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | — | 173,1 | 40,5 | 184,8 | 193,7 | 196,2 | 11,4 | 94,7 | 100,0 | 196,6 | 197,6 |
| `opp3_usage` | 79,4 % | 173,1 | 40,5 | 184,8 | 193,7 | 196,2 | 11,4 | 94,7 | 100,0 | 196,6 | 197,6 |
| `opp3_arret` (complétée) | 59,5 % | 153,2 | 48,5 | 96,2 | 189,2 | 195,1 | 98,9 | 93,1 | 95,3 | 195,8 | 197,1 |
| `opp3_arret` (export seul) | 59,5 % | 153,2 | 48,5 | 96,2 | 189,2 | 195,1 | 99,0 | 93,1 | 95,3 | 195,8 | 197,1 |

**Corse** (360 communes).

| Opp3 | Drapeau (TC ou arrêt) | Moyenne | Écart-type | Min | Q1 | Médiane | Q3 | Écart interquartile | P10 | P20 | P80 | P90 | Max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | — | 140,9 | 53,5 | 63,6 | 89,4 | 173,1 | 192,0 | 102,6 | 82,9 | 87,6 | 192,9 | 195,2 | 294,3 |
| `opp3_usage` | 50,3 % | 139,8 | 51,5 | 63,6 | 89,4 | 173,1 | 191,9 | 102,4 | 82,9 | 87,6 | 192,8 | 194,9 | 200,0 |
| `opp3_arret` (complétée) | 40,8 % | 130,4 | 49,8 | 63,6 | 89,0 | 95,8 | 189,7 | 100,7 | 82,7 | 87,3 | 191,3 | 193,3 | 200,0 |
| `opp3_arret` (export seul) | 37,5 % | 127,1 | 49,0 | 63,6 | 88,9 | 95,2 | 188,9 | 100,1 | 82,6 | 86,7 | 190,6 | 193,3 | 200,0 |

Lecture : le drapeau « arrêt » est présent dans 59,5 % des communes de France contre 79,4 % pour le drapeau « usage » ; en Corse, 40,8 % (complétée) ou 37,5 % (export seul) contre 50,3 %. Passer à l'arrêt déplace la médiane nationale d'Opp3 de 193,7 à 189,2 et le percentile 20 de 100,0 à 95,3 ; retirer le bonus bus ne change pratiquement pas la distribution nationale (quartiles identiques à 0,00 point près).

### 1.2 Profils, seuils et condition de séparation (`p20_50_80`)

| Opp3 | Profils P20 / médiane / P80 | q | p | Marges de séparation (profils 1-2 ; 2-3) | Violation pour Opp3 | Autres indicateurs en violation |
|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | 100,0 / 193,7 / 196,6 | 1,14 | 3,41 | 86,9 ; -3,9 | oui (profils 2-3) | Cho2, Opp1, Opp2, Opp4, Vec1, Vec2, Vec3, Vec4 |
| `opp3_usage` | 100,0 / 193,7 / 196,6 | 1,14 | 3,41 | 86,9 ; -3,9 | oui (profils 2-3) | Cho2, Opp1, Opp2, Opp4, Vec1, Vec2, Vec3, Vec4 |
| `opp3_arret` (complétée) | 95,3 / 189,2 / 195,8 | 9,89 | 29,68 | 34,6 ; -52,8 | oui (profils 2-3) | Cho2, Opp1, Opp2, Opp4, Vec1, Vec2, Vec3, Vec4 |
| `opp3_arret` (export seul) | 95,3 / 189,2 / 195,8 | 9,90 | 29,69 | 34,6 ; -52,8 | oui (profils 2-3) | Cho2, Opp1, Opp2, Opp4, Vec1, Vec2, Vec3, Vec4 |

La condition de séparation (g(b_h+1) − p(b_h+1) ≥ g(b_h) + p(b_h)) n'est pas imposée dans `p20_50_80` (seuils constants) : elle est seulement signalée, comme dans la configuration d'origine. Une marge négative veut dire que les zones d'indifférence et de préférence de deux profils voisins se chevauchent. Opp3 est en violation dans 4 des 4 cas (profils 2-3 = médiane et percentile 80 ; profils 1-2 = percentile 20 et médiane) ; les autres indicateurs en violation sont les mêmes que dans `p20_50_80` (leurs profils ne changent pas).

**Effet sur les seuils.** Les seuils q et p valent 0,10 et 0,30 écart interquartile. Avec l'usage, 20,6 % des communes de France n'ont pas le drapeau : moins d'un quart, donc le premier quartile d'Opp3 reste dans le groupe qui l'a (184,8) et l'écart interquartile vaut 11,4. Avec l'arrêt, 40,5 % des communes n'ont pas le drapeau : plus d'un quart, donc le premier quartile tombe dans le groupe sans drapeau (96,2) et l'écart interquartile passe à 98,9. Les seuils q et p d'Opp3 sont multipliés par 8,7 (p = 3,4 → 29,7 points, pour un drapeau qui vaut 100 points) : une commune jusqu'à 10 points d'Opp3 sous un profil est tout de même comptée comme à son niveau (concordance complète), et la concordance ne tombe à zéro qu'à 30 points sous le profil. Ce changement d'échelle des seuils accompagne le changement de définition ; il est inclus dans les résultats de la section 2.

### 1.3 Poids de Betti, côte à côte

| Opp3 | Calcul | Poids Opp | Poids Cho | Poids Vec | Poids de l'indicateur Opp3 (= Opp ÷ 4) |
|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | Betti Corse | 48,49 % | 17,82 % | 33,69 % | 12,12 % |
| Opp3 actuel (avec bonus bus) | Betti France P1-P99 | 41,58 % | 26,24 % | 32,18 % | 10,40 % |
| `opp3_usage` | Betti Corse | 49,86 % | 17,66 % | 32,48 % | 12,46 % |
| `opp3_usage` | Betti France P1-P99 | 41,58 % | 26,24 % | 32,18 % | 10,40 % |
| `opp3_arret` (complétée) | Betti Corse | 50,36 % | 16,43 % | 33,21 % | 12,59 % |
| `opp3_arret` (complétée) | Betti France P1-P99 | 45,30 % | 23,99 % | 30,71 % | 11,32 % |
| `opp3_arret` (export seul) | Betti Corse | 50,18 % | 16,30 % | 33,52 % | 12,54 % |
| `opp3_arret` (export seul) | Betti France P1-P99 | 45,30 % | 23,99 % | 30,71 % | 11,32 % |

Lecture : les poids de Betti dépendent du coefficient de variation de chaque dimension et de leurs corrélations ; un Opp3 plus dispersé ou moins corrélé aux autres dimensions fait varier le poids d'Opp. Poids égaux : 33,33 % par dimension, 8,33 % pour Opp3.

### 1.4 λ de la règle v4

| Opp3 | Poids | λ (plafond 20 %) | λ (plafond 25 %, règle v4) | λ (plafond 30 %) | λ retenu | Plus petite classe nationale à λ = 0,65 | Incomparables à λ = 0,65 |
|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | poids égaux | aucun | 0,65 | 0,65 | 0,65 | 6,4 % | 20,7 % |
| Opp3 actuel (avec bonus bus) | Betti Corse | 0,60 | 0,65 | 0,65 | 0,65 | 8,4 % | 20,0 % |
| Opp3 actuel (avec bonus bus) | Betti France P1-P99 | aucun | 0,65 | 0,65 | 0,65 | 7,2 % | 21,3 % |
| `opp3_usage` | poids égaux | aucun | 0,65 | 0,65 | 0,65 | 6,4 % | 20,7 % |
| `opp3_usage` | Betti Corse | 0,60 | 0,65 | 0,65 | 0,65 | 8,4 % | 20,0 % |
| `opp3_usage` | Betti France P1-P99 | aucun | 0,65 | 0,65 | 0,65 | 7,2 % | 21,3 % |
| `opp3_arret` (complétée) | poids égaux | aucun | aucun | aucun | 0,65 (provisoire) | 4,9 % | 17,6 % |
| `opp3_arret` (complétée) | Betti Corse | 0,65 | 0,65 | 0,65 | 0,65 | 5,2 % | 16,0 % |
| `opp3_arret` (complétée) | Betti France P1-P99 | aucun | aucun | aucun | 0,65 (provisoire) | 4,8 % | 17,8 % |
| `opp3_arret` (export seul) | poids égaux | aucun | aucun | aucun | 0,65 (provisoire) | 4,9 % | 17,6 % |
| `opp3_arret` (export seul) | Betti Corse | 0,65 | 0,65 | 0,65 | 0,65 | 5,2 % | 16,0 % |
| `opp3_arret` (export seul) | Betti France P1-P99 | aucun | aucun | aucun | 0,65 (provisoire) | 4,8 % | 17,8 % |

Pour les configurations dont la règle v4 donne « aucun », aucun λ de la grille (0,50 à 0,85) ne laisse toutes les classes nationales à 5 % ou plus ; le λ retenu est alors provisoire (celui qui maximise la plus petite classe parmi ceux qui respectent le plafond d'incomparables). Configurations concernées : `opp3_arret` (complétée) avec poids égaux, `opp3_arret` (complétée) avec Betti France P1-P99, `opp3_arret` (export seul) avec poids égaux, `opp3_arret` (export seul) avec Betti France P1-P99. Dans tous les cas le λ retenu est 0,65, donc la décomposition à λ de la règle v4 (section 2) est identique à celle de λ = 0,65 ; elle est quand même présentée à part. Pour `opp3_arret` à poids égaux, la plus petite classe nationale à λ = 0,65 est de 4,9 %, juste sous le seuil de 5 %.

## 2. Décomposition pas à pas

Quatre étapes pour chaque jeu de poids : **Opp3 actuel** (avec le bonus bus) → **`opp3_usage`** (effet du retrait du bonus bus) → **`opp3_arret` complétée** (effet du passage de l'usage à l'arrêt) → **`opp3_arret` export seul** (effet de la complétion de la Corse). Chaque étape a ses propres profils, seuils et poids (Betti recalculé) ; seul Opp3 change. Effectifs de la Corse (360 communes) par classe, de la plus basse à la plus haute : Bien en deçà / En deçà / Niveau national / Quart supérieur. France : 34 689 communes, en %. « Contrastées » = classe prudente différente de la classe favorable. « Évolution » = nombre de communes dont la classe prudente monte / ne change pas / baisse par rapport à l'étape précédente.

### 2.1 À λ = 0,65

**Poids égaux**

| Étape | λ | Corse : prudente | Corse : favorable | Contrastées | Évolution (monte / identique / baisse) | France : prudente | France : favorable | France : incomparables |
|---|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | 0,65 | [128, 198, 33, 1] | [31, 205, 123, 1] | 162 | — | 6,4 / 36,0 / 43,6 / 14,0 % | 1,1 / 24,9 / 59,9 / 14,0 % | 20,7 % |
| `opp3_usage` | 0,65 | [128, 198, 33, 1] | [31, 205, 123, 1] | 162 | 0 / 360 / 0 | 6,4 / 36,0 / 43,6 / 14,0 % | 1,1 / 24,9 / 59,9 / 14,0 % | 20,7 % |
| `opp3_arret` (complétée) | 0,65 | [98, 227, 34, 1] | [30, 209, 120, 1] | 135 | 38 / 314 / 8 | 4,9 / 37,3 / 43,4 / 14,5 % | 1,2 / 26,6 / 57,8 / 14,5 % | 17,6 % |
| `opp3_arret` (export seul) | 0,65 | [98, 229, 33, 0] | [31, 208, 121, 0] | 136 | 0 / 358 / 2 | 4,9 / 37,3 / 43,4 / 14,5 % | 1,2 / 26,6 / 57,8 / 14,5 % | 17,6 % |

**Betti Corse**

| Étape | λ | Corse : prudente | Corse : favorable | Contrastées | Évolution (monte / identique / baisse) | France : prudente | France : favorable | France : incomparables |
|---|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | 0,65 | [165, 162, 31, 2] | [47, 213, 97, 3] | 160 | — | 8,4 / 40,1 / 40,7 / 10,8 % | 1,6 / 33,0 / 53,9 / 11,4 % | 20,0 % |
| `opp3_usage` | 0,65 | [163, 165, 30, 2] | [47, 212, 98, 3] | 160 | 2 / 357 / 1 | 8,4 / 40,1 / 40,7 / 10,8 % | 1,7 / 33,0 / 53,8 / 11,4 % | 20,0 % |
| `opp3_arret` (complétée) | 0,65 | [112, 220, 26, 2] | [47, 222, 89, 2] | 115 | 60 / 286 / 14 | 5,2 / 45,2 / 38,6 / 11,0 % | 1,5 / 36,6 / 50,4 / 11,5 % | 16,0 % |
| `opp3_arret` (export seul) | 0,65 | [114, 220, 25, 1] | [48, 221, 90, 1] | 117 | 0 / 356 / 4 | 5,2 / 45,2 / 38,7 / 10,9 % | 1,5 / 36,6 / 50,4 / 11,5 % | 16,0 % |

**Betti France P1-P99**

| Étape | λ | Corse : prudente | Corse : favorable | Contrastées | Évolution (monte / identique / baisse) | France : prudente | France : favorable | France : incomparables |
|---|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | 0,65 | [144, 182, 32, 2] | [38, 212, 108, 2] | 158 | — | 7,2 / 38,8 / 42,1 / 11,9 % | 1,2 / 28,6 / 58,0 / 12,2 % | 21,3 % |
| `opp3_usage` | 0,65 | [144, 183, 31, 2] | [38, 212, 108, 2] | 159 | 0 / 359 / 1 | 7,2 / 38,9 / 42,1 / 11,9 % | 1,2 / 28,6 / 58,0 / 12,2 % | 21,3 % |
| `opp3_arret` (complétée) | 0,65 | [106, 221, 31, 2] | [39, 217, 102, 2] | 120 | 48 / 301 / 11 | 4,8 / 42,5 / 40,6 / 12,0 % | 1,2 / 31,8 / 54,8 / 12,2 % | 17,8 % |
| `opp3_arret` (export seul) | 0,65 | [106, 223, 30, 1] | [40, 216, 103, 1] | 121 | 0 / 358 / 2 | 4,8 / 42,5 / 40,6 / 12,0 % | 1,2 / 31,8 / 54,8 / 12,2 % | 17,8 % |

### 2.2 À λ de la règle v4 de chaque configuration

Le λ de la règle v4 vaut 0,65 pour les douze configurations (voir 1.4) ; les résultats sont donc ceux de 2.1. Les valeurs retenues sont rappelées dans la colonne λ ; * = λ provisoire.

**Poids égaux**

| Étape | λ | Corse : prudente | Corse : favorable | Contrastées | Évolution (monte / identique / baisse) | France : prudente | France : favorable | France : incomparables |
|---|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | 0,65 | [128, 198, 33, 1] | [31, 205, 123, 1] | 162 | — | 6,4 / 36,0 / 43,6 / 14,0 % | 1,1 / 24,9 / 59,9 / 14,0 % | 20,7 % |
| `opp3_usage` | 0,65 | [128, 198, 33, 1] | [31, 205, 123, 1] | 162 | 0 / 360 / 0 | 6,4 / 36,0 / 43,6 / 14,0 % | 1,1 / 24,9 / 59,9 / 14,0 % | 20,7 % |
| `opp3_arret` (complétée) | 0,65* | [98, 227, 34, 1] | [30, 209, 120, 1] | 135 | 38 / 314 / 8 | 4,9 / 37,3 / 43,4 / 14,5 % | 1,2 / 26,6 / 57,8 / 14,5 % | 17,6 % |
| `opp3_arret` (export seul) | 0,65* | [98, 229, 33, 0] | [31, 208, 121, 0] | 136 | 0 / 358 / 2 | 4,9 / 37,3 / 43,4 / 14,5 % | 1,2 / 26,6 / 57,8 / 14,5 % | 17,6 % |

**Betti Corse**

| Étape | λ | Corse : prudente | Corse : favorable | Contrastées | Évolution (monte / identique / baisse) | France : prudente | France : favorable | France : incomparables |
|---|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | 0,65 | [165, 162, 31, 2] | [47, 213, 97, 3] | 160 | — | 8,4 / 40,1 / 40,7 / 10,8 % | 1,6 / 33,0 / 53,9 / 11,4 % | 20,0 % |
| `opp3_usage` | 0,65 | [163, 165, 30, 2] | [47, 212, 98, 3] | 160 | 2 / 357 / 1 | 8,4 / 40,1 / 40,7 / 10,8 % | 1,7 / 33,0 / 53,8 / 11,4 % | 20,0 % |
| `opp3_arret` (complétée) | 0,65 | [112, 220, 26, 2] | [47, 222, 89, 2] | 115 | 60 / 286 / 14 | 5,2 / 45,2 / 38,6 / 11,0 % | 1,5 / 36,6 / 50,4 / 11,5 % | 16,0 % |
| `opp3_arret` (export seul) | 0,65 | [114, 220, 25, 1] | [48, 221, 90, 1] | 117 | 0 / 356 / 4 | 5,2 / 45,2 / 38,7 / 10,9 % | 1,5 / 36,6 / 50,4 / 11,5 % | 16,0 % |

**Betti France P1-P99**

| Étape | λ | Corse : prudente | Corse : favorable | Contrastées | Évolution (monte / identique / baisse) | France : prudente | France : favorable | France : incomparables |
|---|---|---|---|---|---|---|---|---|
| Opp3 actuel (avec bonus bus) | 0,65 | [144, 182, 32, 2] | [38, 212, 108, 2] | 158 | — | 7,2 / 38,8 / 42,1 / 11,9 % | 1,2 / 28,6 / 58,0 / 12,2 % | 21,3 % |
| `opp3_usage` | 0,65 | [144, 183, 31, 2] | [38, 212, 108, 2] | 159 | 0 / 359 / 1 | 7,2 / 38,9 / 42,1 / 11,9 % | 1,2 / 28,6 / 58,0 / 12,2 % | 21,3 % |
| `opp3_arret` (complétée) | 0,65* | [106, 221, 31, 2] | [39, 217, 102, 2] | 120 | 48 / 301 / 11 | 4,8 / 42,5 / 40,6 / 12,0 % | 1,2 / 31,8 / 54,8 / 12,2 % | 17,8 % |
| `opp3_arret` (export seul) | 0,65* | [106, 223, 30, 1] | [40, 216, 103, 1] | 121 | 0 / 358 / 2 | 4,8 / 42,5 / 40,6 / 12,0 % | 1,2 / 31,8 / 54,8 / 12,2 % | 17,8 % |

### 2.3 Communes dont la classe prudente change au passage de l'usage à l'arrêt (λ = 0,65)

- **Poids égaux** : 38 communes montent, 8 baissent. Montent : Bastelica (Bien en deçà → En deçà), Campo (En deçà → Niveau national), Carbini (Bien en deçà → En deçà), Carpineto (Bien en deçà → En deçà), Casevecchie (Bien en deçà → En deçà), Cognocoli-Monticchi (Bien en deçà → En deçà), Corrano (Bien en deçà → En deçà), Costa (En deçà → Niveau national), Ersa (Bien en deçà → En deçà), Feliceto (Bien en deçà → En deçà), Focicchia (Bien en deçà → En deçà), Frasseto (En deçà → Niveau national), Ghisoni (Bien en deçà → En deçà), Grossa (Bien en deçà → En deçà), Lama (Bien en deçà → En deçà), Lano (Bien en deçà → En deçà), Monacia-d'Aullène (Bien en deçà → En deçà), Montegrosso (En deçà → Niveau national), Morsiglia (Bien en deçà → En deçà), Occhiatana (En deçà → Niveau national), Ogliastro (Bien en deçà → En deçà), Olcani (Bien en deçà → En deçà), Olmi-Cappella (Bien en deçà → En deçà), Ortiporio (Bien en deçà → En deçà), Penta-Acquatella (Bien en deçà → En deçà), Petreto-Bicchisano (En deçà → Niveau national), Piedipartino (Bien en deçà → En deçà), Pietra-di-Verde (Bien en deçà → En deçà), Rezza (Bien en deçà → En deçà), San-Martino-di-Lota (En deçà → Quart supérieur), Sant'Andréa-di-Bozio (Bien en deçà → En deçà), Santa-Reparata-di-Moriani (Bien en deçà → En deçà), Santo-Pietro-di-Tenda (Bien en deçà → En deçà), Sorbo-Ocagnano (Bien en deçà → En deçà), Sorio (Bien en deçà → En deçà), Speloncato (Bien en deçà → En deçà), Ville-di-Pietrabugno (En deçà → Niveau national), Zalana (Bien en deçà → En deçà). Baissent : Appietto (Niveau national → En deçà), Bastelicaccia (Quart supérieur → Niveau national), Eccica-Suarella (Niveau national → En deçà), Granace (Niveau national → En deçà), Olmeta-di-Tuda (Niveau national → En deçà), Porri (Niveau national → En deçà), Rutali (Niveau national → En deçà), Vallecalle (Niveau national → En deçà).
- **Betti Corse** : 60 communes montent, 14 baissent. Montent : Ajaccio (En deçà → Niveau national), Alando (Bien en deçà → En deçà), Alzi (Bien en deçà → En deçà), Ambiegna (Bien en deçà → En deçà), Arbori (Bien en deçà → En deçà), Aregno (Bien en deçà → En deçà), Asco (Bien en deçà → En deçà), Bastelica (Bien en deçà → En deçà), Calcatoggio (Bien en deçà → En deçà), Cannelle (Bien en deçà → En deçà), Carcheto-Brustico (Bien en deçà → En deçà), Casamaccioli (Bien en deçà → En deçà), Castifao (Bien en deçà → En deçà), Castiglione (Bien en deçà → En deçà), Chisa (Bien en deçà → En deçà), Cognocoli-Monticchi (Bien en deçà → En deçà), Corscia (Bien en deçà → En deçà), Costa (En deçà → Niveau national), Cozzano (Bien en deçà → En deçà), Cristinacce (Bien en deçà → En deçà), Croce (Bien en deçà → En deçà), Feliceto (Bien en deçà → En deçà), Fozzano (Bien en deçà → En deçà), Gavignano (Bien en deçà → En deçà), Ghisoni (Bien en deçà → En deçà), Grossa (Bien en deçà → En deçà), Guitera-les-Bains (Bien en deçà → En deçà), Lopigna (Bien en deçà → En deçà), Loreto-di-Casinca (Bien en deçà → En deçà), Loreto-di-Tallano (Bien en deçà → En deçà), Meria (Bien en deçà → En deçà), Monacia-d'Aullène (Bien en deçà → En deçà), Montegrosso (En deçà → Niveau national), Morsiglia (Bien en deçà → En deçà), Noceta (Bien en deçà → En deçà), Occhiatana (En deçà → Niveau national), Ogliastro (Bien en deçà → En deçà), Olmi-Cappella (Bien en deçà → En deçà), Ortiporio (Bien en deçà → En deçà), Partinello (Bien en deçà → En deçà), Patrimonio (En deçà → Niveau national), Pero-Casevecchie (Bien en deçà → En deçà), Pietra-di-Verde (Bien en deçà → En deçà), Pietroso (Bien en deçà → En deçà), Rosazia (Bien en deçà → En deçà), Sampolo (Bien en deçà → En deçà), San-Gavino-di-Tenda (Bien en deçà → En deçà), San-Giovanni-di-Moriani (Bien en deçà → En deçà), San-Lorenzo (Bien en deçà → En deçà), San-Martino-di-Lota (En deçà → Quart supérieur), Scata (Bien en deçà → En deçà), Sisco (En deçà → Niveau national), Sorbo-Ocagnano (Bien en deçà → En deçà), Sorbollano (Bien en deçà → En deçà), Speloncato (Bien en deçà → En deçà), Stazzona (Bien en deçà → En deçà), Tolla (Bien en deçà → En deçà), Tox (Bien en deçà → En deçà), Ville-di-Pietrabugno (En deçà → Niveau national), Zicavo (Bien en deçà → En deçà). Baissent : Bastelicaccia (Quart supérieur → Niveau national), Calacuccia (En deçà → Bien en deçà), Ciamannacce (Niveau national → En deçà), Cuttoli-Corticchiato (Niveau national → En deçà), Eccica-Suarella (Niveau national → En deçà), Matra (Niveau national → En deçà), Moltifao (Niveau national → En deçà), Oletta (Niveau national → En deçà), Olmeta-di-Tuda (Niveau national → En deçà), Peri (Niveau national → En deçà), Poggio-Mezzana (Niveau national → En deçà), Vallecalle (Niveau national → En deçà), Vero (Niveau national → En deçà), Viggianello (Niveau national → En deçà).
- **Betti France P1-P99** : 48 communes montent, 11 baissent. Montent : Ajaccio (En deçà → Niveau national), Alzi (Bien en deçà → En deçà), Ambiegna (Bien en deçà → En deçà), Arbori (Bien en deçà → En deçà), Asco (Bien en deçà → En deçà), Bastelica (Bien en deçà → En deçà), Carcheto-Brustico (Bien en deçà → En deçà), Castifao (Bien en deçà → En deçà), Castiglione (Bien en deçà → En deçà), Chisa (Bien en deçà → En deçà), Cognocoli-Monticchi (Bien en deçà → En deçà), Corrano (Bien en deçà → En deçà), Corscia (Bien en deçà → En deçà), Costa (En deçà → Niveau national), Feliceto (Bien en deçà → En deçà), Focicchia (Bien en deçà → En deçà), Frasseto (En deçà → Niveau national), Gavignano (Bien en deçà → En deçà), Ghisoni (Bien en deçà → En deçà), Grossa (Bien en deçà → En deçà), Lama (Bien en deçà → En deçà), Lopigna (Bien en deçà → En deçà), Loreto-di-Tallano (Bien en deçà → En deçà), Monacia-d'Aullène (Bien en deçà → En deçà), Montegrosso (En deçà → Niveau national), Morsiglia (Bien en deçà → En deçà), Moïta (Bien en deçà → En deçà), Occhiatana (En deçà → Niveau national), Ogliastro (Bien en deçà → En deçà), Olcani (Bien en deçà → En deçà), Olmi-Cappella (Bien en deçà → En deçà), Ortiporio (Bien en deçà → En deçà), Pero-Casevecchie (Bien en deçà → En deçà), Petreto-Bicchisano (En deçà → Niveau national), Piedipartino (Bien en deçà → En deçà), Pietra-di-Verde (Bien en deçà → En deçà), Quenza (Bien en deçà → En deçà), Rosazia (Bien en deçà → En deçà), San-Gavino-di-Tenda (Bien en deçà → En deçà), San-Martino-di-Lota (En deçà → Quart supérieur), Santa-Reparata-di-Moriani (Bien en deçà → En deçà), Sisco (En deçà → Niveau national), Sorbo-Ocagnano (Bien en deçà → En deçà), Sorbollano (Bien en deçà → En deçà), Speloncato (Bien en deçà → En deçà), Stazzona (Bien en deçà → En deçà), Ville-di-Pietrabugno (En deçà → Niveau national), Zicavo (Bien en deçà → En deçà). Baissent : Bastelicaccia (Quart supérieur → Niveau national), Campi (Niveau national → En deçà), Eccica-Suarella (Niveau national → En deçà), Matra (Niveau national → En deçà), Oletta (Niveau national → En deçà), Olmeta-di-Tuda (Niveau national → En deçà), Orto (En deçà → Bien en deçà), Porri (Niveau national → En deçà), Rutali (Niveau national → En deçà), Vallecalle (Niveau national → En deçà), Vero (Niveau national → En deçà).

Lecture : retirer le bonus bus change 0 / 3 / 1 classe(s) prudente(s) (poids égaux / Betti Corse / Betti France P1-P99). Passer à l'arrêt retire 100 points d'Opp3 aux 83 communes avec usager mais sans arrêt et en ajoute 100 aux 49 communes avec arrêt mais sans usager, et change aussi les profils nationaux d'Opp3 ; la classe prudente change pour 46 / 74 / 59 communes (mêmes jeux de poids). Compléter la Corse par Via Bastia et les chemins de fer ajoute 12 communes avec arrêt et change 2 / 4 / 2 classe(s) prudente(s) (dernière ligne de chaque tableau).

## 3. Croisement usage × arrêt en Corse

Usage = au moins un actif de la commune va travailler en transports en commun (bonus actuel d'Opp3, recensement 2023). Arrêt = au moins un arrêt desservi, avec les exclusions ci-dessus. Les effectifs de la phase 1 (89 / 92 / 46 / 133) sont retrouvés avec l'export seul : les exclusions ne changent aucune case en Corse.

| Case | Arrêt : export complété (principale) | Arrêt : export seul (sensibilité) |
|---|---|---|
| usage et arrêt | 98 | 89 |
| usage sans arrêt | 83 | 92 |
| arrêt sans usage | 49 | 46 |
| ni l'un ni l'autre | 130 | 133 |

Répartition de la **classe prudente** par case, dans chaque variante, à λ = 0,65 (effectifs, de la classe la plus basse à la plus haute : Bien en deçà / En deçà / Niveau national / Quart supérieur). Les cases sont celles de l'arrêt complété.

**Poids égaux**

| Case (effectif) | actuel | usage | arrêt complétée | arrêt export seul |
|---|---|---|---|---|
| usage et arrêt (98) | [22, 60, 16, 0] | [22, 60, 16, 0] | [22, 56, 19, 1] | [22, 58, 18, 0] |
| usage sans arrêt (83) | [15, 53, 14, 1] | [15, 53, 14, 1] | [15, 60, 8, 0] | [15, 60, 8, 0] |
| arrêt sans usage (49) | [22, 27, 0, 0] | [22, 27, 0, 0] | [13, 32, 4, 0] | [13, 32, 4, 0] |
| ni l'un ni l'autre (130) | [69, 58, 3, 0] | [69, 58, 3, 0] | [48, 79, 3, 0] | [48, 79, 3, 0] |

**Betti Corse**

| Case (effectif) | actuel | usage | arrêt complétée | arrêt export seul |
|---|---|---|---|---|
| usage et arrêt (98) | [21, 60, 16, 1] | [19, 63, 15, 1] | [19, 57, 20, 2] | [20, 58, 19, 1] |
| usage sans arrêt (83) | [17, 51, 14, 1] | [17, 51, 14, 1] | [17, 63, 3, 0] | [17, 63, 3, 0] |
| arrêt sans usage (49) | [30, 19, 0, 0] | [30, 19, 0, 0] | [13, 34, 2, 0] | [14, 33, 2, 0] |
| ni l'un ni l'autre (130) | [97, 32, 1, 0] | [97, 32, 1, 0] | [63, 66, 1, 0] | [63, 66, 1, 0] |

**Betti France P1-P99**

| Case (effectif) | actuel | usage | arrêt complétée | arrêt export seul |
|---|---|---|---|---|
| usage et arrêt (98) | [19, 61, 17, 1] | [19, 62, 16, 1] | [18, 57, 21, 2] | [18, 59, 20, 1] |
| usage sans arrêt (83) | [16, 52, 14, 1] | [16, 52, 14, 1] | [16, 61, 6, 0] | [16, 61, 6, 0] |
| arrêt sans usage (49) | [26, 23, 0, 0] | [26, 23, 0, 0] | [13, 33, 3, 0] | [13, 33, 3, 0] |
| ni l'un ni l'autre (130) | [83, 46, 1, 0] | [83, 46, 1, 0] | [59, 70, 1, 0] | [59, 70, 1, 0] |

Répartition de la **classe favorable**, mêmes cases, poids égaux, λ = 0,65.

| Case (effectif) | actuel | usage | arrêt complétée | arrêt export seul |
|---|---|---|---|---|
| usage et arrêt (98) | [2, 63, 33, 0] | [2, 63, 33, 0] | [2, 63, 32, 1] | [3, 62, 33, 0] |
| usage sans arrêt (83) | [2, 46, 34, 1] | [2, 46, 34, 1] | [8, 44, 31, 0] | [8, 44, 31, 0] |
| arrêt sans usage (49) | [7, 33, 9, 0] | [7, 33, 9, 0] | [2, 37, 10, 0] | [2, 37, 10, 0] |
| ni l'un ni l'autre (130) | [20, 63, 47, 0] | [20, 63, 47, 0] | [18, 65, 47, 0] | [18, 65, 47, 0] |

Listes des communes (arrêt complété).

- **Usage et arrêt (98)** : Afa, Aiti, Ajaccio, Albertacce, Albitreccia, Algajola, Altiani, Aléria, Aullène, Bastia, Belgodère, Biguglia, Bocognano, Bonifacio, Borgo, Brando, Calacuccia, Calcatoggio, Calenzana, Calvi, Carbuccia, Cargèse, Casaglione, Casalabriva, Castello-di-Rostino, Cauro, Cervione, Coggia, Conca, Corbara, Corte, Figari, Frasseto, Furiani, Galéria, Ghisonaccia, Grosseto-Prugna, Lecci, Linguizzetta, Lucciana, Lumio, Luri, Monticello, Morosaglia, Novella, Occhiatana, Olmeto, Olmiccia, Omessa, Palasca, Palneca, Patrimonio, Penta-di-Casinca, Piana, Pietracorbara, Pietralba, Pila-Canale, Pioggiola, Porto-Vecchio, Propriano, Prunelli-di-Fiumorbo, Quenza, Renno, Rogliano, Saint-Florent, Sainte-Lucie-de-Tallano, San-Gavino-di-Carbini, San-Giuliano, San-Martino-di-Lota, San-Nicolao, Sant'Antonino, Santa-Maria-di-Lota, Santa-Reparata-di-Balagna, Sari-Solenzara, Sarrola-Carcopino, Sartène, Serra-di-Ferro, Serra-di-Fiumorbo, Serra-di-Scopamène, Sisco, Sotta, Soveria, Talasani, Tallone, Tavera, Urbalacone, Urtaca, Venaco, Ventiseri, Venzolasca, Vescovato, Vico, Ville-di-Pietrabugno, Vivario, Volpajola, Zilia, Zonza, Île-Rousse.
- **Usage sans arrêt (83)** : Aghione, Alata, Appietto, Arro, Azilone-Ampaza, Bastelicaccia, Bilia, Bisinchi, Campana, Campi, Canale-di-Verde, Canari, Cargiaca, Casabianca, Casalta, Castellare-di-Casinca, Castineta, Centuri, Chiatra, Ciamannacce, Coti-Chiavari, Crocicchia, Cuttoli-Corticchiato, Eccica-Suarella, Farinole, Foce, Forciolo, Granace, Isolaccio-di-Fiumorbo, Lento, Letia, Matra, Moca-Croce, Moltifao, Moncale, Monte, Murato, Nonza, Novale, Ocana, Oletta, Olmeta-di-Tuda, Olmo, Pancheraccia, Peri, Piazzali, Piedicorte-di-Gaggio, Pietrosella, Piobetta, Piève, Poggio-Mezzana, Poggio-d'Oletta, Poggio-di-Venaco, Poggiolo, Porri, Prunelli-di-Casacconi, Pruno, Quercitello, Rapale, Rutali, San-Damiano, Sant'Andréa-di-Cotone, Santa-Lucia-di-Mercurio, Santa-Lucia-di-Moriani, Santa-Maria-Poggio, Santo-Pietro-di-Venaco, Sari-d'Orcino, Scolca, Sermano, Silvareccio, Soccia, Solaro, Sollacaro, Tavaco, Valle-di-Campoloro, Valle-di-Mezzana, Valle-di-Rostino, Vallecalle, Velone-Orneto, Vero, Viggianello, Vignale, Zigliara.
- **Arrêt sans usage (49)** : Aregno, Asco, Avapessa, Barbaggio, Barrettali, Cagnano, Campo, Castifao, Cateri, Cognocoli-Monticchi, Corrano, Corscia, Costa, Cozzano, Cristinacce, Feliceto, Guitera-les-Bains, Lama, Levie, Manso, Marignana, Mausoléo, Meria, Monacia-d'Aullène, Montegrosso, Muro, Nessa, Olmi-Cappella, Osani, Ota, Partinello, Petreto-Bicchisano, Pianottoli-Caldarello, Pigna, Pino, Riventosa, San-Gavino-di-Fiumorbo, Santa-Maria-Siché, Santo-Pietro-di-Tenda, Serriera, Sorbo-Ocagnano, Sorbollano, Speloncato, Ucciani, Ville-di-Paraso, Zicavo, Zévaco, Érone, Évisa.
- **Ni l'un ni l'autre (130)** : Alando, Altagène, Alzi, Ambiegna, Ampriani, Antisanti, Arbellara, Arbori, Argiusta-Moriccio, Azzana, Balogna, Bastelica, Belvédère-Campomoro, Bigorno, Bustanico, Cambia, Campile, Campitello, Canavaggia, Cannelle, Carbini, Carcheto-Brustico, Cardo-Torgia, Carpineto, Carticasi, Casamaccioli, Casanova, Casevecchie, Castellare-di-Mercurio, Castiglione, Castirla, Chisa, Croce, Erbajolo, Ersa, Favalello, Felce, Ficaja, Focicchia, Fozzano, Gavignano, Ghisoni, Giocatojo, Giuncaggio, Giuncheto, Grossa, Guagno, Guargualé, Lano, Lavatoggio, Lopigna, Loreto-di-Casinca, Loreto-di-Tallano, Lozzi, Lugo-di-Nazza, Mazzola, Mela, Monacia-d'Orezza, Morsiglia, Moïta, Muracciole, Murzo, Nocario, Noceta, Ogliastro, Olcani, Olivese, Olmeta-di-Capocorso, Ortale, Ortiporio, Orto, Parata, Pastricciola, Penta-Acquatella, Perelli, Pero-Casevecchie, Pianello, Piano, Piazzole, Pie-d'Orezza, Piedicroce, Piedigriggio, Piedipartino, Pietra-di-Verde, Pietraserena, Pietricaggio, Pietroso, Poggio-Marinaccio, Poggio-di-Nazza, Polveroso, Popolasca, Porta, Prato-di-Giovellina, Quasquara, Rapaggio, Rezza, Rosazia, Rospigliani, Rusio, Salice, Saliceto, Sampolo, San-Gavino-d'Ampugnani, San-Gavino-di-Tenda, San-Giovanni-di-Moriani, San-Lorenzo, Sant'Andréa-d'Orcino, Sant'Andréa-di-Bozio, Santa-Maria-Figaniella, Santa-Reparata-di-Moriani, Scata, Sorio, Stazzona, Taglio-Isolaccio, Tarrano, Tasso, Tolla, Tomino, Tox, Tralonca, Valle-d'Alesani, Valle-d'Orezza, Vallica, Verdèse, Vezzani, Villanova, Zalana, Zoza, Zuani, Zérubia.

## 4. Communes à suivre

Cellule : classe prudente / classe favorable · fiabilité (part des 400 tirages, graine 42, λ tiré dans [0,55 ; 0,75], qui redonnent la classe modale ; entre parenthèses le pourcentage) · critères qui retiennent la commune sous le profil suivant (perte de concordance pondérée la plus forte, deux critères au plus) · λ = 0,65. « Opp3 » : valeur d'Opp3 de la commune dans la variante.

Groupes : villes demandées (Ajaccio, Bastia, Porto-Vecchio, Île-Rousse, Corte) ; communes avec quartier prioritaire (Ajaccio, Bastia, Porto-Vecchio) ; cinq premières communes de l'indice actuel en mode égal (Afa, Bastelicaccia, Alata, Eccica-Suarella, Appietto) et en mode Betti Corse (Afa, Bastelicaccia, Alata, Eccica-Suarella, Cauro) ; communes « au niveau national » du rapport sur les profils de la v3 (Afa, Alata, Appietto, Bastelicaccia, Biguglia, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Matra, Santa-Maria-di-Lota, Villanova) et les douze de la demande d'origine (Campi, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Granace, Matra, Porri, Prato-di-Giovellina, Quercitello, Santa-Maria-di-Lota, Sermano, Villanova).

### 4.1 Poids égaux

| Commune | Groupe | Opp3 : actuel / usage / arrêt | actuel | usage | arrêt complétée | arrêt export seul |
|---|---|---|---|---|---|---|
| Ajaccio | ville ; quartier prioritaire | 287 / 187 / 187 | En deçà / Niveau national · fragile (44 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | En deçà / Niveau national · moyenne (58 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | En deçà / Niveau national · fragile (44 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | En deçà / Niveau national · fragile (44 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 |
| Bastia | ville ; quartier prioritaire | 280 / 180 / 180 | Bien en deçà / En deçà · bonne (79 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | Bien en deçà / En deçà · bonne (79 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | Bien en deçà / En deçà · bonne (79 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | Bien en deçà / En deçà · bonne (79 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 |
| Porto-Vecchio | ville ; quartier prioritaire | 294 / 194 / 194 | Niveau national / Niveau national · moyenne (52 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | Niveau national / Niveau national · moyenne (52 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | Niveau national / Niveau national · moyenne (52 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 | Niveau national / Niveau national · moyenne (52 %) · Droit de vote −0,167, Quartiers prioritaires −0,167 |
| Île-Rousse | ville | 280 / 180 / 180 | En deçà / En deçà · bonne (72 %) · Droit de vote −0,167, Emploi stable −0,083 | En deçà / En deçà · bonne (73 %) · Droit de vote −0,167, Emploi stable −0,083 | En deçà / En deçà · bonne (72 %) · Droit de vote −0,167, Emploi stable −0,083 | En deçà / En deçà · bonne (72 %) · Droit de vote −0,167, Emploi stable −0,083 |
| Corte | ville | 178 / 178 / 178 | En deçà / En deçà · bonne (82 %) · Droit de vote −0,167, Services −0,083 | En deçà / En deçà · bonne (82 %) · Droit de vote −0,167, Services −0,083 | En deçà / En deçà · bonne (76 %) · Droit de vote −0,167, Services −0,083 | En deçà / En deçà · bonne (76 %) · Droit de vote −0,167, Services −0,083 |
| Afa | premières indice égal ; premières indice Betti ; niveau national v3 | 195 / 195 / 195 | Niveau national / Niveau national · moyenne (53 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (53 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (55 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (55 %) · Droit de vote −0,167, Logement −0,083 |
| Bastelicaccia | premières indice égal ; premières indice Betti ; niveau national v3 | 197 / 197 / 97 | Quart supérieur / Quart supérieur · moyenne (68 %) · — | Quart supérieur / Quart supérieur · moyenne (68 %) · — | Niveau national / Niveau national · fragile (41 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · fragile (41 %) · Droit de vote −0,167, Logement −0,083 |
| Alata | premières indice égal ; premières indice Betti ; niveau national v3 | 196 / 196 / 96 | Niveau national / Niveau national · fragile (44 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · fragile (44 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · fragile (49 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · fragile (49 %) · Droit de vote −0,167, Logement −0,083 |
| Eccica-Suarella | premières indice égal ; premières indice Betti | 197 / 197 / 97 | Niveau national / Niveau national · fragile (42 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · fragile (42 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · bonne (72 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · bonne (72 %) · Droit de vote −0,167, Logement −0,083 |
| Appietto | premières indice égal ; niveau national v3 | 196 / 196 / 96 | Niveau national / Niveau national · bonne (82 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (82 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · moyenne (58 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · moyenne (58 %) · Droit de vote −0,167, Logement −0,083 |
| Cauro | premières indice Betti | 195 / 195 / 195 | Niveau national / Niveau national · moyenne (64 %) · Droit de vote −0,167, Emploi stable −0,083 | Niveau national / Niveau national · moyenne (64 %) · Droit de vote −0,167, Emploi stable −0,083 | Niveau national / Niveau national · moyenne (64 %) · Droit de vote −0,167, Emploi stable −0,083 | Niveau national / Niveau national · moyenne (64 %) · Droit de vote −0,167, Emploi stable −0,083 |
| Biguglia | niveau national v3 | 195 / 195 / 195 | Niveau national / Niveau national · bonne (74 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (74 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (71 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (71 %) · Droit de vote −0,167, Logement −0,083 |
| Ciamannacce | niveau national v3 ; niveau national demande | 192 / 192 / 92 | Niveau national / Niveau national · moyenne (63 %) · Services −0,083, Logement −0,083 | Niveau national / Niveau national · moyenne (63 %) · Services −0,083, Logement −0,083 | Niveau national / Niveau national · fragile (46 %) · Services −0,083, Logement −0,083 | Niveau national / Niveau national · fragile (46 %) · Services −0,083, Logement −0,083 |
| Cuttoli-Corticchiato | niveau national v3 ; niveau national demande | 196 / 196 / 96 | Niveau national / Niveau national · très bonne (87 %) · Services −0,083, Emploi stable −0,083 | Niveau national / Niveau national · très bonne (87 %) · Services −0,083, Emploi stable −0,083 | Niveau national / Niveau national · bonne (78 %) · Services −0,083, Emploi stable −0,083 | Niveau national / Niveau national · bonne (78 %) · Services −0,083, Emploi stable −0,083 |
| Forciolo | niveau national v3 ; niveau national demande | 188 / 188 / 88 | Niveau national / Niveau national · moyenne (68 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (68 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (67 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (67 %) · Services −0,083, Revenu −0,083 |
| Matra | niveau national v3 ; niveau national demande | 194 / 194 / 94 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · moyenne (53 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · moyenne (53 %) · Droit de vote −0,167, Services −0,083 |
| Santa-Maria-di-Lota | niveau national v3 ; niveau national demande | 192 / 192 / 192 | Niveau national / Niveau national · bonne (83 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · bonne (83 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · bonne (79 %) · Droit de vote −0,167, Services −0,083 |
| Villanova | niveau national v3 ; niveau national demande | 96 / 96 / 96 | Niveau national / Niveau national · moyenne (63 %) · Droit de vote −0,155, Services −0,083 | Niveau national / Niveau national · moyenne (63 %) · Droit de vote −0,155, Services −0,083 | Niveau national / Niveau national · moyenne (63 %) · Droit de vote −0,155, Services −0,083 | Niveau national / Niveau national · moyenne (63 %) · Droit de vote −0,155, Services −0,083 |
| Campi | niveau national demande | 191 / 191 / 91 | Niveau national / Niveau national · fragile (41 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · fragile (41 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · fragile (38 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · fragile (38 %) · Services −0,083, Revenu −0,083 |
| Granace | niveau national demande | 195 / 195 / 95 | Niveau national / Niveau national · fragile (42 %) · Services −0,083, Logement −0,083 | Niveau national / Niveau national · fragile (42 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · moyenne (69 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · moyenne (69 %) · Services −0,083, Logement −0,083 |
| Porri | niveau national demande | 196 / 196 / 96 | Niveau national / Niveau national · fragile (44 %) · Services −0,083, Logement −0,083 | Niveau national / Niveau national · fragile (44 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · bonne (76 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · bonne (76 %) · Services −0,083, Logement −0,083 |
| Prato-di-Giovellina | niveau national demande | 87 / 87 / 87 | Niveau national / Niveau national · moyenne (58 %) · Droit de vote −0,093, Services −0,083 | Niveau national / Niveau national · moyenne (58 %) · Droit de vote −0,093, Services −0,083 | Niveau national / Niveau national · moyenne (58 %) · Droit de vote −0,093, Services −0,083 | Niveau national / Niveau national · moyenne (58 %) · Droit de vote −0,093, Services −0,083 |
| Quercitello | niveau national demande | 190 / 190 / 90 | Niveau national / Niveau national · fragile (48 %) · Services −0,083, Connectivité −0,083 | Niveau national / Niveau national · fragile (48 %) · Services −0,083, Connectivité −0,083 | Niveau national / Niveau national · fragile (43 %) · Services −0,083, Connectivité −0,083 | Niveau national / Niveau national · fragile (43 %) · Services −0,083, Connectivité −0,083 |
| Sermano | niveau national demande | 197 / 197 / 97 | En deçà / Niveau national · moyenne (54 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · moyenne (54 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · bonne (84 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · bonne (84 %) · Services −0,083, Logement −0,083 |

### 4.2 Betti Corse

| Commune | Groupe | Opp3 : actuel / usage / arrêt | actuel | usage | arrêt complétée | arrêt export seul |
|---|---|---|---|---|---|---|
| Ajaccio | ville ; quartier prioritaire | 287 / 187 / 187 | Niveau national / Niveau national · moyenne (58 %) · Droit de vote −0,089, Quartiers prioritaires −0,089 | En deçà / Niveau national · moyenne (56 %) · Mobilité −0,125, Droit de vote −0,088 | Niveau national / Niveau national · moyenne (55 %) · Logement −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (55 %) · Logement −0,084, Revenu −0,084 |
| Bastia | ville ; quartier prioritaire | 280 / 180 / 180 | En deçà / En deçà · moyenne (68 %) · Droit de vote −0,089, Quartiers prioritaires −0,089 | En deçà / En deçà · bonne (82 %) · Mobilité −0,125, Droit de vote −0,088 | En deçà / En deçà · moyenne (67 %) · Emploi stable −0,083, Logement −0,083 | En deçà / En deçà · moyenne (68 %) · Emploi stable −0,084, Logement −0,084 |
| Porto-Vecchio | ville ; quartier prioritaire | 294 / 194 / 194 | Niveau national / Niveau national · moyenne (64 %) · Connectivité −0,121, Éducation −0,121 | Niveau national / Niveau national · bonne (71 %) · Connectivité −0,125, Éducation −0,125 | Niveau national / Niveau national · bonne (72 %) · Connectivité −0,126, Éducation −0,126 | Niveau national / Niveau national · bonne (70 %) · Connectivité −0,125, Éducation −0,125 |
| Île-Rousse | ville | 280 / 180 / 180 | En deçà / En deçà · très bonne (88 %) · Connectivité −0,121, Éducation −0,121 | En deçà / En deçà · très bonne (88 %) · Connectivité −0,125, Mobilité −0,125 | En deçà / En deçà · très bonne (88 %) · Connectivité −0,126, Éducation −0,126 | En deçà / En deçà · très bonne (88 %) · Connectivité −0,125, Éducation −0,125 |
| Corte | ville | 178 / 178 / 178 | En deçà / En deçà · très bonne (93 %) · Mobilité −0,121, Droit de vote −0,089 | En deçà / En deçà · très bonne (91 %) · Mobilité −0,125, Droit de vote −0,088 | En deçà / En deçà · moyenne (64 %) · Services −0,083, Emploi stable −0,083 | En deçà / En deçà · moyenne (64 %) · Services −0,084, Emploi stable −0,084 |
| Afa | premières indice égal ; premières indice Betti ; niveau national v3 | 195 / 195 / 195 | Quart supérieur / Quart supérieur · moyenne (68 %) · — | Quart supérieur / Quart supérieur · moyenne (68 %) · — | Quart supérieur / Quart supérieur · bonne (75 %) · — | Quart supérieur / Quart supérieur · bonne (74 %) · — |
| Bastelicaccia | premières indice égal ; premières indice Betti ; niveau national v3 | 197 / 197 / 97 | Quart supérieur / Quart supérieur · bonne (84 %) · — | Quart supérieur / Quart supérieur · bonne (84 %) · — | Niveau national / Niveau national · fragile (48 %) · Mobilité −0,126, Logement −0,083 | Niveau national / Niveau national · fragile (48 %) · Mobilité −0,125, Logement −0,084 |
| Alata | premières indice égal ; premières indice Betti ; niveau national v3 | 196 / 196 / 96 | Niveau national / Niveau national · moyenne (50 %) · Diversité sociale −0,121, Droit de vote −0,089 | Niveau national / Niveau national · moyenne (54 %) · Diversité sociale −0,125, Droit de vote −0,088 | Niveau national / Niveau national · moyenne (62 %) · Mobilité −0,126, Diversité sociale −0,126 | Niveau national / Niveau national · moyenne (64 %) · Mobilité −0,125, Diversité sociale −0,125 |
| Eccica-Suarella | premières indice égal ; premières indice Betti | 197 / 197 / 97 | Niveau national / Niveau national · moyenne (50 %) · Connectivité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · moyenne (53 %) · Connectivité −0,125, Diversité sociale −0,125 | En deçà / Niveau national · bonne (76 %) · Connectivité −0,126, Mobilité −0,126 | En deçà / Niveau national · bonne (76 %) · Connectivité −0,125, Mobilité −0,125 |
| Appietto | premières indice égal ; niveau national v3 | 196 / 196 / 96 | Niveau national / Niveau national · très bonne (93 %) · Connectivité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · très bonne (94 %) · Connectivité −0,125, Diversité sociale −0,125 | Niveau national / Niveau national · moyenne (62 %) · Connectivité −0,126, Mobilité −0,126 | Niveau national / Niveau national · moyenne (64 %) · Connectivité −0,125, Mobilité −0,125 |
| Cauro | premières indice Betti | 195 / 195 / 195 | Niveau national / Niveau national · bonne (70 %) · Connectivité −0,121, Diversité sociale −0,106 | Niveau national / Niveau national · bonne (71 %) · Connectivité −0,125, Diversité sociale −0,109 | Niveau national / Niveau national · bonne (71 %) · Connectivité −0,126, Diversité sociale −0,110 | Niveau national / Niveau national · bonne (72 %) · Connectivité −0,125, Diversité sociale −0,110 |
| Biguglia | niveau national v3 | 195 / 195 / 195 | Niveau national / Niveau national · bonne (81 %) · Éducation −0,121, Droit de vote −0,089 | Niveau national / Niveau national · bonne (76 %) · Éducation −0,125, Droit de vote −0,088 | Niveau national / Niveau national · bonne (74 %) · Éducation −0,126, Connectivité −0,085 | Niveau national / Niveau national · bonne (72 %) · Éducation −0,125, Connectivité −0,085 |
| Ciamannacce | niveau national v3 ; niveau national demande | 192 / 192 / 92 | Niveau national / Niveau national · moyenne (68 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · bonne (73 %) · Mobilité −0,125, Diversité sociale −0,125 | En deçà / Niveau national · moyenne (56 %) · Mobilité −0,126, Services −0,083 | En deçà / Niveau national · moyenne (56 %) · Mobilité −0,125, Services −0,084 |
| Cuttoli-Corticchiato | niveau national v3 ; niveau national demande | 196 / 196 / 96 | Niveau national / Niveau national · très bonne (89 %) · Diversité sociale −0,121, Éducation −0,121 | Niveau national / Niveau national · très bonne (89 %) · Diversité sociale −0,125, Éducation −0,125 | En deçà / En deçà · moyenne (56 %) · Mobilité −0,126, Diversité sociale −0,111 | En deçà / En deçà · moyenne (56 %) · Mobilité −0,125, Diversité sociale −0,111 |
| Forciolo | niveau national v3 ; niveau national demande | 188 / 188 / 88 | En deçà / Niveau national · moyenne (50 %) · Connectivité −0,121, Mobilité −0,121 | En deçà / Niveau national · moyenne (51 %) · Connectivité −0,125, Mobilité −0,125 | En deçà / Niveau national · moyenne (53 %) · Connectivité −0,126, Mobilité −0,126 | En deçà / Niveau national · moyenne (54 %) · Connectivité −0,125, Mobilité −0,125 |
| Matra | niveau national v3 ; niveau national demande | 194 / 194 / 94 | Niveau national / Niveau national · bonne (70 %) · Diversité sociale −0,121, Éducation −0,121 | Niveau national / Niveau national · bonne (72 %) · Diversité sociale −0,125, Éducation −0,125 | En deçà / En deçà · bonne (81 %) · Mobilité −0,126, Diversité sociale −0,126 | En deçà / En deçà · bonne (82 %) · Mobilité −0,125, Diversité sociale −0,125 |
| Santa-Maria-di-Lota | niveau national v3 ; niveau national demande | 192 / 192 / 192 | Niveau national / Niveau national · bonne (82 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · bonne (80 %) · Mobilité −0,125, Diversité sociale −0,125 | Niveau national / Niveau national · moyenne (70 %) · Diversité sociale −0,126, Services −0,083 | Niveau national / Niveau national · moyenne (66 %) · Mobilité −0,125, Diversité sociale −0,125 |
| Villanova | niveau national v3 ; niveau national demande | 96 / 96 / 96 | Niveau national / Niveau national · moyenne (58 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · moyenne (56 %) · Mobilité −0,125, Diversité sociale −0,125 | Niveau national / Niveau national · moyenne (54 %) · Mobilité −0,126, Diversité sociale −0,126 | Niveau national / Niveau national · moyenne (57 %) · Mobilité −0,125, Diversité sociale −0,125 |
| Campi | niveau national demande | 191 / 191 / 91 | En deçà / Niveau national · fragile (41 %) · Diversité sociale −0,121, Mobilité −0,090 | En deçà / Niveau national · fragile (42 %) · Diversité sociale −0,125, Mobilité −0,092 | En deçà / Niveau national · moyenne (63 %) · Mobilité −0,126, Diversité sociale −0,126 | En deçà / Niveau national · moyenne (63 %) · Mobilité −0,125, Diversité sociale −0,125 |
| Granace | niveau national demande | 195 / 195 / 95 | En deçà / Niveau national · moyenne (64 %) · Connectivité −0,121, Diversité sociale −0,121 | En deçà / Niveau national · moyenne (61 %) · Connectivité −0,125, Diversité sociale −0,125 | En deçà / Niveau national · très bonne (94 %) · Connectivité −0,126, Mobilité −0,126 | En deçà / Niveau national · très bonne (95 %) · Connectivité −0,125, Mobilité −0,125 |
| Porri | niveau national demande | 196 / 196 / 96 | En deçà / Niveau national · moyenne (60 %) · Diversité sociale −0,121, Services −0,084 | En deçà / Niveau national · moyenne (54 %) · Diversité sociale −0,125, Services −0,081 | En deçà / Niveau national · très bonne (94 %) · Mobilité −0,126, Diversité sociale −0,126 | En deçà / Niveau national · très bonne (94 %) · Mobilité −0,125, Diversité sociale −0,125 |
| Prato-di-Giovellina | niveau national demande | 87 / 87 / 87 | En deçà / Niveau national · moyenne (57 %) · Mobilité −0,121, Diversité sociale −0,121 | En deçà / Niveau national · moyenne (57 %) · Mobilité −0,125, Diversité sociale −0,125 | En deçà / Niveau national · moyenne (70 %) · Mobilité −0,126, Diversité sociale −0,126 | En deçà / Niveau national · bonne (70 %) · Mobilité −0,125, Diversité sociale −0,125 |
| Quercitello | niveau national demande | 190 / 190 / 90 | En deçà / Niveau national · moyenne (53 %) · Connectivité −0,121, Mobilité −0,121 | En deçà / Niveau national · moyenne (52 %) · Connectivité −0,125, Mobilité −0,125 | En deçà / Niveau national · moyenne (61 %) · Connectivité −0,126, Mobilité −0,126 | En deçà / Niveau national · moyenne (63 %) · Connectivité −0,125, Mobilité −0,125 |
| Sermano | niveau national demande | 197 / 197 / 97 | En deçà / Niveau national · moyenne (69 %) · Diversité sociale −0,121, Services −0,084 | En deçà / Niveau national · moyenne (63 %) · Diversité sociale −0,125, Services −0,081 | En deçà / Niveau national · très bonne (96 %) · Mobilité −0,126, Diversité sociale −0,126 | En deçà / Niveau national · très bonne (95 %) · Mobilité −0,125, Diversité sociale −0,125 |

### 4.3 Betti France P1-P99

| Commune | Groupe | Opp3 : actuel / usage / arrêt | actuel | usage | arrêt complétée | arrêt export seul |
|---|---|---|---|---|---|---|
| Ajaccio | ville ; quartier prioritaire | 287 / 187 / 187 | Niveau national / Niveau national · fragile (46 %) · Droit de vote −0,131, Quartiers prioritaires −0,131 | En deçà / Niveau national · moyenne (69 %) · Droit de vote −0,131, Quartiers prioritaires −0,131 | Niveau national / Niveau national · fragile (49 %) · Droit de vote −0,120, Quartiers prioritaires −0,120 | Niveau national / Niveau national · fragile (49 %) · Droit de vote −0,120, Quartiers prioritaires −0,120 |
| Bastia | ville ; quartier prioritaire | 280 / 180 / 180 | En deçà / En deçà · fragile (50 %) · Droit de vote −0,131, Quartiers prioritaires −0,131 | En deçà / En deçà · moyenne (56 %) · Droit de vote −0,131, Quartiers prioritaires −0,131 | En deçà / En deçà · moyenne (55 %) · Droit de vote −0,120, Quartiers prioritaires −0,120 | En deçà / En deçà · moyenne (55 %) · Droit de vote −0,120, Quartiers prioritaires −0,120 |
| Porto-Vecchio | ville ; quartier prioritaire | 294 / 194 / 194 | Niveau national / Niveau national · moyenne (62 %) · Droit de vote −0,131, Quartiers prioritaires −0,131 | Niveau national / Niveau national · moyenne (62 %) · Droit de vote −0,131, Quartiers prioritaires −0,131 | Niveau national / Niveau national · moyenne (66 %) · Droit de vote −0,120, Quartiers prioritaires −0,120 | Niveau national / Niveau national · moyenne (66 %) · Droit de vote −0,120, Quartiers prioritaires −0,120 |
| Île-Rousse | ville | 280 / 180 / 180 | En deçà / En deçà · bonne (81 %) · Droit de vote −0,131, Connectivité −0,104 | En deçà / En deçà · bonne (84 %) · Droit de vote −0,131, Connectivité −0,104 | En deçà / En deçà · bonne (82 %) · Droit de vote −0,120, Connectivité −0,113 | En deçà / En deçà · bonne (82 %) · Droit de vote −0,120, Connectivité −0,113 |
| Corte | ville | 178 / 178 / 178 | En deçà / En deçà · très bonne (88 %) · Droit de vote −0,131, Mobilité −0,104 | En deçà / En deçà · très bonne (88 %) · Droit de vote −0,131, Mobilité −0,104 | En deçà / En deçà · moyenne (64 %) · Droit de vote −0,120, Services −0,077 | En deçà / En deçà · moyenne (64 %) · Droit de vote −0,120, Services −0,077 |
| Afa | premières indice égal ; premières indice Betti ; niveau national v3 | 195 / 195 / 195 | Quart supérieur / Quart supérieur · moyenne (64 %) · — | Quart supérieur / Quart supérieur · moyenne (64 %) · — | Quart supérieur / Quart supérieur · moyenne (69 %) · — | Quart supérieur / Quart supérieur · moyenne (69 %) · — |
| Bastelicaccia | premières indice égal ; premières indice Betti ; niveau national v3 | 197 / 197 / 97 | Quart supérieur / Quart supérieur · bonne (79 %) · — | Quart supérieur / Quart supérieur · bonne (79 %) · — | Niveau national / Niveau national · fragile (46 %) · Droit de vote −0,120, Mobilité −0,113 | Niveau national / Niveau national · fragile (46 %) · Droit de vote −0,120, Mobilité −0,113 |
| Alata | premières indice égal ; premières indice Betti ; niveau national v3 | 196 / 196 / 96 | Niveau national / Niveau national · moyenne (50 %) · Droit de vote −0,131, Diversité sociale −0,104 | Niveau national / Niveau national · moyenne (50 %) · Droit de vote −0,131, Diversité sociale −0,104 | Niveau national / Niveau national · moyenne (59 %) · Droit de vote −0,120, Mobilité −0,113 | Niveau national / Niveau national · moyenne (59 %) · Droit de vote −0,120, Mobilité −0,113 |
| Eccica-Suarella | premières indice égal ; premières indice Betti | 197 / 197 / 97 | Niveau national / Niveau national · fragile (46 %) · Droit de vote −0,131, Connectivité −0,104 | Niveau national / Niveau national · fragile (46 %) · Droit de vote −0,131, Connectivité −0,104 | En deçà / Niveau national · bonne (75 %) · Droit de vote −0,120, Connectivité −0,113 | En deçà / Niveau national · bonne (75 %) · Droit de vote −0,120, Connectivité −0,113 |
| Appietto | premières indice égal ; niveau national v3 | 196 / 196 / 96 | Niveau national / Niveau national · très bonne (88 %) · Droit de vote −0,131, Connectivité −0,104 | Niveau national / Niveau national · très bonne (88 %) · Droit de vote −0,131, Connectivité −0,104 | Niveau national / Niveau national · moyenne (64 %) · Droit de vote −0,120, Connectivité −0,113 | Niveau national / Niveau national · moyenne (64 %) · Droit de vote −0,120, Connectivité −0,113 |
| Cauro | premières indice Betti | 195 / 195 / 195 | Niveau national / Niveau national · moyenne (68 %) · Droit de vote −0,131, Connectivité −0,104 | Niveau national / Niveau national · moyenne (68 %) · Droit de vote −0,131, Connectivité −0,104 | Niveau national / Niveau national · moyenne (67 %) · Droit de vote −0,120, Connectivité −0,113 | Niveau national / Niveau national · moyenne (67 %) · Droit de vote −0,120, Connectivité −0,113 |
| Biguglia | niveau national v3 | 195 / 195 / 195 | Niveau national / Niveau national · bonne (77 %) · Droit de vote −0,131, Éducation −0,104 | Niveau national / Niveau national · bonne (77 %) · Droit de vote −0,131, Éducation −0,104 | Niveau national / Niveau national · bonne (72 %) · Droit de vote −0,120, Éducation −0,113 | Niveau national / Niveau national · bonne (72 %) · Droit de vote −0,120, Éducation −0,113 |
| Ciamannacce | niveau national v3 ; niveau national demande | 192 / 192 / 92 | Niveau national / Niveau national · bonne (71 %) · Mobilité −0,104, Diversité sociale −0,104 | Niveau national / Niveau national · bonne (71 %) · Mobilité −0,104, Diversité sociale −0,104 | Niveau national / Niveau national · moyenne (51 %) · Mobilité −0,113, Diversité sociale −0,113 | Niveau national / Niveau national · moyenne (51 %) · Mobilité −0,113, Diversité sociale −0,113 |
| Cuttoli-Corticchiato | niveau national v3 ; niveau national demande | 196 / 196 / 96 | Niveau national / Niveau national · très bonne (88 %) · Diversité sociale −0,104, Éducation −0,104 | Niveau national / Niveau national · très bonne (88 %) · Diversité sociale −0,104, Éducation −0,104 | Niveau national / Niveau national · bonne (70 %) · Mobilité −0,113, Diversité sociale −0,113 | Niveau national / Niveau national · bonne (70 %) · Mobilité −0,113, Diversité sociale −0,113 |
| Forciolo | niveau national v3 ; niveau national demande | 188 / 188 / 88 | Niveau national / Niveau national · moyenne (65 %) · Connectivité −0,104, Mobilité −0,104 | Niveau national / Niveau national · moyenne (65 %) · Connectivité −0,104, Mobilité −0,104 | Niveau national / Niveau national · moyenne (57 %) · Connectivité −0,113, Mobilité −0,113 | Niveau national / Niveau national · moyenne (57 %) · Connectivité −0,113, Mobilité −0,113 |
| Matra | niveau national v3 ; niveau national demande | 194 / 194 / 94 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,131, Diversité sociale −0,104 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,131, Diversité sociale −0,104 | En deçà / En deçà · moyenne (64 %) · Mobilité −0,113, Diversité sociale −0,113 | En deçà / En deçà · moyenne (64 %) · Mobilité −0,113, Diversité sociale −0,113 |
| Santa-Maria-di-Lota | niveau national v3 ; niveau national demande | 192 / 192 / 192 | Niveau national / Niveau national · bonne (82 %) · Droit de vote −0,131, Mobilité −0,104 | Niveau national / Niveau national · bonne (82 %) · Droit de vote −0,131, Mobilité −0,104 | Niveau national / Niveau national · moyenne (70 %) · Droit de vote −0,120, Diversité sociale −0,113 | Niveau national / Niveau national · bonne (72 %) · Droit de vote −0,120, Mobilité −0,113 |
| Villanova | niveau national v3 ; niveau national demande | 96 / 96 / 96 | Niveau national / Niveau national · moyenne (61 %) · Droit de vote −0,122, Mobilité −0,104 | Niveau national / Niveau national · moyenne (61 %) · Droit de vote −0,122, Mobilité −0,104 | Niveau national / Niveau national · moyenne (57 %) · Mobilité −0,113, Diversité sociale −0,113 | Niveau national / Niveau national · moyenne (57 %) · Mobilité −0,113, Diversité sociale −0,113 |
| Campi | niveau national demande | 191 / 191 / 91 | Niveau national / Niveau national · moyenne (51 %) · Mobilité −0,104, Diversité sociale −0,104 | Niveau national / Niveau national · moyenne (51 %) · Mobilité −0,104, Diversité sociale −0,104 | En deçà / Niveau national · moyenne (50 %) · Mobilité −0,113, Diversité sociale −0,113 | En deçà / Niveau national · moyenne (50 %) · Mobilité −0,113, Diversité sociale −0,113 |
| Granace | niveau national demande | 195 / 195 / 95 | En deçà / Niveau national · fragile (48 %) · Connectivité −0,104, Diversité sociale −0,104 | En deçà / Niveau national · fragile (48 %) · Connectivité −0,104, Diversité sociale −0,104 | En deçà / Niveau national · très bonne (90 %) · Connectivité −0,113, Mobilité −0,113 | En deçà / Niveau national · très bonne (90 %) · Connectivité −0,113, Mobilité −0,113 |
| Porri | niveau national demande | 196 / 196 / 96 | Niveau national / Niveau national · fragile (47 %) · Diversité sociale −0,104, Éducation −0,104 | Niveau national / Niveau national · fragile (47 %) · Diversité sociale −0,104, Éducation −0,104 | En deçà / Niveau national · très bonne (86 %) · Mobilité −0,113, Diversité sociale −0,113 | En deçà / Niveau national · très bonne (86 %) · Mobilité −0,113, Diversité sociale −0,113 |
| Prato-di-Giovellina | niveau national demande | 87 / 87 / 87 | En deçà / Niveau national · fragile (48 %) · Mobilité −0,104, Diversité sociale −0,104 | En deçà / Niveau national · fragile (48 %) · Mobilité −0,104, Diversité sociale −0,104 | En deçà / Niveau national · moyenne (54 %) · Mobilité −0,113, Diversité sociale −0,113 | En deçà / Niveau national · moyenne (54 %) · Mobilité −0,113, Diversité sociale −0,113 |
| Quercitello | niveau national demande | 190 / 190 / 90 | En deçà / Niveau national · fragile (48 %) · Connectivité −0,104, Mobilité −0,104 | En deçà / Niveau national · fragile (48 %) · Connectivité −0,104, Mobilité −0,104 | En deçà / Niveau national · moyenne (58 %) · Connectivité −0,113, Mobilité −0,113 | En deçà / Niveau national · moyenne (58 %) · Connectivité −0,113, Mobilité −0,113 |
| Sermano | niveau national demande | 197 / 197 / 97 | En deçà / Niveau national · moyenne (57 %) · Diversité sociale −0,104, Services −0,080 | En deçà / Niveau national · moyenne (57 %) · Diversité sociale −0,104, Services −0,080 | En deçà / Niveau national · très bonne (88 %) · Mobilité −0,113, Diversité sociale −0,113 | En deçà / Niveau national · très bonne (88 %) · Mobilité −0,113, Diversité sociale −0,113 |

Parmi ces 24 communes, 5 changent de classe prudente d'une variante à l'autre à poids égaux : Bastelicaccia, Eccica-Suarella, Appietto, Granace, Porri.

## 5. Rang dans l'indice recalculé

L'indice OppChoVec est recalculé hors application avec chaque Opp3 : normalisation min-max sur les 360 communes avec les valeurs de la variante, score de dimension = moyenne des indicateurs normalisés, indice = ⅓ × (Σ p_k × score^1,5)^(2,5/1,5). Mode égal : p_k = 1 pour chaque dimension. Mode Betti Corse : p_k de Betti recalculés avec la variante. **Contrôle** : avec l'Opp3 actuel, l'indice recalculé retrouve `OppChoVec` et `OppChoVec_0_10` de `data_scores_0_10.json` (écart < 1e-9) et les poids de `poids_betti.json`. Rang 1 = la commune où l'indice est le plus élevé. Les dix premières et les dix dernières sont celles de `opp3_usage` ; on donne leur rang avec chaque autre Opp3.

### 5.1 Mode égal

**Dix premières communes de `opp3_usage`**

| Commune | Rang : Opp3 actuel | Rang : usage | Rang : arrêt complétée | Rang : arrêt export seul | Écart usage → arrêt |
|---|---|---|---|---|---|
| Afa | 1 | 1 | 1 | 1 | +0 |
| Bastelicaccia | 2 | 2 | 11 | 8 | +9 |
| Alata | 3 | 3 | 13 | 10 | +10 |
| Eccica-Suarella | 4 | 4 | 17 | 14 | +13 |
| Appietto | 5 | 5 | 19 | 16 | +14 |
| Cauro | 6 | 6 | 2 | 2 | -4 |
| Ville-di-Pietrabugno | 7 | 7 | 3 | 25 | -4 |
| Biguglia | 8 | 8 | 4 | 3 | -4 |
| San-Martino-di-Lota | 9 | 9 | 5 | 38 | -4 |
| Poggio-d'Oletta | 10 | 10 | 42 | 40 | +32 |

**Dix dernières communes de `opp3_usage`**

| Commune | Rang : Opp3 actuel | Rang : usage | Rang : arrêt complétée | Rang : arrêt export seul | Écart usage → arrêt |
|---|---|---|---|---|---|
| Érone | 360 | 360 | 360 | 360 | +0 |
| Ota | 358 | 359 | 336 | 336 | -23 |
| Aghione | 359 | 358 | 359 | 359 | +1 |
| Antisanti | 357 | 357 | 357 | 357 | +0 |
| Pietraserena | 356 | 356 | 354 | 354 | -2 |
| Avapessa | 355 | 355 | 320 | 320 | -35 |
| Pietricaggio | 354 | 354 | 353 | 353 | -1 |
| Zévaco | 353 | 353 | 293 | 292 | -60 |
| Partinello | 352 | 352 | 298 | 297 | -54 |
| Verdèse | 348 | 351 | 351 | 351 | +0 |

Avec `opp3_arret` : entrent dans les dix premières Corbara, Furiani, Brando, Santa-Maria-di-Lota, Grosseto-Prugna (sortent : Bastelicaccia, Alata, Eccica-Suarella, Appietto, Poggio-d'Oletta) ; entrent dans les dix dernières Olmo, Piedicorte-di-Gaggio, Cargiaca, Pancheraccia (sortent : Ota, Avapessa, Zévaco, Partinello). Écart de rang entre usage et arrêt : médian 11, maximal 132 (Levie).

### 5.2 Mode Betti Corse

**Dix premières communes de `opp3_usage`**

| Commune | Rang : Opp3 actuel | Rang : usage | Rang : arrêt complétée | Rang : arrêt export seul | Écart usage → arrêt |
|---|---|---|---|---|---|
| Afa | 1 | 1 | 1 | 1 | +0 |
| Bastelicaccia | 2 | 2 | 19 | 16 | +17 |
| Alata | 3 | 3 | 27 | 24 | +24 |
| Eccica-Suarella | 4 | 4 | 34 | 29 | +30 |
| Cauro | 5 | 5 | 2 | 2 | -3 |
| Biguglia | 7 | 6 | 3 | 3 | -3 |
| Appietto | 6 | 7 | 52 | 47 | +45 |
| Ville-di-Pietrabugno | 8 | 8 | 4 | 55 | -4 |
| Corbara | 9 | 9 | 5 | 4 | -4 |
| Poggio-d'Oletta | 10 | 10 | 69 | 64 | +59 |

**Dix dernières communes de `opp3_usage`**

| Commune | Rang : Opp3 actuel | Rang : usage | Rang : arrêt complétée | Rang : arrêt export seul | Écart usage → arrêt |
|---|---|---|---|---|---|
| Érone | 360 | 360 | 360 | 360 | +0 |
| Parata | 358 | 359 | 358 | 358 | -1 |
| Ota | 359 | 358 | 280 | 278 | -78 |
| Valle-d'Orezza | 354 | 357 | 356 | 356 | -1 |
| Pastricciola | 357 | 356 | 355 | 355 | -1 |
| Avapessa | 355 | 355 | 279 | 277 | -76 |
| Poggio-di-Nazza | 356 | 354 | 354 | 354 | +0 |
| Pietricaggio | 352 | 353 | 352 | 352 | -1 |
| San-Gavino-di-Fiumorbo | 351 | 352 | 283 | 282 | -69 |
| Perelli | 353 | 351 | 351 | 351 | +0 |

Avec `opp3_arret` : entrent dans les dix premières Furiani, Grosseto-Prugna, San-Martino-di-Lota, Brando, Pioggiola (sortent : Bastelicaccia, Alata, Eccica-Suarella, Appietto, Poggio-d'Oletta) ; entrent dans les dix dernières Castineta, Piedicorte-di-Gaggio, Aghione (sortent : Ota, Avapessa, San-Gavino-di-Fiumorbo). Écart de rang entre usage et arrêt : médian 14, maximal 142 (Lama).

## 6. Corrélations de rang

### 6.1 L'indice actuel contre l'indice recalculé avec chaque variante

| Mode de l'indice | Comparaison | Spearman | Kendall τ-b | Dix premières en commun | Dix dernières en commun |
|---|---|---|---|---|---|
| Mode égal | actuel contre usage | 0,983 | 0,905 | 10 / 10 | 9 / 10 |
| Mode égal | actuel contre arrêt complétée | 0,883 | 0,716 | 5 / 10 | 5 / 10 |
| Mode égal | actuel contre arrêt export seul | 0,883 | 0,714 | 5 / 10 | 5 / 10 |
| Mode égal | usage contre arrêt complétée | 0,854 | 0,707 | 5 / 10 | 6 / 10 |
| Mode égal | usage contre arrêt export seul | 0,852 | 0,702 | 5 / 10 | 6 / 10 |
| Mode Betti Corse | actuel contre usage | 0,982 | 0,910 | 10 / 10 | 10 / 10 |
| Mode Betti Corse | actuel contre arrêt complétée | 0,863 | 0,693 | 5 / 10 | 7 / 10 |
| Mode Betti Corse | actuel contre arrêt export seul | 0,861 | 0,690 | 4 / 10 | 7 / 10 |
| Mode Betti Corse | usage contre arrêt complétée | 0,830 | 0,675 | 5 / 10 | 7 / 10 |
| Mode Betti Corse | usage contre arrêt export seul | 0,826 | 0,667 | 4 / 10 | 7 / 10 |

### 6.2 ELECTRE TRI contre l'indice recalculé dans le mode correspondant

Corrélation de Spearman entre la classe ELECTRE TRI (prudente, favorable, ou milieu des deux) et l'indice recalculé avec la même variante d'Opp3 : poids égaux ↔ mode égal ; Betti Corse ↔ mode Betti Corse ; Betti France P1-P99 ↔ mode Betti Corse (l'application n'a que deux modes). λ = 0,65 (identique au λ de la règle v4 ici). Les classes ont peu de valeurs distinctes, d'où beaucoup d'égalités de rang.

| Opp3 | Poids | Mode de l'indice | Spearman : prudente | Spearman : favorable | Spearman : milieu | Kendall τ-b : prudente |
|---|---|---|---|---|---|---|
| actuel | poids égaux | égal | 0,718 | 0,493 | 0,713 | 0,592 |
| actuel | Betti Corse | Betti Corse | 0,754 | 0,572 | 0,768 | 0,625 |
| actuel | Betti France P1-P99 | Betti Corse | 0,738 | 0,517 | 0,733 | 0,609 |
| usage | poids égaux | égal | 0,711 | 0,456 | 0,683 | 0,587 |
| usage | Betti Corse | Betti Corse | 0,760 | 0,544 | 0,756 | 0,629 |
| usage | Betti France P1-P99 | Betti Corse | 0,726 | 0,488 | 0,708 | 0,597 |
| arrêt complétée | poids égaux | égal | 0,625 | 0,427 | 0,600 | 0,516 |
| arrêt complétée | Betti Corse | Betti Corse | 0,670 | 0,527 | 0,662 | 0,557 |
| arrêt complétée | Betti France P1-P99 | Betti Corse | 0,640 | 0,454 | 0,614 | 0,529 |
| arrêt export seul | poids égaux | égal | 0,623 | 0,442 | 0,611 | 0,513 |
| arrêt export seul | Betti Corse | Betti Corse | 0,642 | 0,534 | 0,653 | 0,533 |
| arrêt export seul | Betti France P1-P99 | Betti Corse | 0,629 | 0,463 | 0,615 | 0,520 |

## 7. Vérifications

- **Anciens jeux inchangés** : la nouvelle référence des tests est comparée à l'ancienne clé par clé : 175 jeux de grille (dont 103 des versions précédentes), 14 configurations (paramètres, profils, seuils, λ par défaut), stabilités et calibrages sont identiques ; 72 jeux sont ajoutés (12 par nouvelle configuration), sans en supprimer aucun. La configuration par défaut reste `v2`.
- **Trois implémentations concordantes** : numpy (`construire_electre_tri.py`), boucles simples sans numpy (`test_14_electre_tri.py`) et JavaScript (`electre_tri.js`, `tests/js/electre_tri.test.js`) donnent les mêmes classes (prudente et favorable) pour les 360 communes sur les 247 jeux de la grille de paramètres (λ, veto, sens d'Opp2, seuils), dont les 72 des six configurations ajoutées.
- **py-mcda, profil par profil** : sur les six configurations ajoutées, 18 jeux de paramètres (λ par défaut sans et avec veto, et λ = 0,60), 12960 classes comparées (prudentes et favorables) ; **12960 sur 12960 identiques**. Chaque profil est évalué par la classe `ElectreTri` de py-mcda (concordance, discordance, crédibilité), l'affectation pessimiste / optimiste est recomposée comme dans ELECTRE TRI-B ; les configurations ajoutées ont des seuils constants, que py-mcda accepte directement.
- **Tests de propriétés** : la classe pessimiste ne dépasse jamais l'optimiste, elle ne baisse pas quand λ baisse, le veto ne la relève jamais (20 configurations) ; les poids de Betti de la Corse recalculés à la main depuis les données de l'application et le décalage de la variante ; formules de Betti de la France vérifiées sur les ingrédients enregistrés ; V et décalages recomposés commune par commune ; profils, écarts interquartiles et seuils des configurations lus dans `opp3_variantes.json`.
- **Suite complète et tests navigateur** : suite complète (python tests/run_tests.py) : Python 191 tests, 0 échec (5 ignorés, 1 dette connue) ; JavaScript 92 tests, 0 échec ; navigateur 43 tests, 3 échecs à la première exécution (dont « Chart is not defined » : Chart.js est chargé depuis son CDN ; cause non vérifiée, probablement le réseau), 43 sur 43 au rejeu des seuls tests navigateur ; tests de documentation, de cohérence du code et ELECTRE TRI rejoués après la dernière mise à jour de la documentation : 54 tests, 0 échec.
- **Point d'attention (égalités à λ = 0,50)** : avec des poids égaux, certaines crédibilités valent exactement 0,5 ; la comparaison `≥ λ` y dépend de l'ordre de sommation des nombres flottants (disposition de la matrice en mémoire). Cela ne touche que la ligne λ = 0,50 des tableaux de calibrage à poids égaux (jamais choisie) ; les calibrages des nouvelles configurations utilisent la disposition des calibrages précédents.

## 8. Limites

- L'arrêt mesure la **présence** d'un arrêt, pas son niveau de service : 170 des 554 arrêts déclarés du réseau d'Ajaccio n'ont aucune course (phase 1). `opp3_desserte` n'est pas calculée.
- L'export des arrêts date du 13 janvier 2026 et ne contient ni Via Bastia ni les chemins de fer de la Corse (ajoutés pour la Corse par leurs fichiers actuels, d'une autre date). Le fichier GTFS de la Haute-Corse (« Lignes privées Corse ») est inaccessible : ses arrêts sont dans l'export, son calendrier n'est pas vérifié.
- Hors de Corse, un arrêt absent de l'export veut dire un arrêt non publié, pas forcément une absence de service (transport à la demande, petites autorités organisatrices).
- Le drapeau « usage » vient d'un seul actif déclaré dans le recensement (fragile dans les très petites communes) ; le drapeau « arrêt » dépend de ce que les autorités organisatrices publient.
- Les trois jeux de poids de Betti sont recalculés avec chaque Opp3 ; le mode Betti de l'indice utilise ceux de la Corse. Il n'existe pas de mode de l'application pour les poids Betti France P1-P99.
- Deux configurations (`opp3_arret` à poids égaux et à poids Betti France P1-P99) n'ont pas de λ de règle v4 : leur λ (0,65) est provisoire, leur plus petite classe nationale est juste sous 5 %.

## Résumé

- V est disponible séparément : 34 740 communes, Opp3 actuel = V + tc + bus à 7e-14 près ; le bonus bus concernait Ajaccio, Bastia, Porto-Vecchio, Île-Rousse.
- Drapeau présent : usage 79,4 % des communes de France et 50,3 % de la Corse ; arrêt 59,5 % et 40,8 % (export seul : 37,5 %).
- Retirer le bonus bus (`opp3_usage`) change 0 classe(s) prudente(s) à poids égaux, 3 avec Betti Corse.
- Passer à l'arrêt déplace la classe prudente de 46 communes à poids égaux (38 montent, 8 baissent), 74 avec Betti Corse, 59 avec Betti France P1-P99.
- Classe prudente en Corse, poids égaux (λ 0,65) : actuel [128, 198, 33, 1], arrêt complétée [98, 227, 34, 1], arrêt export seul [98, 229, 33, 0]. Les contrastées passent de 162 à 135.
- Croisement usage × arrêt (360 communes, complétée) : 98 / 83 / 49 / 130 ; export seul 89 / 92 / 46 / 133.
- Poids de Betti Corse (Opp / Cho / Vec) : actuel 48,5 % / 17,8 % / 33,7 %, usage 49,9 % / 17,7 % / 32,5 %, arrêt 50,4 % / 16,4 % / 33,2 %.
- λ de la règle v4 : 0,65 pour les douze configurations ; provisoire pour `opp3_arret` à poids égaux et à poids Betti France P1-P99 (plus petite classe nationale 4,9 % et 4,8 %).
- Indice recalculé : corrélation de rang (Spearman) avec l'indice actuel 0,983 pour l'usage et 0,883 pour l'arrêt en mode égal ; 0,982 et 0,863 en mode Betti Corse.
- Dix premières de l'indice (mode égal) : 5 sur 10 en commun entre usage et arrêt ; dix dernières : 6 sur 10.
- ELECTRE TRI (classe prudente) contre l'indice du mode correspondant, poids égaux : Spearman 0,72 (actuel), 0,71 (usage), 0,63 (arrêt).
- Vérifications : 247 jeux de la grille identiques entre numpy, boucles simples et JavaScript ; anciens jeux et 14 configurations inchangés ; py-mcda, tests de propriétés, suite complète et tests navigateur : section 7.
- Les deux définitions ne mesurent pas la même chose (offre publiée contre usage déclaré) ; le rapport ne tranche pas entre elles.

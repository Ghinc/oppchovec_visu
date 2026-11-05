# ELECTRE TRI avec les poids de Betti entre dimensions

Rapport généré par `Code/Python/rapport_electre_tri_poids_betti.py` (branche `electre_tri_poids_betti`, depuis `electre_tri_profils_v3`). Les rapports précédents ne sont pas modifiés. L'indice OppChoVec, ses indicateurs, leur sens, ses poids et son calcul ne sont pas touchés. Les quatorze configurations sont sélectionnables dans l'onglet ; la configuration par défaut reste **v2**, et les huit configurations précédentes sont strictement inchangées (paramètres, lambda par défaut, jeux de la référence des tests : comparaison avec le commit précédent).

**Ce qui s'ajoute.** Jusqu'ici ELECTRE TRI donne à chaque dimension le même poids (1/3 : 1/12 par indicateur d'Opp et de Vec, 1/6 par indicateur de Cho). L'indice OppChoVec utilise par défaut les poids de Betti et al. (2008), calculés par `calculerPkBetti` (`script.js`) : p_k ∝ cv_k × 1 / moyenne_k'(|ρ_kk'|), normalisés pour sommer à 1, où cv_k est le coefficient de variation du score de dimension k (écart-type de la population / moyenne), ρ la corrélation de Pearson entre scores de dimension, et la moyenne porte sur les trois dimensions (k lui-même compris, ρ_kk = 1). Ici ces poids sont calculés de trois façons et appliqués à `cho1_seul` et `p20_50_80`, soit six nouvelles configurations ; dans chaque dimension le poids reste partagé à égalité entre ses indicateurs. Profils et seuils sont ceux de la configuration de base, seuls les poids et le lambda changent.

| Configuration | Profils et seuils | Poids | Statut | λ par défaut | λ de la règle v4 (plafond 25 %) |
|---|---|---|---|---|---|
| `cho1_seul` | Cho1 seul | poids égaux | précédente (inchangée) | 0,80 (conservé) | 0,65 |
| `cho1_seul_betti_corse` | Cho1 seul | Betti Corse | **nouvelle** | 0,65 (règle v4) | 0,65 |
| `cho1_seul_betti_france` | Cho1 seul | Betti France | **nouvelle** | 0,65 (règle v4) | 0,65 |
| `cho1_seul_betti_france_p1p99` | Cho1 seul | Betti France P1-P99 | **nouvelle** | 0,65 (règle v4) | 0,65 |
| `p20_50_80` | P20-50-80 | poids égaux | précédente (inchangée) | 0,75 (conservé) | 0,65 |
| `p20_50_80_betti_corse` | P20-50-80 | Betti Corse | **nouvelle** | 0,65 (règle v4) | 0,65 |
| `p20_50_80_betti_france` | P20-50-80 | Betti France | **nouvelle** | 0,65 (règle v4) | 0,65 |
| `p20_50_80_betti_france_p1p99` | P20-50-80 | Betti France P1-P99 | **nouvelle** | 0,65 (règle v4) | 0,65 |

Population de calibrage : **34 689** communes de France métropolitaine ayant les 10 indicateurs (768 avec un quartier prioritaire).

## 1. Les poids de Betti calculés de trois façons

- **betti_corse** : les 360 communes corses, données actuelles de l'appli, min-max de chaque indicateur sur la Corse. **Vérification** : retrouve les poids de l'appli (`referencePk('betti').pk`, lu dans l'appli réelle par un test JavaScript), Opp 48,49 %, Cho 17,82 %, Vec 33,69 % (écart < 1e-9).
- **betti_france** : les 34 689 communes de France métropolitaine qui ont les 10 indicateurs, même chaîne (min-max de chaque indicateur sur la France, scores de dimension = moyenne des indicateurs, c'est-à-dire 25 % / 50 % / 25 % pour Opp / Cho / Vec), puis coefficient de variation et corrélations de Pearson.
- **betti_france_p1p99** : comme betti_france, mais la normalisation se fait entre les percentiles 1 et 99 de chaque indicateur, les valeurs hors de cet intervalle étant ramenées à 0 ou à 1.

### 1.1 Ingrédients et poids, côte à côte

| Ingrédient | betti_corse (360 communes) | betti_france (34 689 communes) | betti_france_p1p99 |
|---|---|---|---|
| Opp : moyenne du score de dimension | 0,5506 | 0,6573 | 0,6867 |
| Cho : moyenne du score de dimension | 0,9228 | 0,9813 | 0,9270 |
| Vec : moyenne du score de dimension | 0,4381 | 0,4423 | 0,4568 |
| Opp : écart-type | 0,1597 | 0,0813 | 0,1532 |
| Cho : écart-type | 0,0905 | 0,0605 | 0,1336 |
| Vec : écart-type | 0,0796 | 0,0331 | 0,0982 |
| Opp : coefficient de variation (p¹) | 0,2900 | 0,1237 | 0,2231 |
| Cho : coefficient de variation (p¹) | 0,0980 | 0,0617 | 0,1441 |
| Vec : coefficient de variation (p¹) | 0,1817 | 0,0747 | 0,2149 |
| corrélation Opp–Cho | -0,2495 | -0,0561 | 0,0072 |
| corrélation Opp–Vec | 0,2226 | 0,0086 | 0,2952 |
| corrélation Cho–Vec | 0,1049 | 0,4853 | 0,3258 |
| Opp : moyenne des valeurs absolues des ρ (soi-même compris) | 0,4907 | 0,3549 | 0,4342 |
| Cho : moyenne des valeurs absolues des ρ (soi-même compris) | 0,4515 | 0,5138 | 0,4444 |
| Vec : moyenne des valeurs absolues des ρ (soi-même compris) | 0,4425 | 0,4980 | 0,5404 |
| Opp : p² = 1 / moyenne des valeurs absolues des ρ | 2,0378 | 2,8177 | 2,3033 |
| Cho : p² = 1 / moyenne des valeurs absolues des ρ | 2,2149 | 1,9463 | 2,2504 |
| Vec : p² = 1 / moyenne des valeurs absolues des ρ | 2,2598 | 2,0082 | 1,8506 |
| Opp : p¹ × p² | 0,5910 | 0,3485 | 0,5140 |
| Cho : p¹ × p² | 0,2171 | 0,1200 | 0,3243 |
| Vec : p¹ × p² | 0,4106 | 0,1501 | 0,3977 |
| **Opp : poids final p_k** | **48,49 %** | **56,33 %** | **41,58 %** |
| **Cho : poids final p_k** | **17,82 %** | **19,40 %** | **26,24 %** |
| **Vec : poids final p_k** | **33,69 %** | **24,26 %** | **32,18 %** |

Poids égaux pour comparaison : 33,33 % / 33,33 % / 33,33 %.

| Jeu de poids | Opp | Cho | Vec |
|---|---|---|---|
| poids égaux | 33,33 % | 33,33 % | 33,33 % |
| Betti Corse | 48,49 % | 17,82 % | 33,69 % |
| Betti France | 56,33 % | 19,40 % | 24,26 % |
| Betti France P1-P99 | 41,58 % | 26,24 % | 32,18 % |

### 1.2 Poids par indicateur

| Indicateur | égaux | Betti Corse | Betti France | Betti France P1-P99 |
|---|---|---|---|---|
| Opp1 Éducation | 8,33 % | 12,12 % | 14,08 % | 10,40 % |
| Opp2 Diversité sociale | 8,33 % | 12,12 % | 14,08 % | 10,40 % |
| Opp3 Mobilité | 8,33 % | 12,12 % | 14,08 % | 10,40 % |
| Opp4 Connectivité | 8,33 % | 12,12 % | 14,08 % | 10,40 % |
| Cho1 Quartiers prioritaires | 16,67 % | 8,91 % | 9,70 % | 13,12 % |
| Cho2 Droit de vote | 16,67 % | 8,91 % | 9,70 % | 13,12 % |
| Vec1 Revenu | 8,33 % | 8,42 % | 6,07 % | 8,04 % |
| Vec2 Logement | 8,33 % | 8,42 % | 6,07 % | 8,04 % |
| Vec3 Emploi stable | 8,33 % | 8,42 % | 6,07 % | 8,04 % |
| Vec4 Services | 8,33 % | 8,42 % | 6,07 % | 8,04 % |

### 1.3 Bornes de la normalisation

| Indicateur | Corse : min-max | France : min-max | France : percentiles 1 à 99 |
|---|---|---|---|
| Opp1 Éducation | 2,13 à 4,67 | 1,60 à 5,86 | 2,73 à 4,71 |
| Opp2 Diversité sociale | 0,1915 à 0,9067 | -0,0000 à 0,9725 | 0,2935 à 0,8918 |
| Opp3 Mobilité | 63,64 à 294,29 | 37,81 à 294,29 | 86,36 à 200,00 |
| Opp4 Connectivité | 32,18 à 100,00 | 0,00 à 100,00 | 33,33 à 100,00 |
| Cho1 Quartiers prioritaires | -9,31 à 0,00 | -11,36 à 0,00 | -8,12 à 0,00 |
| Cho2 Droit de vote | 71,43 à 100,00 | 0,00 à 100,00 | 83,01 à 100,00 |
| Vec1 Revenu | 12746 à 56621 | 8243 à 231792 | 18314 à 63721 |
| Vec2 Logement | 0,3032 à 0,8779 | 0,2258 à 0,9145 | 0,4294 à 0,8446 |
| Vec3 Emploi stable | 0,5833 à 1,0000 | 0,0000 à 1,0000 | 0,7115 à 0,9556 |
| Vec4 Services | 0 à 5278 | 0 à 190644 | 47 à 24597 |

## 2. Résultats à λ de la règle v4, pour les quatre jeux de poids

**Règle v4** : le lambda le plus élevé de la grille 0,50 à 0,85 (pas de 0,05) pour lequel, sans veto, (a) aucune classe nationale pessimiste ne descend sous 5 % des communes françaises et (b) au plus 25 % des communes françaises sont incomparables (vue prudente ≠ vue favorable). Les huit configurations de ce chapitre obtiennent le même lambda, **0,65** : les différences entre jeux de poids ne viennent donc pas d'un lambda différent. Attention : dans l'onglet, `cho1_seul` et `p20_50_80` gardent leur lambda par défaut d'avant (0,80 et 0,75) ; les lignes « poids égaux » ci-dessous sont à 0,65 pour comparer à poids différents mais lambda identique. La fiabilité est la part des 400 tirages (graine 42 ; poids tirés par une loi de Dirichlet centrée sur les poids de la configuration, concentration 40 ; lambda dans ±0,10 autour du lambda ; q et p tirés comme en v3) qui redonnent la classe prudente de la commune ; on donne la médiane sur les communes.

### 2.1 Cho1 seul (`cho1_seul`)

**Corse (360 communes)**

| Poids | λ | vue prudente (Bien en deçà / En deçà / Niveau national / Quart supérieur) | vue favorable | profils contrastés | fiabilité médiane |
|---|---|---|---|---|---|
| poids égaux | 0,65 | [184, 142, 32, 2] | [53, 183, 122, 2] | 181 | 0,71 (bonne) |
| Betti Corse | 0,65 | [201, 126, 30, 3] | [85, 175, 96, 4] | 153 | 0,77 (bonne) |
| Betti France | 0,65 | [196, 122, 39, 3] | [75, 165, 116, 4] | 164 | 0,74 (bonne) |
| Betti France P1-P99 | 0,65 | [191, 135, 32, 2] | [68, 182, 108, 2] | 166 | 0,73 (bonne) |

**France** (34 689 communes, répartition en % : Bien en deçà / En deçà / Niveau national / Quart supérieur)

| Poids | vue prudente | vue favorable | incomparables |
|---|---|---|---|
| poids égaux | 11,3 / 31,1 / 37,4 / 20,2 % | 3,0 / 23,1 / 53,6 / 20,3 % | 22,5 % |
| Betti Corse | 14,5 / 34,0 / 35,3 / 16,2 % | 4,2 / 30,5 / 48,1 / 17,3 % | 22,7 % |
| Betti France | 15,0 / 33,2 / 34,8 / 17,0 % | 3,9 / 28,9 / 49,3 / 17,9 % | 24,1 % |
| Betti France P1-P99 | 12,7 / 33,3 / 36,2 / 17,8 % | 3,2 / 26,6 / 51,8 / 18,4 % | 23,6 % |

**Communes françaises avec un quartier prioritaire** (768, répartition en %)

| Poids | vue prudente | vue favorable | incomparables |
|---|---|---|---|
| poids égaux | 69,4 / 27,3 / 3,3 / 0,0 % | 28,6 / 50,9 / 20,3 / 0,1 % | 53,0 % |
| Betti Corse | 65,6 / 30,6 / 3,8 / 0,0 % | 16,1 / 54,0 / 27,9 / 2,0 % | 65,6 % |
| Betti France | 62,9 / 32,3 / 4,7 / 0,1 % | 14,2 / 53,5 / 30,2 / 2,1 % | 65,4 % |
| Betti France P1-P99 | 66,9 / 29,4 / 3,6 / 0,0 % | 17,8 / 54,8 / 25,5 / 1,8 % | 64,6 % |

### 2.2 P20-50-80 (`p20_50_80`)

**Corse (360 communes)**

| Poids | λ | vue prudente (Bien en deçà / En deçà / Niveau national / Quart supérieur) | vue favorable | profils contrastés | fiabilité médiane |
|---|---|---|---|---|---|
| poids égaux | 0,65 | [128, 198, 33, 1] | [31, 205, 123, 1] | 162 | 0,73 (bonne) |
| Betti Corse | 0,65 | [165, 162, 31, 2] | [47, 213, 97, 3] | 160 | 0,77 (bonne) |
| Betti France | 0,65 | [150, 168, 40, 2] | [40, 200, 117, 3] | 164 | 0,76 (bonne) |
| Betti France P1-P99 | 0,65 | [144, 182, 32, 2] | [38, 212, 108, 2] | 158 | 0,74 (bonne) |

**France** (34 689 communes, répartition en % : Bien en deçà / En deçà / Niveau national / Quart supérieur)

| Poids | vue prudente | vue favorable | incomparables |
|---|---|---|---|
| poids égaux | 6,4 / 36,0 / 43,6 / 14,0 % | 1,1 / 24,9 / 59,9 / 14,0 % | 20,7 % |
| Betti Corse | 8,4 / 40,1 / 40,7 / 10,8 % | 1,6 / 33,0 / 53,9 / 11,4 % | 20,0 % |
| Betti France | 8,7 / 39,5 / 40,3 / 11,6 % | 1,6 / 31,2 / 55,2 / 12,0 % | 21,4 % |
| Betti France P1-P99 | 7,2 / 38,8 / 42,1 / 11,9 % | 1,2 / 28,6 / 58,0 / 12,2 % | 21,3 % |

**Communes françaises avec un quartier prioritaire** (768, répartition en %)

| Poids | vue prudente | vue favorable | incomparables |
|---|---|---|---|
| poids égaux | 47,1 / 49,6 / 3,3 / 0,0 % | 10,4 / 69,1 / 20,4 / 0,0 % | 52,9 % |
| Betti Corse | 28,4 / 67,8 / 3,8 / 0,0 % | 0,4 / 69,8 / 28,4 / 1,4 % | 52,9 % |
| Betti France | 21,0 / 74,2 / 4,8 / 0,0 % | 0,3 / 67,4 / 31,0 / 1,3 % | 47,3 % |
| Betti France P1-P99 | 41,0 / 55,3 / 3,6 / 0,0 % | 0,7 / 72,0 / 27,0 / 0,4 % | 62,0 % |

## 3. Effectifs de la Corse à lambda fixé : l'effet des poids, sans l'effet du lambda

Effectifs corses (de la classe la plus basse à la plus haute) pour la vue prudente **p**, la vue favorable **f**, et nombre de profils contrastés **c**, à lambda 0,60, 0,65 et 0,70, sans veto.

| Configuration | λ 0,60 | λ 0,65 | λ 0,70 |
|---|---|---|---|
| Cho1 seul, poids égaux | p [153, 157, 46, 4] · f [72, 182, 102, 4] · c 113 | p [184, 142, 32, 2] · f [53, 183, 122, 2] · c 181 | p [236, 113, 9, 2] · f [27, 148, 182, 3] · c 282 |
| Cho1 seul, Betti Corse | p [172, 131, 51, 6] · f [113, 164, 77, 6] · c 75 | p [201, 126, 30, 3] · f [85, 175, 96, 4] · c 153 | p [236, 103, 19, 2] · f [57, 176, 120, 7] · c 229 |
| Cho1 seul, Betti France | p [162, 134, 55, 9] · f [107, 161, 83, 9] · c 70 | p [196, 122, 39, 3] · f [75, 165, 116, 4] · c 164 | p [231, 103, 24, 2] · f [51, 167, 136, 6] · c 233 |
| Cho1 seul, Betti France P1-P99 | p [155, 146, 56, 3] · f [92, 175, 90, 3] · c 82 | p [191, 135, 32, 2] · f [68, 182, 108, 2] · c 166 | p [234, 112, 12, 2] · f [34, 155, 168, 3] · c 269 |
| P20-50-80, poids égaux | p [102, 208, 47, 3] · f [33, 221, 103, 3] · c 110 | p [128, 198, 33, 1] · f [31, 205, 123, 1] · c 162 | p [191, 158, 11, 0] · f [11, 164, 185, 0] · c 274 |
| P20-50-80, Betti Corse | p [126, 177, 54, 3] · f [69, 208, 80, 3] · c 74 | p [165, 162, 31, 2] · f [47, 213, 97, 3] · c 160 | p [193, 146, 20, 1] · f [35, 198, 125, 2] · c 221 |
| P20-50-80, Betti France | p [104, 192, 61, 3] · f [60, 208, 89, 3] · c 66 | p [150, 168, 40, 2] · f [40, 200, 117, 3] · c 164 | p [190, 144, 25, 1] · f [30, 188, 138, 4] · c 229 |
| P20-50-80, Betti France P1-P99 | p [108, 193, 56, 3] · f [49, 218, 90, 3] · c 83 | p [144, 182, 32, 2] · f [38, 212, 108, 2] · c 158 | p [189, 157, 13, 1] · f [19, 170, 169, 2] · c 260 |

Part de communes françaises incomparables au même lambda (sans veto) :

| Configuration | λ 0,60 | λ 0,65 | λ 0,70 |
|---|---|---|---|
| Cho1 seul, poids égaux | 13,2 % | 22,5 % | 44,3 % |
| Cho1 seul, Betti Corse | 9,3 % | 22,7 % | 39,1 % |
| Cho1 seul, Betti France | 10,3 % | 24,1 % | 39,7 % |
| Cho1 seul, Betti France P1-P99 | 9,6 % | 23,6 % | 43,6 % |
| P20-50-80, poids égaux | 12,1 % | 20,7 % | 42,1 % |
| P20-50-80, Betti Corse | 7,8 % | 20,0 % | 35,7 % |
| P20-50-80, Betti France | 8,6 % | 21,4 % | 36,3 % |
| P20-50-80, Betti France P1-P99 | 8,5 % | 21,3 % | 40,8 % |

## 4. Communes à suivre

Cellule : classe prudente / classe favorable · fiabilité (part des 400 tirages qui redonnent la classe prudente) · critères qui retiennent la commune sous le profil suivant (perte de concordance pondérée la plus forte), à λ 0,65.

### 4.1 Cho1 seul

Les trois communes corses avec un quartier prioritaire, puis les communes « au niveau national » de la version d'origine à lambda 0,70 (11 aujourd'hui : Afa, Alata, Appietto, Bastelicaccia, Biguglia, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Matra, Santa-Maria-di-Lota, Villanova ; les 12 de la demande d'origine, d'avant la mise à jour d'Opp2 du 2026-10-29, sont ajoutées : Campi, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Granace, Matra, Porri, Prato-di-Giovellina, Quercitello, Santa-Maria-di-Lota, Sermano, Villanova).

| Commune | Cho1 | poids égaux | Betti Corse | Betti France | Betti France P1-P99 |
|---|---|---|---|---|---|
| Ajaccio | -8,66 | En deçà / Niveau national · fragile (44 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Niveau national / Niveau national · moyenne (50 %) · Quartiers prioritaires −0,089, Droit de vote −0,089 | Quart supérieur / Quart supérieur · moyenne (62 %) · — | Niveau national / Niveau national · fragile (35 %) · Quartiers prioritaires −0,131, Droit de vote −0,131 |
| Bastia | -9,31 | Bien en deçà / En deçà · bonne (79 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | En deçà / En deçà · moyenne (68 %) · Quartiers prioritaires −0,089, Droit de vote −0,089 | En deçà / En deçà · moyenne (57 %) · Quartiers prioritaires −0,097, Droit de vote −0,097 | En deçà / En deçà · fragile (50 %) · Quartiers prioritaires −0,131, Droit de vote −0,131 |
| Porto-Vecchio | -7,03 | Niveau national / Niveau national · moyenne (52 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Niveau national / Niveau national · moyenne (64 %) · Éducation −0,121, Connectivité −0,121 | Niveau national / Niveau national · bonne (71 %) · Éducation −0,141, Connectivité −0,141 | Niveau national / Niveau national · moyenne (62 %) · Quartiers prioritaires −0,131, Droit de vote −0,131 |
| Afa | 0,00 | Quart supérieur / Quart supérieur · bonne (76 %) · — | Quart supérieur / Quart supérieur · très bonne (90 %) · — | Quart supérieur / Quart supérieur · très bonne (92 %) · — | Quart supérieur / Quart supérieur · très bonne (86 %) · — |
| Alata | 0,00 | Niveau national / Niveau national · moyenne (50 %) · Droit de vote −0,167, Logement −0,083 | Quart supérieur / Quart supérieur · moyenne (61 %) · — | Niveau national / Niveau national · moyenne (62 %) · Diversité sociale −0,141, Droit de vote −0,097 | Niveau national / Niveau national · moyenne (59 %) · Droit de vote −0,131, Diversité sociale −0,104 |
| Appietto | 0,00 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · très bonne (91 %) · Éducation −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · très bonne (91 %) · Éducation −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · très bonne (86 %) · Droit de vote −0,131, Éducation −0,104 |
| Bastelicaccia | 0,00 | Quart supérieur / Quart supérieur · bonne (76 %) · — | Quart supérieur / Quart supérieur · très bonne (91 %) · — | Quart supérieur / Quart supérieur · très bonne (94 %) · — | Quart supérieur / Quart supérieur · très bonne (86 %) · — |
| Biguglia | 0,00 | Niveau national / Niveau national · moyenne (61 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · moyenne (66 %) · Éducation −0,121, Droit de vote −0,089 | Niveau national / Niveau national · moyenne (57 %) · Éducation −0,141, Droit de vote −0,097 | Niveau national / Niveau national · moyenne (65 %) · Droit de vote −0,131, Éducation −0,104 |
| Ciamannacce | 0,00 | Niveau national / Niveau national · fragile (50 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (64 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · moyenne (69 %) · Mobilité −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · moyenne (61 %) · Mobilité −0,104, Diversité sociale −0,104 |
| Cuttoli-Corticchiato | 0,00 | Niveau national / Niveau national · bonne (80 %) · Éducation −0,083, Services −0,083 | Niveau national / Niveau national · très bonne (86 %) · Éducation −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · bonne (82 %) · Éducation −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · bonne (82 %) · Éducation −0,104, Diversité sociale −0,104 |
| Forciolo | 0,00 | Niveau national / Niveau national · moyenne (62 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · fragile (49 %) · Mobilité −0,121, Connectivité −0,121 | En deçà / Niveau national · moyenne (51 %) · Mobilité −0,141, Connectivité −0,141 | Niveau national / Niveau national · moyenne (63 %) · Mobilité −0,104, Diversité sociale −0,104 |
| Matra | 0,00 | Niveau national / Niveau national · bonne (78 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · moyenne (69 %) · Éducation −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · bonne (76 %) · Éducation −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · bonne (78 %) · Droit de vote −0,131, Éducation −0,104 |
| Santa-Maria-di-Lota | 0,00 | Niveau national / Niveau national · moyenne (69 %) · Droit de vote −0,167, Mobilité −0,083 | Niveau national / Niveau national · moyenne (68 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · moyenne (65 %) · Mobilité −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · moyenne (65 %) · Droit de vote −0,131, Mobilité −0,104 |
| Villanova | 0,00 | Niveau national / Niveau national · moyenne (58 %) · Droit de vote −0,155, Services −0,083 | Niveau national / Niveau national · moyenne (54 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · fragile (46 %) · Mobilité −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · moyenne (57 %) · Droit de vote −0,122, Mobilité −0,104 |
| Campi | 0,00 | Niveau national / Niveau national · fragile (38 %) · Éducation −0,083, Services −0,083 | En deçà / Niveau national · fragile (39 %) · Diversité sociale −0,121, Mobilité −0,090 | En deçà / Niveau national · fragile (46 %) · Diversité sociale −0,141, Mobilité −0,104 | Niveau national / Niveau national · fragile (46 %) · Éducation −0,104, Mobilité −0,104 |
| Granace | 0,00 | Niveau national / Niveau national · fragile (36 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · moyenne (60 %) · Diversité sociale −0,121, Connectivité −0,121 | En deçà / Niveau national · moyenne (52 %) · Diversité sociale −0,141, Connectivité −0,141 | En deçà / Niveau national · fragile (45 %) · Diversité sociale −0,104, Connectivité −0,104 |
| Porri | 0,00 | Niveau national / Niveau national · fragile (35 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (51 %) · Diversité sociale −0,121, Services −0,084 | Niveau national / Niveau national · fragile (38 %) · Diversité sociale −0,141, Éducation −0,126 | Niveau national / Niveau national · fragile (40 %) · Diversité sociale −0,104, Éducation −0,093 |
| Prato-di-Giovellina | 0,00 | Niveau national / Niveau national · moyenne (57 %) · Droit de vote −0,093, Éducation −0,083 | En deçà / Niveau national · fragile (37 %) · Mobilité −0,121, Diversité sociale −0,121 | En deçà / Niveau national · fragile (42 %) · Mobilité −0,141, Diversité sociale −0,141 | En deçà / Niveau national · fragile (48 %) · Mobilité −0,104, Diversité sociale −0,104 |
| Quercitello | 0,00 | Niveau national / Niveau national · fragile (40 %) · Éducation −0,083, Services −0,083 | En deçà / Niveau national · fragile (48 %) · Mobilité −0,121, Diversité sociale −0,121 | En deçà / Niveau national · fragile (48 %) · Mobilité −0,141, Diversité sociale −0,141 | En deçà / Niveau national · fragile (44 %) · Mobilité −0,104, Diversité sociale −0,104 |
| Sermano | 0,00 | En deçà / Niveau national · moyenne (51 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (63 %) · Diversité sociale −0,121, Services −0,084 | Niveau national / Niveau national · fragile (40 %) · Diversité sociale −0,141, Services −0,061 | En deçà / Niveau national · moyenne (52 %) · Diversité sociale −0,104, Services −0,080 |

### 4.2 P20-50-80

Les trois communes corses avec un quartier prioritaire, puis les communes « au niveau national » de la version d'origine à lambda 0,70 (11 aujourd'hui : Afa, Alata, Appietto, Bastelicaccia, Biguglia, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Matra, Santa-Maria-di-Lota, Villanova ; les 12 de la demande d'origine, d'avant la mise à jour d'Opp2 du 2026-10-29, sont ajoutées : Campi, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Granace, Matra, Porri, Prato-di-Giovellina, Quercitello, Santa-Maria-di-Lota, Sermano, Villanova).

| Commune | Cho1 | poids égaux | Betti Corse | Betti France | Betti France P1-P99 |
|---|---|---|---|---|---|
| Ajaccio | -8,66 | En deçà / Niveau national · fragile (44 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Niveau national / Niveau national · moyenne (58 %) · Quartiers prioritaires −0,089, Droit de vote −0,089 | Niveau national / Niveau national · moyenne (50 %) · Quartiers prioritaires −0,097, Droit de vote −0,097 | Niveau national / Niveau national · fragile (46 %) · Quartiers prioritaires −0,131, Droit de vote −0,131 |
| Bastia | -9,31 | Bien en deçà / En deçà · bonne (79 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | En deçà / En deçà · moyenne (68 %) · Quartiers prioritaires −0,089, Droit de vote −0,089 | En deçà / En deçà · moyenne (57 %) · Quartiers prioritaires −0,097, Droit de vote −0,097 | En deçà / En deçà · fragile (50 %) · Quartiers prioritaires −0,131, Droit de vote −0,131 |
| Porto-Vecchio | -7,03 | Niveau national / Niveau national · moyenne (52 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Niveau national / Niveau national · moyenne (64 %) · Éducation −0,121, Connectivité −0,121 | Niveau national / Niveau national · bonne (71 %) · Éducation −0,141, Connectivité −0,141 | Niveau national / Niveau national · moyenne (62 %) · Quartiers prioritaires −0,131, Droit de vote −0,131 |
| Afa | 0,00 | Niveau national / Niveau national · moyenne (53 %) · Droit de vote −0,167, Éducation −0,083 | Quart supérieur / Quart supérieur · moyenne (68 %) · — | Quart supérieur / Quart supérieur · bonne (72 %) · — | Quart supérieur / Quart supérieur · moyenne (64 %) · — |
| Alata | 0,00 | Niveau national / Niveau national · fragile (44 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (50 %) · Diversité sociale −0,121, Droit de vote −0,089 | Niveau national / Niveau national · moyenne (51 %) · Diversité sociale −0,141, Droit de vote −0,097 | Niveau national / Niveau national · moyenne (50 %) · Droit de vote −0,131, Diversité sociale −0,104 |
| Appietto | 0,00 | Niveau national / Niveau national · bonne (82 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · très bonne (93 %) · Éducation −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · très bonne (94 %) · Éducation −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · très bonne (88 %) · Droit de vote −0,131, Éducation −0,104 |
| Bastelicaccia | 0,00 | Quart supérieur / Quart supérieur · moyenne (68 %) · — | Quart supérieur / Quart supérieur · bonne (84 %) · — | Quart supérieur / Quart supérieur · très bonne (88 %) · — | Quart supérieur / Quart supérieur · bonne (79 %) · — |
| Biguglia | 0,00 | Niveau national / Niveau national · bonne (74 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · bonne (81 %) · Éducation −0,121, Droit de vote −0,089 | Niveau national / Niveau national · bonne (77 %) · Éducation −0,141, Droit de vote −0,097 | Niveau national / Niveau national · bonne (77 %) · Droit de vote −0,131, Éducation −0,104 |
| Ciamannacce | 0,00 | Niveau national / Niveau national · moyenne (63 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (68 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · bonne (82 %) · Mobilité −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · bonne (71 %) · Mobilité −0,104, Diversité sociale −0,104 |
| Cuttoli-Corticchiato | 0,00 | Niveau national / Niveau national · très bonne (87 %) · Éducation −0,083, Services −0,083 | Niveau national / Niveau national · très bonne (89 %) · Éducation −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · très bonne (88 %) · Éducation −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · très bonne (88 %) · Éducation −0,104, Diversité sociale −0,104 |
| Forciolo | 0,00 | Niveau national / Niveau national · moyenne (68 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (50 %) · Mobilité −0,121, Connectivité −0,121 | En deçà / Niveau national · moyenne (51 %) · Mobilité −0,141, Connectivité −0,141 | Niveau national / Niveau national · moyenne (65 %) · Mobilité −0,104, Diversité sociale −0,104 |
| Matra | 0,00 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · bonne (70 %) · Éducation −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · bonne (80 %) · Éducation −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,131, Éducation −0,104 |
| Santa-Maria-di-Lota | 0,00 | Niveau national / Niveau national · bonne (83 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · bonne (82 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · bonne (78 %) · Mobilité −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · bonne (82 %) · Droit de vote −0,131, Mobilité −0,104 |
| Villanova | 0,00 | Niveau national / Niveau national · moyenne (63 %) · Droit de vote −0,155, Services −0,083 | Niveau national / Niveau national · moyenne (58 %) · Mobilité −0,121, Diversité sociale −0,121 | Niveau national / Niveau national · moyenne (50 %) · Mobilité −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · moyenne (61 %) · Droit de vote −0,122, Mobilité −0,104 |
| Campi | 0,00 | Niveau national / Niveau national · fragile (41 %) · Éducation −0,083, Services −0,083 | En deçà / Niveau national · fragile (41 %) · Diversité sociale −0,121, Mobilité −0,090 | En deçà / Niveau national · fragile (49 %) · Diversité sociale −0,141, Mobilité −0,104 | Niveau national / Niveau national · moyenne (51 %) · Éducation −0,104, Mobilité −0,104 |
| Granace | 0,00 | Niveau national / Niveau national · fragile (42 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (64 %) · Diversité sociale −0,121, Connectivité −0,121 | En deçà / Niveau national · moyenne (57 %) · Diversité sociale −0,141, Connectivité −0,141 | En deçà / Niveau national · fragile (48 %) · Diversité sociale −0,104, Connectivité −0,104 |
| Porri | 0,00 | Niveau national / Niveau national · fragile (44 %) · Éducation −0,083, Services −0,083 | En deçà / Niveau national · moyenne (60 %) · Diversité sociale −0,121, Services −0,084 | Niveau national / Niveau national · moyenne (50 %) · Éducation −0,141, Diversité sociale −0,141 | Niveau national / Niveau national · fragile (47 %) · Éducation −0,104, Diversité sociale −0,104 |
| Prato-di-Giovellina | 0,00 | Niveau national / Niveau national · moyenne (58 %) · Droit de vote −0,093, Éducation −0,083 | En deçà / Niveau national · moyenne (57 %) · Mobilité −0,121, Diversité sociale −0,121 | En deçà / Niveau national · fragile (42 %) · Mobilité −0,141, Diversité sociale −0,141 | En deçà / Niveau national · fragile (48 %) · Mobilité −0,104, Diversité sociale −0,104 |
| Quercitello | 0,00 | Niveau national / Niveau national · fragile (48 %) · Éducation −0,083, Services −0,083 | En deçà / Niveau national · moyenne (53 %) · Mobilité −0,121, Diversité sociale −0,121 | En deçà / Niveau national · moyenne (52 %) · Mobilité −0,141, Diversité sociale −0,141 | En deçà / Niveau national · fragile (48 %) · Mobilité −0,104, Diversité sociale −0,104 |
| Sermano | 0,00 | En deçà / Niveau national · moyenne (54 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (69 %) · Diversité sociale −0,121, Services −0,084 | Niveau national / Niveau national · fragile (44 %) · Diversité sociale −0,141, Services −0,061 | En deçà / Niveau national · moyenne (57 %) · Diversité sociale −0,104, Services −0,080 |

### 4.3 Les 20 communes corses dont la classe prudente change le plus entre poids égaux et `betti_france`

Pour chaque configuration de base, à λ 0,65 : tri par écart absolu de classe prudente (de 0 à 3), puis, à écart égal, par la somme des écarts de crédibilité σ(commune surclasse le profil h), h = 1 à 3, entre les deux jeux de poids (sans veto). Seules les communes dont la classe prudente change sont listées si elles sont moins de 20.

**Cho1 seul** : 56 communes sur 360 changent de classe prudente (26 montent, 30 baissent) quand on passe des poids égaux à `betti_france`.

| Commune | poids égaux (prudente / favorable) | Betti France (prudente / favorable) | Δ prudente | somme des écarts de crédibilité | scores de dimension 0-1 (Corse) | critères qui bloquent, poids égaux | critères qui bloquent, Betti France |
|---|---|---|---|---|---|---|---|
| Ajaccio | En deçà / Niveau national | Quart supérieur / Quart supérieur | +2 | 0,459 | Opp 0,88 · Cho 0,43 · Vec 0,52 | Quartiers prioritaires −0,167, Droit de vote −0,167 | — |
| Bastia | Bien en deçà / En deçà | En deçà / En deçà | +1 | 0,431 | Opp 0,84 · Cho 0,34 · Vec 0,45 | Quartiers prioritaires −0,167, Droit de vote −0,167 | Quartiers prioritaires −0,097, Droit de vote −0,097 |
| Quercitello | Niveau national / Niveau national | En deçà / Niveau national | -1 | 0,423 | Opp 0,40 · Cho 0,99 · Vec 0,62 | Éducation −0,083, Services −0,083 | Mobilité −0,141, Diversité sociale −0,141 |
| Salice | En deçà / Niveau national | Bien en deçà / Niveau national | -1 | 0,327 | Opp 0,43 · Cho 1,00 · Vec 0,48 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Guitera-les-Bains | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,313 | Opp 0,35 · Cho 0,99 · Vec 0,43 | Éducation −0,083, Services −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Altagène | Niveau national / Niveau national | En deçà / Niveau national | -1 | 0,298 | Opp 0,38 · Cho 1,00 · Vec 0,57 | Services −0,083, Mobilité −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Saliceto | En deçà / Niveau national | Bien en deçà / Niveau national | -1 | 0,298 | Opp 0,49 · Cho 1,00 · Vec 0,47 | Services −0,083, Mobilité −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Arbori | En deçà / Niveau national | Bien en deçà / Niveau national | -1 | 0,293 | Opp 0,50 · Cho 0,99 · Vec 0,50 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Poggio-Mezzana | En deçà / En deçà | Niveau national / Niveau national | +1 | 0,287 | Opp 0,71 · Cho 0,87 · Vec 0,45 | Droit de vote −0,167, Revenu −0,083 | Éducation −0,141, Diversité sociale −0,141 |
| Oletta | En deçà / Niveau national | Niveau national / Niveau national | +1 | 0,280 | Opp 0,75 · Cho 0,94 · Vec 0,45 | Droit de vote −0,167, Logement −0,083 | Connectivité −0,141, Droit de vote −0,097 |
| Lopigna | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,278 | Opp 0,42 · Cho 0,98 · Vec 0,47 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Moncale | En deçà / En deçà | Niveau national / Niveau national | +1 | 0,274 | Opp 0,71 · Cho 0,94 · Vec 0,43 | Droit de vote −0,167, Revenu −0,083 | Éducation −0,141, Diversité sociale −0,141 |
| Pino | En deçà / En deçà | Bien en deçà / Bien en deçà | -1 | 0,273 | Opp 0,29 · Cho 0,97 · Vec 0,45 | Droit de vote −0,120, Éducation −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Forciolo | Niveau national / Niveau national | En deçà / Niveau national | -1 | 0,264 | Opp 0,57 · Cho 1,00 · Vec 0,51 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Rosazia | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,260 | Opp 0,34 · Cho 1,00 · Vec 0,38 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Soccia | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,258 | Opp 0,39 · Cho 0,97 · Vec 0,46 | Droit de vote −0,167, Services −0,083 | Diversité sociale −0,141, Connectivité −0,141 |
| Pietracorbara | En deçà / En deçà | Niveau national / Niveau national | +1 | 0,232 | Opp 0,72 · Cho 0,93 · Vec 0,46 | Droit de vote −0,167, Services −0,083 | Mobilité −0,141, Diversité sociale −0,141 |
| Prato-di-Giovellina | Niveau national / Niveau national | En deçà / Niveau national | -1 | 0,226 | Opp 0,52 · Cho 0,99 · Vec 0,53 | Droit de vote −0,093, Éducation −0,083 | Mobilité −0,141, Diversité sociale −0,141 |
| Novale | En deçà / En deçà | Bien en deçà / Bien en deçà | -1 | 0,220 | Opp 0,39 · Cho 0,96 · Vec 0,41 | Droit de vote −0,167, Éducation −0,083 | Éducation −0,141, Connectivité −0,141 |
| Luri | Bien en deçà / En deçà | En deçà / En deçà | +1 | 0,217 | Opp 0,73 · Cho 0,94 · Vec 0,37 | Droit de vote −0,167, Logement −0,083 | Connectivité −0,141, Droit de vote −0,097 |

**P20-50-80** : 69 communes sur 360 changent de classe prudente (28 montent, 41 baissent) quand on passe des poids égaux à `betti_france`.

| Commune | poids égaux (prudente / favorable) | Betti France (prudente / favorable) | Δ prudente | somme des écarts de crédibilité | scores de dimension 0-1 (Corse) | critères qui bloquent, poids égaux | critères qui bloquent, Betti France |
|---|---|---|---|---|---|---|---|
| Orto | En deçà / Niveau national | Bien en deçà / Bien en deçà | -1 | 0,493 | Opp 0,26 · Cho 1,00 · Vec 0,55 | Éducation −0,083, Services −0,083 | Diversité sociale −0,141, Connectivité −0,141 |
| Bastia | Bien en deçà / En deçà | En deçà / En deçà | +1 | 0,431 | Opp 0,84 · Cho 0,34 · Vec 0,45 | Quartiers prioritaires −0,167, Droit de vote −0,167 | Quartiers prioritaires −0,097, Droit de vote −0,097 |
| Quercitello | Niveau national / Niveau national | En deçà / Niveau national | -1 | 0,428 | Opp 0,40 · Cho 0,99 · Vec 0,62 | Éducation −0,083, Services −0,083 | Mobilité −0,141, Diversité sociale −0,141 |
| Ajaccio | En deçà / Niveau national | Niveau national / Niveau national | +1 | 0,416 | Opp 0,88 · Cho 0,43 · Vec 0,52 | Quartiers prioritaires −0,167, Droit de vote −0,167 | Quartiers prioritaires −0,097, Droit de vote −0,097 |
| Azzana | En deçà / Niveau national | Bien en deçà / En deçà | -1 | 0,383 | Opp 0,25 · Cho 1,00 · Vec 0,47 | Éducation −0,083, Services −0,083 | Éducation −0,141, Connectivité −0,141 |
| Salice | En deçà / Niveau national | Bien en deçà / Niveau national | -1 | 0,357 | Opp 0,43 · Cho 1,00 · Vec 0,48 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Sorbollano | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,345 | Opp 0,29 · Cho 0,99 · Vec 0,43 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Diversité sociale −0,141 |
| Mela | En deçà / En deçà | Bien en deçà / Bien en deçà | -1 | 0,339 | Opp 0,14 · Cho 0,95 · Vec 0,52 | Droit de vote −0,167, Éducation −0,083 | Éducation −0,141, Diversité sociale −0,141 |
| Altagène | Niveau national / Niveau national | En deçà / Niveau national | -1 | 0,334 | Opp 0,38 · Cho 1,00 · Vec 0,57 | Services −0,083, Mobilité −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Arbori | En deçà / Niveau national | Bien en deçà / Niveau national | -1 | 0,329 | Opp 0,50 · Cho 0,99 · Vec 0,50 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Tarrano | En deçà / Niveau national | Bien en deçà / Niveau national | -1 | 0,326 | Opp 0,29 · Cho 1,00 · Vec 0,47 | Services −0,083, Revenu −0,083 | Diversité sociale −0,141, Connectivité −0,141 |
| Zicavo | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,326 | Opp 0,37 · Cho 0,99 · Vec 0,38 | Éducation −0,083, Services −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Arro | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,325 | Opp 0,36 · Cho 0,99 · Vec 0,41 | Éducation −0,083, Services −0,083 | Diversité sociale −0,141, Connectivité −0,141 |
| Casamaccioli | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,322 | Opp 0,45 · Cho 0,98 · Vec 0,43 | Éducation −0,083, Services −0,083 | Éducation −0,141, Mobilité −0,141 |
| Guitera-les-Bains | En deçà / En deçà | Bien en deçà / En deçà | -1 | 0,321 | Opp 0,35 · Cho 0,99 · Vec 0,43 | Éducation −0,083, Services −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Meria | En deçà / Niveau national | Bien en deçà / En deçà | -1 | 0,298 | Opp 0,54 · Cho 1,00 · Vec 0,40 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Poggio-Mezzana | En deçà / En deçà | Niveau national / Niveau national | +1 | 0,298 | Opp 0,71 · Cho 0,87 · Vec 0,45 | Droit de vote −0,167, Revenu −0,083 | Éducation −0,141, Diversité sociale −0,141 |
| Carticasi | En deçà / Niveau national | Bien en deçà / Niveau national | -1 | 0,295 | Opp 0,31 · Cho 1,00 · Vec 0,33 | Services −0,083, Revenu −0,083 | Diversité sociale −0,141, Connectivité −0,141 |
| Noceta | En deçà / Niveau national | Bien en deçà / En deçà | -1 | 0,289 | Opp 0,38 · Cho 1,00 · Vec 0,44 | Services −0,083, Revenu −0,083 | Mobilité −0,141, Connectivité −0,141 |
| Cristinacce | En deçà / Niveau national | Bien en deçà / Niveau national | -1 | 0,287 | Opp 0,36 · Cho 1,00 · Vec 0,47 | Services −0,083, Mobilité −0,083 | Mobilité −0,141, Connectivité −0,141 |

## 5. Communes corses sans transports en commun (bonus d'Opp3 nul)

Le bonus d'Opp3 (100 points si des actifs prennent les transports en commun, 100 pour les quatre communes à bus urbain) vaut 0 pour **179** communes corses sur 360 ; 181 ont un bonus. Opp pèse davantage avec les poids de Betti (33,33 % → 48,49 % avec betti_corse, 56,33 % avec betti_france) ; on regarde si cela pénalise ces communes. Répartition de la vue prudente (effectifs, de la classe la plus basse à la plus haute) :

**Cho1 seul**

| Poids | sans transports en commun (179) : prudente | dont classe basse | avec transports en commun (181) : prudente | dont classe basse | fiabilité médiane, sans TC | fiabilité médiane, avec TC |
|---|---|---|---|---|---|---|
| poids égaux | [121, 55, 3, 0] | 67,6 % | [63, 87, 29, 2] | 34,8 % | 0,79 | 0,67 |
| Betti Corse | [143, 35, 1, 0] | 79,9 % | [58, 91, 29, 3] | 32,0 % | 0,88 | 0,68 |
| Betti France | [139, 38, 2, 0] | 77,7 % | [57, 84, 37, 3] | 31,5 % | 0,86 | 0,68 |
| Betti France P1-P99 | [132, 46, 1, 0] | 73,7 % | [59, 89, 31, 2] | 32,6 % | 0,83 | 0,68 |

Passage des poids égaux aux poids de Betti : nombre de communes dont la classe prudente monte / ne change pas / baisse.

| Poids | sans transports en commun | avec transports en commun |
|---|---|---|
| Betti Corse | 3 / 149 / 27 | 19 / 150 / 12 |
| Betti France | 4 / 152 / 23 | 22 / 152 / 7 |
| Betti France P1-P99 | 1 / 164 / 14 | 10 / 167 / 4 |

**P20-50-80**

| Poids | sans transports en commun (179) : prudente | dont classe basse | avec transports en commun (181) : prudente | dont classe basse | fiabilité médiane, sans TC | fiabilité médiane, avec TC |
|---|---|---|---|---|---|---|
| poids égaux | [91, 85, 3, 0] | 50,8 % | [37, 113, 30, 1] | 20,4 % | 0,75 | 0,69 |
| Betti Corse | [127, 51, 1, 0] | 70,9 % | [38, 111, 30, 2] | 21,0 % | 0,81 | 0,72 |
| Betti France | [122, 55, 2, 0] | 68,2 % | [28, 113, 38, 2] | 15,5 % | 0,80 | 0,73 |
| Betti France P1-P99 | [109, 69, 1, 0] | 60,9 % | [35, 113, 31, 2] | 19,3 % | 0,78 | 0,69 |

Passage des poids égaux aux poids de Betti : nombre de communes dont la classe prudente monte / ne change pas / baisse.

| Poids | sans transports en commun | avec transports en commun |
|---|---|---|
| Betti Corse | 1 / 139 / 39 | 15 / 152 / 14 |
| Betti France | 3 / 141 / 35 | 25 / 150 / 6 |
| Betti France P1-P99 | 0 / 159 / 20 | 9 / 168 / 4 |

## 6. Corrélation de rang avec l'indice OppChoVec

Spearman entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans les rapports précédents) et l'indice de la Corse (360 communes) **dans le mode correspondant** : poids égaux contre l'indice en mode égal (`OppChoVec_0_10` de `data_scores_0_10.json`, retrouvé à l'identique par recalcul), chaque variante Betti contre l'indice en mode Betti de l'appli (poids de `betti_corse`). Les colonnes de droite croisent les modes, pour information. Entre les deux indices eux-mêmes : 0,927.

| Configuration | Indice de comparaison | ρ (classe moyenne) | ρ (vue prudente seule) | pour information : ρ avec l'indice de l'autre mode |
|---|---|---|---|---|
| Cho1 seul, poids égaux | égal | 0,706 | 0,701 | 0,636 |
| Cho1 seul, Betti Corse | Betti | 0,750 | 0,729 | 0,743 |
| Cho1 seul, Betti France | Betti | 0,792 | 0,762 | 0,773 |
| Cho1 seul, Betti France P1-P99 | Betti | 0,712 | 0,713 | 0,737 |
| P20-50-80, poids égaux | égal | 0,713 | 0,718 | 0,635 |
| P20-50-80, Betti Corse | Betti | 0,768 | 0,754 | 0,756 |
| P20-50-80, Betti France | Betti | 0,801 | 0,784 | 0,772 |
| P20-50-80, Betti France P1-P99 | Betti | 0,733 | 0,738 | 0,759 |

## 7. Lambda donnés par la règle v4, toutes les configurations

Pour chaque configuration (avec ses propres poids), lambda le plus élevé de la grille tel que, sans veto, aucune classe pessimiste nationale ne soit sous 5 % des communes françaises et que les incomparables soient au plus 20, 25 ou 30 % ; « aucun » : aucun lambda de la grille ne satisfait les deux conditions. Pour les huit configurations précédentes c'est une information : leur lambda par défaut ne change pas. Les six configurations « betti » prennent le lambda au plafond de 25 % comme lambda par défaut.

| Clé | Configuration | plafond 20 % | plafond 25 % | plafond 30 % | λ par défaut dans l'onglet | incomparables à λ (25 %) |
|---|---|---|---|---|---|---|
| `v2` | Profils v2 (par défaut) | 0,55 | 0,60 | 0,60 | 0,55 (conservé) | 24,3 % |
| `quartiles_bruts` | Quartiers bruts (version précédente) | 0,65 | 0,70 | 0,70 | 0,70 (conservé) | 20,1 % |
| `cho1_haut_seul` | Cho1 seulement au profil du haut | 0,55 | 0,55 | 0,60 | 0,55 (conservé) | 4,8 % |
| `cho1_seul` | Cho1 corrigé seul | 0,60 | 0,65 | 0,65 | 0,80 (conservé) | 22,5 % |
| `p20_50_80` | Percentiles 20-50-80 | **aucun** | 0,65 | 0,65 | 0,75 (conservé) | 20,7 % |
| `p10_50_90` | Percentiles 10-50-90 | **aucun** | **aucun** | **aucun** | 0,70 (conservé) | — |
| `p20_50_80_hybride` | Percentiles 20-50-80, seuils réduits si besoin | 0,60 | 0,60 | 0,65 | 0,70 (conservé) | 19,6 % |
| `p10_50_90_hybride` | Percentiles 10-50-90, seuils réduits si besoin | **aucun** | **aucun** | **aucun** | 0,65 (conservé) | — |
| `cho1_seul_betti_corse` | Cho1 corrigé seul, poids de Betti calculés sur la Corse | 0,60 | 0,65 | 0,65 | 0,65 (règle v4) | 22,7 % |
| `cho1_seul_betti_france` | Cho1 corrigé seul, poids de Betti calculés sur la France | 0,60 | 0,65 | 0,65 | 0,65 (règle v4) | 24,1 % |
| `cho1_seul_betti_france_p1p99` | Cho1 corrigé seul, poids de Betti calculés sur la France, percentiles 1-99 | 0,60 | 0,65 | 0,65 | 0,65 (règle v4) | 23,6 % |
| `p20_50_80_betti_corse` | Percentiles 20-50-80, poids de Betti calculés sur la Corse | 0,60 | 0,65 | 0,65 | 0,65 (règle v4) | 20,0 % |
| `p20_50_80_betti_france` | Percentiles 20-50-80, poids de Betti calculés sur la France | 0,60 | 0,65 | 0,65 | 0,65 (règle v4) | 21,4 % |
| `p20_50_80_betti_france_p1p99` | Percentiles 20-50-80, poids de Betti calculés sur la France, percentiles 1-99 | **aucun** | 0,65 | 0,65 | 0,65 (règle v4) | 21,3 % |

Pour les configurations en percentiles 10-90 (`p10_50_90`, `p10_50_90_hybride`), aucun lambda de la grille ne satisfait la règle, même avec 30 % : la condition sur les classes (aucune sous 5 %) n'est jamais tenue.

## 8. Validation

- **Trois implémentations** (numpy ; Python pur sans numpy dans `tests/python/test_14_electre_tri.py` ; JavaScript dans `Code/WEB/electre_tri.js`) donnent exactement les mêmes classes sur les 360 communes pour les **175 jeux** de la référence : les 103 jeux existants (17 + 24 + 62, strictement inchangés : comparaison avec le commit précédent) et 72 nouveaux (plusieurs lambda, avec et sans veto, sens d'Opp2 inversé, autres q/p, pour chacune des six configurations « betti »).

- Les poids de `betti_corse` sont ceux que calcule l'appli (`calculerPkBetti` dans `script.js`, lu dans l'appli réelle) ; ils sont aussi recalculés à la main en Python pur dans les tests. Les ingrédients enregistrés (moyennes, écarts-types, corrélations) redonnent les poids pour les trois variantes (formule vérifiée dans les tests).

- **py-mcda**, profil par profil (sa classe `ElectreTri` n'accepte qu'un seuil par critère, pas par profil ; chaque profil est traité séparément avec ses seuils et les poids de la configuration, et les classes sont recomposées selon l'affectation d'ELECTRE TRI-B ; les 360 communes sont passées par blocs de 45, la classe d'une commune ne dépendant que de sa comparaison aux profils), pour chaque configuration « betti » à son lambda par défaut avec et sans veto, et à lambda 0,60 sans veto (le lambda par défaut vaut 0,65 pour les six) :

```
cho1_seul_betti_corse lambda 0.65 veto aucun  pessimiste : 360/360 identiques
cho1_seul_betti_corse lambda 0.65 veto aucun  optimiste  : 360/360 identiques
cho1_seul_betti_corse lambda 0.65 veto 3.0    pessimiste : 360/360 identiques
cho1_seul_betti_corse lambda 0.65 veto 3.0    optimiste  : 360/360 identiques
cho1_seul_betti_corse lambda 0.60 veto aucun  pessimiste : 360/360 identiques
cho1_seul_betti_corse lambda 0.60 veto aucun  optimiste  : 360/360 identiques
cho1_seul_betti_france lambda 0.65 veto aucun  pessimiste : 360/360 identiques
cho1_seul_betti_france lambda 0.65 veto aucun  optimiste  : 360/360 identiques
cho1_seul_betti_france lambda 0.65 veto 3.0    pessimiste : 360/360 identiques
cho1_seul_betti_france lambda 0.65 veto 3.0    optimiste  : 360/360 identiques
cho1_seul_betti_france lambda 0.60 veto aucun  pessimiste : 360/360 identiques
cho1_seul_betti_france lambda 0.60 veto aucun  optimiste  : 360/360 identiques
cho1_seul_betti_france_p1p99 lambda 0.65 veto aucun  pessimiste : 360/360 identiques
cho1_seul_betti_france_p1p99 lambda 0.65 veto aucun  optimiste  : 360/360 identiques
cho1_seul_betti_france_p1p99 lambda 0.65 veto 3.0    pessimiste : 360/360 identiques
cho1_seul_betti_france_p1p99 lambda 0.65 veto 3.0    optimiste  : 360/360 identiques
cho1_seul_betti_france_p1p99 lambda 0.60 veto aucun  pessimiste : 360/360 identiques
cho1_seul_betti_france_p1p99 lambda 0.60 veto aucun  optimiste  : 360/360 identiques
p20_50_80_betti_corse lambda 0.65 veto aucun  pessimiste : 360/360 identiques
p20_50_80_betti_corse lambda 0.65 veto aucun  optimiste  : 360/360 identiques
p20_50_80_betti_corse lambda 0.65 veto 3.0    pessimiste : 360/360 identiques
p20_50_80_betti_corse lambda 0.65 veto 3.0    optimiste  : 360/360 identiques
p20_50_80_betti_corse lambda 0.60 veto aucun  pessimiste : 360/360 identiques
p20_50_80_betti_corse lambda 0.60 veto aucun  optimiste  : 360/360 identiques
p20_50_80_betti_france lambda 0.65 veto aucun  pessimiste : 360/360 identiques
p20_50_80_betti_france lambda 0.65 veto aucun  optimiste  : 360/360 identiques
p20_50_80_betti_france lambda 0.65 veto 3.0    pessimiste : 360/360 identiques
p20_50_80_betti_france lambda 0.65 veto 3.0    optimiste  : 360/360 identiques
p20_50_80_betti_france lambda 0.60 veto aucun  pessimiste : 360/360 identiques
p20_50_80_betti_france lambda 0.60 veto aucun  optimiste  : 360/360 identiques
p20_50_80_betti_france_p1p99 lambda 0.65 veto aucun  pessimiste : 360/360 identiques
p20_50_80_betti_france_p1p99 lambda 0.65 veto aucun  optimiste  : 360/360 identiques
p20_50_80_betti_france_p1p99 lambda 0.65 veto 3.0    pessimiste : 360/360 identiques
p20_50_80_betti_france_p1p99 lambda 0.65 veto 3.0    optimiste  : 360/360 identiques
p20_50_80_betti_france_p1p99 lambda 0.60 veto aucun  pessimiste : 360/360 identiques
p20_50_80_betti_france_p1p99 lambda 0.60 veto aucun  optimiste  : 360/360 identiques
TOTAL : 12960/12960 classes identiques
```

- **Propriétés** testées pour les quatorze configurations : classe pessimiste ≤ optimiste ; classe pessimiste qui monte quand lambda baisse ; le veto ne relève jamais une classe ; profils croissants ; poids qui somment à 1 ; une configuration « betti » a les mêmes profils et seuils que sa base ; lambda de la règle v4 recalculé à partir des tableaux de calibrage pour les quatorze configurations.

- **Suite de tests** complète et tests navigateur (sélection de chacune des quatorze configurations dans l'onglet avec son lambda par défaut et un lambda modifiable, poids affichés dans la fiche d'une commune) :

```
Suite de tests OppChoVec

  Python (données, formules…)     186 tests   0 échec(s)   5 ignoré(s)   1 dette(s) connue(s)   31.2s  [ok]
  JavaScript (script.js réel)      91 tests   0 échec(s)   0 ignoré(s)   0 dette(s) connue(s)   12.5s  [ok]
  Navigateur (e2e)                 43 tests   0 échec(s)   0 ignoré(s)   0 dette(s) connue(s)  134.3s  [ok]

  TOTAL : 320 tests, 0 échec(s)
```

## 9. Résumé

- **Fait** : trois calculs de Betti (Corse, France, France entre les percentiles 1 et 99) et six configurations (`cho1_seul` et `p20_50_80` avec chacun) ; la règle de lambda v4 donne **0,65** aux huit configurations comparées ; les huit configurations précédentes, la configuration par défaut (v2) et la référence des tests (103 jeux conservés, 72 ajoutés) sont inchangées.
- **Poids** (Opp / Cho / Vec, %) : égaux 33,3 / 33,3 / 33,3 ; Corse 48,5 / 17,8 / 33,7 (= ceux de l'appli) ; France 56,3 / 19,4 / 24,3 ; France P1-P99 41,6 / 26,2 / 32,2. Dans les trois cas Opp pèse davantage et Cho moins qu'à poids égaux ; Vec reste proche de 1/3 sauf avec la France en min-max (24,3 %), ce qui va avec des bornes très étendues de Vec1 et de Vec4 sur la France (section 1.3 : Vec4 jusqu'à 190 644 contre 24 597 au percentile 99).
- **Effet sur la répartition** (poids égaux → Corse → France → France P1-P99) : classe la plus basse en Corse, 184 → 201 → 196 → 191 pour Cho1 seul et 128 → 165 → 150 → 144 pour P20-50-80 ; en France, 11,3 → 14,5 → 15,0 → 12,7 % et 6,4 → 8,4 → 8,7 → 7,2 %. Les poids de Betti font donc descendre plus de communes dans la classe la plus basse, en Corse comme en France.
- **Communes avec quartier prioritaire** : en France (768), part en classe la plus basse (vue prudente), poids égaux → Corse → France → France P1-P99 : Cho1 seul 69,4 → 65,6 → 62,9 → 66,9 % ; P20-50-80 47,1 → 28,4 → 21,0 → 41,0 %. En Corse, Ajaccio passe de « En deçà » (poids égaux, Cho1 seul) à « Niveau national » (Betti Corse) et « Quart supérieur » (Betti France) ; Bastia de « Bien en deçà » à « En deçà » ; Porto-Vecchio reste « Niveau national ». Avec des poids de Cho plus faibles, les critères liés au quartier prioritaire retiennent moins ces communes (section 4).
- **Communes sans transports en commun** (179) : oui : leur part en classe la plus basse augmente nettement quand Opp pèse davantage. Part en classe la plus basse, poids égaux → Corse → France → France P1-P99 : Cho1 seul 67,6 → 79,9 → 77,7 → 73,7 % (contre 34,8 → 32,0 → 31,5 → 32,6 % pour les 181 communes avec transports) ; P20-50-80 50,8 → 70,9 → 68,2 → 60,9 % (contre 20,4 → 21,0 → 15,5 → 19,3 %). 23 des 30 communes dont la classe prudente baisse avec `betti_france` (Cho1 seul) et 35 des 41 (P20-50-80) sont sans transports en commun ; dans la liste des 20 plus fortes variations (section 4.3), elles sont retenues par Mobilité, Diversité sociale, Connectivité ou Éducation, au lieu de Services, Revenu ou Droit de vote à poids égaux.
- **Classes qui changent** entre poids égaux et `betti_france` : 56 communes sur 360 pour Cho1 seul et 69 pour P20-50-80 (26 montent et 30 baissent pour Cho1 seul ; 28 et 41 pour P20-50-80) ; la fiabilité médiane de la classe prudente va de 0,71 à 0,77 pour les huit configurations (« bonne » dans tous les cas).
- **Rang et indice** : corrélation de Spearman avec l'indice du mode correspondant, Cho1 seul : poids égaux 0,706, Betti Corse 0,750, Betti France 0,792, Betti France P1-P99 0,712 ; P20-50-80 : 0,713, 0,768, 0,801, 0,733.
- **Règle v4 sur toutes les configurations** (plafond 25 %) : v2 0,60, quartiles bruts 0,70, 2b 0,55, Cho1 seul 0,65, P20-50-80 0,65, hybride 20-80 0,60 ; aucun lambda de la grille pour les percentiles 10-90, même avec un plafond de 30 % (la condition sur les classes n'est jamais tenue). Les lambda par défaut des huit configurations précédentes n'ont pas été changés.
- **Validation** : numpy, Python pur et JavaScript concordent sur les 175 jeux de la référence ; poids de `betti_corse` identiques à ceux de l'appli réelle ; py-mcda concorde profil par profil (section 8) ; suite complète de tests et tests navigateur verts (section 8).
- **À décider** : (1) quel calcul de poids retenir, s'il y en a un — les trois donnent des poids de Cho et de Vec assez différents, et betti_france dépend des valeurs extrêmes de la France (min-max) ; (2) si des poids issus de la dispersion et de la corrélation des scores (Betti et al.) conviennent à ELECTRE TRI, où les poids sont des coefficients d'importance dans le vote de concordance ; (3) la configuration par défaut de l'onglet, restée **v2** ; (4) le lambda à retenir : 0,65 par la règle v4 pour les six nouvelles configurations, alors que les huit précédentes gardent le leur.

# ELECTRE TRI : profils plus écartés, seuils inchangés (version 3)

Rapport généré par `Code/Python/rapport_electre_tri_profils_v3.py` (branche `electre_tri_profils_v3`, depuis `electre_tri_profils_v2`). Il complète `rapport_profils_v2.md`, qui n'est pas modifié. L'indice OppChoVec, ses indicateurs, leur sens (Opp2 : plus haut = mieux), ses poids et son calcul ne sont pas touchés : seuls les paramètres d'ELECTRE TRI changent. La configuration par défaut de l'onglet reste **v2** ; les huit configurations sont sélectionnables (réglage « Profils »), chacune avec son lambda par défaut et un lambda modifiable.

Pourquoi cette étape : le rapport v2 a montré que réduire p pour séparer les profils rend les seuils plus petits que l'imprécision des données (57 % d'incomparables en France à lambda 0,70) et que les quartiles nationaux sont trop proches sur plusieurs critères (Opp3, Opp4, Cho2, Vec2). On teste donc des profils plus écartés avec des seuils inchangés.

| Configuration | Version | Profils | Seuils q et p | λ par défaut |
|---|---|---|---|---|
| **quartiles bruts** | v2 | quartiles ; Cho1 : 0, 0, 0 | constants (q = 0,10 ; p = 0,30 écart interquartile) | 0,70 |
| **v2** (défaut) | v2 | quartiles ; Cho1 : terciles puis 0 | p réduit au demi-écart partout, q = p / 3 | 0,55 |
| **2b** | v2 | quartiles ; Cho1 : pire valeur, pire valeur, 0 | p réduit au demi-écart partout, q = p / 3 | 0,55 |
| **Cho1 seul** | **v3** | quartiles ; Cho1 : terciles puis 0 | constants (q = 0,10 ; p = 0,30 écart interquartile) | 0,80 |
| **P20-50-80** | **v3** | percentiles 20, 50, 80 ; Cho1 : terciles puis 0 | constants (q = 0,10 ; p = 0,30 écart interquartile) | 0,75 |
| **P10-50-90** | **v3** | percentiles 10, 50, 90 ; Cho1 : terciles puis 0 | constants (q = 0,10 ; p = 0,30 écart interquartile) | 0,70 (provisoire) |
| **P20-50-80 hybride** | **v3** | percentiles 20, 50, 80 ; Cho1 : terciles puis 0 | constants, réduits (p demi-écart, q = p / 3) là où la séparation est violée | 0,70 |
| **P10-50-90 hybride** | **v3** | percentiles 10, 50, 90 ; Cho1 : terciles puis 0 | constants, réduits (p demi-écart, q = p / 3) là où la séparation est violée | 0,65 (provisoire) |

Population de calibrage : **34 689** communes de France métropolitaine ayant les 10 indicateurs (768 avec un quartier prioritaire). Les trois configurations de la v2 sont strictement inchangées (paramètres, lambda, résultats : vérifié par comparaison avec le commit précédent).

## 1. Percentiles nationaux et profils trop proches

Percentiles 10, 20, 80 et 90 calculés comme les quartiles actuels : mêmes séries nationales de chaque indicateur, `numpy.quantile` (type 7) ; le script retrouve d'abord les quartiles enregistrés à l'identique (écart 0). Méthode et provenance dans `Données/electre_tri/profils_france.json`, bloc `percentiles`. Cho1 n'a pas de percentiles : ses profils restent les terciles de la v2.

| Critère | P10 | P20 | Q1 | Médiane | Q3 | P80 | P90 | 2 × p (seuils constants) |
|---|---|---|---|---|---|---|---|---|
| Opp1 Éducation | 3,07 | 3,22 | 3,28 | 3,53 | 3,80 | 3,88 | 4,08 | 0,31 |
| Opp2 Diversité sociale | 0,5309 | 0,6100 | 0,6377 | 0,7321 | 0,8027 | 0,8164 | 0,8460 | 0,0990 |
| Opp3 Mobilité | 94,74 | 100,00 | 184,84 | 193,72 | 196,20 | 196,64 | 197,58 | 6,82 |
| Opp4 Connectivité | 78,84 | 90,83 | 92,75 | 96,82 | 98,64 | 98,92 | 99,49 | 3,54 |
| Cho2 Droit de vote | 93,95 | 96,51 | 97,22 | 99,12 | 100,00 | 100,00 | 100,00 | 1,67 |
| Vec1 Revenu | 23463 | 25678 | 26590 | 30523 | 35628 | 37146 | 41970 | 5422 |
| Vec2 Logement | 0,6844 | 0,7417 | 0,7562 | 0,7916 | 0,8089 | 0,8124 | 0,8214 | 0,0316 |
| Vec3 Emploi stable | 0,8009 | 0,8288 | 0,8380 | 0,8699 | 0,8951 | 0,9005 | 0,9146 | 0,0342 |
| Vec4 Services | 327 | 502 | 586 | 1102 | 2276 | 2804 | 4866 | 1014 |

Pour que la condition de séparation tienne avec des seuils constants, chaque écart entre deux profils consécutifs doit être au moins 2 × p (dernière colonne).

**Profils égaux ou presque** (écart inférieur à 5 % de l'écart interquartile, dans une même configuration) : aucun.

**Critères plafonnés** : Cho2 (valeur 100 : percentiles 80, 90 égaux au troisième quartile). Dans les configurations en percentiles, le profil du haut de Cho2 reste donc égal au troisième quartile (100), et c'est l'écart avec la médiane qui compte (0,875).

Autres points : Opp3 additionne le pourcentage de ménages avec voiture (au plus 100) et 100 si des actifs prennent les transports en commun (provenance dans `profils_france.json`) : son percentile 20 vaut exactement 100,0, d'où un écart de 94 points entre b1 et b2, alors que l'écart entre b2 et b3 reste petit (2,9 et 3,9 points) : c'est lui qui viole la condition de séparation.

## 2. Condition de séparation : couples (critère, profil) qui la violent

Condition g(b_h+1) − p(b_h+1) ≥ g(b_h) + p(b_h). Marge négative = violation (en unités du critère). Seules les configurations à seuils constants (quartiles bruts, Cho1 seul, percentiles purs) peuvent la violer ; pour elles c'est signalé, pas interdit. Les variantes hybrides, v2 et 2b ne la violent nulle part (assertion).

- **quartiles bruts** : **15 violations** : Opp1 entre b1 et b2 (marge -0,064); Opp1 entre b2 et b3 (marge -0,040); Opp2 entre b1 et b2 (marge -0,005); Opp2 entre b2 et b3 (marge -0,028); Opp3 entre b2 et b3 (marge -4,335); Opp4 entre b2 et b3 (marge -1,716); Cho1 entre b1 et b2 (marge -0,600); Cho1 entre b2 et b3 (marge -0,600); Cho2 entre b2 et b3 (marge -0,794); Vec1 entre b1 et b2 (marge -1489,980); Vec1 entre b2 et b3 (marge -317,489); Vec2 entre b2 et b3 (marge -0,014); Vec3 entre b1 et b2 (marge -0,002); Vec3 entre b2 et b3 (marge -0,009); Vec4 entre b1 et b2 (marge -498,000).
- **Cho1 seul** : **13 violations** : Opp1 entre b1 et b2 (marge -0,064); Opp1 entre b2 et b3 (marge -0,040); Opp2 entre b1 et b2 (marge -0,005); Opp2 entre b2 et b3 (marge -0,028); Opp3 entre b2 et b3 (marge -4,335); Opp4 entre b2 et b3 (marge -1,716); Cho2 entre b2 et b3 (marge -0,794); Vec1 entre b1 et b2 (marge -1489,980); Vec1 entre b2 et b3 (marge -317,489); Vec2 entre b2 et b3 (marge -0,014); Vec3 entre b1 et b2 (marge -0,002); Vec3 entre b2 et b3 (marge -0,009); Vec4 entre b1 et b2 (marge -498,000).
- **P20-50-80** : **9 violations** : Opp1 entre b1 et b2 (marge -0,004); Opp2 entre b2 et b3 (marge -0,015); Opp3 entre b2 et b3 (marge -3,893); Opp4 entre b2 et b3 (marge -1,435); Cho2 entre b2 et b3 (marge -0,794); Vec1 entre b1 et b2 (marge -577,581); Vec2 entre b2 et b3 (marge -0,011); Vec3 entre b2 et b3 (marge -0,004); Vec4 entre b1 et b2 (marge -414,000).
- **P10-50-90** : **5 violations** : Opp3 entre b2 et b3 (marge -2,953); Opp4 entre b2 et b3 (marge -0,869); Cho2 entre b2 et b3 (marge -0,794); Vec2 entre b2 et b3 (marge -0,002); Vec4 entre b1 et b2 (marge -239,000).

- **P20-50-80 hybride** : mêmes couples que « P20-50-80 » à réduire, soit 9 critères : Opp1 (profils b1 et b2), Opp2 (profils b2 et b3), Opp3 (profils b2 et b3), Opp4 (profils b2 et b3), Cho2 (profils b2 et b3), Vec1 (profils b1 et b2), Vec2 (profils b2 et b3), Vec3 (profils b2 et b3), Vec4 (profils b1 et b2). Aucun autre profil n'est touché.
- **P10-50-90 hybride** : mêmes couples que « P10-50-90 » à réduire, soit 5 critères : Opp3 (profils b2 et b3), Opp4 (profils b2 et b3), Cho2 (profils b2 et b3), Vec2 (profils b2 et b3), Vec4 (profils b1 et b2). Aucun autre profil n'est touché.

Seuils réduits des variantes hybrides (q / p, avant → après) :

| Configuration | Critère | q / p du profil 1 | q / p du profil 2 | q / p du profil 3 |
|---|---|---|---|---|
| P20-50-80 hybride | Opp1 Éducation | **0,05 / 0,16 → 0,05 / 0,15** | **0,05 / 0,16 → 0,05 / 0,15** | 0,05 / 0,16 (inchangé) |
| P20-50-80 hybride | Opp2 Diversité sociale | 0,0165 / 0,0495 (inchangé) | **0,0165 / 0,0495 → 0,0140 / 0,0421** | **0,0165 / 0,0495 → 0,0140 / 0,0421** |
| P20-50-80 hybride | Opp3 Mobilité | 1,14 / 3,41 (inchangé) | **1,14 / 3,41 → 0,49 / 1,46** | **1,14 / 3,41 → 0,49 / 1,46** |
| P20-50-80 hybride | Opp4 Connectivité | 0,59 / 1,77 (inchangé) | **0,59 / 1,77 → 0,35 / 1,05** | **0,59 / 1,77 → 0,35 / 1,05** |
| P20-50-80 hybride | Cho2 Droit de vote | 0,28 / 0,83 (inchangé) | **0,28 / 0,83 → 0,15 / 0,44** | **0,28 / 0,83 → 0,15 / 0,44** |
| P20-50-80 hybride | Vec1 Revenu | **904 / 2711 → 807 / 2422** | **904 / 2711 → 807 / 2422** | 904 / 2711 (inchangé) |
| P20-50-80 hybride | Vec2 Logement | 0,0053 / 0,0158 (inchangé) | **0,0053 / 0,0158 → 0,0035 / 0,0104** | **0,0053 / 0,0158 → 0,0035 / 0,0104** |
| P20-50-80 hybride | Vec3 Emploi stable | 0,0057 / 0,0171 (inchangé) | **0,0057 / 0,0171 → 0,0051 / 0,0153** | **0,0057 / 0,0171 → 0,0051 / 0,0153** |
| P20-50-80 hybride | Vec4 Services | **169 / 507 → 100 / 300** | **169 / 507 → 100 / 300** | 169 / 507 (inchangé) |
| P10-50-90 hybride | Opp3 Mobilité | 1,14 / 3,41 (inchangé) | **1,14 / 3,41 → 0,64 / 1,93** | **1,14 / 3,41 → 0,64 / 1,93** |
| P10-50-90 hybride | Opp4 Connectivité | 0,59 / 1,77 (inchangé) | **0,59 / 1,77 → 0,44 / 1,33** | **0,59 / 1,77 → 0,44 / 1,33** |
| P10-50-90 hybride | Cho2 Droit de vote | 0,28 / 0,83 (inchangé) | **0,28 / 0,83 → 0,15 / 0,44** | **0,28 / 0,83 → 0,15 / 0,44** |
| P10-50-90 hybride | Vec2 Logement | 0,0053 / 0,0158 (inchangé) | **0,0053 / 0,0158 → 0,0050 / 0,0149** | **0,0053 / 0,0158 → 0,0050 / 0,0149** |
| P10-50-90 hybride | Vec4 Services | **169 / 507 → 129 / 388** | **169 / 507 → 129 / 388** | 169 / 507 (inchangé) |

## 3. Profils et seuils par critère et par profil (nouvelles configurations)

Profils (b1, b2, b3) de chaque nouvelle configuration, avec les profils de la v2 pour comparaison ; les seuils q / p figurent au chapitre 2 pour ce qui change, ils valent q = 0,10 et p = 0,30 écart interquartile sinon.

| Critère | Écart interquartile | v2 / Cho1 seul / hybrides : b1 ; b2 ; b3 (quartiles) | P20-50-80 (et hybride) | P10-50-90 (et hybride) | Veto (3 écarts interquartiles) |
|---|---|---|---|---|---|
| Opp1 Éducation | 0,5215 | 3,28 ; 3,53 ; 3,80 | 3,22 ; 3,53 ; 3,88 | 3,07 ; 3,53 ; 4,08 | 1,56 |
| Opp2 Diversité sociale | 0,1651 | 0,6377 ; 0,7321 ; 0,8027 | 0,6100 ; 0,7321 ; 0,8164 | 0,5309 ; 0,7321 ; 0,8460 | 0,4952 |
| Opp3 Mobilité | 11,3586 | 184,84 ; 193,72 ; 196,20 | 100,00 ; 193,72 ; 196,64 | 94,74 ; 193,72 ; 197,58 | 34,08 |
| Opp4 Connectivité | 5,8921 | 92,75 ; 96,82 ; 98,64 | 90,83 ; 96,82 ; 98,92 | 78,84 ; 96,82 ; 99,49 | 17,68 |
| Cho1 Quartiers prioritaires | 1,0000 | -8,49 ; -7,52 ; 0,00 | -8,49 ; -7,52 ; 0,00 | -8,49 ; -7,52 ; 0,00 | 3,00 |
| Cho2 Droit de vote | 2,7823 | 97,22 ; 99,12 ; 100,00 | 96,51 ; 99,12 ; 100,00 | 93,95 ; 99,12 ; 100,00 | 8,35 |
| Vec1 Revenu | 9037,3445 | 26590 ; 30523 ; 35628 | 25678 ; 30523 ; 37146 | 23463 ; 30523 ; 41970 | 27112 |
| Vec2 Logement | 0,0527 | 0,7562 ; 0,7916 ; 0,8089 | 0,7417 ; 0,7916 ; 0,8124 | 0,6844 ; 0,7916 ; 0,8214 | 0,1582 |
| Vec3 Emploi stable | 0,0570 | 0,8380 ; 0,8699 ; 0,8951 | 0,8288 ; 0,8699 ; 0,9005 | 0,8009 ; 0,8699 ; 0,9146 | 0,1711 |
| Vec4 Services | 1690,0000 | 586 ; 1102 ; 2276 | 502 ; 1102 ; 2804 | 327 ; 1102 ; 4866 | 5070 |

## 4. Calibrage de lambda sur la France

34 689 communes, lambda de 0,50 à 0,85 par pas de 0,05. Répartition par classe en % (de la plus basse à la plus haute) ; « incomp. » = part de communes dont la classe pessimiste diffère de l'optimiste.
**Règle de choix v3** : le lambda le plus élevé de la grille pour lequel aucune classe pessimiste n'est sous 5 % des communes (sans veto). La part d'incomparables est affichée mais n'entre plus dans le choix.

| Configuration | λ par défaut | λ que donne la règle v3 | Remarque |
|---|---|---|---|
| quartiles bruts | 0,70 (inchangé) | 0,80 | lambda par défaut conservé ; la règle v3 le donnerait à 0,80 |
| v2 | 0,55 (inchangé) | 0,75 | lambda par défaut conservé ; la règle v3 le donnerait à 0,75 |
| 2b | 0,55 (inchangé) | 0,75 | lambda par défaut conservé ; la règle v3 le donnerait à 0,75 |
| Cho1 seul | 0,80 (règle v3) | 0,80 |  |
| P20-50-80 | 0,75 (règle v3) | 0,75 |  |
| P10-50-90 | 0,70 (provisoire) | **aucun** | aucun lambda de la grille ne satisfait la règle v3 (une classe est toujours sous 5 %) : lambda provisoire = celui qui maximise la plus petite classe nationale ; à valider |
| P20-50-80 hybride | 0,70 (règle v3) | 0,70 |  |
| P10-50-90 hybride | 0,65 (provisoire) | **aucun** | aucun lambda de la grille ne satisfait la règle v3 (une classe est toujours sous 5 %) : lambda provisoire = celui qui maximise la plus petite classe nationale ; à valider |

### Cho1 seul (Cho1 corrigé seul)

Lambda de la règle v3 : **0,80** ; lambda retenu : **0,80**.

| λ | pessimiste, sans veto | optimiste, sans veto | incomp. | pessimiste, avec veto | optimiste, avec veto | incomp. |
|---|---|---|---|---|---|---|
| 0,50 | 3,6 / 18,8 / 34,9 / 42,8 % | 3,5 / 18,4 / 35,3 / 42,8 % | 0,5 | 34,6 / 11,6 / 23,0 / 30,9 % | 0,5 / 0,3 / 63,5 / 35,7 % | 46,6 |
| **0,55** | 5,0 / 22,4 / 37,1 / 35,5 % | 4,4 / 21,7 / 38,4 / 35,5 % | 1,8 | 35,0 / 13,5 / 25,1 / 26,5 % | 0,5 / 0,3 / 67,7 / 31,5 % | 49,0 |
| **0,60** | 8,7 / 28,0 / 37,8 / 25,6 % | 3,5 / 23,9 / 46,9 / 25,6 % | 13,2 | 35,9 / 16,5 / 27,0 / 20,6 % | 0,2 / 0,5 / 73,2 / 26,0 % | 53,4 |
| **0,65** | 11,3 / 31,1 / 37,4 / 20,2 % | 3,0 / 23,1 / 53,6 / 20,3 % | 22,5 | 36,6 / 18,9 / 27,9 / 16,6 % | 0,2 / 0,5 / 76,7 / 22,5 % | 56,8 |
| **0,70** | 17,7 / 35,2 / 33,7 / 13,4 % | 1,0 / 16,1 / 67,5 / 15,4 % | 44,3 | 38,6 / 22,8 / 26,9 / 11,8 % | 0,1 / 0,5 / 80,2 / 19,1 % | 63,4 |
| **0,75** | 21,6 / 37,2 / 31,4 / 9,7 % | 0,7 / 11,7 / 73,7 / 13,9 % | 55,7 | 40,2 / 25,2 / 25,8 / 8,8 % | 0,1 / 0,5 / 81,7 / 17,8 % | 68,3 |
| **0,80** | 31,5 / 37,5 / 25,2 / 5,8 % | 0,1 / 3,7 / 79,6 / 16,6 % | 72,6 | 44,8 / 28,0 / 21,7 / 5,5 % | 0,0 / 0,4 / 80,3 / 19,3 % | 77,2 |
| 0,85 | 44,5 / 35,3 / 17,7 / 2,6 % | 0,0 / 0,1 / 74,9 / 25,0 % | 86,2 | 51,8 / 29,4 / 16,3 / 2,5 % | 0,0 / 0,1 / 73,4 / 26,5 % | 87,3 |

En gras : les lambda pour lesquels aucune classe pessimiste n'est sous 5 % (règle v3).

### P20-50-80 (Percentiles 20-50-80)

Lambda de la règle v3 : **0,75** ; lambda retenu : **0,75**.

| λ | pessimiste, sans veto | optimiste, sans veto | incomp. | pessimiste, avec veto | optimiste, avec veto | incomp. |
|---|---|---|---|---|---|---|
| 0,50 | 1,7 / 20,6 / 42,5 / 35,1 % | 1,6 / 20,4 / 42,9 / 35,1 % | 0,6 | 16,7 / 29,5 / 28,4 / 25,4 % | 0,0 / 0,8 / 69,2 / 30,0 % | 47,1 |
| 0,55 | 2,6 / 24,8 / 45,1 / 27,5 % | 2,1 / 24,0 / 46,4 / 27,5 % | 1,9 | 17,1 / 31,3 / 31,0 / 20,6 % | 0,0 / 0,8 / 73,8 / 25,4 % | 49,6 |
| 0,60 | 4,7 / 31,9 / 44,9 / 18,4 % | 1,3 / 26,1 / 54,1 / 18,4 % | 12,1 | 18,0 / 34,4 / 32,6 / 15,0 % | 0,0 / 0,8 / 79,1 / 20,2 % | 53,6 |
| **0,65** | 6,4 / 36,0 / 43,6 / 14,0 % | 1,1 / 24,9 / 59,9 / 14,0 % | 20,7 | 19,0 / 36,5 / 32,9 / 11,7 % | 0,0 / 0,7 / 82,1 / 17,2 % | 57,0 |
| **0,70** | 11,5 / 41,4 / 38,3 / 8,8 % | 0,2 / 17,0 / 73,0 / 9,9 % | 42,1 | 21,6 / 39,7 / 30,8 / 7,8 % | 0,0 / 0,6 / 85,1 / 14,3 % | 63,2 |
| **0,75** | 14,7 / 44,1 / 35,0 / 6,2 % | 0,1 / 12,2 / 78,8 / 8,8 % | 53,6 | 23,8 / 41,6 / 29,0 / 5,6 % | 0,0 / 0,6 / 86,2 / 13,2 % | 67,9 |
| 0,80 | 23,5 / 45,5 / 27,6 / 3,4 % | 0,0 / 3,7 / 85,2 / 11,1 % | 71,0 | 29,5 / 43,3 / 24,0 / 3,2 % | 0,0 / 0,4 / 85,4 / 14,2 % | 76,4 |
| 0,85 | 34,8 / 44,9 / 18,9 / 1,4 % | 0,0 / 0,1 / 82,1 / 17,8 % | 84,6 | 38,8 / 42,4 / 17,4 / 1,4 % | 0,0 / 0,1 / 80,3 / 19,7 % | 85,9 |

En gras : les lambda pour lesquels aucune classe pessimiste n'est sous 5 % (règle v3).

### P10-50-90 (Percentiles 10-50-90)

Lambda de la règle v3 : **aucun** ; lambda retenu : **0,70** (provisoire : voir la remarque ci-dessus).

| λ | pessimiste, sans veto | optimiste, sans veto | incomp. | pessimiste, avec veto | optimiste, avec veto | incomp. |
|---|---|---|---|---|---|---|
| 0,50 | 0,5 / 21,8 / 60,4 / 17,2 % | 0,4 / 21,5 / 60,9 / 17,2 % | 0,5 | 11,4 / 34,8 / 45,3 / 8,5 % | 0,0 / 0,8 / 86,9 / 12,3 % | 46,9 |
| 0,55 | 0,6 / 26,7 / 61,6 / 11,0 % | 0,5 / 25,6 / 62,9 / 11,0 % | 1,5 | 11,5 / 37,0 / 45,2 / 6,4 % | 0,0 / 0,8 / 88,8 / 10,4 % | 49,3 |
| 0,60 | 1,3 / 35,3 / 57,3 / 6,0 % | 0,3 / 27,2 / 66,5 / 6,0 % | 10,1 | 11,6 / 40,7 / 43,2 / 4,4 % | 0,0 / 0,8 / 90,7 / 8,6 % | 53,3 |
| 0,65 | 1,7 / 40,7 / 53,6 / 4,0 % | 0,2 / 25,8 / 70,0 / 4,0 % | 17,7 | 11,8 / 43,6 / 41,4 / 3,1 % | 0,0 / 0,7 / 91,8 / 7,5 % | 56,6 |
| 0,70 | 3,2 / 49,7 / 45,0 / 2,1 % | 0,0 / 17,2 / 80,6 / 2,2 % | 37,7 | 12,5 / 48,9 / 36,8 / 1,8 % | 0,0 / 0,6 / 92,9 / 6,5 % | 62,5 |
| 0,75 | 4,2 / 54,6 / 39,9 / 1,3 % | 0,0 / 12,4 / 85,9 / 1,7 % | 48,7 | 13,1 / 52,4 / 33,4 / 1,2 % | 0,0 / 0,6 / 93,4 / 6,1 % | 66,7 |
| 0,80 | 8,7 / 60,3 / 30,4 / 0,6 % | 0,0 / 3,7 / 93,2 / 3,0 % | 67,6 | 15,4 / 57,4 / 26,6 / 0,6 % | 0,0 / 0,4 / 93,1 / 6,5 % | 74,3 |
| 0,85 | 15,5 / 64,3 / 20,1 / 0,2 % | 0,0 / 0,1 / 93,5 / 6,4 % | 81,6 | 20,5 / 60,7 / 18,6 / 0,2 % | 0,0 / 0,1 / 90,9 / 9,0 % | 83,2 |

En gras : les lambda pour lesquels aucune classe pessimiste n'est sous 5 % (règle v3).

### P20-50-80 hybride (Percentiles 20-50-80, seuils réduits si besoin)

Lambda de la règle v3 : **0,70** ; lambda retenu : **0,70**.

| λ | pessimiste, sans veto | optimiste, sans veto | incomp. | pessimiste, avec veto | optimiste, avec veto | incomp. |
|---|---|---|---|---|---|---|
| 0,50 | 2,2 / 25,3 / 44,7 / 27,8 % | 1,9 / 24,6 / 45,7 / 27,8 % | 1,4 | 16,9 / 32,3 / 30,8 / 20,1 % | 0,0 / 0,8 / 74,3 / 24,9 % | 50,2 |
| 0,55 | 3,2 / 29,0 / 46,0 / 21,8 % | 2,3 / 27,2 / 48,7 / 21,8 % | 3,6 | 17,4 / 34,1 / 32,3 / 16,2 % | 0,0 / 0,8 / 77,9 / 21,3 % | 52,8 |
| **0,60** | 5,5 / 37,0 / 43,6 / 13,8 % | 1,4 / 25,0 / 59,7 / 13,9 % | 19,6 | 18,5 / 37,6 / 32,6 / 11,3 % | 0,0 / 0,7 / 82,3 / 17,0 % | 57,7 |
| **0,65** | 7,2 / 40,3 / 41,9 / 10,7 % | 1,1 / 22,7 / 65,2 / 10,9 % | 28,5 | 19,5 / 39,6 / 32,0 / 8,9 % | 0,0 / 0,7 / 84,3 / 15,0 % | 60,9 |
| **0,70** | 12,7 / 45,8 / 35,3 / 6,3 % | 0,2 / 13,2 / 78,0 / 8,6 % | 51,8 | 22,4 / 43,1 / 28,9 / 5,6 % | 0,0 / 0,6 / 86,2 / 13,3 % | 68,0 |
| 0,75 | 15,7 / 47,5 / 32,3 / 4,5 % | 0,1 / 9,8 / 81,5 / 8,6 % | 61,1 | 24,5 / 44,4 / 27,0 / 4,1 % | 0,0 / 0,6 / 86,4 / 13,0 % | 72,3 |
| 0,80 | 24,7 / 48,7 / 24,4 / 2,2 % | 0,0 / 2,6 / 84,7 / 12,6 % | 77,3 | 30,4 / 46,0 / 21,5 / 2,1 % | 0,0 / 0,4 / 83,9 / 15,7 % | 81,1 |
| 0,85 | 35,9 / 47,8 / 15,6 / 0,7 % | 0,0 / 0,1 / 77,4 / 22,5 % | 89,5 | 39,7 / 45,1 / 14,5 / 0,7 % | 0,0 / 0,1 / 75,8 / 24,2 % | 90,4 |

En gras : les lambda pour lesquels aucune classe pessimiste n'est sous 5 % (règle v3).

### P10-50-90 hybride (Percentiles 10-50-90, seuils réduits si besoin)

Lambda de la règle v3 : **aucun** ; lambda retenu : **0,65** (provisoire : voir la remarque ci-dessus).

| λ | pessimiste, sans veto | optimiste, sans veto | incomp. | pessimiste, avec veto | optimiste, avec veto | incomp. |
|---|---|---|---|---|---|---|
| 0,50 | 0,5 / 25,0 / 61,3 / 13,2 % | 0,4 / 24,4 / 61,9 / 13,2 % | 0,8 | 11,4 / 36,6 / 45,2 / 6,9 % | 0,0 / 0,8 / 88,4 / 10,8 % | 48,8 |
| 0,55 | 0,7 / 29,7 / 61,0 / 8,6 % | 0,5 / 28,0 / 62,9 / 8,6 % | 2,2 | 11,5 / 38,9 / 44,5 / 5,2 % | 0,0 / 0,8 / 90,0 / 9,2 % | 51,2 |
| 0,60 | 1,3 / 38,8 / 55,3 / 4,6 % | 0,3 / 26,8 / 68,3 / 4,6 % | 14,0 | 11,7 / 43,0 / 41,9 / 3,4 % | 0,0 / 0,7 / 91,5 / 7,7 % | 55,7 |
| 0,65 | 1,8 / 43,9 / 51,3 / 3,1 % | 0,2 / 24,7 / 72,0 / 3,1 % | 22,1 | 11,9 / 45,9 / 39,9 / 2,4 % | 0,0 / 0,7 / 92,4 / 6,9 % | 58,9 |
| 0,70 | 3,3 / 53,0 / 42,1 / 1,6 % | 0,0 / 14,9 / 83,3 / 1,7 % | 43,4 | 12,5 / 51,3 / 34,8 / 1,4 % | 0,0 / 0,6 / 93,3 / 6,1 % | 65,0 |
| 0,75 | 4,4 / 57,4 / 37,3 / 0,9 % | 0,0 / 10,9 / 87,6 / 1,5 % | 53,3 | 13,1 / 54,7 / 31,4 / 0,9 % | 0,0 / 0,6 / 93,6 / 5,9 % | 69,1 |
| 0,80 | 8,9 / 62,8 / 27,9 / 0,4 % | 0,0 / 3,2 / 93,7 / 3,2 % | 70,9 | 15,6 / 59,5 / 24,5 / 0,4 % | 0,0 / 0,4 / 93,0 / 6,6 % | 76,7 |
| 0,85 | 15,5 / 66,5 / 17,9 / 0,1 % | 0,0 / 0,1 / 93,1 / 6,8 % | 83,8 | 20,5 / 62,8 / 16,6 / 0,1 % | 0,0 / 0,1 / 90,5 / 9,4 % | 85,2 |

En gras : les lambda pour lesquels aucune classe pessimiste n'est sous 5 % (règle v3).

Les tableaux des trois configurations de la v2 sont dans `rapport_profils_v2.md` (inchangés).

## 5. Résultats de chaque configuration à son lambda par défaut

### 5.1 quartiles bruts, λ 0,70

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 237 | 112 | 9 | 2 | 119 | 0,76 (bonne) |
| vue favorable | 144 | 155 | 58 | 3 |  |  |

**France** (34 689 communes). Vue prudente 18,1 / 34,8 / 33,7 / 13,4 %, vue favorable 8,2 / 33,8 / 42,7 / 15,4 %, incomparables 20,1 %. **Communes françaises avec quartier prioritaire** (768) : prudente 97,7 / 2,3 / 0,0 / 0,0 %, favorable 37,2 / 43,5 / 17,4 / 1,8 %, incomparables 61,8 % ; sans quartier (33 921) : prudente 16,3 / 35,6 / 34,4 / 13,7 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **0,711**.

### 5.2 v2, λ 0,55

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 115 | 170 | 60 | 15 | 33 | 0,70 (bonne) |
| vue favorable | 98 | 168 | 79 | 15 |  |  |

**France** (34 689 communes). Vue prudente 6,2 / 27,5 / 38,3 / 28,0 %, vue favorable 5,1 / 25,2 / 41,8 / 28,0 %, incomparables 4,5 %. **Communes françaises avec quartier prioritaire** (768) : prudente 49,3 / 39,3 / 11,3 / 0,0 %, favorable 45,6 / 40,8 / 13,7 / 0,0 %, incomparables 6,0 % ; sans quartier (33 921) : prudente 5,3 / 27,3 / 38,9 / 28,6 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **0,693**.

### 5.3 2b, λ 0,55

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 115 | 170 | 60 | 15 | 33 | 0,70 (bonne) |
| vue favorable | 98 | 168 | 79 | 15 |  |  |

**France** (34 689 communes). Vue prudente 5,9 / 27,6 / 38,5 / 28,0 %, vue favorable 4,6 / 25,3 / 42,1 / 28,0 %, incomparables 4,8 %. **Communes françaises avec quartier prioritaire** (768) : prudente 36,1 / 41,9 / 22,0 / 0,0 %, favorable 26,2 / 42,4 / 31,4 / 0,0 %, incomparables 17,8 % ; sans quartier (33 921) : prudente 5,3 / 27,3 / 38,9 / 28,6 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **0,693**.

### 5.4 Cho1 seul, λ 0,80

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 313 | 46 | 1 | 0 | 351 | 0,93 (très bonne) |
| vue favorable | 5 | 45 | 297 | 13 |  |  |

**France** (34 689 communes). Vue prudente 31,5 / 37,5 / 25,2 / 5,8 %, vue favorable 0,1 / 3,7 / 79,6 / 16,6 %, incomparables 72,6 %. **Communes françaises avec quartier prioritaire** (768) : prudente 94,3 / 5,3 / 0,4 / 0,0 %, favorable 2,1 / 30,7 / 50,5 / 16,7 %, incomparables 97,3 % ; sans quartier (33 921) : prudente 30,1 / 38,2 / 25,7 / 6,0 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **0,466**.

### 5.5 P20-50-80, λ 0,75

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 222 | 131 | 7 | 0 | 309 | 0,78 (bonne) |
| vue favorable | 8 | 139 | 212 | 1 |  |  |

**France** (34 689 communes). Vue prudente 14,7 / 44,1 / 35,0 / 6,2 %, vue favorable 0,1 / 12,2 / 78,8 / 8,8 %, incomparables 53,6 %. **Communes françaises avec quartier prioritaire** (768) : prudente 72,0 / 27,1 / 0,9 / 0,0 %, favorable 0,4 / 55,9 / 41,8 / 2,0 %, incomparables 93,6 % ; sans quartier (33 921) : prudente 13,4 / 44,5 / 35,8 / 6,3 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **0,685**.

### 5.6 P10-50-90, λ 0,70

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 53 | 296 | 11 | 0 | 206 | 0,83 (bonne) |
| vue favorable | 1 | 174 | 185 | 0 |  |  |

**France** (34 689 communes). Vue prudente 3,2 / 49,7 / 45,0 / 2,1 %, vue favorable 0,0 / 17,2 / 80,6 / 2,2 %, incomparables 37,7 %. **Communes françaises avec quartier prioritaire** (768) : prudente 43,2 / 55,3 / 1,4 / 0,0 %, favorable 0,0 / 64,5 / 35,5 / 0,0 %, incomparables 71,6 % ; sans quartier (33 921) : prudente 2,2 / 49,6 / 46,0 / 2,1 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **0,645**.

### 5.7 P20-50-80 hybride, λ 0,70

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 205 | 148 | 7 | 0 | 290 | 0,80 (bonne) |
| vue favorable | 11 | 153 | 195 | 1 |  |  |

**France** (34 689 communes). Vue prudente 12,7 / 45,8 / 35,3 / 6,3 %, vue favorable 0,2 / 13,2 / 78,0 / 8,6 %, incomparables 51,8 %. **Communes françaises avec quartier prioritaire** (768) : prudente 67,3 / 31,9 / 0,8 / 0,0 %, favorable 0,5 / 59,5 / 38,3 / 1,7 %, incomparables 90,6 % ; sans quartier (33 921) : prudente 11,4 / 46,1 / 36,0 / 6,4 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **0,688**.

### 5.8 P10-50-90 hybride, λ 0,65

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 41 | 290 | 29 | 0 | 131 | 0,84 (bonne) |
| vue favorable | 3 | 223 | 134 | 0 |  |  |

**France** (34 689 communes). Vue prudente 1,8 / 43,9 / 51,3 / 3,1 %, vue favorable 0,2 / 24,7 / 72,0 / 3,1 %, incomparables 22,1 %. **Communes françaises avec quartier prioritaire** (768) : prudente 31,5 / 65,4 / 3,1 / 0,0 %, favorable 4,6 / 73,6 / 21,9 / 0,0 %, incomparables 44,8 % ; sans quartier (33 921) : prudente 1,1 / 43,4 / 52,4 / 3,1 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste), comme dans le prototype) et l'indice OppChoVec_0_10 : **0,627**.

Synthèse :

| Configuration | λ | Corse prudente | Corse favorable | contrastées | fiabilité méd. | France prudente | France incomp. % | quartier prio. en classe basse % | Spearman |
|---|---|---|---|---|---|---|---|---|---|
| quartiles bruts | 0,70 | [237, 112, 9, 2] | [144, 155, 58, 3] | 119 | 0,76 | 18,1 / 34,8 / 33,7 / 13,4 % | 20,1 | 97,7 | 0,711 |
| v2 | 0,55 | [115, 170, 60, 15] | [98, 168, 79, 15] | 33 | 0,70 | 6,2 / 27,5 / 38,3 / 28,0 % | 4,5 | 49,3 | 0,693 |
| 2b | 0,55 | [115, 170, 60, 15] | [98, 168, 79, 15] | 33 | 0,70 | 5,9 / 27,6 / 38,5 / 28,0 % | 4,8 | 36,1 | 0,693 |
| Cho1 seul | 0,80 | [313, 46, 1, 0] | [5, 45, 297, 13] | 351 | 0,93 | 31,5 / 37,5 / 25,2 / 5,8 % | 72,6 | 94,3 | 0,466 |
| P20-50-80 | 0,75 | [222, 131, 7, 0] | [8, 139, 212, 1] | 309 | 0,78 | 14,7 / 44,1 / 35,0 / 6,2 % | 53,6 | 72,0 | 0,685 |
| P10-50-90 | 0,70 | [53, 296, 11, 0] | [1, 174, 185, 0] | 206 | 0,83 | 3,2 / 49,7 / 45,0 / 2,1 % | 37,7 | 43,2 | 0,645 |
| P20-50-80 hybride | 0,70 | [205, 148, 7, 0] | [11, 153, 195, 1] | 290 | 0,80 | 12,7 / 45,8 / 35,3 / 6,3 % | 51,8 | 67,3 | 0,688 |
| P10-50-90 hybride | 0,65 | [41, 290, 29, 0] | [3, 223, 134, 0] | 131 | 0,84 | 1,8 / 43,9 / 51,3 / 3,1 % | 22,1 | 31,5 | 0,627 |

## 6. Effet des profils et effet du lambda

Pour séparer ce qui vient des profils et des seuils de ce qui vient de lambda, effectifs de la Corse en vue prudente (classes de la plus basse à la plus haute) à lambda égal :

| Configuration | λ 0,55 | λ 0,60 | λ 0,65 | λ 0,70 | λ 0,75 | λ 0,80 |
|---|---|---|---|---|---|---|
| quartiles bruts | [107, 165, 68, 20] (0) | [155, 156, 45, 4] (14) | [186, 141, 31, 2] (34) | [237, 112, 9, 2] (119) | [264, 89, 7, 0] (173) | [313, 46, 1, 0] (271) |
| v2 | [115, 170, 60, 15] (33) | [173, 155, 30, 2] (166) | [196, 140, 22, 2] (212) | [250, 103, 7, 0] (301) | [274, 80, 6, 0] (324) | [319, 41, 0, 0] (354) |
| 2b | [115, 170, 60, 15] (33) | [172, 155, 31, 2] (165) | [195, 140, 23, 2] (211) | [248, 104, 8, 0] (300) | [272, 81, 7, 0] (323) | [319, 41, 0, 0] (354) |
| Cho1 seul | [107, 164, 69, 20] (24) | [153, 157, 46, 4] (113) | [184, 142, 32, 2] (181) | [236, 113, 9, 2] (282) | [263, 90, 7, 0] (315) | [313, 46, 1, 0] (351) |
| P20-50-80 | [68, 203, 77, 12] (24) | [102, 208, 47, 3] (110) | [128, 198, 33, 1] (162) | [191, 158, 11, 0] (274) | [222, 131, 7, 0] (309) | [274, 85, 1, 0] (352) |
| P10-50-90 | [8, 263, 88, 1] (14) | [21, 289, 50, 0] (69) | [36, 290, 34, 0] (114) | [53, 296, 11, 0] (206) | [98, 255, 7, 0] (259) | [148, 211, 1, 0] (334) |
| P20-50-80 hybride | [79, 206, 66, 9] (35) | [124, 198, 37, 1] (153) | [138, 196, 25, 1] (190) | [205, 148, 7, 0] (290) | [227, 127, 6, 0] (313) | [286, 74, 0, 0] (354) |
| P10-50-90 hybride | [16, 262, 81, 1] (21) | [21, 296, 43, 0] (85) | [41, 290, 29, 0] (131) | [68, 283, 9, 0] (223) | [106, 248, 6, 0] (269) | [162, 198, 0, 0] (340) |

Entre parenthèses : nombre de communes corses à profil contrasté.

Part des communes françaises incomparables selon lambda (sans veto) :

| Configuration | λ 0,50 | λ 0,55 | λ 0,60 | λ 0,65 | λ 0,70 | λ 0,75 | λ 0,80 | λ 0,85 |
|---|---|---|---|---|---|---|---|---|
| quartiles bruts | 0,0 | 0,1 | 1,4 | 3,5 | 20,1 | 32,5 | 58,0 | 80,7 |
| v2 | 1,9 | 4,5 | 24,3 | 33,1 | 57,2 | 65,5 | 81,5 | 92,9 |
| 2b | 2,1 | 4,8 | 25,0 | 33,8 | 57,6 | 65,8 | 81,6 | 92,9 |
| Cho1 seul | 0,5 | 1,8 | 13,2 | 22,5 | 44,3 | 55,7 | 72,6 | 86,2 |
| P20-50-80 | 0,6 | 1,9 | 12,1 | 20,7 | 42,1 | 53,6 | 71,0 | 84,6 |
| P10-50-90 | 0,5 | 1,5 | 10,1 | 17,7 | 37,7 | 48,7 | 67,6 | 81,6 |
| P20-50-80 hybride | 1,4 | 3,6 | 19,6 | 28,5 | 51,8 | 61,1 | 77,3 | 89,5 |
| P10-50-90 hybride | 0,8 | 2,2 | 14,0 | 22,1 | 43,4 | 53,3 | 70,9 | 83,8 |

Part des communes françaises avec un quartier prioritaire (768) rangées dans la classe la plus basse en vue prudente, selon lambda (sans veto) :

| Configuration | λ 0,50 | λ 0,55 | λ 0,60 | λ 0,65 | λ 0,70 | λ 0,75 | λ 0,80 | λ 0,85 |
|---|---|---|---|---|---|---|---|---|
| quartiles bruts | 78,8 % | 81,5 % | 93,1 % | 94,8 % | 97,7 % | 98,0 % | 99,1 % | 100,0 % |
| v2 | 44,3 % | 49,3 % | 64,6 % | 70,1 % | 81,9 % | 85,3 % | 94,7 % | 97,8 % |
| 2b | 29,3 % | 36,1 % | 61,1 % | 67,2 % | 81,2 % | 84,6 % | 94,7 % | 97,8 % |
| Cho1 seul | 41,5 % | 47,3 % | 63,5 % | 69,4 % | 81,2 % | 85,0 % | 94,3 % | 97,7 % |
| P20-50-80 | 28,4 % | 31,8 % | 42,4 % | 47,1 % | 66,8 % | 72,0 % | 88,4 % | 92,8 % |
| P10-50-90 | 15,8 % | 18,4 % | 28,0 % | 31,5 % | 43,2 % | 45,7 % | 67,2 % | 75,0 % |
| P20-50-80 hybride | 28,8 % | 32,4 % | 43,1 % | 47,7 % | 67,3 % | 72,0 % | 88,5 % | 93,0 % |
| P10-50-90 hybride | 15,8 % | 18,5 % | 28,0 % | 31,5 % | 43,2 % | 45,7 % | 67,2 % | 75,0 % |

Pour les communes sans quartier prioritaire, la part en classe basse à lambda 0,70 vaut : quartiles bruts 16,3 %, v2 18,9 %, 2b 18,9 %, Cho1 seul 16,3 %, P20-50-80 10,3 %, P10-50-90 2,2 %, P20-50-80 hybride 11,4 %, P10-50-90 hybride 2,4 %.

## 7. Communes à suivre

Cellule : classe prudente / classe favorable · fiabilité (part des 400 tirages qui redonnent la classe prudente) · critères qui retiennent la commune sous le profil suivant (perte de concordance pondérée), au lambda par défaut de la colonne.

### Communes corses avec un quartier prioritaire

| Commune | Cho1 | quartiles bruts, λ 0,70 | v2, λ 0,55 | Cho1 seul, λ 0,80 | P20-50-80, λ 0,75 | P10-50-90, λ 0,70 | P20-50-80 hybride, λ 0,70 | P10-50-90 hybride, λ 0,65 |
|---|---|---|---|---|---|---|---|---|
| Ajaccio | -8,66 | Bien en deçà / Niveau national · très bonne (88 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Niveau national / Niveau national · moyenne (51 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Bien en deçà / Quart supérieur · bonne (83 %) · Droit de vote −0,167, Logement −0,083 | Bien en deçà / Niveau national · moyenne (66 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · bonne (80 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Bien en deçà / Niveau national · fragile (50 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · bonne (76 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 |
| Bastia | -9,31 | Bien en deçà / En deçà · très bonne (88 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | En deçà / En deçà · moyenne (62 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Bien en deçà / Quart supérieur · très bonne (99 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Bien en deçà / En deçà · très bonne (96 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Bien en deçà / En deçà · très bonne (88 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Bien en deçà / En deçà · très bonne (88 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Bien en deçà / En deçà · bonne (79 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 |
| Porto-Vecchio | -7,03 | Bien en deçà / Niveau national · très bonne (89 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Niveau national / Niveau national · bonne (79 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 | Bien en deçà / Niveau national · bonne (71 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · fragile (48 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · fragile (38 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · fragile (43 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (52 %) · Quartiers prioritaires −0,167, Droit de vote −0,167 |

À lambda égal (0,70) :

| Commune | quartiles bruts | v2 | Cho1 seul | P20-50-80 | P10-50-90 | P20-50-80 hybride | P10-50-90 hybride |
|---|---|---|---|---|---|---|---|
| Ajaccio | Bien en deçà / Niveau national | Bien en deçà / Niveau national | Bien en deçà / Niveau national | Bien en deçà / Niveau national | En deçà / Niveau national | Bien en deçà / Niveau national | En deçà / Niveau national |
| Bastia | Bien en deçà / En deçà | Bien en deçà / En deçà | Bien en deçà / En deçà | Bien en deçà / En deçà | Bien en deçà / En deçà | Bien en deçà / En deçà | Bien en deçà / En deçà |
| Porto-Vecchio | Bien en deçà / Niveau national | En deçà / Niveau national | En deçà / Niveau national | En deçà / Niveau national | En deçà / Niveau national | En deçà / Niveau national | En deçà / Niveau national |

### Communes « au niveau national » de la version d'origine

Dans la version d'origine à lambda 0,70, **11** communes sont en classe « Niveau national » ou au-dessus (Afa, Alata, Appietto, Bastelicaccia, Biguglia, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Matra, Santa-Maria-di-Lota, Villanova). Les 12 communes de la demande d'origine (Campi, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Granace, Matra, Porri, Prato-di-Giovellina, Quercitello, Santa-Maria-di-Lota, Sermano, Villanova) sont celles d'avant la mise à jour d'Opp2 du 2026-10-29. Les deux listes sont données.

| Commune | Cho1 | quartiles bruts, λ 0,70 | v2, λ 0,55 | Cho1 seul, λ 0,80 | P20-50-80, λ 0,75 | P10-50-90, λ 0,70 | P20-50-80 hybride, λ 0,70 | P10-50-90 hybride, λ 0,65 |
|---|---|---|---|---|---|---|---|---|
| Afa | 0,00 | Quart supérieur / Quart supérieur · moyenne (60 %) · — | Quart supérieur / Quart supérieur · très bonne (88 %) · — | En deçà / Niveau national · moyenne (62 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · fragile (47 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · moyenne (69 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · moyenne (54 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · bonne (83 %) · Droit de vote −0,167, Éducation −0,083 |
| Alata | 0,00 | Niveau national / Niveau national · fragile (44 %) · Droit de vote −0,167, Logement −0,083 | Quart supérieur / Quart supérieur · moyenne (64 %) · — | En deçà / Niveau national · moyenne (60 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (50 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (74 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · moyenne (59 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (84 %) · Droit de vote −0,167, Éducation −0,083 |
| Appietto | 0,00 | Niveau national / Niveau national · moyenne (67 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,167, Éducation −0,083 | En deçà / Niveau national · moyenne (57 %) · Droit de vote −0,167, Logement −0,083 | En deçà / Niveau national · moyenne (54 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (68 %) · Droit de vote −0,167, Éducation −0,083 | En deçà / Niveau national · moyenne (60 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (72 %) · Droit de vote −0,167, Éducation −0,083 |
| Bastelicaccia | 0,00 | Quart supérieur / Quart supérieur · moyenne (58 %) · — | Quart supérieur / Quart supérieur · très bonne (87 %) · — | Bien en deçà / Niveau national · fragile (50 %) · Droit de vote −0,166, Logement −0,083 | Niveau national / Niveau national · fragile (46 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (64 %) · Droit de vote −0,167, Revenu −0,083 | Niveau national / Niveau national · fragile (36 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (79 %) · Droit de vote −0,167, Revenu −0,083 |
| Biguglia | 0,00 | Niveau national / Niveau national · moyenne (60 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · très bonne (90 %) · Droit de vote −0,167, Éducation −0,083 | Bien en deçà / Niveau national · bonne (70 %) · Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (50 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · moyenne (70 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · bonne (70 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · bonne (84 %) · Droit de vote −0,167, Éducation −0,083 |
| Ciamannacce | 0,00 | Niveau national / Niveau national · fragile (46 %) · Services −0,083, Revenu −0,083 | Quart supérieur / Quart supérieur · moyenne (59 %) · — | En deçà / Niveau national · moyenne (54 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (54 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (58 %) · Éducation −0,083, Services −0,083 | En deçà / Niveau national · moyenne (58 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (56 %) · Éducation −0,083, Services −0,083 |
| Cuttoli-Corticchiato | 0,00 | Niveau national / Niveau national · bonne (83 %) · Éducation −0,083, Services −0,083 | Niveau national / Niveau national · moyenne (70 %) · Éducation −0,083, Services −0,083 | En deçà / Niveau national · moyenne (59 %) · Logement −0,083, Diversité sociale −0,073 | Niveau national / Niveau national · bonne (76 %) · Éducation −0,083, Services −0,083 | Niveau national / Niveau national · très bonne (86 %) · Éducation −0,083, Services −0,083 | Niveau national / Niveau national · moyenne (67 %) · Éducation −0,083, Services −0,083 | Niveau national / Niveau national · très bonne (89 %) · Éducation −0,083, Services −0,083 |
| Forciolo | 0,00 | Niveau national / Niveau national · moyenne (56 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (61 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (52 %) · Services −0,083, Mobilité −0,083 | En deçà / Niveau national · fragile (47 %) · Services −0,083, Mobilité −0,083 | Niveau national / Niveau national · moyenne (66 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (57 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · bonne (80 %) · Services −0,083, Revenu −0,083 |
| Matra | 0,00 | Niveau national / Niveau national · moyenne (62 %) · Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · très bonne (87 %) · Droit de vote −0,167, Éducation −0,083 | En deçà / Niveau national · moyenne (64 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (57 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (62 %) · Droit de vote −0,167, Éducation −0,083 | En deçà / En deçà · moyenne (60 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (69 %) · Droit de vote −0,167, Éducation −0,083 |
| Santa-Maria-di-Lota | 0,00 | Niveau national / Niveau national · moyenne (70 %) · Droit de vote −0,167, Mobilité −0,083 | Niveau national / Niveau national · fragile (50 %) · Droit de vote −0,167, Mobilité −0,083 | Niveau national / Niveau national · moyenne (56 %) · Droit de vote −0,167, Mobilité −0,083 | Niveau national / Niveau national · bonne (71 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,167, Éducation −0,083 | En deçà / Niveau national · bonne (79 %) · Droit de vote −0,129, Mobilité −0,083 | Niveau national / Niveau national · moyenne (58 %) · Droit de vote −0,167, Éducation −0,083 |
| Villanova | 0,00 | Niveau national / Niveau national · moyenne (60 %) · Droit de vote −0,155, Services −0,083 | Niveau national / Niveau national · moyenne (66 %) · Droit de vote −0,167, Services −0,083 | En deçà / Niveau national · moyenne (52 %) · Services −0,083, Mobilité −0,083 | Niveau national / Niveau national · moyenne (57 %) · Droit de vote −0,155, Services −0,083 | Niveau national / Niveau national · bonne (74 %) · Droit de vote −0,155, Services −0,083 | Niveau national / Niveau national · moyenne (69 %) · Droit de vote −0,167, Services −0,083 | Niveau national / Niveau national · très bonne (89 %) · Droit de vote −0,167, Services −0,083 |
| Campi | 0,00 | En deçà / Niveau national · fragile (34 %) · Services −0,083, Revenu −0,083 | Quart supérieur / Quart supérieur · moyenne (63 %) · — | Bien en deçà / Quart supérieur · moyenne (68 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · fragile (40 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · fragile (48 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · fragile (32 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · fragile (43 %) · Éducation −0,083, Services −0,083 |
| Granace | 0,00 | En deçà / Niveau national · fragile (47 %) · Services −0,083, Logement −0,083 | Quart supérieur / Quart supérieur · moyenne (51 %) · — | En deçà / Niveau national · moyenne (60 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · bonne (74 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · moyenne (56 %) · Services −0,083, Logement −0,083 | En deçà / Niveau national · moyenne (60 %) · Services −0,083, Logement −0,083 | Niveau national / Niveau national · moyenne (56 %) · Éducation −0,083, Services −0,083 |
| Porri | 0,00 | En deçà / Niveau national · fragile (48 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · fragile (48 %) · Éducation −0,083, Services −0,083 | Bien en deçà / Niveau national · moyenne (50 %) · Logement −0,083, Services −0,075 | En deçà / Niveau national · bonne (78 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (65 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (63 %) · Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (54 %) · Éducation −0,083, Services −0,083 |
| Prato-di-Giovellina | 0,00 | En deçà / En deçà · fragile (43 %) · Services −0,083, Mobilité −0,083 | Niveau national / Niveau national · bonne (78 %) · Droit de vote −0,167, Éducation −0,083 | Bien en deçà / Niveau national · moyenne (64 %) · Mobilité −0,083, Logement −0,083 | En deçà / Niveau national · moyenne (62 %) · Services −0,083, Mobilité −0,083 | En deçà / Niveau national · moyenne (51 %) · Services −0,083, Mobilité −0,083 | En deçà / Niveau national · moyenne (64 %) · Services −0,083, Mobilité −0,083 | Niveau national / Niveau national · moyenne (52 %) · Droit de vote −0,167, Éducation −0,083 |
| Quercitello | 0,00 | En deçà / Niveau national · fragile (34 %) · Services −0,083, Mobilité −0,083 | Niveau national / Niveau national · bonne (80 %) · Droit de vote −0,167, Éducation −0,083 | Bien en deçà / Niveau national · moyenne (61 %) · Diversité sociale −0,083, Connectivité −0,083 | En deçà / Niveau national · fragile (42 %) · Services −0,083, Mobilité −0,083 | En deçà / Niveau national · moyenne (51 %) · Services −0,083, Mobilité −0,083 | En deçà / Niveau national · fragile (39 %) · Services −0,083, Mobilité −0,083 | Niveau national / Niveau national · moyenne (56 %) · Droit de vote −0,167, Éducation −0,083 |
| Sermano | 0,00 | En deçà / Niveau national · moyenne (60 %) · Services −0,083, Revenu −0,083 | Quart supérieur / Quart supérieur · moyenne (61 %) · — | Bien en deçà / Niveau national · moyenne (54 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · bonne (83 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · bonne (73 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · bonne (74 %) · Services −0,083, Revenu −0,083 | En deçà / Niveau national · moyenne (56 %) · Services −0,083, Revenu −0,083 |

## 8. Classe avant × classe après (vue prudente, 360 communes)

Lignes : v2 (λ 0,55) ; colonnes : Cho1 seul (λ 0,80).

| v2 \ Cho1 seul | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 115 | 0 | 0 | 0 | 115 |
| En deçà | 149 | 21 | 0 | 0 | 170 |
| Niveau national | 40 | 19 | 1 | 0 | 60 |
| Quart supérieur | 9 | 6 | 0 | 0 | 15 |
| total | 313 | 46 | 1 | 0 | 360 |

Lignes : v2 (λ 0,55) ; colonnes : P20-50-80 (λ 0,75).

| v2 \ P20-50-80 | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 114 | 1 | 0 | 0 | 115 |
| En deçà | 86 | 84 | 0 | 0 | 170 |
| Niveau national | 18 | 38 | 4 | 0 | 60 |
| Quart supérieur | 4 | 8 | 3 | 0 | 15 |
| total | 222 | 131 | 7 | 0 | 360 |

Lignes : v2 (λ 0,55) ; colonnes : P10-50-90 (λ 0,70).

| v2 \ P10-50-90 | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 43 | 72 | 0 | 0 | 115 |
| En deçà | 10 | 160 | 0 | 0 | 170 |
| Niveau national | 0 | 53 | 7 | 0 | 60 |
| Quart supérieur | 0 | 11 | 4 | 0 | 15 |
| total | 53 | 296 | 11 | 0 | 360 |

Lignes : v2 (λ 0,55) ; colonnes : P20-50-80 hybride (λ 0,70).

| v2 \ P20-50-80 hybride | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 112 | 3 | 0 | 0 | 115 |
| En deçà | 73 | 97 | 0 | 0 | 170 |
| Niveau national | 16 | 40 | 4 | 0 | 60 |
| Quart supérieur | 4 | 8 | 3 | 0 | 15 |
| total | 205 | 148 | 7 | 0 | 360 |

Lignes : v2 (λ 0,55) ; colonnes : P10-50-90 hybride (λ 0,65).

| v2 \ P10-50-90 hybride | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 36 | 79 | 0 | 0 | 115 |
| En deçà | 5 | 165 | 0 | 0 | 170 |
| Niveau national | 0 | 39 | 21 | 0 | 60 |
| Quart supérieur | 0 | 7 | 8 | 0 | 15 |
| total | 41 | 290 | 29 | 0 | 360 |

Lignes : quartiles bruts (λ 0,70) ; colonnes : Cho1 seul (λ 0,80).

| quartiles bruts \ Cho1 seul | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 237 | 0 | 0 | 0 | 237 |
| En deçà | 74 | 38 | 0 | 0 | 112 |
| Niveau national | 1 | 7 | 1 | 0 | 9 |
| Quart supérieur | 1 | 1 | 0 | 0 | 2 |
| total | 313 | 46 | 1 | 0 | 360 |

Lignes : quartiles bruts (λ 0,70) ; colonnes : P20-50-80 (λ 0,75).

| quartiles bruts \ P20-50-80 | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 218 | 19 | 0 | 0 | 237 |
| En deçà | 4 | 108 | 0 | 0 | 112 |
| Niveau national | 0 | 4 | 5 | 0 | 9 |
| Quart supérieur | 0 | 0 | 2 | 0 | 2 |
| total | 222 | 131 | 7 | 0 | 360 |

Lignes : quartiles bruts (λ 0,70) ; colonnes : P10-50-90 (λ 0,70).

| quartiles bruts \ P10-50-90 | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 53 | 184 | 0 | 0 | 237 |
| En deçà | 0 | 112 | 0 | 0 | 112 |
| Niveau national | 0 | 0 | 9 | 0 | 9 |
| Quart supérieur | 0 | 0 | 2 | 0 | 2 |
| total | 53 | 296 | 11 | 0 | 360 |

Lignes : quartiles bruts (λ 0,70) ; colonnes : P20-50-80 hybride (λ 0,70).

| quartiles bruts \ P20-50-80 hybride | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 204 | 33 | 0 | 0 | 237 |
| En deçà | 1 | 111 | 0 | 0 | 112 |
| Niveau national | 0 | 4 | 5 | 0 | 9 |
| Quart supérieur | 0 | 0 | 2 | 0 | 2 |
| total | 205 | 148 | 7 | 0 | 360 |

Lignes : quartiles bruts (λ 0,70) ; colonnes : P10-50-90 hybride (λ 0,65).

| quartiles bruts \ P10-50-90 hybride | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 41 | 194 | 2 | 0 | 237 |
| En deçà | 0 | 96 | 16 | 0 | 112 |
| Niveau national | 0 | 0 | 9 | 0 | 9 |
| Quart supérieur | 0 | 0 | 2 | 0 | 2 |
| total | 41 | 290 | 29 | 0 | 360 |

## 9. Validation

- **Trois implémentations** (numpy ; Python pur sans numpy dans `tests/python/test_14_electre_tri.py` ; JavaScript dans `Code/WEB/electre_tri.js`) donnent exactement les mêmes classes sur les 360 communes pour les **103 jeux** de la référence : les 41 jeux existants (17 d'origine + 24 de la v2, strictement inchangés : comparaison avec le commit précédent) et 62 nouveaux (plusieurs lambda, avec et sans veto, sens d'Opp2 inversé, autres q/p, pour chacune des cinq nouvelles configurations).

- **py-mcda**, profil par profil comme en v2 (sa classe `ElectreTri` n'accepte qu'un seuil par critère, pas par profil ; chaque profil est traité séparément avec ses seuils, et les classes sont recomposées selon l'affectation d'ELECTRE TRI-B), pour chaque nouvelle configuration à son lambda par défaut, avec et sans veto :

```
cho1_seul        lambda 0.80 veto aucun  pessimiste : 360/360 identiques
cho1_seul        lambda 0.80 veto aucun  optimiste  : 360/360 identiques
cho1_seul        lambda 0.80 veto 3.0    pessimiste : 360/360 identiques
cho1_seul        lambda 0.80 veto 3.0    optimiste  : 360/360 identiques
p20_50_80        lambda 0.75 veto aucun  pessimiste : 360/360 identiques
p20_50_80        lambda 0.75 veto aucun  optimiste  : 360/360 identiques
p20_50_80        lambda 0.75 veto 3.0    pessimiste : 360/360 identiques
p20_50_80        lambda 0.75 veto 3.0    optimiste  : 360/360 identiques
p10_50_90        lambda 0.70 veto aucun  pessimiste : 360/360 identiques
p10_50_90        lambda 0.70 veto aucun  optimiste  : 360/360 identiques
p10_50_90        lambda 0.70 veto 3.0    pessimiste : 360/360 identiques
p10_50_90        lambda 0.70 veto 3.0    optimiste  : 360/360 identiques
p20_50_80_hybride lambda 0.70 veto aucun  pessimiste : 360/360 identiques
p20_50_80_hybride lambda 0.70 veto aucun  optimiste  : 360/360 identiques
p20_50_80_hybride lambda 0.70 veto 3.0    pessimiste : 360/360 identiques
p20_50_80_hybride lambda 0.70 veto 3.0    optimiste  : 360/360 identiques
p10_50_90_hybride lambda 0.65 veto aucun  pessimiste : 360/360 identiques
p10_50_90_hybride lambda 0.65 veto aucun  optimiste  : 360/360 identiques
p10_50_90_hybride lambda 0.65 veto 3.0    pessimiste : 360/360 identiques
p10_50_90_hybride lambda 0.65 veto 3.0    optimiste  : 360/360 identiques
TOTAL : 7200/7200 classes identiques
```

- **Propriétés** testées pour les huit configurations : classe pessimiste ≤ optimiste ; classe pessimiste qui monte quand lambda baisse ; le veto ne relève jamais une classe ; profils croissants. La condition de séparation est vérifiée par assertion pour v2, 2b et les deux variantes hybrides, et seulement signalée pour les trois configurations à seuils constants. Le fichier de paramètres de chaque configuration liste ses violations (`violations_separation`).

- **Suite de tests** complète et tests navigateur (sélection de chacune des huit configurations dans l'onglet, avec son lambda par défaut et un lambda modifiable) : voir le résumé ci-dessous.

## 10. Résumé

**Ce qui a changé**

- Cinq configurations s'ajoutent aux trois de la v2 (inchangées ; v2 reste le défaut de l'onglet) : « Cho1 seul » (quartiles, Cho1 corrigé, seuils constants), percentiles 20-50-80 et 10-50-90 avec seuils constants, et leurs variantes hybrides (seuils réduits seulement là où la séparation est violée). Percentiles 10, 20, 80 et 90 consignés dans `profils_france.json`.
- Nouvelle règle de choix de lambda (aucune classe nationale sous 5 %, les incomparables n'entrent plus) : 0,80 pour Cho1 seul, 0,75 pour P20-50-80, 0,70 pour l'hybride 20-80 ; **aucune valeur de la grille ne la satisfait pour les percentiles 10-90** (il y a toujours une classe extrême sous 5 %) : lambda provisoire 0,70 (P10-50-90) et 0,65 (hybride), choisis comme ceux qui maximisent la plus petite classe, à valider. Pour les trois configurations de la v2, la règle v3 donnerait 0,80 (quartiles bruts), 0,75 (v2) et 0,75 (2b) ; leur lambda par défaut est resté 0,70, 0,55 et 0,55.

**Ce que montrent les résultats**

- **La correction de Cho1 seule ne change presque rien en Corse** : à lambda égal, « Cho1 seul » et « quartiles bruts » donnent la même répartition (à 0,55 : [107, 164, 69, 20] contre [107, 165, 68, 20]). Elle joue au niveau national : à lambda 0,70, la part des communes françaises à quartier prioritaire en classe basse passe de 97,7 % à 81,2 %.
- **Des profils plus écartés avec des seuils inchangés réduisent les incomparables, sans les ramener au niveau des quartiles bruts.** À lambda 0,60, part de communes françaises incomparables : quartiles bruts 1,4 %, v2 24,3 %, 2b 25,0 %, Cho1 seul 13,2 %, P20-50-80 12,1 %, P10-50-90 10,1 %, P20-50-80 hybride 19,6 %, P10-50-90 hybride 14,0 %. Les profils plus écartés divisent à peu près par deux les incomparables de la v2 (de 24 % à 10-13 % pour les variantes à seuils constants), mais les quartiles bruts restent bien plus bas parce que leurs profils se chevauchent (la séparation y est violée en 15 endroits).
- **Plus les profils sont écartés, moins de communes tombent en classe basse** : à lambda 0,70, effectif de la classe la plus basse en Corse : quartiles bruts 237, v2 250, 2b 248, Cho1 seul 236, P20-50-80 191, P10-50-90 53, P20-50-80 hybride 205, P10-50-90 hybride 68. Avec les percentiles 10-90, presque aucune commune ne tombe ni ne monte aux extrêmes : la quasi-totalité est en « En deçà » ou « Niveau national », ce qui explique l'absence de lambda admissible.
- **La règle v3 pousse lambda haut (0,70 à 0,80), où presque toutes les communes corses ont un profil contrasté** : 351 sur 360 pour Cho1 seul, 309 pour P20-50-80, 290 pour l'hybride 20-80. La vue prudente y est très basse (Cho1 seul : [313, 46, 1, 0]) et la vue favorable très haute. C'est la conséquence directe d'avoir retiré le critère sur les incomparables : à lambda plus bas, les profils écartés donnent des répartitions plus équilibrées avec peu d'incomparables (section 6).
- **Réduire p augmente les incomparables** : à lambda égal, chaque variante hybride a plus d'incomparables que son équivalent pur (à 0,70 : 42,1 % pour P20-50-80 contre 51,8 % pour l'hybride), alors que leurs classes prudentes ne diffèrent que d'une quinzaine de communes au plus en Corse. C'est le même effet que celui diagnostiqué en v2.
- **Communes à quartier prioritaire de Corse, à lambda égal (0,70)** : voir le second tableau de la section 7. Ajaccio reste « Bien en deçà » en vue prudente avec v2, Cho1 seul, P20-50-80 et son hybride, et passe à « En deçà » seulement avec les percentiles 10-90 ; Bastia reste « Bien en deçà » dans toutes les configurations ; Porto-Vecchio passe de « Bien en deçà » à « En deçà » dès que Cho1 est corrigé. Droit de vote et, selon la configuration, Cho1 sont les critères qui retiennent le plus ces communes.

**Ce qui est robuste**

- Les trois implémentations concordent sur les 360 communes pour les 103 jeux de la référence (41 existants inchangés, 62 nouveaux) ; py-mcda concorde sur les cinq nouvelles configurations (profil par profil).
- Les trois configurations de la v2 sont strictement inchangées (paramètres, lambda, jeux de référence, calibrage : comparaison avec le commit précédent).
- L'ordre des configurations selon l'écartement des profils (Cho1 seul, P20-50-80, P10-50-90, à seuils constants) est le même à tous les lambda de la grille : plus les profils sont écartés, moins de communes en classe basse, et, dès lambda 0,60, moins d'incomparables (sections 4 et 6).

**Ce qui reste à décider**

- **La configuration par défaut** de l'onglet reste v2, dans l'attente de votre décision.
- **Le lambda des configurations 10-90** (provisoire : aucune valeur ne satisfait la règle v3) et, plus généralement, **la règle v3** : elle donne des lambda de 0,70 à 0,80 où presque toutes les communes sont à profil contrasté. Une règle qui garde un plafond d'incomparables donnerait des lambda plus bas (voir le tableau de la section 6 pour le compromis) ; c'est à vous de trancher entre « classes bien réparties au niveau national » et « peu de communes à profil contrasté ».
- **Cho2 plafonné à 100** : dans les configurations en percentiles, le profil du haut de Cho2 est égal au troisième quartile (100).
- **Opp3 composite** : son percentile 20 tombe pile sur la frontière entre les deux situations (100,0), et ses profils du bas en percentiles reflètent cette frontière plus que l'échelle continue du critère.
- Le poids de Cho1 (1/6) et le veto (désactivé par défaut) n'ont pas été touchés.

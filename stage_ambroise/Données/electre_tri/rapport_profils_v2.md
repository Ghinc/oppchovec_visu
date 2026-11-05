# ELECTRE TRI : profils v2, seuils propres à chaque profil, lambda recalibré

Rapport généré par `Code/Python/rapport_electre_tri_profils_v2.py` (branche `electre_tri_profils_v2`, depuis `electre_tri`). L'indice OppChoVec, ses indicateurs, leur sens (Opp2 : plus haut = mieux), ses poids et son calcul ne sont pas touchés : seuls les paramètres d'ELECTRE TRI changent (profils, seuils, lambda).

Trois configurations sont comparées, toutes disponibles dans l'onglet (réglage « Profils ») :

| Configuration | Profils | Seuils q et p | Lambda par défaut |
|---|---|---|---|
| **v2** (défaut) | quartiles nationaux ; Cho1 : terciles des communes avec quartier prioritaire, puis 0 | propres à chaque profil (étape 1) | 0,55 (règle de choix) |
| quartiles bruts (version précédente) | quartiles nationaux ; Cho1 : 0, 0, 0 | constants : q = 0,10 et p = 0,30 écart interquartile | 0,70 (inchangé) |
| **2b** (cho1_haut_seul) | comme v2, mais Cho1 : pire valeur de France, pire valeur de France, 0 | propres à chaque profil | 0,55 (règle de choix) |

Population de calibrage : **34 689** communes de France métropolitaine ayant les 10 indicateurs (768 avec un quartier prioritaire). Le chiffre de 34 727 cité dans la demande est celui d'avant la mise à jour d'Opp2 (nuit + jour) : l'Opp2 de jour manque pour 38 communes de plus, qui sortent du calibrage.

## 1. Profils de Cho1 (étape 2a)

Cho1 = −ln(personnes vivant en quartier prioritaire), 0 sans quartier ; formule identique à celle de la Corse (le recalcul national retrouve les valeurs de l'appli : Ajaccio -8,6618, Bastia -9,3081, Porto-Vecchio -7,0273).

|  | valeur |
|---|---|
| communes de France métropolitaine avec une valeur | 34746 |
| dont avec au moins un quartier prioritaire (Cho1 < 0) | 768 |
| b1 = tercile bas (le plus négatif) | -8,4913 |
| b2 = tercile haut | -7,5217 |
| b3 | 0 (pas de quartier prioritaire) |
| pire valeur de France (profils b1 et b2 de la variante 2b) | -11,3590 |

Terciles : interpolation linéaire (`numpy.quantile`, type 7). Provenance dans `Données/electre_tri/profils_france.json`, bloc `cho1_v2`. Avec ces profils, une commune sans quartier prioritaire passe les trois frontières sur Cho1, une commune dont le quartier compte peu de monde en passe une ou deux, et une commune dont le quartier est très peuplé n'en passe aucune : le critère n'est plus un veto tout ou rien.

## 2. Profils et seuils par critère et par profil (avant / après)

Règle (v2 et 2b) : p_j(b_h) = min(0,30 × écart interquartile_j ; ½ × plus petit écart entre g_j(b_h) et les profils voisins), q_j(b_h) = p_j(b_h) / 3, veto v_j = 3 × écart interquartile_j (vérifié > p_j(b_h)). Cho1 : écart de référence fixé à 1 par convention. Avant : q = 0,10 et p = 0,30 écart interquartile pour tous les profils. Chaque case donne q / p ; en gras ce qui a changé.

| Critère | Écart interquartile | q / p du profil 1 (≈ Q1) | q / p du profil 2 (médiane) | q / p du profil 3 (≈ Q3) |
|---|---|---|---|---|
| Opp1 Éducation | 0,5215 | **0,052 / 0,156 → 0,041 / 0,124** | **0,052 / 0,156 → 0,041 / 0,124** | **0,052 / 0,156 → 0,045 / 0,136** |
| Opp2 Diversité sociale | 0,1651 | **0,0165 / 0,0495 → 0,0157 / 0,0472** | **0,0165 / 0,0495 → 0,0118 / 0,0353** | **0,0165 / 0,0495 → 0,0118 / 0,0353** |
| Opp3 Mobilité | 11,3586 | 1,14 / 3,41 (inchangé) | **1,14 / 3,41 → 0,41 / 1,24** | **1,14 / 3,41 → 0,41 / 1,24** |
| Opp4 Connectivité | 5,8921 | 0,589 / 1,768 (inchangé) | **0,589 / 1,768 → 0,303 / 0,909** | **0,589 / 1,768 → 0,303 / 0,909** |
| Cho1 Quartiers prioritaires | 1,0000 | 0,10 / 0,30 (inchangé) | 0,10 / 0,30 (inchangé) | 0,10 / 0,30 (inchangé) |
| Cho2 Droit de vote | 2,7823 | 0,278 / 0,835 (inchangé) | **0,278 / 0,835 → 0,146 / 0,438** | **0,278 / 0,835 → 0,146 / 0,438** |
| Vec1 Revenu | 9037,3445 | **903,73 / 2711,20 → 655,40 / 1966,21** | **903,73 / 2711,20 → 655,40 / 1966,21** | **903,73 / 2711,20 → 850,82 / 2552,46** |
| Vec2 Logement | 0,0527 | 0,0053 / 0,0158 (inchangé) | **0,0053 / 0,0158 → 0,0029 / 0,0087** | **0,0053 / 0,0158 → 0,0029 / 0,0087** |
| Vec3 Emploi stable | 0,0570 | **0,0057 / 0,0171 → 0,0053 / 0,0159** | **0,0057 / 0,0171 → 0,0042 / 0,0126** | **0,0057 / 0,0171 → 0,0042 / 0,0126** |
| Vec4 Services | 1690,0000 | **169,00 / 507,00 → 86,00 / 258,00** | **169,00 / 507,00 → 86,00 / 258,00** | 169,00 / 507,00 (inchangé) |

**Critères dont p ou q a changé** (9 sur 10) : Opp1 Éducation, Opp2 Diversité sociale, Opp3 Mobilité, Opp4 Connectivité, Cho2 Droit de vote, Vec1 Revenu, Vec2 Logement, Vec3 Emploi stable, Vec4 Services. Seul Cho1 garde les mêmes seuils (0,10 / 0,30), mais change de profils.

Profils (avant → après) et profils de la variante 2b :

| Critère | b1 | b2 | b3 | 2b |
|---|---|---|---|---|
| Opp1 Éducation | 3,2825 | 3,5312 | 3,8040 | = v2 |
| Opp2 Diversité sociale | 0,6377 | 0,7321 | 0,8027 | = v2 |
| Opp3 Mobilité | 184,8440 | 193,7223 | 196,2025 | = v2 |
| Opp4 Connectivité | 92,7473 | 96,8206 | 98,6395 | = v2 |
| Cho1 Quartiers prioritaires | 0,0000 → -8,4913 | 0,0000 → -7,5217 | 0,0000 | -11,3590 ; -11,3590 ; 0,0000 |
| Cho2 Droit de vote | 97,2177 | 99,1247 | 100,0000 | = v2 |
| Vec1 Revenu | 26590,2447 | 30522,6713 | 35627,5892 | = v2 |
| Vec2 Logement | 0,7562 | 0,7916 | 0,8089 | = v2 |
| Vec3 Emploi stable | 0,8380 | 0,8699 | 0,8951 | = v2 |
| Vec4 Services | 586,0000 | 1102,0000 | 2276,0000 | = v2 |

Condition de séparation g(b_h+1) − p(b_h+1) ≥ g(b_h) + p(b_h) et ordre b1 ≤ b2 ≤ b3 :

- version précédente : **15 violations** : Opp1 entre b1 et b2 (marge -0,064); Opp1 entre b2 et b3 (marge -0,040); Opp2 entre b1 et b2 (marge -0,005); Opp2 entre b2 et b3 (marge -0,028); Opp3 entre b2 et b3 (marge -4,335); Opp4 entre b2 et b3 (marge -1,716); Cho1 entre b1 et b2 (marge -0,600); Cho1 entre b2 et b3 (marge -0,600); Cho2 entre b2 et b3 (marge -0,794); Vec1 entre b1 et b2 (marge -1489,980); Vec1 entre b2 et b3 (marge -317,489); Vec2 entre b2 et b3 (marge -0,014); Vec3 entre b1 et b2 (marge -0,002); Vec3 entre b2 et b3 (marge -0,009); Vec4 entre b1 et b2 (marge -498,000) ;
- v2 et 2b : aucune (assertion dans `construire_electre_tri.py`, test `test_ordre_separation_et_veto`). Dans la variante 2b, les profils b1 et b2 de Cho1 sont confondus : la règle donne p = q = 0 à ces deux profils (critère net : une commune passe ou non), la condition tient avec égalité.

## 3. Calibrage de lambda sur la France (étape 3)

34 689 communes, lambda de 0,50 à 0,85 par pas de 0,05. Répartition par classe en % (de la plus basse à la plus haute) ; « incomp. » = part de communes dont la classe pessimiste diffère de l'optimiste. **Règle de choix** : le lambda le plus élevé pour lequel aucune classe pessimiste n'est sous 5 % et moins de 5 % des communes sont incomparables (appliquée sans veto).

### Profils v2 (par défaut)

Lambda de la règle : **0,55** (retenu).

| λ | pessimiste, sans veto | optimiste, sans veto | incomp. | pessimiste, avec veto | optimiste, avec veto | incomp. |
|---|---|---|---|---|---|---|
| 0,50 | 4,8 / 24,5 / 36,9 / 33,8 % | 4,4 / 23,5 / 38,4 / 33,8 % | 1,9 | 34,9 / 15,2 / 25,4 / 24,5 % | 0,5 / 0,3 / 69,5 / 29,7 % | 50,8 |
| **0,55** | 6,2 / 27,5 / 38,3 / 28,0 % | 5,1 / 25,2 / 41,8 / 28,0 % | 4,5 | 35,3 / 17,1 / 26,8 / 20,7 % | 0,4 / 0,4 / 73,0 / 26,2 % | 53,3 |
| 0,60 | 10,6 / 34,2 / 36,4 / 18,8 % | 3,5 / 22,2 / 55,3 / 19,0 % | 24,3 | 36,4 / 21,1 / 27,4 / 15,2 % | 0,2 / 0,5 / 77,8 / 21,5 % | 59,0 |
| 0,65 | 13,0 / 36,1 / 35,8 / 15,1 % | 2,9 / 20,3 / 61,0 / 15,8 % | 33,1 | 37,2 / 23,1 / 27,3 / 12,4 % | 0,2 / 0,5 / 79,9 / 19,4 % | 62,2 |
| 0,70 | 20,3 / 40,1 / 30,5 / 9,2 % | 1,0 / 11,4 / 73,9 / 13,8 % | 57,2 | 39,5 / 27,4 / 24,9 / 8,2 % | 0,1 / 0,5 / 81,6 / 17,8 % | 70,2 |
| 0,75 | 23,6 / 41,1 / 28,4 / 7,0 % | 0,7 / 8,7 / 76,6 / 14,1 % | 65,5 | 41,1 / 29,0 / 23,7 / 6,2 % | 0,1 / 0,5 / 81,6 / 17,8 % | 74,4 |
| 0,80 | 34,0 / 40,9 / 21,4 / 3,7 % | 0,1 / 2,3 / 77,4 / 20,2 % | 81,5 | 46,1 / 31,7 / 18,8 / 3,4 % | 0,0 / 0,3 / 76,9 / 22,8 % | 84,3 |
| 0,85 | 46,8 / 38,2 / 13,7 / 1,3 % | 0,0 / 0,1 / 65,7 / 34,2 % | 92,9 | 53,4 / 32,5 / 12,8 / 1,3 % | 0,0 / 0,1 / 64,7 / 35,2 % | 93,4 |

En gras : les lambda qui satisfont la règle (a) et (b).

### Quartiers bruts (version précédente)

Lambda de la règle : **0,65** ; lambda retenu : **0,70** (valeur de la version précédente, conservée).

| λ | pessimiste, sans veto | optimiste, sans veto | incomp. | pessimiste, avec veto | optimiste, avec veto | incomp. |
|---|---|---|---|---|---|---|
| 0,50 | 4,4 / 18,3 / 34,6 / 42,8 % | 4,4 / 18,3 / 34,6 / 42,8 % | 0,0 | 34,9 / 11,3 / 22,9 / 30,9 % | 18,7 / 20,7 / 24,9 / 35,7 % | 18,4 |
| **0,55** | 5,8 / 21,9 / 36,8 / 35,5 % | 5,7 / 22,0 / 36,8 / 35,5 % | 0,1 | 35,3 / 13,3 / 25,0 / 26,5 % | 17,1 / 23,5 / 27,9 / 31,5 % | 20,6 |
| **0,60** | 9,3 / 27,4 / 37,7 / 25,6 % | 8,3 / 27,9 / 38,2 / 25,6 % | 1,4 | 36,1 / 16,3 / 27,0 / 20,6 % | 13,7 / 28,4 / 31,8 / 26,0 % | 25,5 |
| **0,65** | 11,9 / 30,6 / 37,3 / 20,2 % | 9,9 / 31,1 / 38,8 / 20,3 % | 3,5 | 36,8 / 18,7 / 27,9 / 16,6 % | 12,4 / 30,8 / 34,2 / 22,5 % | 28,4 |
| 0,70 | 18,1 / 34,8 / 33,7 / 13,4 % | 8,2 / 33,8 / 42,7 / 15,4 % | 20,1 | 38,7 / 22,6 / 26,9 / 11,8 % | 8,4 / 33,1 / 39,3 / 19,1 % | 38,9 |
| 0,75 | 21,9 / 36,9 / 31,4 / 9,7 % | 7,0 / 33,0 / 46,0 / 13,9 % | 32,5 | 40,3 / 25,1 / 25,8 / 8,8 % | 6,8 / 32,1 / 43,3 / 17,8 % | 47,3 |
| 0,80 | 31,6 / 37,4 / 25,1 / 5,8 % | 3,1 / 27,9 / 52,4 / 16,6 % | 58,0 | 44,9 / 27,9 / 21,7 / 5,5 % | 3,0 / 27,1 / 50,5 / 19,3 % | 64,9 |
| 0,85 | 44,5 / 35,2 / 17,7 / 2,6 % | 0,8 / 17,9 / 56,2 / 25,0 % | 80,7 | 51,8 / 29,3 / 16,3 / 2,5 % | 0,8 / 17,8 / 54,9 / 26,5 % | 82,6 |

En gras : les lambda qui satisfont la règle (a) et (b).

### Cho1 seulement au profil du haut

Lambda de la règle : **0,55** (retenu).

| λ | pessimiste, sans veto | optimiste, sans veto | incomp. | pessimiste, avec veto | optimiste, avec veto | incomp. |
|---|---|---|---|---|---|---|
| 0,50 | 4,5 / 24,6 / 37,2 / 33,8 % | 4,0 / 23,5 / 38,8 / 33,8 % | 2,1 | 34,9 / 15,2 / 25,4 / 24,5 % | 0,0 / 0,0 / 70,3 / 29,7 % | 51,4 |
| **0,55** | 5,9 / 27,6 / 38,5 / 28,0 % | 4,6 / 25,3 / 42,1 / 28,0 % | 4,8 | 35,3 / 17,1 / 26,8 / 20,7 % | 0,0 / 0,0 / 73,7 / 26,2 % | 53,8 |
| 0,60 | 10,6 / 34,2 / 36,4 / 18,8 % | 2,9 / 21,9 / 56,2 / 19,0 % | 25,0 | 36,4 / 21,1 / 27,4 / 15,2 % | 0,0 / 0,0 / 78,5 / 21,5 % | 59,3 |
| 0,65 | 13,0 / 36,2 / 35,8 / 15,1 % | 2,4 / 19,9 / 61,9 / 15,8 % | 33,8 | 37,2 / 23,1 / 27,3 / 12,4 % | 0,0 / 0,0 / 80,6 / 19,4 % | 62,4 |
| 0,70 | 20,2 / 40,1 / 30,5 / 9,2 % | 0,6 / 10,5 / 75,1 / 13,8 % | 57,6 | 39,5 / 27,4 / 24,9 / 8,2 % | 0,0 / 0,0 / 82,2 / 17,8 % | 70,3 |
| 0,75 | 23,6 / 41,1 / 28,4 / 7,0 % | 0,4 / 7,9 / 77,7 / 14,1 % | 65,8 | 41,1 / 29,0 / 23,7 / 6,2 % | 0,0 / 0,0 / 82,2 / 17,8 % | 74,5 |
| 0,80 | 34,0 / 40,9 / 21,4 / 3,7 % | 0,0 / 1,7 / 78,0 / 20,2 % | 81,6 | 46,1 / 31,7 / 18,8 / 3,4 % | 0,0 / 0,0 / 77,2 / 22,8 % | 84,3 |
| 0,85 | 46,8 / 38,2 / 13,7 / 1,3 % | 0,0 / 0,0 / 65,8 / 34,2 % | 92,9 | 53,4 / 32,5 / 12,8 / 1,3 % | 0,0 / 0,0 / 64,8 / 35,2 % | 93,4 |

En gras : les lambda qui satisfont la règle (a) et (b).

## 4.1 Configuration « v2 » au lambda 0,55

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 115 | 170 | 60 | 15 | 33 | 0,70 (bonne) |
| vue favorable | 98 | 168 | 79 | 15 |  |  |

**France** (34 689 communes). Vue prudente 6,2 / 27,5 / 38,3 / 28,0 %, vue favorable 5,1 / 25,2 / 41,8 / 28,0 %, incomparables 4,5 %. **Communes françaises avec quartier prioritaire** (768) : prudente 49,3 / 39,3 / 11,3 / 0,0 %, favorable 45,6 / 40,8 / 13,7 / 0,0 %, incomparables 6,0 % ; sans quartier (33 921) : prudente 5,3 / 27,3 / 38,9 / 28,6 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste) ; comme dans le prototype) et l'indice OppChoVec_0_10 : **0,693**.

## 4.2 Configuration « Quartiles bruts (version précédente) » au lambda 0,70

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 237 | 112 | 9 | 2 | 119 | 0,76 (bonne) |
| vue favorable | 144 | 155 | 58 | 3 |  |  |

**France** (34 689 communes). Vue prudente 18,1 / 34,8 / 33,7 / 13,4 %, vue favorable 8,2 / 33,8 / 42,7 / 15,4 %, incomparables 20,1 %. **Communes françaises avec quartier prioritaire** (768) : prudente 97,7 / 2,3 / 0,0 / 0,0 %, favorable 37,2 / 43,5 / 17,4 / 1,8 %, incomparables 61,8 % ; sans quartier (33 921) : prudente 16,3 / 35,6 / 34,4 / 13,7 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste) ; comme dans le prototype) et l'indice OppChoVec_0_10 : **0,711**.

## 4.3 Configuration « Variante 2b » au lambda 0,55

**Corse (360 communes)**

| Classe | Bien en deçà | En deçà | Niveau national | Quart supérieur | profil contrasté | fiabilité médiane |
|---|---|---|---|---|---|---|
| vue prudente | 115 | 170 | 60 | 15 | 33 | 0,70 (bonne) |
| vue favorable | 98 | 168 | 79 | 15 |  |  |

**France** (34 689 communes). Vue prudente 5,9 / 27,6 / 38,5 / 28,0 %, vue favorable 4,6 / 25,3 / 42,1 / 28,0 %, incomparables 4,8 %. **Communes françaises avec quartier prioritaire** (768) : prudente 36,1 / 41,9 / 22,0 / 0,0 %, favorable 26,2 / 42,4 / 31,4 / 0,0 %, incomparables 17,8 % ; sans quartier (33 921) : prudente 5,3 / 27,3 / 38,9 / 28,6 %.

**Corrélation de rang** (Spearman) entre la classe moyenne ELECTRE ((pessimiste + optimiste) ; comme dans le prototype) et l'indice OppChoVec_0_10 : **0,693**.

## 5. Communes à suivre : avant et après

Avant = quartiles bruts à lambda 0,70 ; après = v2 (lambda 0,55) et 2b. Fiabilité = part des 400 tirages qui redonnent la classe prudente. « Bloque » = critères qui retiennent la commune sous le profil suivant en vue prudente (perte de concordance pondérée ; « veto » si la discordance l'emporte), au réglage de la colonne.

### Communes corses avec un quartier prioritaire

| Commune | Cho1 | Avant : quartiles bruts, λ 0,70 | Après : v2, λ 0,55 | 2b, λ 0,55 |
|---|---|---|---|---|
| Ajaccio | -8,66 | Bien en deçà / Niveau national · très bonne (88 %) · bloque : Quartiers prioritaires −0,167, Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · moyenne (51 %) · bloque : Quartiers prioritaires −0,167, Droit de vote −0,167, Revenu −0,083 | Niveau national / Niveau national · très bonne (86 %) · bloque : Quartiers prioritaires −0,167, Droit de vote −0,167, Revenu −0,083 |
| Bastia | -9,31 | Bien en deçà / En deçà · très bonne (88 %) · bloque : Quartiers prioritaires −0,167, Droit de vote −0,167, Logement −0,083 | En deçà / En deçà · moyenne (62 %) · bloque : Quartiers prioritaires −0,167, Droit de vote −0,167, Revenu −0,083 | En deçà / En deçà · moyenne (68 %) · bloque : Droit de vote −0,167, Revenu −0,083, Logement −0,083 |
| Porto-Vecchio | -7,03 | Bien en deçà / Niveau national · très bonne (89 %) · bloque : Quartiers prioritaires −0,167, Droit de vote −0,167, Logement −0,083 | Niveau national / Niveau national · bonne (79 %) · bloque : Quartiers prioritaires −0,167, Droit de vote −0,167, Éducation −0,083 | Niveau national / Niveau national · bonne (79 %) · bloque : Quartiers prioritaires −0,167, Droit de vote −0,167, Éducation −0,083 |

À lambda égal (0,70), la configuration v2 donne : Ajaccio Bien en deçà / Niveau national, Bastia Bien en deçà / En deçà, Porto-Vecchio En deçà / Niveau national. Une partie du changement vient donc du lambda (0,55 au lieu de 0,70) et pas seulement des profils de Cho1 ; le tableau des effectifs de la section 6 sépare les deux effets.

### Communes « au niveau national » de la version précédente

La version actuelle de la branche (Opp2 nuit + jour, mise à jour du 2026-10-29) en compte **11** (Afa, Alata, Appietto, Bastelicaccia, Biguglia, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Matra, Santa-Maria-di-Lota, Villanova), pas 12 : les 12 de la demande (Campi, Ciamannacce, Cuttoli-Corticchiato, Forciolo, Granace, Matra, Porri, Prato-di-Giovellina, Quercitello, Santa-Maria-di-Lota, Sermano, Villanova) sont ceux d'avant la mise à jour d'Opp2 (effectifs 241 / 107 / 12 / 0). Les deux listes sont données.

| Commune | Cho1 | Avant : quartiles bruts, λ 0,70 | Après : v2, λ 0,55 | 2b, λ 0,55 |
|---|---|---|---|---|
| Afa | 0,00 | Quart supérieur / Quart supérieur · moyenne (60 %) · bloque : — | Quart supérieur / Quart supérieur · très bonne (88 %) · bloque : — | Quart supérieur / Quart supérieur · très bonne (88 %) · bloque : — |
| Alata | 0,00 | Niveau national / Niveau national · fragile (44 %) · bloque : Droit de vote −0,167, Logement −0,083, Diversité sociale −0,083 | Quart supérieur / Quart supérieur · moyenne (64 %) · bloque : — | Quart supérieur / Quart supérieur · moyenne (64 %) · bloque : — |
| Appietto | 0,00 | Niveau national / Niveau national · moyenne (67 %) · bloque : Droit de vote −0,167, Éducation −0,083, Revenu −0,083 | Niveau national / Niveau national · bonne (80 %) · bloque : Droit de vote −0,167, Éducation −0,083, Revenu −0,083 | Niveau national / Niveau national · bonne (80 %) · bloque : Droit de vote −0,167, Éducation −0,083, Revenu −0,083 |
| Bastelicaccia | 0,00 | Quart supérieur / Quart supérieur · moyenne (58 %) · bloque : — | Quart supérieur / Quart supérieur · très bonne (87 %) · bloque : — | Quart supérieur / Quart supérieur · très bonne (87 %) · bloque : — |
| Biguglia | 0,00 | Niveau national / Niveau national · moyenne (60 %) · bloque : Droit de vote −0,167, Éducation −0,083, Revenu −0,083 | Niveau national / Niveau national · très bonne (90 %) · bloque : Droit de vote −0,167, Éducation −0,083, Revenu −0,083 | Niveau national / Niveau national · très bonne (90 %) · bloque : Droit de vote −0,167, Éducation −0,083, Revenu −0,083 |
| Ciamannacce | 0,00 | Niveau national / Niveau national · fragile (46 %) · bloque : Services −0,083, Revenu −0,083, Mobilité −0,083 | Quart supérieur / Quart supérieur · moyenne (59 %) · bloque : — | Quart supérieur / Quart supérieur · moyenne (59 %) · bloque : — |
| Cuttoli-Corticchiato | 0,00 | Niveau national / Niveau national · bonne (83 %) · bloque : Éducation −0,083, Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (70 %) · bloque : Éducation −0,083, Services −0,083, Revenu −0,083 | Niveau national / Niveau national · moyenne (70 %) · bloque : Éducation −0,083, Services −0,083, Revenu −0,083 |
| Forciolo | 0,00 | Niveau national / Niveau national · moyenne (56 %) · bloque : Services −0,083, Revenu −0,083, Mobilité −0,083 | Niveau national / Niveau national · moyenne (61 %) · bloque : Services −0,083, Revenu −0,083, Mobilité −0,083 | Niveau national / Niveau national · moyenne (61 %) · bloque : Services −0,083, Revenu −0,083, Mobilité −0,083 |
| Matra | 0,00 | Niveau national / Niveau national · moyenne (62 %) · bloque : Droit de vote −0,167, Éducation −0,083, Services −0,083 | Niveau national / Niveau national · très bonne (87 %) · bloque : Droit de vote −0,167, Éducation −0,083, Services −0,083 | Niveau national / Niveau national · très bonne (87 %) · bloque : Droit de vote −0,167, Éducation −0,083, Services −0,083 |
| Santa-Maria-di-Lota | 0,00 | Niveau national / Niveau national · moyenne (70 %) · bloque : Droit de vote −0,167, Mobilité −0,083, Logement −0,083 | Niveau national / Niveau national · fragile (50 %) · bloque : Droit de vote −0,167, Mobilité −0,083, Logement −0,083 | Niveau national / Niveau national · fragile (50 %) · bloque : Droit de vote −0,167, Mobilité −0,083, Logement −0,083 |
| Villanova | 0,00 | Niveau national / Niveau national · moyenne (60 %) · bloque : Droit de vote −0,155, Services −0,083, Mobilité −0,083 | Niveau national / Niveau national · moyenne (66 %) · bloque : Droit de vote −0,167, Services −0,083, Mobilité −0,083 | Niveau national / Niveau national · moyenne (66 %) · bloque : Droit de vote −0,167, Services −0,083, Mobilité −0,083 |
| Campi | 0,00 | En deçà / Niveau national · fragile (34 %) · bloque : Services −0,083, Revenu −0,083, Diversité sociale −0,083 | Quart supérieur / Quart supérieur · moyenne (63 %) · bloque : — | Quart supérieur / Quart supérieur · moyenne (63 %) · bloque : — |
| Granace | 0,00 | En deçà / Niveau national · fragile (47 %) · bloque : Services −0,083, Logement −0,083, Diversité sociale −0,083 | Quart supérieur / Quart supérieur · moyenne (51 %) · bloque : — | Quart supérieur / Quart supérieur · moyenne (51 %) · bloque : — |
| Porri | 0,00 | En deçà / Niveau national · fragile (48 %) · bloque : Services −0,083, Revenu −0,083, Logement −0,083 | Niveau national / Niveau national · fragile (48 %) · bloque : Éducation −0,083, Services −0,083, Revenu −0,083 | Niveau national / Niveau national · fragile (48 %) · bloque : Éducation −0,083, Services −0,083, Revenu −0,083 |
| Prato-di-Giovellina | 0,00 | En deçà / En deçà · fragile (43 %) · bloque : Services −0,083, Mobilité −0,083, Logement −0,083 | Niveau national / Niveau national · bonne (78 %) · bloque : Droit de vote −0,167, Éducation −0,083, Services −0,083 | Niveau national / Niveau national · bonne (78 %) · bloque : Droit de vote −0,167, Éducation −0,083, Services −0,083 |
| Quercitello | 0,00 | En deçà / Niveau national · fragile (34 %) · bloque : Services −0,083, Mobilité −0,083, Diversité sociale −0,083 | Niveau national / Niveau national · bonne (80 %) · bloque : Droit de vote −0,167, Éducation −0,083, Services −0,083 | Niveau national / Niveau national · bonne (80 %) · bloque : Droit de vote −0,167, Éducation −0,083, Services −0,083 |
| Sermano | 0,00 | En deçà / Niveau national · moyenne (60 %) · bloque : Services −0,083, Revenu −0,083, Logement −0,083 | Quart supérieur / Quart supérieur · moyenne (61 %) · bloque : — | Quart supérieur / Quart supérieur · moyenne (61 %) · bloque : — |

## 6. Classe avant × classe après (vue prudente, 360 communes)

Lignes : avant (quartiles bruts, λ 0,70) ; colonnes : après, v2 (λ 0,55).

| avant \ après | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 115 | 99 | 19 | 4 | 237 |
| En deçà | 0 | 71 | 34 | 7 | 112 |
| Niveau national | 0 | 0 | 7 | 2 | 9 |
| Quart supérieur | 0 | 0 | 0 | 2 | 2 |
| total | 115 | 170 | 60 | 15 | 360 |

Lignes : avant (quartiles bruts, λ 0,70) ; colonnes : après, 2b (λ 0,55).

| avant \ après | Bien en deçà | En deçà | Niveau national | Quart supérieur | total |
|---|---|---|---|---|---|
| Bien en deçà | 115 | 99 | 19 | 4 | 237 |
| En deçà | 0 | 71 | 34 | 7 | 112 |
| Niveau national | 0 | 0 | 7 | 2 | 9 |
| Quart supérieur | 0 | 0 | 0 | 2 | 2 |
| total | 115 | 170 | 60 | 15 | 360 |

Pour distinguer l'effet des profils et seuils de celui du lambda, effectifs de la Corse (vue prudente) pour chaque configuration à plusieurs lambda :

| Configuration | λ | prudente | favorable | contrastées |
|---|---|---|---|---|
| Profils v2 (par défaut) | 0,55 | [115, 170, 60, 15] | [98, 168, 79, 15] | 33 |
| Profils v2 (par défaut) | 0,60 | [173, 155, 30, 2] | [70, 159, 129, 2] | 166 |
| Profils v2 (par défaut) | 0,65 | [196, 140, 22, 2] | [51, 168, 139, 2] | 212 |
| Profils v2 (par défaut) | 0,70 | [250, 103, 7, 0] | [24, 130, 204, 2] | 301 |
| Quartiers bruts (version précédente) | 0,55 | [107, 165, 68, 20] | [107, 165, 68, 20] | 0 |
| Quartiers bruts (version précédente) | 0,60 | [155, 156, 45, 4] | [142, 164, 50, 4] | 14 |
| Quartiers bruts (version précédente) | 0,65 | [186, 141, 31, 2] | [161, 153, 44, 2] | 34 |
| Quartiers bruts (version précédente) | 0,70 | [237, 112, 9, 2] | [144, 155, 58, 3] | 119 |
| Cho1 seulement au profil du haut | 0,55 | [115, 170, 60, 15] | [98, 168, 79, 15] | 33 |
| Cho1 seulement au profil du haut | 0,60 | [172, 155, 31, 2] | [70, 158, 130, 2] | 165 |
| Cho1 seulement au profil du haut | 0,65 | [195, 140, 23, 2] | [51, 167, 140, 2] | 211 |
| Cho1 seulement au profil du haut | 0,70 | [248, 104, 8, 0] | [24, 129, 205, 2] | 300 |

## 7. Validation

- **Trois implémentations** (numpy, Python pur sans numpy dans `tests/python/test_14_electre_tri.py`, JavaScript dans `Code/WEB/electre_tri.js`) donnent exactement les mêmes classes sur les 360 communes, pour les 17 jeux de la version précédente (clés et valeurs inchangées, vérifié par comparaison avec la référence du commit précédent) et pour 24 nouveaux jeux (v2 et 2b : plusieurs lambda, avec et sans veto, sens d'Opp2 inversé, autres q/p).

- **py-mcda** : sa classe `ElectreTri` n'accepte qu'un seuil d'indifférence, de préférence et de veto par critère, **pas de seuils propres à chaque profil**. Pour la version précédente (seuils constants), la validation directe à trois profils tient. Pour v2 et 2b, on fait tourner py-mcda une fois par profil (avec les seuils de ce profil) et on recompose les classes ; ce n'est pas une validation « native » mais elle réutilise ses calculs de concordance, de discordance et de crédibilité. Résultat :

```
v2               lambda 0.55 veto aucun  pessimiste : 360/360 identiques
v2               lambda 0.55 veto aucun  optimiste  : 360/360 identiques
v2               lambda 0.55 veto 3.0    pessimiste : 360/360 identiques
v2               lambda 0.55 veto 3.0    optimiste  : 360/360 identiques
quartiles_bruts  lambda 0.70 veto aucun  pessimiste : 360/360 identiques
quartiles_bruts  lambda 0.70 veto aucun  optimiste  : 360/360 identiques
quartiles_bruts  lambda 0.70 veto 3.0    pessimiste : 360/360 identiques
quartiles_bruts  lambda 0.70 veto 3.0    optimiste  : 360/360 identiques
cho1_haut_seul   lambda 0.55 veto aucun  pessimiste : 360/360 identiques
cho1_haut_seul   lambda 0.55 veto aucun  optimiste  : 360/360 identiques
cho1_haut_seul   lambda 0.55 veto 3.0    pessimiste : 360/360 identiques
cho1_haut_seul   lambda 0.55 veto 3.0    optimiste  : 360/360 identiques
TOTAL : 4320/4320 classes identiques
```

- **Calculs détaillés sur 3 communes** (λ = 0,55, v2) : une commune sans quartier prioritaire (Corte), Ajaccio et Bastia. Pour chaque profil b_h : c_j(a, b_h) = 1 si g_j(a) − g_j(b_h) ≥ −q_j(b_h), 0 si ≤ −p_j(b_h), linéaire entre les deux ; concordance C = Σ w_j c_j ; sans veto, σ = C ; la commune surclasse b_h si σ ≥ λ. Les valeurs sont recalculées par une fonction en Python pur et comparées au numpy (écart < 1e-12).

**Corte** (Cho1 = 0,000) : surclasse b1 → classe prudente **En deçà** (= calcul numpy, En deçà).

| Critère | Poids | Valeur | b1 : profil ; q/p ; c | b2 : profil ; q/p ; c | b3 : profil ; q/p ; c |
|---|---|---|---|---|---|
| Opp1 Éducation | 0,0833 | 3,71 | 3,283 ; 0,041/0,124 ; **1,00** | 3,531 ; 0,041/0,124 ; **1,00** | 3,804 ; 0,045/0,136 ; **0,46** |
| Opp2 Diversité sociale | 0,0833 | 0,848 | 0,638 ; 0,016/0,047 ; **1,00** | 0,732 ; 0,012/0,035 ; **1,00** | 0,803 ; 0,012/0,035 ; **1,00** |
| Opp3 Mobilité | 0,0833 | 177,63 | 184,844 ; 1,136/3,408 ; **0,00** | 193,722 ; 0,413/1,240 ; **0,00** | 196,203 ; 0,413/1,240 ; **0,00** |
| Opp4 Connectivité | 0,0833 | 96,61 | 92,747 ; 0,589/1,768 ; **1,00** | 96,821 ; 0,303/0,909 ; **1,00** | 98,639 ; 0,303/0,909 ; **0,00** |
| Cho1 Quartiers prioritaires | 0,1667 | 0,00 | -8,491 ; 0,100/0,300 ; **1,00** | -7,522 ; 0,100/0,300 ; **1,00** | 0,000 ; 0,100/0,300 ; **1,00** |
| Cho2 Droit de vote | 0,1667 | 84,97 | 97,218 ; 0,278/0,835 ; **0,00** | 99,125 ; 0,146/0,438 ; **0,00** | 100,000 ; 0,146/0,438 ; **0,00** |
| Vec1 Revenu | 0,0833 | 25631,77 | 26590,245 ; 655,404/1966,213 ; **0,77** | 30522,671 ; 655,404/1966,213 ; **0,00** | 35627,589 ; 850,820/2552,459 ; **0,00** |
| Vec2 Logement | 0,0833 | 0,362 | 0,756 ; 0,005/0,016 ; **0,00** | 0,792 ; 0,003/0,009 ; **0,00** | 0,809 ; 0,003/0,009 ; **0,00** |
| Vec3 Emploi stable | 0,0833 | 0,841 | 0,838 ; 0,005/0,016 ; **1,00** | 0,870 ; 0,004/0,013 ; **0,00** | 0,895 ; 0,004/0,013 ; **0,00** |
| Vec4 Services | 0,0833 | 500,00 | 586,000 ; 86,000/258,000 ; **1,00** | 1102,000 ; 86,000/258,000 ; **0,00** | 2276,000 ; 169,000/507,000 ; **0,00** |
| **C = σ** | 1 |  | **0,647** ≥ 0,55 | **0,417** < 0,55 | **0,288** < 0,55 |

**Ajaccio** (Cho1 = -8,662) : surclasse b1, b2 → classe prudente **Niveau national** (= calcul numpy, Niveau national).

| Critère | Poids | Valeur | b1 : profil ; q/p ; c | b2 : profil ; q/p ; c | b3 : profil ; q/p ; c |
|---|---|---|---|---|---|
| Opp1 Éducation | 0,0833 | 3,77 | 3,283 ; 0,041/0,124 ; **1,00** | 3,531 ; 0,041/0,124 ; **1,00** | 3,804 ; 0,045/0,136 ; **1,00** |
| Opp2 Diversité sociale | 0,0833 | 0,853 | 0,638 ; 0,016/0,047 ; **1,00** | 0,732 ; 0,012/0,035 ; **1,00** | 0,803 ; 0,012/0,035 ; **1,00** |
| Opp3 Mobilité | 0,0833 | 286,81 | 184,844 ; 1,136/3,408 ; **1,00** | 193,722 ; 0,413/1,240 ; **1,00** | 196,203 ; 0,413/1,240 ; **1,00** |
| Opp4 Connectivité | 0,0833 | 97,95 | 92,747 ; 0,589/1,768 ; **1,00** | 96,821 ; 0,303/0,909 ; **1,00** | 98,639 ; 0,303/0,909 ; **0,37** |
| Cho1 Quartiers prioritaires | 0,1667 | -8,66 | -8,491 ; 0,100/0,300 ; **0,65** | -7,522 ; 0,100/0,300 ; **0,00** | 0,000 ; 0,100/0,300 ; **0,00** |
| Cho2 Droit de vote | 0,1667 | 94,07 | 97,218 ; 0,278/0,835 ; **0,00** | 99,125 ; 0,146/0,438 ; **0,00** | 100,000 ; 0,146/0,438 ; **0,00** |
| Vec1 Revenu | 0,0833 | 30920,77 | 26590,245 ; 655,404/1966,213 ; **1,00** | 30522,671 ; 655,404/1966,213 ; **1,00** | 35627,589 ; 850,820/2552,459 ; **0,00** |
| Vec2 Logement | 0,0833 | 0,304 | 0,756 ; 0,005/0,016 ; **0,00** | 0,792 ; 0,003/0,009 ; **0,00** | 0,809 ; 0,003/0,009 ; **0,00** |
| Vec3 Emploi stable | 0,0833 | 0,896 | 0,838 ; 0,005/0,016 ; **1,00** | 0,870 ; 0,004/0,013 ; **1,00** | 0,895 ; 0,004/0,013 ; **1,00** |
| Vec4 Services | 0,0833 | 4799,00 | 586,000 ; 86,000/258,000 ; **1,00** | 1102,000 ; 86,000/258,000 ; **1,00** | 2276,000 ; 169,000/507,000 ; **1,00** |
| **C = σ** | 1 |  | **0,691** ≥ 0,55 | **0,583** ≥ 0,55 | **0,447** < 0,55 |

**Bastia** (Cho1 = -9,308) : surclasse b1 → classe prudente **En deçà** (= calcul numpy, En deçà).

| Critère | Poids | Valeur | b1 : profil ; q/p ; c | b2 : profil ; q/p ; c | b3 : profil ; q/p ; c |
|---|---|---|---|---|---|
| Opp1 Éducation | 0,0833 | 3,54 | 3,283 ; 0,041/0,124 ; **1,00** | 3,531 ; 0,041/0,124 ; **1,00** | 3,804 ; 0,045/0,136 ; **0,00** |
| Opp2 Diversité sociale | 0,0833 | 0,858 | 0,638 ; 0,016/0,047 ; **1,00** | 0,732 ; 0,012/0,035 ; **1,00** | 0,803 ; 0,012/0,035 ; **1,00** |
| Opp3 Mobilité | 0,0833 | 280,28 | 184,844 ; 1,136/3,408 ; **1,00** | 193,722 ; 0,413/1,240 ; **1,00** | 196,203 ; 0,413/1,240 ; **1,00** |
| Opp4 Connectivité | 0,0833 | 95,61 | 92,747 ; 0,589/1,768 ; **1,00** | 96,821 ; 0,303/0,909 ; **0,00** | 98,639 ; 0,303/0,909 ; **0,00** |
| Cho1 Quartiers prioritaires | 0,1667 | -9,31 | -8,491 ; 0,100/0,300 ; **0,00** | -7,522 ; 0,100/0,300 ; **0,00** | 0,000 ; 0,100/0,300 ; **0,00** |
| Cho2 Droit de vote | 0,1667 | 90,76 | 97,218 ; 0,278/0,835 ; **0,00** | 99,125 ; 0,146/0,438 ; **0,00** | 100,000 ; 0,146/0,438 ; **0,00** |
| Vec1 Revenu | 0,0833 | 27282,54 | 26590,245 ; 655,404/1966,213 ; **1,00** | 30522,671 ; 655,404/1966,213 ; **0,00** | 35627,589 ; 850,820/2552,459 ; **0,00** |
| Vec2 Logement | 0,0833 | 0,303 | 0,756 ; 0,005/0,016 ; **0,00** | 0,792 ; 0,003/0,009 ; **0,00** | 0,809 ; 0,003/0,009 ; **0,00** |
| Vec3 Emploi stable | 0,0833 | 0,844 | 0,838 ; 0,005/0,016 ; **1,00** | 0,870 ; 0,004/0,013 ; **0,00** | 0,895 ; 0,004/0,013 ; **0,00** |
| Vec4 Services | 0,0833 | 4498,00 | 586,000 ; 86,000/258,000 ; **1,00** | 1102,000 ; 86,000/258,000 ; **1,00** | 2276,000 ; 169,000/507,000 ; **1,00** |
| **C = σ** | 1 |  | **0,583** ≥ 0,55 | **0,333** < 0,55 | **0,250** < 0,55 |

## 8. Résumé

**Ce qui a changé**

- Les profils respectent maintenant la condition de séparation du guide (la version précédente la violait pour Cho1 et Opp3, et était à la limite pour d'autres). Les seuils q et p dépendent du profil ; 9 critères sur 10 ont un p ou un q modifié, Cho1 change de profils (terciles des communes avec quartier prioritaire, puis 0).
- Cho1 n'est plus un veto « tout ou rien », mais **à lambda égal (0,70) cela ne suffit pas à faire sortir Ajaccio de la classe la plus basse en vue prudente** : sa valeur (-8,66) est sous le profil b1 de Cho1 (-8,49), elle ne passe aucune frontière sur ce critère. Ce qui la fait monter dans la configuration v2 par défaut, c'est surtout le lambda de 0,55 : Ajaccio passe de « Bien en deçà » à « Niveau national » en vue prudente, Bastia de « Bien en deçà » à « En deçà », Porto-Vecchio de « Bien en deçà » à « Niveau national ».
- Le lambda par défaut passe de 0,70 à **0,55** (règle appliquée) et la Corse en vue prudente de [237, 112, 9, 2] à **[115, 170, 60, 15]** (France : 6,2 / 27,5 / 38,3 / 28,0 %).

**Ce qui est robuste**

- Les trois implémentations concordent sur les 360 communes pour l'ancienne et la nouvelle configuration ; les propriétés (pessimiste ≤ optimiste, monotonie en lambda, le veto ne relève jamais une classe, ordre et séparation) sont testées.
- La variante 2b (Cho1 seulement au profil du haut) donne presque les mêmes classes que v2 : 360 communes sur 360 ont la même classe prudente, et la répartition nationale est identique à 0,3 point près. Elles ne diffèrent que sur les communes françaises à quartier prioritaire (classe basse : 49 % en v2, 36 % en 2b) et sur la fiabilité de quelques communes corses (Ajaccio : 51 % en v2, 86 % en 2b).
- Corrélation de rang avec l'indice : 0,693 (v2), 0,711 (quartiles bruts), 0,693 (2b). Fiabilité médiane : 0,70 (v2), 0,76 (quartiles bruts).

**Ce qui reste à décider**

- **Le lambda.** La règle donne 0,55, au bas de la grille : avec des seuils propres à chaque profil les profils sont mieux séparés, donc beaucoup plus de communes deviennent incomparables dès que lambda dépasse 0,55 (4,5 % à 0,55, 24 % à 0,60). Une valeur plus haute (0,60 ou 0,65) donne des classes basses plus fournies mais bien plus de profils contrastés ; c'est à vous de valider.
- **Le veto.** Avec seuils par profil et veto à 3 écarts interquartiles, 35 % de la France tombe en classe basse quel que soit lambda : le veto reste désactivé par défaut.
- **v2 ou 2b.** Les deux écartent le veto caché ; 2b est plus radicale (Cho1 ne compte qu'au profil du haut) et ne change presque rien au niveau national.
- **Le poids de Cho1** (1/6, deux fois les autres) n'a pas été touché.
- **La population de calibrage** (34 689 communes) a baissé de 38 communes depuis la mise à jour d'Opp2.

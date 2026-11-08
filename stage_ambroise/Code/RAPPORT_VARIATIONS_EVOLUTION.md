# Pourquoi l'indice varie entre 2016 et 2021 : décomposition des variations

Rapport du 8 novembre 2026, recalculé sur la série actuelle de l'onglet Évolution : Cho2 = Français de 18 ans et plus ÷ population de 16 ans et plus (guide BRRISE 2020), Opp2 = moyenne des diversités de nuit et de jour (plus diversifié = mieux). Il remplace la version du 19 octobre 2026, calculée avec l'ancien Cho2 (100 − étrangers de 18 ans et plus) et l'ancien Opp2 (diversité de nuit seule, sens inverse). Objet : savoir si l'indice comparable est **cohérent**, en expliquant d'où viennent ses variations. Rien n'est modifié dans l'indice : c'est une analyse de la série existante (10 indicateurs, 360 communes). Chiffres produits par `analyses/variations_evolution/calculer_variations.py` (sortie `chiffres.json`), texte par `rediger_rapport.py`.

## En bref

- **La hausse moyenne de l'indice (2,54 → 3,40, soit +0,86) vient pour 62 % d'Opp4**, la connectivité : effet moyen +0,53 point d'indice. La 4G (au moins un opérateur : 74,5 % → 99,7 % en moyenne des communes), le débit de 30 Mbit/s (8,2 % → 31,3 %) et la fibre (0,2 % → 12,9 %) progressent partout. Opp1 (niveau de diplôme, +0,15) et Vec1 (revenu fiscal moyen, +0,09, en euros courants) suivent de loin.
- **223 communes progressent de plus de 0,5 point, 117 restent à moins de 0,5 point, 20 reculent de plus de 0,5 point.**
- **Les écarts entre communes viennent surtout de trois indicateurs :** Opp4 (42 % de la variance des variations), Opp3 (28 %), Cho2 (14 %). Le drapeau « transports en commun » d'Opp3 repose sur une personne dans la plupart des petites communes ; Cho2 ne bouge pas en moyenne (93,65 → 93,56) mais pèse dans les écarts entre communes, moins qu'avec l'ancienne définition (24 % de la variance en octobre).
- **Opp4 rebat les cartes du classement :** sa corrélation entre 2016 et 2021 n'est que de 0,26. La 4G rattrape dans les petites communes (sous 50 % dans 90 communes en 2017, aucune en 2021) et le débit comme la fibre progressent surtout dans les bourgs et les villes.
- **Le bruit des petits effectifs reste présent** : corrélation de l'indice entre 2016 et 2021 de 0,94 pour les communes de 1 000 habitants et plus, de 0,45 sous 100 habitants ; écart-type de la variation de l'indice : 1,03 point sous 100 habitants, 0,93 de 100 à 999, 0,81 à partir de 1 000.
- **Verdict de cohérence :** la série est cohérente pour les communes d'au moins 1 000 habitants et pour les EPCI. Pour les communes de moins de 100 habitants, une évolution individuelle ne dit presque rien. Aucune erreur de calcul n'a été trouvée : les scores recalculés par le script sont ceux du fichier (écart maximal inférieur à 10⁻¹⁴).

## Méthode

Pour chaque commune, j'isole l'effet de chaque indicateur par un calcul « toutes choses égales par ailleurs » : je garde sa valeur de 2016, je laisse les autres indicateurs à leur valeur de 2021, je recalcule l'indice 2021 avec la même échelle (mêmes bornes, mêmes p_k, même passage à 0-10), et la différence est l'effet de cet indicateur (en points d'indice sur 10). L'indice n'est pas additif : la somme des dix effets s'écarte de la variation d'une « interaction » dont la moyenne est de −0,03 point. La part de variance est la covariance entre l'effet d'un indicateur et la variation totale, divisée par la variance de la variation.

## 1. Pourquoi la moyenne monte de +0,86

| Dimension (0-10) | 2016 | 2021 | Variation |
|---|---|---|---|
| Opp (opportunités) | 4,98 | 5,81 | **+0,83** |
| Cho (choix) | 8,42 | 8,39 | **−0,02** |
| Vec (vécu) | 3,88 | 4,31 | **+0,44** |
| Indice OppChoVec | 2,54 | 3,40 | **+0,86** |

| Indicateur | Moyenne 2016 → 2021 | Variation moyenne (échelle 0-1) | Communes en hausse / en baisse | Effet moyen sur l'indice |
|---|---|---|---|---|
| Opp4 connectivité (4G, débit, fibre, %) | 27,7 → 48,0 | +0,203 | 235 / 26 | **+0,53** |
| Opp1 niveau de diplôme (1-4) | 2,295 → 2,408 | +0,060 | 213 / 46 | **+0,15** |
| Vec1 revenu fiscal moyen (€) | 20 029 → 22 817 | +0,047 | 266 / 23 | +0,09 |
| Vec3 stabilité de l'emploi | 0,821 → 0,842 | +0,033 | 183 / 72 | +0,07 |
| Opp2 diversité sociale (nuit et jour, 0-1) | 0,696 → 0,706 | +0,013 | 136 / 109 | +0,04 |
| Vec2 logement | 0,691 → 0,698 | +0,013 | 126 / 91 | +0,02 |
| Cho2 Français 18+ / population 16+ (%) | 93,65 → 93,56 | −0,003 | 108 / 118 | −0,01 |
| Opp3 mobilité | 136,27 → 136,25 | 0,000 | 88 / 60 | 0,00 |
| Vec4 services à 20 min | 304 → 303 | 0,000 | 11 / 9 | 0,00 |
| Cho1 quartiers prioritaires (−log) | −0,07 → −0,07 | 0,000 | 1 / 0 | 0,00 |

(« en hausse / en baisse » : variation de plus de 0,02 sur l'échelle 0-1.)

- **Opp4 monte dans 235 communes sur 360.** C'est la moyenne de trois composantes qui progressent toutes. Deux réserves : le débit change de producteur entre les deux dates (Agence du numérique puis ARCEP, base de locaux modifiée en 2020), et la 4G de 2016 s'appuie sur des cartes de mars 2017.
- **Vec1** (revenu fiscal moyen par foyer, euros courants) monte dans 266 communes : une hausse générale, non corrigée de l'inflation. Son effet sur l'indice reste modeste (+0,09) parce que son échelle est très étendue (7 325 à 66 166 euros).
- **Sensibilité à l'inflation** (Vec1 2021 divisé par 1 + x, le reste et l'échelle inchangés) :

| Hypothèse | Variation moyenne de l'indice | Variation moyenne de Vec | Communes en progression / en recul de plus de 0,5 point |
|---|---|---|---|
| Sans correction (série actuelle) | +0,86 | +0,44 | 223 / 20 |
| Inflation de 4 % | +0,83 | +0,37 | 219 / 22 |
| Inflation de 6 % | +0,82 | +0,33 | 217 / 22 |
| Inflation de 8 % | +0,80 | +0,30 | 217 / 22 |

Le chiffre de +6 % repose sur des moyennes annuelles de l'INSEE dont une (2018) n'est pas confirmée. Corriger l'inflation réduirait la hausse de Vec, mais peu l'indice complet.

- **Opp1** augmente dans 213 communes : le niveau de diplôme des 18 ans et plus monte, ce qui est attendu.
- **Opp2** (diversité sociale) monte légèrement en moyenne : diversité de nuit 0,813 → 0,825, de jour 0,579 → 0,586 ; 136 communes montent et 109 baissent.
- **Cho1, Cho2, Opp3, Vec4** : variations moyennes nulles ou très faibles. Cho1 et Vec4 ne bougent presque pas (trois communes ont un quartier prioritaire, et les équipements à 20 minutes sont presque stables). Les changements individuels de Cho2 et d'Opp3 sont de signes opposés et se compensent.

## 2. Pourquoi les communes diffèrent entre elles

Part de la variance de la variation de l'indice, par indicateur :

| Indicateur | Part de la variance | Écart-type de son effet (points d'indice) |
|---|---|---|
| **Opp4** | **42 %** | 0,61 |
| **Opp3** | **28 %** | 0,53 |
| **Cho2** | **14 %** | 0,36 |
| Vec3 | 7 % | 0,24 |
| Opp2 | 7 % | 0,23 |
| Opp1 | 7 % | 0,25 |
| Vec2 | 2 % | 0,14 |
| Vec1 | 2 % | 0,14 |
| Cho1 | 0 % | 0,00 |
| Vec4 | 0 % | 0,02 |
| interaction | −9 % |  |

### Opp4 : un progrès réel, très inégal entre communes

Moyennes par classe de taille (population 2021), en % :

| Habitants (2021) | 4G 2016 → 2021 | Débit 30 Mbit/s 2016 → 2021 | Fibre 2016 → 2021 |
|---|---|---|---|
| moins de 100 | 58 → 100 | 0 → 23 | 0 → 4 |
| 100 à 999 | 78 → 100 | 9 → 29 | 0 → 8 |
| 1 000 et plus | 99 → 100 | 25 → 56 | 1 → 46 |

La 4G rattrape surtout dans les petites communes, alors que le débit et la fibre progressent surtout dans les communes les plus peuplées. D'où une corrélation de seulement 0,26 entre les deux dates pour Opp4. Une variation de 10 % de l'étendue d'un indicateur d'Opp déplace l'indice de 0,27 point en moyenne.

### Cho2 : une part des écarts plus faible qu'en octobre, un indicateur toujours sensible

Avec la nouvelle définition, Cho2 explique 14 % de la variance des variations, contre 24 % avec l'ancienne. Il reste sensible et bruité dans les petites communes :

- **Une dimension presque réduite à Cho2.** Cho1 ne change que pour 3 communes. Variation de 10 % de l'étendue d'un indicateur : **+0,37 point d'indice pour Cho2**, contre 0,27 pour un indicateur d'Opp et 0,20 pour un indicateur de Vec.
- **Une étendue étroite :** Cho2 varie de 71,7 à 100,0 %, donc **1 point de pourcentage de Cho2 déplace l'indice de 0,13 point**.
- **Des petits effectifs.** Écart-type de la variation de Cho2 : 4,1 points sous 100 habitants, 2,4 de 100 à 999, 1,7 à partir de 1 000. Les étrangers de 18 à 24 ans sont estimés selon la structure d'âge de la commune (et non plus avec un facteur de 0,7) ; l'estimation reste dans l'encadrement exact tiré des tables NAT1 et POP1B, et le plafond à 100 % ne sert jamais (tests automatiques).
- **Aucune tendance de fond :** 108 communes montent et 118 baissent ; la part d'étrangers parmi les 18 ans et plus, pour toute la Corse, est de 8,76 % en 2016 et de 8,77 % en 2021.

### Le drapeau « transports en commun » d'Opp3

Il vaut ±100 points d'Opp3 et change de statut pour 78 communes ; 42 le perdent (−1,11 point d'indice en moyenne) et 36 le gagnent (+1,12). Voir `RAPPORT_AUDIT_EVOLUTION` pour le détail et la variante « robuste ».

### Par taille de commune

| Habitants (2021) | Communes | Variation moyenne de l'indice | Écart-type | Corrélation 2016-2021 de l'indice | Part de variance d'Opp4 | Part de variance de Cho2 |
|---|---|---|---|---|---|---|
| moins de 100 | 121 | +0,86 | 1,03 | 0,45 | 28 % | 24 % |
| 100 à 999 | 183 | +0,72 | 0,93 | 0,63 | 41 % | 9 % |
| 1 000 et plus | 56 | +1,30 | 0,81 | 0,94 | 83 % | 3 % |

Corrélation 2016-2021 par indicateur (toutes communes) : Cho1 1,00, Vec4 1,00, Vec2 0,89, Opp2 0,87, Cho2 0,84, Vec1 0,80, Opp1 0,74, Opp3 0,61, Vec3 0,33, Opp4 0,26.

## 3. Les plus grandes communes : une lecture plus fiable

| Commune | Habitants 2021 | Indice 2016 → 2021 | Variation | Ce qui l'explique (points d'indice) |
|---|---|---|---|---|
| Ajaccio | 73 822 | 3,89 → 5,24 | **+1,34** | Opp4 +0,79, Opp1 +0,29, Vec1 +0,14 |
| Bastia | 48 768 | 2,47 → 3,81 | **+1,34** | Opp4 +1,02, Opp1 +0,21, Vec1 +0,14 |
| Porto-Vecchio | 11 229 | 1,98 → 3,37 | **+1,40** | Opp4 +0,61, Opp1 +0,29, Cho2 +0,21 |
| Borgo | 9 678 | 4,71 → 6,51 | **+1,80** | Opp4 +1,60, Opp1 +0,23, Cho2 −0,17 |
| Biguglia | 7 654 | 6,16 → 8,34 | **+2,19** | Opp4 +2,08, Vec1 +0,09, Vec4 −0,06 |
| Corte | 7 654 | 2,92 → 4,15 | **+1,23** | Opp4 +1,14, Cho2 −0,11, Vec3 +0,10 |
| Lucciana | 6 091 | 4,13 → 5,65 | **+1,53** | Opp4 +1,07, Opp1 +0,48, Cho2 −0,13 |
| Furiani | 6 032 | 6,12 → 7,85 | **+1,73** | Opp4 +1,88, Vec3 +0,19, Vec2 −0,15 |

## 4. Par EPCI (pro rata de la population de chaque année)

À l'échelle des EPCI, le bruit disparaît largement : 19 EPCI sur 19 progressent. Scores des dimensions sur la même échelle 0-10 que les communes, comme dans l'onglet.

| EPCI | Indice 2016 → 2021 | Variation | Opp | Cho | Vec |
|---|---|---|---|---|---|
| CC de Marana-Golo | 4,81 → 6,57 | +1,75 | +1,5 | −0,2 | +0,2 |
| CC du Sartenais Valinco Taravo | 1,81 → 3,46 | +1,65 | +1,4 | +0,5 | +0,5 |
| CC Celavu-Prunelli | 5,01 → 6,60 | +1,59 | +1,1 | −0,1 | +0,7 |
| CA de Bastia | 2,97 → 4,42 | +1,46 | +1,3 | −0,3 | +0,4 |
| CC de la Castagniccia-Casinca | 2,88 → 4,32 | +1,44 | +1,2 | 0,0 | +0,5 |
| CA du Pays Ajaccien | 4,05 → 5,46 | +1,40 | +0,9 | +0,1 | +0,5 |
| CC de la Costa Verde | 2,46 → 3,78 | +1,32 | +1,2 | 0,0 | +0,5 |
| CC de la Pieve de l'Ornano et du Taravo | 4,06 → 5,37 | +1,30 | +1,2 | −0,1 | +0,3 |
| CC du Sud Corse | 2,24 → 3,51 | +1,27 | +0,7 | +0,8 | +0,6 |
| CC de l'Ile-Rousse - Balagne | 2,72 → 3,96 | +1,24 | +1,1 | −0,1 | +0,4 |
| CC du Centre Corse | 2,82 → 3,92 | +1,09 | +1,0 | −0,2 | +0,5 |
| CC de l'Alta Rocca | 2,46 → 3,05 | +0,60 | +0,3 | 0,0 | +0,8 |
| CC Spelunca-Liamone | 2,63 → 3,21 | +0,58 | +0,5 | −0,1 | +0,5 |
| CC de Fium'Orbu Castellu | 2,22 → 2,70 | +0,48 | +0,4 | −0,1 | +0,6 |
| CC Pasquale Paoli | 2,61 → 3,08 | +0,47 | +0,4 | 0,0 | +0,3 |
| CC Nebbiu - Conca d'Oro | 3,38 → 3,81 | +0,44 | +0,2 | 0,0 | +0,6 |
| CC du Cap Corse | 3,46 → 3,89 | +0,43 | +0,2 | +0,1 | +0,4 |
| CC de Calvi Balagne | 1,75 → 2,03 | +0,28 | 0,0 | +0,2 | +0,5 |
| CC de l'Oriente | 1,55 → 1,69 | +0,14 | 0,0 | −0,1 | +0,4 |

12 EPCI sur 19 ont une dimension Cho en baisse, de 0,3 point au plus. Les différences d'Opp entre EPCI reflètent le rattrapage en connectivité.

## 5. Contrôles de cohérence

| Contrôle | Résultat |
|---|---|
| Les populations utilisées sont celles du recensement | égales à la population municipale officielle pour les 360 communes, aux deux dates (test automatique) |
| Aucune variation due à un changement de géographie | 360 communes aux mêmes codes dans tous les fichiers ; Vec1 provient de l'IRCOM (11 communes sous secret statistique en 2016, 12 en 2021, valeur du département) |
| L'évolution de l'indice suit-elle la croissance démographique ? | non, et c'est normal : corrélation de 0,18 pour les 125 communes de 300 habitants et plus (population de la Corse : +5,2 %) |
| Stabilité du classement des communes entre les deux dates | corrélation de l'indice 0,77 en général (0,94 pour les communes d'au moins 1 000 habitants) |
| Recalcul indépendant des scores | identique au fichier (script de ce rapport et tests automatiques : p_k de Betti, échelle 0-10, seuils de Jenks) |
| Cohérence de Vec1, Opp4, Cho1, Cho2 et Vec4 avec leurs fichiers sources | tests automatiques sur chaque composante |

## 6. Ce qui reste incertain

- **Opp4** : la 4G de 2016 vient de cartes de mars 2017, le débit et la fibre changent de producteur (rupture de la base de locaux en 2020). Détail dans `RAPPORT_SOURCES_2016_2021_PAR_INDICATEUR`.
- **Corriger Vec1 de l'inflation** : le chiffre de +6 % repose sur des moyennes annuelles de l'INSEE dont une (2018) n'est pas confirmée.
- **Vec3** est l'un des indicateurs les plus instables (corrélation 0,33 entre les deux dates) : estimations sur de petits effectifs d'actifs.
- **Opp1** n'a que 4 niveaux de diplôme en 2016 : la hausse est mesurée sur une échelle grossière.
- **Opp2** de jour repose sur le fichier détail « Mobilités professionnelles » (échantillon pondéré), bruité dans les petites communes.
- **Cho1** est calculé sur la géographie des quartiers prioritaires de 2015 aux deux dates, avec des populations de 2013 et 2018 : il ne se compare pas au Cho1 de l'appli (géographie 2024).
- Les EPCI utilisent la population de chaque année : une commune qui grossit pèse plus en 2021 qu'en 2016.

## Fichiers

Calcul : `serie_temporelle.json` (série standard), `analyses/variations_evolution/calculer_variations.py` et `chiffres.json`. Rapports liés : `RAPPORT_AUDIT_EVOLUTION` (écarts aberrants), `RAPPORT_DONNEES_SERIE_TEMPORELLE` (sources 2016 et 2021), `RAPPORT_SOURCES_2016_2021_PAR_INDICATEUR` (sources et différences variable par variable).

# Provenances retrouvées (6 novembre 2026)

Trois données de l'outil n'avaient pas de source consignée. Ce document dit ce qui a été retrouvé, comment, et avec quelle certitude.

## Réseau routier

| Point | Constat | Certitude |
|---|---|---|
| Fichier d'origine | `reseau-routier-de-corse@oddc-datacorsica.zip`, téléchargé le 22/11/2025 depuis le portail de la Collectivité de Corse (data.corsica). Trouvé dans `C:/Users/comiti_g/Downloads`. | Élevée : ses 7 002 identifiants `gml_id` couvrent tous ceux de `routes_toutes.geojson`. Le fichier compte 7 021 tronçons ; `creer_routes_par_type.py` retire ceux en mer. |
| Producteur | La page du jeu de données sur data.corsica indique « IGN », cartographie « réalisée dans le cadre de la BD Corse », dernière mise à jour le 13 février 2008. | Élevée pour ce que dit la page (consultée le 06/11/2026). |
| Produit exact de l'IGN | Non établi. La page ne cite ni BD CARTO ni BD TOPO. Les attributs (`vocation`, `class_adm`, `num_route`…) ressemblent à ceux de la BD CARTO, mais c'est une ressemblance, pas une preuve. | Faible : à ne pas citer comme BD CARTO sans confirmation. |
| Licence | Non indiquée dans ce qu'a renvoyé la page. | Inconnue. |

**Conséquence** : ce réseau peut dater de 2008 ou d'avant. Il ne sert que de fond de carte et n'entre dans aucun calcul : Vec4 utilise un réseau OpenStreetMap distinct.

**Citation retenue (décision du 8 novembre 2026)** : « IGN, BD Corse, diffusé par data.corsica, mise à jour du 13 février 2008 ; fond de carte uniquement ». Elle figure dans l'infobulle ⓘ de la section « Affichage des routes » et sur la ligne « routes » des légendes.

## Points de départ de Vec4 (`communes_corse_coordonnees.csv`)

| Point | Constat | Certitude |
|---|---|---|
| Origine | Champ `centre` de l'API Découpage administratif (`https://geo.api.gouv.fr/communes/{code}?fields=centre`). | Élevée : script `temps_acces_services.py` retrouvé (`Code/Archive/Python/Scripts_obsoletes/`, copies du stage dans `C:/These/outil_visu_lebon` et `C:/These/Données2/visualisation_*`), qui appelle cette API et écrit ce fichier. |
| Contrôle | Comparaison du fichier à l'API le 06/11/2026 : 359 communes identiques, 1 écart de 20 m (Olmo). Contre la position de la mairie donnée par la même API : écart médian de 1,5 km, jusqu'à 9,4 km. | Élevée : le point est bien le « centre », pas la mairie. |
| Date | Fichier daté du 05/11/2025 dans les copies du stage. Cette date peut être celle d'une copie. | Moyenne. |
| Sens du « centre » | L'API le donne comme un point par commune ; sa méthode de calcul n'a pas été vérifiée. Il n'est pas forcément dans le village, et le temps de trajet part de ce point. | À vérifier avant de le décrire comme un centroïde. |

## Densité entrepreneuriale (`densite_entrepreneuriale.json`)

| Point | Constat | Certitude |
|---|---|---|
| Formule | Unités légales 2023 ÷ population municipale 2023 × 1 000, arrondi à 2 décimales. | Élevée : recalcul exact (écart < 0,005) pour les 360 communes, rapprochées par code INSEE ; les 10 densités nulles correspondent à 0 unité légale. |
| Numérateur | `entreprises_par_commune.csv` (`C:/Users/comiti_g/Downloads`, 18/05/2026), en-tête « Insee - Statistiques locales », colonne « Unités légales (en nombre) 2023 ». | Élevée. |
| Dénominateur | Population municipale 2023 (`pop_annee.2023` de `WEB/epci_agregation.json`). Le script qui a produit le JSON n'a pas été retrouvé. | Élevée sur la valeur, le fichier lu à l'époque reste inconnu. |

**Ne pas écrire « entreprises »** sans préciser : une unité légale n'est pas exactement une entreprise, et l'appli l'écrit désormais « unités légales pour 1 000 habitants » (décision du 8 novembre 2026 ; auparavant « entr./1000 hab. »). L'onglet Corrélation qui lit ce fichier est masqué dans la version de la thèse.

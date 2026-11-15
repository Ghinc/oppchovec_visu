"""
Recalcule Opp3 seul dans la série 2016-2021 (WEB/serie_temporelle.json) avec la définition de l'article (v + g + h) / 3, sans relancer les neuf autres indicateurs dont les sources
(dossier 2016/ + 2021/ de construire_serie_temporelle.py) ne sont plus sur le disque. Retire la variante « robuste » (serie_temporelle_robuste.json), qui ne différait que par le
seuil du drapeau d'usage des transports en commun, disparu de l'indicateur.

1. Contrôle : assembler() de construire_serie_temporelle.py, rejoué sur les indicateurs et composantes du fichier, doit redonner le fichier à l'identique (sans la clé
   « opp3_seuil_transports », retirée avec la variante robuste).
2. Remplace Opp3 et ses composantes de chaque année (indicateur_mobilite : part des ménages avec voiture de l'année, déjà dans le fichier ; g = arrêts de 2026 ; h = 3 villes),
   puis rejoue assembler() : normalisation sur les deux années, p_k de Betti, indice, passage sur 10, seuils de Jenks.

Usage (depuis stage_ambroise/Code/Python/) :
    python recalculer_opp3_serie.py
"""

import json
import sys

import pandas as pd

import construire_serie_temporelle as S
from recalculer_cho2_serie import relire

ROBUSTE = S.SORTIE.parent / "serie_temporelle_robuste.json"


def main():
    actuel = json.loads(S.SORTIE.read_text(encoding="utf-8"))
    if "part_voiture" not in next(iter(actuel["communes"].values()))[str(S.ANNEES[0])]["composantes"]["Opp3"]:
        sys.exit("composante part_voiture absente : arrêt.")
    if actuel.pop("opp3_seuil_transports", 0) != 0:
        sys.exit("le fichier principal n'a pas le seuil 0 : arrêt.")
    noms, brut, estimees, comp = relire(actuel)
    if json.dumps(S.assembler(noms, brut, estimees, comp), sort_keys=True) != json.dumps(actuel, sort_keys=True):
        sys.exit("assembler() ne redonne pas le fichier actuel : arrêt.")
    for an in S.ANNEES:
        v = pd.Series(comp[an]["Opp3"]["part_voiture"].astype(float))
        valeur, composantes = S.indicateur_mobilite(v)
        brut[an]["Opp3"] = valeur.reindex(brut[an].index)
        comp[an]["Opp3"] = composantes.reindex(brut[an].index)
    nouveau = S.assembler(noms, brut, estimees, comp)
    S.SORTIE.write_text(json.dumps(nouveau, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{S.SORTIE.name} : contrôle OK, Opp3 remplacé ; p_k {({k: round(v, 3) for k, v in nouveau['p_k_betti'].items()})}")
    if ROBUSTE.exists():
        ROBUSTE.unlink()
        print(f"{ROBUSTE.name} supprimé (variante robuste retirée)")


if __name__ == "__main__":
    main()

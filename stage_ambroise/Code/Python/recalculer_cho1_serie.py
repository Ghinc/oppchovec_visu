"""
Recalcule Cho1 seul dans la série 2016-2021 (WEB/serie_temporelle.json ; la variante robuste a été retirée en novembre 2026) avec la définition exp(- part de la population en QPV),
sans relancer les neuf autres indicateurs dont les sources (dossier 2016/ + 2021/ de construire_serie_temporelle.py) ne sont plus sur le disque.

1. Contrôle : assembler() de construire_serie_temporelle.py, rejoué sur les indicateurs et composantes du fichier, doit redonner le fichier à l'identique.
2. Remplace Cho1 et ses composantes de chaque année (indicateur_qpv : Données/qpv2015_population.json, population en QPV et population municipale de la même année),
   puis rejoue assembler() : normalisation sur les deux années, p_k de Betti, indice, passage sur 10, seuils de Jenks.

Usage (depuis stage_ambroise/Code/Python/) :
    python recalculer_cho1_serie.py
"""

import json
import sys

import construire_serie_temporelle as S
from recalculer_cho2_serie import relire


def main():
    for chemin in (S.SORTIE,):
        actuel = json.loads(chemin.read_text(encoding="utf-8"))
        noms, brut, estimees, comp = relire(actuel)
        if json.dumps(S.assembler(noms, brut, estimees, comp), sort_keys=True) != json.dumps(actuel, sort_keys=True):
            sys.exit(f"{chemin.name} : assembler() ne redonne pas le fichier actuel : arrêt.")
        for an in S.ANNEES:
            codes = list(brut[an].index)
            valeur, composantes = S.indicateur_qpv(codes, an)
            brut[an]["Cho1"] = valeur
            comp[an]["Cho1"] = composantes
        nouveau = S.assembler(noms, brut, estimees, comp)
        chemin.write_text(json.dumps(nouveau, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{chemin.name} : contrôle OK, Cho1 remplacé ; p_k {({k: round(v, 3) for k, v in nouveau['p_k_betti'].items()})}")


if __name__ == "__main__":
    main()

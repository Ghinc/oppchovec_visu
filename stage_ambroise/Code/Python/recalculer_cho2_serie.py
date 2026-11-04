"""
Recalcule Cho2 seul dans la série 2016-2021 (WEB/serie_temporelle.json et serie_temporelle_robuste.json), sans relancer les neuf autres indicateurs
dont les sources (dossier 2016/ + 2021/ de construire_serie_temporelle.py) ne sont plus sur le disque.

1. Contrôle : assembler() de construire_serie_temporelle.py, rejoué sur les indicateurs et composantes du fichier, doit redonner le fichier à l'identique.
2. Remplace Cho2 et ses composantes de chaque année (indicateur_nationalite, tables POP1B et NAT1 de l'année), puis rejoue assembler() :
   normalisation sur les deux années, p_k de Betti, indice, passage sur 10, seuils de Jenks.

Usage (depuis stage_ambroise/Code/Python/) :
    python recalculer_cho2_serie.py "C:/These/Données2/serie_cho2_sources"
Le dossier contient 2016/ et 2021/ avec les tables POP1B et NAT1 de l'année (voir son LISEZ_MOI.md).
"""

import json
import sys
from pathlib import Path

import pandas as pd

import construire_serie_temporelle as S


def relire(d):
    """Fichier de la série -> arguments d'assembler()."""
    noms = {v["code"]: n for n, v in d["communes"].items()}
    a0 = str(S.ANNEES[0])
    cles = list(next(iter(d["communes"].values()))[a0]["composantes"])
    brut = {an: pd.DataFrame({v["code"]: v[str(an)]["indicateurs"] for v in d["communes"].values()}).T[S.INDICATEURS] for an in S.ANNEES}
    estimees = {an: pd.Series({v["code"]: v[str(an)]["vec1_departementale"] for v in d["communes"].values()}) for an in S.ANNEES}
    comp = {an: {k: pd.DataFrame({v["code"]: v[str(an)]["composantes"][k] for v in d["communes"].values()}).T for k in cles} for an in S.ANNEES}
    return noms, brut, estimees, comp


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    cho2 = {an: S.indicateur_nationalite(source / str(an)) for an in S.ANNEES}
    for chemin, seuil in ((S.SORTIE, 0), (S.SORTIE_ROBUSTE, S.SEUIL_TRANSPORTS_ROBUSTE)):
        actuel = json.loads(chemin.read_text(encoding="utf-8"))
        if actuel["opp3_seuil_transports"] != seuil:
            sys.exit(f"{chemin.name} : seuil transports {actuel['opp3_seuil_transports']} au lieu de {seuil}")
        noms, brut, estimees, comp = relire(actuel)
        if json.dumps(S.assembler(noms, brut, estimees, comp, seuil), sort_keys=True) != json.dumps(actuel, sort_keys=True):
            sys.exit(f"{chemin.name} : assembler() ne redonne pas le fichier actuel : arrêt.")
        for an in S.ANNEES:
            valeur, composantes = cho2[an]
            if set(valeur.index) != set(noms):
                sys.exit(f"{an} : communes différentes de la série")
            brut[an]["Cho2"] = valeur.reindex(brut[an].index)
            comp[an]["Cho2"] = composantes.reindex(brut[an].index)
        nouveau = S.assembler(noms, brut, estimees, comp, seuil)
        chemin.write_text(json.dumps(nouveau, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{chemin.name} : contrôle OK, Cho2 remplacé ; p_k {({k: round(v, 3) for k, v in nouveau['p_k_betti'].items()})}")


if __name__ == "__main__":
    main()

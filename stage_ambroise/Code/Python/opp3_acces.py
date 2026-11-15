"""Opp3 selon l'article European Planning Studies (tableau 1) : Opp3 = (v + g + h) / 3.

  v = part (0-1) des ménages qui ont au moins une voiture (INSEE, recensement, base Logement) ;
  g = 1 si la commune a au moins un accès à un réseau de transport en commun (train, car), 0 sinon ;
  h = 1 si la commune a un réseau de transport en commun régulier par le bus, 0 sinon.

Corse : g vient de Données/opp3_acces_corse.json (construire_opp3_acces.py : arrêts des cars interurbains 2A et 2B, gares desservies des chemins de fer de la Corse) ;
h = 1 pour Ajaccio, Bastia, Porto-Vecchio et L'Île-Rousse (réseaux de bus urbains réguliers Muvitarra, Via Bastia, A Citadina, A Balanina ; liste de la doctorante).

France (repères nationaux d'ELECTRE TRI, `g_france`) : l'export des arrêts ne donne pas le mode de chaque ligne ; g = au moins un arrêt d'un flux local qui n'est pas un réseau urbain
(titre du jeu de données ne commençant pas par « Réseau urbain » / « Réseaux urbains » ; flux scolaires, saisonniers, maritimes, aériens et autocars longue distance exclus comme dans
diagnostic_arrets.py). Les agrégats régionaux, qui mêlent réseaux urbains, interurbains et TER, comptent pour g. h n'est pas mesuré hors de Corse (0), comme l'ancien bonus « bus ».
"""
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
FICHIER_CORSE = RACINE / "Données" / "opp3_acces_corse.json"
H_CORSE = {"2A004", "2B033", "2A247", "2B134"}        # Ajaccio, Bastia, Porto-Vecchio, L'Île-Rousse
PARQUET_ARRETS = Path("C:/These/Données2/arrets_transport/arrets_communes.parquet")
RE_HORS_LOCAL = re.compile(r"^Réseau scolaire|Navettes? saisonni|estival|Réseau maritime|Navettes maritimes|Ferries|Bateaux|vols|BlaBlaCar|FlixBus|Brittany", re.I)
RE_URBAIN = re.compile(r"^Réseaux? urbains?\b", re.I)


def opp3(v_pct, g, h):
    """Opp3 = (v + g + h) / 3, v donné en % (0-100), g et h en 0/1 ; résultat entre 0 et 1."""
    return (v_pct / 100 + g + h) / 3


def g_corse():
    """{code commune: 0/1} pour les 360 communes corses."""
    return {c: v["g"] for c, v in json.loads(FICHIER_CORSE.read_text(encoding="utf-8"))["communes"].items()}


def detail_corse():
    return json.loads(FICHIER_CORSE.read_text(encoding="utf-8"))


def g_france():
    """Ensemble des codes communaux de France métropolitaine avec g = 1 (règle nationale ci-dessus) ; la Corse prend g_corse(). Renvoie (ensemble, bilan)."""
    import pandas as pd
    a = pd.read_parquet(PARQUET_ARRETS, columns=["dataset_custom_title", "code"])
    a = a[a["code"].notna()]
    titres = a["dataset_custom_title"]
    garde = a[~titres.str.contains(RE_HORS_LOCAL) & ~titres.str.contains(RE_URBAIN)]
    hors_corse = {c for c in set(garde["code"]) if not c.startswith(("2A", "2B"))}
    corse = {c for c, g in g_corse().items() if g}
    bilan = {"communes_g_hors_corse": len(hors_corse), "communes_g_corse": len(corse),
             "communes_avec_un_arret_local_quelconque_hors_corse": len({c for c in set(a.loc[~titres.str.contains(RE_HORS_LOCAL), "code"]) if not c.startswith(("2A", "2B"))})}
    return hors_corse | corse, bilan


RP_FRANCE = Path("C:/These/Données2/medianes_france/rp2023/base_cc_logement_2023.csv")


def opp3_france(index):
    """Opp3 = (v + g + h) / 3 pour les communes de `index` (codes INSEE de France métropolitaine) ; v : INSEE, recensement 2023, base communale Logement (P23_RP_VOIT1P / P23_RP) ;
    g : g_france() ; h : H_CORSE. NaN là où v manque. Renvoie (Series Opp3, DataFrame v en %, g, h, bilan de g)."""
    import pandas as pd
    lg = pd.read_csv(RP_FRANCE, sep=";", dtype={"CODGEO": str}, usecols=["CODGEO", "P23_RP", "P23_RP_VOIT1P"]).set_index("CODGEO")
    v = (100 * pd.to_numeric(lg["P23_RP_VOIT1P"], errors="coerce") / pd.to_numeric(lg["P23_RP"], errors="coerce")).reindex(index)
    avec_g, bilan = g_france()
    g = pd.Series([int(c in avec_g) for c in index], index=index)
    h = pd.Series([int(c in H_CORSE) for c in index], index=index)
    return opp3(v, g, h), pd.DataFrame({"voiture": v, "g": g, "h": h}), bilan

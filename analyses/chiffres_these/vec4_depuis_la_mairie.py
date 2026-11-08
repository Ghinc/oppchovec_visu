"""Effet du point de départ sur Vec4 : nombre d'équipements de la BPE à 20 minutes ou moins en voiture, depuis le point de départ de l'application
(champ « centre » de geo.api.gouv.fr) et depuis la mairie, pour les communes où les deux points sont le plus éloignés.

Même comptage que services_accessibles_osrm_local.py : temps de trajet OSRM (serveur local, fichier corse-251106, algorithme MLD) vers chaque équipement
géolocalisé (colonnes LONGITUDE, LATITUDE de la BPE 2024 de Corse), seuil <= 20 minutes. Le recalcul depuis le point de départ doit redonner Vec4 :
c'est le contrôle de la méthode.

Prérequis : serveur OSRM sur localhost:5000 (conteneur osrm_corse : osrm-routed --algorithm mld --max-table-size 10000 /data/corse-251106.osrm),
chiffres_these.json produit par calculer_chiffres_these.py (liste des communes les plus décalées).
Usage : python3 analyses/chiffres_these/vec4_depuis_la_mairie.py [--bpe <bpe_corse.csv>]
"""
import argparse
import csv
import json
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
BPE_DEFAUT = Path("C:/These/outil_visu_lebon/Stage Ambroise/Code/Python/bpe_corse.csv")
OSRM = "http://localhost:5000/table/v1/driving/"
LOT = 4000


def durees(sources, destinations):
    """Temps (minutes) de chaque source vers chaque destination, par lots."""
    res = [[] for _ in sources]
    for j in range(0, len(destinations), LOT):
        lot = destinations[j:j + LOT]
        pts = sources + lot
        coords = ";".join(f"{x:.6f},{y:.6f}" for x, y in pts)
        url = (f"{OSRM}{coords}?sources={';'.join(map(str, range(len(sources))))}"
               f"&destinations={';'.join(map(str, range(len(sources), len(pts))))}&annotations=duration")
        with urllib.request.urlopen(url, timeout=300) as r:
            d = json.loads(r.read().decode("utf-8"))
        if d.get("code") != "Ok":
            raise RuntimeError(d)
        for i, ligne in enumerate(d["durations"]):
            res[i].extend(None if v is None else v / 60 for v in ligne)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bpe", default=str(BPE_DEFAUT))
    args = ap.parse_args()
    equip = []
    with open(args.bpe, encoding="utf-8") as fh:
        for l in csv.DictReader(fh):
            try:
                equip.append((float(l["LONGITUDE"]), float(l["LATITUDE"])))
            except (TypeError, ValueError):
                pass
    R = json.loads((ICI / "chiffres_these.json").read_text(encoding="utf-8"))
    lignes = []
    for x in R["vec4_depart"]["les_plus_decalees"]:
        t_depart, t_mairie = durees([tuple(x["depart"]), tuple(x["mairie"])], equip)
        n_depart = sum(1 for v in t_depart if v is not None and v <= 20)
        n_mairie = sum(1 for v in t_mairie if v is not None and v <= 20)
        lignes.append({"commune": x["commune"], "ecart_km": x["ecart_km"], "vec4_application": x["vec4"],
                       "recalcul_depuis_le_depart": n_depart, "depuis_la_mairie": n_mairie, "difference": n_mairie - n_depart})
        print(f"{x['commune']:28s} {x['ecart_km']:5.2f} km  Vec4 {x['vec4']:6.0f}  départ {n_depart:5d}  mairie {n_mairie:5d}  écart {n_mairie - n_depart:+d}")
    sortie = {"equipements_geolocalises": len(equip), "bpe": args.bpe, "communes": lignes}
    (ICI / "vec4_depuis_la_mairie.json").write_text(json.dumps(sortie, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

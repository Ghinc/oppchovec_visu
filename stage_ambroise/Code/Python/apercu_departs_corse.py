"""Phase 1 du diagnostic Opp3 « arrêts » : ordre de grandeur du nombre de départs par jour dans les communes corses, un mardi de mars (17 mars 2026) et un mardi de juillet (21 juillet 2026).

CE N'EST PAS l'indicateur de desserte : uniquement pour savoir quels seuils de départs auraient un sens en Corse (aperçu). Pour chaque réseau routier ou ferroviaire (bus urbains, interurbains,
navette) on prend la version du fichier GTFS en vigueur le jour choisi (gtfs_corse_versions.py), on compte les passages de courses actives ce jour-là à chaque arrêt, sauf à l'arrêt terminus
(approximation d'un départ), et on les additionne par commune. Les liaisons maritimes sont écartées. Les réseaux sans fichier couvrant le jour (chemins de fer de la Corse, Via Bastia en mars,
navette de Corte en mars, Haute-Corse) sont listés à part : leurs communes ne sont pas comptées.

Sortie : Données/electre_tri/apercu_departs_corse.json
"""
import io
import json
import sys
import zipfile
from datetime import date
from pathlib import Path

import gzip
import geopandas as gpd
import pandas as pd

import construire_electre_tri as ce
import diagnostic_arrets as da
import gtfs_corse as g

sys.stdout.reconfigure(encoding="utf-8")
D = g.D.parent
JOURS = {"mars 2026": date(2026, 3, 17), "juillet 2026": date(2026, 7, 21)}
FLUX = {"Muvitarra (Ajaccio)": "muvitarra", "Via Strada (interurbain 2A)": "via", "A Berlina": "a", "A Balanina": "a", "A Citadina (Porto-Vecchio)": "a", "Via Bastia": "via",
        "Chemins de fer de la Corse": "chemins", "Navette estivale Corte-Restonica": "navette"}
SEUILS = [1, 2, 4, 6, 10, 20]


def fichier(nom, version):
    prefixe = nom.split(" (")[0].replace(" ", "_").lower()
    trouves = sorted((D / "gtfs_corse" / "versions").glob(f"{prefixe}_{version}_*.zip"))
    return trouves[0]


def version_tardive(nom, etiquette):
    """À défaut de version déposée avant le jour qui le couvre : une version déposée après dont le calendrier le couvre (calendrier rétroactif), la plus ancienne ; (fichier, date) ou None."""
    prefixe = nom.split(" (")[0].replace(" ", "_").lower()
    for f in sorted((D / "gtfs_corse" / "versions").glob(f"{prefixe}_*.zip"), key=lambda p: p.name.split("_")[-2]):
        if f.name.split("_")[-2] > JOURS[etiquette].isoformat() and g.analyser(f)["jours"][etiquette]["courses"] > 0:
            return f, f.name.split("_")[-2]
    return None


def departs(chemin, jour):
    z = zipfile.ZipFile(chemin)
    cal, dates, trips = g.lire(z, "calendar.txt"), g.lire(z, "calendar_dates.txt"), g.lire(z, "trips.txt")
    actifs = g.services_actifs(cal, dates, jour)
    ok = {t["trip_id"] for t in trips if t["service_id"] in actifs}
    nom = next(n for n in z.namelist() if n.endswith("stop_times.txt"))
    st = pd.read_csv(z.open(nom), dtype=str, usecols=["trip_id", "stop_id", "stop_sequence"])
    st = st[st["trip_id"].isin(ok)].copy()
    st["seq"] = pd.to_numeric(st["stop_sequence"], errors="coerce")
    st = st[st["seq"] < st.groupby("trip_id")["seq"].transform("max")]
    stops = pd.DataFrame(g.lire(z, "stops.txt"))
    parent = dict(zip(stops["stop_id"], stops.get("parent_station", pd.Series([""] * len(stops)))))
    return st.groupby("stop_id").size(), stops


def main():
    with gzip.open(da.CONTOURS) as f:
        com = gpd.read_file(f)
    com = com[com["code"].str.startswith(("2A", "2B"))][["code", "nom", "geometry"]].to_crs(2154).reset_index(drop=True)
    versions = json.loads((D / "gtfs_corse" / "analyse_versions.json").read_text(encoding="utf-8"))
    corse = json.loads((ce.RACINE / "Données" / "Commune_Corse.geojson").read_text(encoding="utf-8"))
    noms = {f["properties"]["code"]: f["properties"]["nom"] for f in corse["features"]}
    out = {}
    for etiquette, jour in JOURS.items():
        par_commune = pd.Series(0, index=list(noms))
        sans_fichier, versions_tardives = [], []
        for flux in FLUX:
            v = versions[flux]["jours"][etiquette]["version_qui_couvre"]
            chemin = fichier(flux, v) if v else None
            if chemin is None:
                tard = version_tardive(flux, etiquette)
                if tard is None:
                    sans_fichier.append(flux)
                    continue
                chemin = tard[0]
                versions_tardives.append(f"{flux} (version déposée le {tard[1]})")
            n, stops = departs(chemin, jour)
            stops = stops[stops["stop_id"].isin(n.index)].copy()
            stops["lat"], stops["lon"] = stops["stop_lat"].astype(float), stops["stop_lon"].astype(float)
            stops["code"] = da.rattacher_points(stops, com)
            tot = pd.Series(stops["stop_id"].map(n).values, index=stops["code"].values).groupby(level=0).sum()
            par_commune = par_commune.add(tot[tot.index.notna()], fill_value=0)
        par_commune = par_commune.fillna(0)
        out[etiquette] = {"jour": jour.isoformat(), "reseaux_sans_fichier_ce_jour": sans_fichier, "versions_deposees_apres_le_jour": versions_tardives, "communes_avec_au_moins": {str(s): int((par_commune >= s).sum()) for s in SEUILS},
                          "mediane_parmi_communes_desservies": float(par_commune[par_commune > 0].median()), "quartiles_parmi_desservies": [float(x) for x in par_commune[par_commune > 0].quantile([.25, .5, .75])],
                          "maximum": {"commune": noms[par_commune.idxmax()], "departs": int(par_commune.max())},
                          "par_commune": {noms[c]: int(v) for c, v in par_commune[par_commune > 0].items()}}
        print(etiquette, out[etiquette]["communes_avec_au_moins"], out[etiquette]["mediane_parmi_communes_desservies"], sans_fichier)
    (ce.DONNEES / "apercu_departs_corse.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

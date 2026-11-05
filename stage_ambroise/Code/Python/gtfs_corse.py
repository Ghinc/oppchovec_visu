"""Phase 1 du diagnostic Opp3 « arrêts » : lecture des flux GTFS corses téléchargés (hors dépôt, Données2/arrets_transport/gtfs_corse/).

Pour chaque flux : période de validité, nombre de services/courses actifs un mardi de mars hors vacances scolaires et un mardi de juillet (en 2026 et en 2027, les flux
actuels du Point d'accès national couvrant surtout l'avenir), arrêts déclarés (stops.txt) et arrêts réellement desservis (présents dans stop_times.txt).

Ce module ne compte pas de départs par commune : il ne sert qu'au diagnostic (calendriers, arrêts non desservis).
"""
import csv
import io
import zipfile
from datetime import date, timedelta
from pathlib import Path

D = Path("C:/These/Données2/arrets_transport/gtfs_corse")
# mardis de référence hors vacances scolaires (aucune zone) et hors jour férié : 17 mars 2026, 16 mars 2027 ; mardis de juillet : 21 juillet 2026, 20 juillet 2027
JOURS = {"mars 2026": date(2026, 3, 17), "juillet 2026": date(2026, 7, 21), "mars 2027": date(2027, 3, 16), "juillet 2027": date(2027, 7, 20)}
JOURS_SEMAINE = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def lire(z, nom):
    chemin = next((n for n in z.namelist() if n.split("/")[-1] == nom), None)
    if chemin is None:
        return []
    with z.open(chemin) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))


def d8(s):
    s = (s or "").strip()
    return date(int(s[:4]), int(s[4:6]), int(s[6:8])) if len(s) == 8 else None


def services_actifs(cal, dates, jour):
    actifs = set()
    for r in cal:
        a, b = d8(r["start_date"]), d8(r["end_date"])
        if a and b and a <= jour <= b and r[JOURS_SEMAINE[jour.weekday()]] == "1":
            actifs.add(r["service_id"])
    for r in dates:
        if d8(r["date"]) == jour:
            (actifs.add if r["exception_type"] == "1" else actifs.discard)(r["service_id"])
    return actifs


def analyser(chemin):
    z = zipfile.ZipFile(chemin)
    cal, dates, trips = lire(z, "calendar.txt"), lire(z, "calendar_dates.txt"), lire(z, "trips.txt")
    stops, st = lire(z, "stops.txt"), lire(z, "stop_times.txt")
    routes = {r["route_id"]: r for r in lire(z, "routes.txt")}
    bornes = [d8(r["start_date"]) for r in cal] + [d8(r["end_date"]) for r in cal] + [d8(r["date"]) for r in dates]
    bornes = [b for b in bornes if b]
    out = {"debut": min(bornes).isoformat() if bornes else None, "fin": max(bornes).isoformat() if bornes else None,
           "calendar": len(cal), "calendar_dates": len(dates), "courses": len(trips), "routes": len(routes),
           "types_routes": sorted({r.get("route_type", "") for r in routes.values()})}
    out["noms_lignes_scolaire_ou_saisonnier"] = sorted({(r.get("route_short_name", "") + " " + r.get("route_long_name", "")).strip() for r in routes.values()
                                                       if any(m in (r.get("route_short_name", "") + " " + r.get("route_long_name", "")).lower() for m in ("scolaire", "estiv", "été", "ete ", "saison", "navette", "école", "ecole", "collège", "lycée"))})
    trip_service = {t["trip_id"]: t["service_id"] for t in trips}
    jours = {}
    for nom, j in JOURS.items():
        actifs = services_actifs(cal, dates, j)
        jours[nom] = {"date": j.isoformat(), "services": len(actifs), "courses": sum(1 for s in trip_service.values() if s in actifs)}
    out["jours"] = jours
    out["stop_times"] = len(st)
    utilises = {r["stop_id"] for r in st}
    # arrêts « physiques » : location_type vide, 0 ou 1
    phys = [s for s in stops if s.get("location_type", "") in ("", "0", "1")]
    out["arrets_declares"] = len(phys)
    out["arrets_desservis"] = sum(1 for s in phys if s["stop_id"] in utilises or (s.get("location_type") == "1" and any(t.get("parent_station") == s["stop_id"] and t["stop_id"] in utilises for t in stops)))
    out["arrets"] = [{"stop_id": s["stop_id"], "nom": s.get("stop_name", ""), "lat": s.get("stop_lat"), "lon": s.get("stop_lon"), "location_type": s.get("location_type", ""),
                      "desservi": s["stop_id"] in utilises} for s in phys]
    return out


def main():
    import json
    res = {}
    for f in sorted(D.glob("*.zip")):
        try:
            res[f.stem] = analyser(f)
        except Exception as e:                                   # noqa: BLE001
            res[f.stem] = {"erreur": repr(e)}
        r = res[f.stem]
        print(f.stem, {k: v for k, v in r.items() if k not in ("arrets", "noms_lignes_scolaire_ou_saisonnier")}, flush=True)
    (D / "analyse_calendriers.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

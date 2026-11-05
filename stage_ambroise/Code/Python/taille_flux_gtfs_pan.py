"""Phase 1 du diagnostic Opp3 « arrêts » : taille des flux GTFS du Point d'accès national dont l'API ne donne pas la taille (requête HEAD, puis GET partiel si HEAD refusé).

Entrée : C:/These/Données2/arrets_transport/pan_api_datasets_20261031.json. Sortie : tailles_flux_gtfs.json (même dossier) : {id de ressource: octets ou null}.
Aucun fichier n'est téléchargé en entier ; l'URL utilisée est celle du PAN (« url », redirigeant vers la dernière version).
"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
D = Path("C:/These/Données2/arrets_transport")


def taille(item):
    rid, url = item
    for methode, entetes in (("HEAD", {}), ("GET", {"Range": "bytes=0-0"})):
        try:
            req = urllib.request.Request(url, method=methode, headers={"User-Agent": "diagnostic-opp3", **entetes})
            with urllib.request.urlopen(req, timeout=25) as r:
                cr = r.headers.get("Content-Range")
                if cr and "/" in cr and cr.split("/")[-1].isdigit():
                    return rid, int(cr.split("/")[-1])
                cl = r.headers.get("Content-Length")
                if cl and cl.isdigit() and methode == "HEAD":
                    return rid, int(cl)
        except Exception:                                       # noqa: BLE001
            continue
    return rid, None


def main():
    pan = json.loads((D / "pan_api_datasets_20261031.json").read_text(encoding="utf-8"))
    a_faire = [(r["id"], r["url"]) for x in pan if x["type"] == "public-transit" for r in x["resources"]
               if (r.get("format") or "").upper() == "GTFS" and r.get("is_available") and not r.get("filesize")]
    print(len(a_faire), "flux sans taille dans l'API", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(12) as ex:
        res = dict(ex.map(taille, a_faire))
    (D / "tailles_flux_gtfs.json").write_text(json.dumps({str(k): v for k, v in res.items()}), encoding="utf-8")
    ok = [v for v in res.values() if v]
    print(f"{len(ok)} tailles obtenues sur {len(res)}, total {sum(ok) / 1e6:.0f} Mo, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()

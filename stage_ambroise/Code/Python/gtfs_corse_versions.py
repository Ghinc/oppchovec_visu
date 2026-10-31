"""Phase 1 du diagnostic Opp3 « arrêts » : pour chaque flux GTFS corse, télécharge (hors dépôt, Données2/arrets_transport/gtfs_corse/versions/) la version du fichier en vigueur
le mardi 17 mars 2026 et le mardi 21 juillet 2026 d'après l'historique du Point d'accès national (la dernière version déposée avant ce jour), et vérifie si son calendrier couvre le jour.

Pour les flux dont la version en vigueur ne couvre pas le jour (calendrier de quelques jours seulement, par exemple), les versions précédentes déposées sont aussi essayées, de la plus
récente à la plus ancienne ; le résultat dit quelle version couvre le jour, s'il y en a une.

Entrée : C:/These/Données2/arrets_transport/pan_api_datasets_20261031.json, API https://transport.data.gouv.fr/api/datasets/<id> (historique des ressources).
Sortie : gtfs_corse/versions/*.zip et gtfs_corse/analyse_versions.json
"""
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

import gtfs_corse as g

sys.stdout.reconfigure(encoding="utf-8")
D = g.D.parent
JOURS = {"mars 2026": date(2026, 3, 17), "juillet 2026": date(2026, 7, 21)}

def ids_jeux():
    pan = json.loads((D / "pan_api_datasets_20261031.json").read_text(encoding="utf-8"))
    par_slug = {x["slug"]: x["datagouv_id"] for x in pan}
    return {"Muvitarra (Ajaccio)": par_slug["information-sur-les-transports-en-commun"], "Via Strada (interurbain 2A)": par_slug["gtfs-transport-via-strada"],
            "A Berlina": par_slug["gtfs-transport-horaires-des-lignes-de-la-communaute-de-communes-corse-du-sud-a-berlina"],
            "A Balanina": par_slug["gtfs-transport-horaires-des-lignes-de-la-communaute-dile-rousse-balagne-a-balanina"],
            "A Citadina (Porto-Vecchio)": par_slug["reseau-a-citadina-porto-vecchio-horaires-theoriques-et-temps-reel"], "Via Bastia": par_slug["via-bastia-1"],
            "Chemins de fer de la Corse": par_slug["gtfs-transport-horaires-chemins-de-fer-corse-1"],
            "Navette estivale Corte-Restonica": par_slug["gtfs-transport-via-corsica-corte-a-la-vallee-de-la-restonica-ligne-c13"],
            "Via Mare (maritime 2A)": par_slug["gtfs-transport-maritime-via-mare"], "Corsica Ferries": par_slug["programme-des-rotations-corsica-ferries"],
            "Corsica Linea": par_slug["programme-des-rotations-corsica-linea"]}


def couvre(r, jour):
    return r["jours"][jour]["courses"] > 0


def main():
    (D / "gtfs_corse" / "versions").mkdir(exist_ok=True)
    g.JOURS.clear()
    g.JOURS.update(JOURS)
    sortie = {}
    for nom, ident in ids_jeux().items():
        d = json.load(urllib.request.urlopen(f"https://transport.data.gouv.fr/api/datasets/{ident}", timeout=60))
        hist = [(e["payload"]["download_datetime"][:10], e["payload"]["permanent_url"], e["resource_id"]) for e in d.get("history", []) if e["payload"].get("permanent_url")]
        hist.sort(reverse=True)
        sortie[nom] = {"versions_historique": len(hist), "premiere_version": hist[-1][0] if hist else None, "jours": {}}
        for etiquette, jour in JOURS.items():
            candidates = [h for h in hist if h[0] <= jour.isoformat()]
            essais = []
            trouve = None
            for dep, url, rid in candidates[:6]:
                fichier = D / "gtfs_corse" / "versions" / f"{nom.split(' (')[0].replace(' ', '_').lower()}_{dep}_{rid}.zip"
                if not fichier.exists():
                    urllib.request.urlretrieve(url, fichier)
                try:
                    r = g.analyser(fichier)
                except Exception as e:                  # noqa: BLE001
                    essais.append({"version": dep, "erreur": repr(e)})
                    continue
                essais.append({"version": dep, "debut": r["debut"], "fin": r["fin"], "courses_ce_jour": r["jours"][etiquette]["courses"]})
                if couvre(r, etiquette):
                    trouve = dep
                    break
            sortie[nom]["jours"][etiquette] = {"jour": jour.isoformat(), "version_en_vigueur": candidates[0][0] if candidates else None, "version_qui_couvre": trouve, "essais": essais}
        print(nom, {e: (v["version_en_vigueur"], v["version_qui_couvre"]) for e, v in sortie[nom]["jours"].items()}, flush=True)
    (D / "gtfs_corse" / "analyse_versions.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

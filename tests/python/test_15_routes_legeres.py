"""Routes nationales allégées (seul fichier de routes chargé à l'ouverture) : mêmes tronçons et mêmes sommets que le fichier complet, à l'arrondi près."""
import json
import re
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent.parent
WEB = RACINE / "stage_ambroise/Code/WEB"
sys.path.insert(0, str(RACINE / "stage_ambroise/Code/Python"))


class RoutesLegeres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.complet = json.loads((WEB / "routes_nationales.geojson").read_text(encoding="utf-8"))
        cls.leger = json.loads((WEB / "routes_nationales_legeres.geojson").read_text(encoding="utf-8"))

    def test_memes_troncons_memes_sommets(self):
        self.assertEqual(len(self.leger["features"]), 647)
        self.assertEqual(len(self.leger["features"]), len(self.complet["features"]))
        for a, b in zip(self.complet["features"], self.leger["features"]):
            self.assertEqual(len(a["geometry"]["coordinates"]), len(b["geometry"]["coordinates"]))
            for p, q in zip(a["geometry"]["coordinates"], b["geometry"]["coordinates"]):
                self.assertLessEqual(abs(p[0] - q[0]), 0.5e-5 + 1e-12)
                self.assertLessEqual(abs(p[1] - q[1]), 0.5e-5 + 1e-12)

    def test_attributs_de_la_bulle_conserves(self):
        for a, b in zip(self.complet["features"], self.leger["features"]):
            for k in ("num_route", "class_adm", "toponyme"):
                self.assertEqual(a["properties"].get(k), b["properties"].get(k))

    def test_fichier_a_jour_avec_le_script(self):
        from alleger_routes_nationales import alleger
        self.assertEqual(alleger(self.complet), self.leger)

    def test_gain_de_poids(self):
        self.assertLess((WEB / "routes_nationales_legeres.geojson").stat().st_size, 250_000)


class VersionsFigees(unittest.TestCase):
    def test_bibliotheques_du_navigateur_a_version_exacte(self):
        html = (RACINE / "index.html").read_text(encoding="utf-8")
        for adresse in ("unpkg.com/leaflet@1.9.4/dist/leaflet.js", "unpkg.com/leaflet@1.9.4/dist/leaflet.css", "npm/chart.js@4.4.0/", "dom-to-image/2.6.0/"):
            self.assertIn(adresse, html)
        for url in re.findall(r"""(?:src|href)="(https://[^"]+)""", html):
            self.assertRegex(url, r"@\d+\.\d+\.\d+|/\d+\.\d+\.\d+/", url)

    def test_requirements_a_version_exacte(self):
        lignes = [l.strip() for l in (RACINE / "stage_ambroise/Code/Python/requirements.txt").read_text(encoding="utf-8").splitlines()]
        paquets = [l for l in lignes if l and not l.startswith("#")]
        self.assertGreaterEqual(len(paquets), 10)
        for l in paquets:
            self.assertRegex(l, r"^[A-Za-z0-9_-]+==[\w.]+$")


class LibellesDecides(unittest.TestCase):
    """Libellés décidés le 8 novembre 2026."""
    def test_densite_en_unites_legales(self):
        js = (WEB / "script.js").read_text(encoding="utf-8")
        self.assertNotIn("entr./1000", js)
        self.assertGreaterEqual(js.count("unités légales pour 1 000 habitants"), 9)

    def test_citation_du_reseau_routier(self):
        citation = "IGN, BD Corse, diffusé par data.corsica, mise à jour du 13 février 2008 ; fond de carte uniquement"
        for f in (RACINE / "index.html", WEB / "script.js", WEB / "README_FICHIERS.md", RACINE / "stage_ambroise/Code/PROVENANCES_RETROUVEES.md"):
            self.assertIn(citation, f.read_text(encoding="utf-8"), f.name)


if __name__ == "__main__":
    unittest.main()

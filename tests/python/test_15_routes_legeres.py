"""Routes nationales allégées (seul fichier de routes chargé à l'ouverture) : mêmes tronçons et mêmes sommets que le fichier complet, à l'arrondi près."""
import json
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


if __name__ == "__main__":
    unittest.main()

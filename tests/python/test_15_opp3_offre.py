"""15. Opp3 « offre de transport » (partie A) : indicateurs construits sur la population qui habite près d'un lieu d'arrêt (Données/electre_tri/opp3_offre_indicateurs.json).

* formules : offre 500 m = V + part à 500 m, offre 1 km = V + part à 1 km, population desservie = part à 500 m, nb_arrets = ln(1 + lieux) ; parts dans [0, 100], 1 km >= 500 m ;
* cohérence avec les variantes précédentes : V, usage et arrêt identiques à opp3_variantes.json ; une commune sans lieu d'arrêt sur son territoire et sans habitant près de celui d'une voisine a une part nulle ;
* indépendance du calcul : pour les 360 communes corses, la part à 500 m et à 1 km est recalculée sans le code de opp3_offre.py (centre du carreau lu dans la géométrie, distances par numpy, rattachement
  par shapely) à partir de la grille et des arrêts hors dépôt ; le test est ignoré si ces fichiers sont absents.
Ne modifie aucun fichier du dépôt.
"""
import math
import unittest
from pathlib import Path

from common import STAGE, charger_json, libs_disponibles

DONNEES = STAGE / "Données" / "electre_tri"
GRILLE = Path("C:/These/Données2/medianes_france/4g/carreaux-200m-met-3035_2021.parquet")
ARRETS = Path("C:/These/Données2/arrets_transport/arrets_communes.parquet")
CONTOURS = Path("C:/These/Données2/medianes_france/4g/communes-100m.geojson.gz")


class Indicateurs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.j = charger_json(DONNEES / "opp3_offre_indicateurs.json")
        cls.v = charger_json(DONNEES / "opp3_variantes.json")
        cls.corse = cls.j["corse"]

    def test_360_communes_corses_et_formules(self):
        self.assertEqual(len(self.corse), 360)
        for nom, c in self.corse.items():
            self.assertAlmostEqual(c["opp3_motorisation_offre"], c["V"] + c["part_500"], places=9, msg=nom)
            self.assertAlmostEqual(c["opp3_motorisation_offre_1km"], c["V"] + c["part_1000"], places=9, msg=nom)
            self.assertAlmostEqual(c["opp3_pop_desservie"], c["part_500"], places=9, msg=nom)
            self.assertAlmostEqual(c["opp3_nb_arrets"], math.log1p(c["nb_lieux"]), places=9, msg=nom)
            self.assertTrue(0 <= c["part_500"] <= c["part_1000"] + 1e-9 <= 100 + 1e-9, nom)
            self.assertLessEqual(c["opp3_motorisation_offre"], 200 + 1e-9, nom)

    def test_coherence_avec_les_variantes_precedentes(self):
        for nom, c in self.corse.items():
            p = self.v["corse"][nom]
            self.assertAlmostEqual(c["V"], p["V"], places=9, msg=nom)
            # opp3_offre_indicateurs.json est resté sur l'ancienne échelle (V + 100 x drapeau) ; opp3_variantes.json est passé à (v + drapeau + h) / 3 en novembre 2026
            h = 1 if p["bus"] else 0
            self.assertAlmostEqual((c["opp3_usage"] / 100 + h) / 3, p["opp3_usage"], places=9, msg=nom)
            self.assertAlmostEqual((c["opp3_arret"] / 100 + h) / 3, p["opp3_arret"], places=9, msg=nom)
            self.assertEqual(c["arret_dans_commune"], c["nb_lieux"] > 0, nom)
            self.assertEqual(c["arret_dans_commune"], p["arret"], nom)       # même lieux d'arrêt que opp3_arret (export + Via Bastia + chemins de fer)

    def test_statistiques_corse_recalculees_depuis_la_fiche(self):
        import numpy as np
        for k in ("opp3_motorisation_offre", "opp3_motorisation_offre_1km", "opp3_pop_desservie", "opp3_nb_arrets"):
            x = np.array([c[k] for c in self.corse.values()])
            s = self.j["indicateurs"][k]["corse"]
            self.assertAlmostEqual(s["mediane"], float(np.median(x)), places=9, msg=k)
            self.assertAlmostEqual(s["q1"], float(np.quantile(x, 0.25)), places=9, msg=k)
            self.assertAlmostEqual(s["iqr"], float(np.quantile(x, 0.75) - np.quantile(x, 0.25)), places=9, msg=k)

    def test_bilan_national(self):
        g = self.j["grille"]
        self.assertGreater(g["carreaux_habites"], 2_000_000)
        self.assertLess(g["population_ecartee"], 5000)
        self.assertEqual(self.j["communes_sans_population"]["corse"], 0)
        for k, s in self.j["indicateurs"].items():
            self.assertEqual(s["france"]["n"], 34740, k)
        self.assertGreater(self.j["points_arrets"]["lieux_distincts"], 150_000)


class RecalculIndependant(unittest.TestCase):
    """Part de population à 500 m et à 1 km recalculée en Corse sans réutiliser opp3_offre.py."""

    @classmethod
    def setUpClass(cls):
        if not libs_disponibles("numpy", "pandas", "geopandas", "shapely", "pyarrow", "pyproj"):
            raise unittest.SkipTest("modules manquants")
        if not (GRILLE.exists() and ARRETS.exists() and CONTOURS.exists()):
            raise unittest.SkipTest("grille Filosofi 200 m, arrêts ou contours absents (hors dépôt)")
        cls.j = charger_json(DONNEES / "opp3_offre_indicateurs.json")
        cls.v = charger_json(DONNEES / "opp3_variantes.json")

    def test_parts_corses_recalculees(self):
        import gzip
        import geopandas as gpd
        import numpy as np
        import pandas as pd
        import shapely
        from pyproj import Transformer

        t = Transformer.from_crs(2154, 3035, always_xy=True)
        a = pd.read_parquet(ARRETS)
        a = a[a["code"].notna() & a["code"].str.startswith(("2A", "2B"))]
        # mêmes exclusions de flux que opp3_offre.py : on part des lignes de l'export déjà filtrées par nom de flux
        import re
        hors = re.compile(r"^Réseau scolaire|Navettes? saisonni|estival|Réseau maritime|Navettes maritimes|Ferries|Bateaux|vols|BlaBlaCar|FlixBus|Brittany", re.I)
        a = a[~a["dataset_custom_title"].str.contains(hors) & ~(a["resource_id"].astype(int) == 79818)]
        ex, ey = t.transform(a["x"].to_numpy(), a["y"].to_numpy())
        stops = np.column_stack([ex, ey])
        g = pd.read_parquet(GRILLE, columns=["ind", "geometry"])
        g = g[g["ind"] > 0]
        pts = shapely.centroid(shapely.from_wkb(g["geometry"].to_numpy()))
        cx, cy = shapely.get_x(pts), shapely.get_y(pts)
        # emprise de la Corse (EPSG:3035)
        m = (cx > 4_150_000) & (cx < 4_320_000) & (cy > 2_000_000) & (cy < 2_250_000)
        cx, cy, ind = cx[m], cy[m], g["ind"].to_numpy()[m]
        with gzip.open(CONTOURS) as fh:
            com = gpd.read_file(fh)
        com = com[com["code"].str.startswith(("2A", "2B"))].to_crs(3035)[["code", "geometry"]].reset_index(drop=True)
        cell = gpd.GeoDataFrame({"ind": ind}, geometry=gpd.points_from_xy(cx, cy), crs=3035)
        j = gpd.sjoin(cell, com, how="left", predicate="within")
        j = j[~j.index.duplicated(keep="first")]
        sans = j["code"].isna()
        if sans.any():
            pn = gpd.sjoin_nearest(cell.loc[sans[sans].index], com, how="left", max_distance=150)
            pn = pn[~pn.index.duplicated(keep="first")]
            j.loc[pn.index, "code"] = pn["code"].values
        j = j[j["code"].notna()]
        # distance minimale à un arrêt, par blocs, sans arbre
        d = np.empty(len(j))
        X, Y = cx[j.index.to_numpy()], cy[j.index.to_numpy()]
        for i in range(0, len(j), 500):
            dx = X[i:i + 500, None] - stops[None, :, 0]
            dy = Y[i:i + 500, None] - stops[None, :, 1]
            d[i:i + 500] = np.sqrt((dx * dx + dy * dy).min(axis=1))
        j = j.assign(d=d)
        tot = j.groupby("code")["ind"].sum()
        # Deux écarts attendus : (1) la projection (Lambert 93 dans opp3_offre.py, LAEA 3035 ici) déplace de quelques mètres la distance d'un carreau à l'arrêt, ce qui fait basculer les carreaux
        # situés à 500 m ou 1 km pile ; (2) les arrêts de Via Bastia et des chemins de fer, absents de l'export, ne sont pas dans ce recalcul : les communes qu'ils desservent sont écartées de la comparaison.
        ajoutees = set(self.v["bilan_arrets"]["corse"]["communes_via_bastia"]) | set(self.v["bilan_arrets"]["corse"]["communes_chemins_de_fer"])
        ecarts = []
        for nom, c in self.j["corse"].items():
            code = c["code"]
            if code not in tot.index or nom in ajoutees:
                continue
            for r, cle in ((500, "part_500"), (1000, "part_1000")):
                part = 100 * j.loc[(j["code"] == code) & (j["d"] <= r), "ind"].sum() / tot[code]
                ecarts.append(abs(part - c[cle]))
        ecarts = np.array(ecarts)
        self.assertGreater(len(ecarts), 550)
        self.assertLess(float(np.median(ecarts)), 0.01)
        self.assertGreater(float((ecarts < 3).mean()), 0.97, np.sort(ecarts)[-30:])
        self.assertLess(float(ecarts.mean()), 1.0)


if __name__ == "__main__":
    unittest.main()

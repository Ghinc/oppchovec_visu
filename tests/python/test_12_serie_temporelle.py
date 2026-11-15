"""12. Série temporelle (onglet Évolution) : indice comparable 2016 / 2021, recalculé en Python depuis les indicateurs bruts du fichier.

* normalisation min-max commune aux deux années, dimensions = moyenne des indicateurs disponibles, p_k de Betti sur les deux années ensemble,
  mise à l'échelle 0-10 sur les deux années ensemble, seuils de Jenks sur les deux années ensemble ;
* rejeu du script construire_serie_temporelle.py si OPPCHOVEC_SERIE désigne le dossier contenant les sous-dossiers 2016 et 2021 (fichiers INSEE / DGFiP).
"""
import json
import os
import sys
import unittest
from pathlib import Path

import math

from common import PYDIR, RACINE, WEB, charger_json, donnees_actuelles, exige_libs, indice_brut, pk_betti, vers_0_10

ANNEES = ("2016", "2021")
DIMENSIONS = {"Opp": ["Opp1", "Opp2", "Opp3", "Opp4"], "Cho": ["Cho1", "Cho2"], "Vec": ["Vec1", "Vec2", "Vec3", "Vec4"]}


class SerieTemporelle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = charger_json(WEB / "serie_temporelle.json")
        cls.noms = sorted(cls.d["communes"])

    def test_structure(self):
        self.assertEqual(len(self.noms), 360)
        self.assertEqual(self.d["annees"], [2016, 2021])
        self.assertEqual(self.d["indicateurs"], [k for ks in DIMENSIONS.values() for k in ks])
        self.assertEqual(self.d["exclus"], {})
        for c in self.noms:
            for a in ANNEES:
                for v in self.d["communes"][c][a]["indicateurs"].values():
                    self.assertTrue(v == v and abs(v) != float("inf"), f"{c} {a}")

    def test_vec1_est_le_revenu_fiscal_moyen_par_foyer_de_la_commune(self):
        """Vec1 = revenu fiscal moyen par foyer fiscal (IRCOM) : propre à la commune aux deux dates, valeur départementale seulement sous secret statistique
        (11 communes en 2016, 12 en 2021) ; 2021 identique à la variante « revenu fiscal 2021 » archivée de l'ancien indice (Données/archive_indice_v1_2020_2024/vec1_revenu_fiscal.json)."""
        alt = json.loads((RACINE / "stage_ambroise" / "Données" / "archive_indice_v1_2020_2024" / "vec1_revenu_fiscal.json").read_text(encoding="utf-8"))["communes"]
        for c in self.noms:
            x = self.d["communes"][c]["2021"]
            self.assertAlmostEqual(x["indicateurs"]["Vec1"], alt[c]["revenu_moyen"], 6, c)
            self.assertEqual(x["vec1_departementale"], alt[c]["estime_departement"], c)
        for a, attendu in (("2016", 11), ("2021", 12)):
            self.assertEqual(sum(self.d["communes"][c][a]["vec1_departementale"] for c in self.noms), attendu, a)
            for c in self.noms:
                x = self.d["communes"][c][a]
                comp = x["composantes"]["Vec1"]
                if not x["vec1_departementale"]:
                    self.assertAlmostEqual(x["indicateurs"]["Vec1"], comp["revenu_fiscal"] / comp["nb_foyers"], 4, f"{c} {a}")
            for dep in ("2A", "2B"):                          # communes sous secret : exactement la valeur de leur département
                valeurs = {self.d["communes"][c][a]["indicateurs"]["Vec1"] for c in self.noms
                           if self.d["communes"][c]["code"].startswith(dep) and self.d["communes"][c][a]["vec1_departementale"]}
                self.assertLessEqual(len(valeurs), 1, f"{a} {dep}")

    def test_cho1_est_exp_moins_la_part_en_quartier_prioritaire_geographie_2015(self):
        """Cho1 = exp(- part de la population en QPV), 1 sans quartier ; trois communes (Ajaccio, Bastia, Porto-Vecchio) ; population en QPV et population municipale
        de 2013 pour 2016, de 2018 pour 2021 (INSEE, séries historiques de population)."""
        attendu = {"Ajaccio": (2833, 2877), "Bastia": (10432, 11488), "Porto-Vecchio": (1012, 797)}
        population = {"Ajaccio": (67507, 70817), "Bastia": (42254, 48044), "Porto-Vecchio": (11354, 11748)}
        for c in self.noms:
            for a, i in (("2016", 0), ("2021", 1)):
                x = self.d["communes"][c][a]
                if c in attendu:
                    self.assertEqual(x["composantes"]["Cho1"]["personnes_qpv"], attendu[c][i], f"{c} {a}")
                    self.assertEqual(x["composantes"]["Cho1"]["population"], population[c][i], f"{c} {a}")
                    self.assertAlmostEqual(x["indicateurs"]["Cho1"], math.exp(-attendu[c][i] / population[c][i]), 9, f"{c} {a}")
                else:
                    self.assertEqual(x["indicateurs"]["Cho1"], 1.0, f"{c} {a}")

    def test_vec4_est_celui_du_fichier_2016_2021(self):
        """Vec4 de la série = nombre d'équipements à 20 minutes du fichier Données/vec4_serie_2016_2021.json (BPE 2016 et 2021, 147 types, pharmacies et gynécologues rapprochés)."""
        v = json.loads((RACINE / "stage_ambroise" / "Données" / "vec4_serie_2016_2021.json").read_text(encoding="utf-8"))
        self.assertEqual(v["types_communs"], 147)
        for c in self.noms:
            for a in ANNEES:
                self.assertEqual(self.d["communes"][c][a]["indicateurs"]["Vec4"], v["communes"][c][a], f"{c} {a}")
                self.assertEqual(self.d["communes"][c][a]["composantes"]["Vec4"]["services_20min"], v["communes"][c][a], f"{c} {a}")

    def test_opp2_moyenne_des_diversites_de_nuit_et_de_jour_comme_l_indice_courant(self):
        """Opp2 = (diversité de nuit + diversité de jour) / 2, chacune = 1 - Theil / ln n ; nuit : 8 catégories des habitants, jour : 6 groupes d'actifs à leur commune de travail + retraités (7)."""
        def diversite(x):
            mu = sum(x) / len(x)
            return 1 - sum((v / mu) * math.log(v / mu) for v in x if v > 0) / len(x) / math.log(len(x))
        for c in self.noms:
            for a in ANNEES:
                x = self.d["communes"][c][a]
                o = x["composantes"]["Opp2"]
                nuit = diversite([o[f"cs{i}"] for i in range(1, 9)])
                jour = diversite([o[f"j{i}"] for i in range(1, 8)])
                self.assertAlmostEqual(o["nuit"], nuit, delta=1e-5, msg=f"{c} {a}")
                self.assertAlmostEqual(o["jour"], jour, delta=1e-5, msg=f"{c} {a}")
                self.assertAlmostEqual(x["indicateurs"]["Opp2"], (nuit + jour) / 2, delta=1e-5, msg=f"{c} {a}")

    def test_opp2_a_la_meme_definition_que_l_indice_courant(self):
        """Mêmes catégories et même formule qu'en 2023 : les moyennes de nuit et de jour 2021 sont proches de celles de l'indice courant."""
        courant = charger_json(RACINE / "stage_ambroise" / "Données" / "indice_v2" / "sources_indice_v2.json")["communes"]
        for cle in ("nuit", "jour"):
            moy_serie = sum(self.d["communes"][c]["2021"]["composantes"]["Opp2"][cle] for c in self.noms) / 360
            moy_courant = sum(v["Opp2"][cle] for v in courant.values()) / 360
            self.assertAlmostEqual(moy_serie, moy_courant, delta=0.03, msg=cle)

    def test_opp4_est_la_moyenne_de_la_4g_du_debit_et_de_la_fibre(self):
        """Opp4 = (4G + débit >= 30 Mbit/s + fibre) / 3, en %, depuis Données/opp4_serie_2016_2021.json (4G : population couverte par au moins un opérateur)."""
        o = json.loads((RACINE / "stage_ambroise" / "Données" / "opp4_serie_2016_2021.json").read_text(encoding="utf-8"))["communes"]
        for c in self.noms:
            for a in ANNEES:
                x = o[c][a]
                for k in ("g4", "debit", "fibre"):
                    self.assertTrue(0 <= x[k] <= 100, f"{c} {a} {k} = {x[k]}")
                    self.assertAlmostEqual(self.d["communes"][c][a]["composantes"]["Opp4"][k], x[k], 5, f"{c} {a} {k}")
                self.assertAlmostEqual(self.d["communes"][c][a]["indicateurs"]["Opp4"], (x["g4"] + x["debit"] + x["fibre"]) / 3, 9, f"{c} {a}")
        # ordre de grandeur : la 4G et le débit progressent, la fibre part de presque rien
        moy = lambda a, k: sum(o[c][a][k] for c in self.noms) / len(self.noms)
        self.assertLess(moy("2016", "fibre"), 1)
        self.assertGreater(moy("2021", "debit"), moy("2016", "debit") + 15)
        self.assertGreater(moy("2021", "g4"), moy("2016", "g4") + 15)

    def test_cho2_meme_formule_que_l_indice_courant_plafond_jamais_utilise_et_encadrement_exact(self):
        """Cho2 = 100 x Français 18+ / pop 16+ (guide BRRISE 2020) aux deux dates ; le plafond à 100 ne sert jamais et les étrangers adultes estimés
        restent dans l'encadrement exact tiré de NAT1 et POP1B. Un échec signale des données de commune à vérifier."""
        trop, hors = [], []
        for c in self.noms:
            for an in ("2016", "2021"):
                o = self.d["communes"][c][an]["composantes"]["Cho2"]
                part = o["pop_18_24"] / o["pop_15_24"] if o["pop_15_24"] > 0 else 0.0
                etr = o["etrangers_15_24"] * part + o["etrangers_25_plus"]
                self.assertAlmostEqual(o["etrangers_18_plus"], etr, delta=1e-4, msg=(c, an))
                self.assertAlmostEqual(100 * (o["pop_18_plus"] - etr) / o["pop_16_plus"], self.d["communes"][c][an]["indicateurs"]["Cho2"], delta=1e-4, msg=(c, an))
                if o["pop_18_plus"] - etr > o["pop_16_plus"] + 1e-6:
                    trop.append((c, an))
                if not o["etrangers_18_plus_min"] - 1e-4 <= o["etrangers_18_plus"] <= o["etrangers_18_plus_max"] + 1e-4:
                    hors.append((c, an))
        self.assertEqual(trop, [], "Cho2 dépasserait 100 avant plafond (données à vérifier)")
        self.assertEqual(hors, [], "étrangers adultes estimés hors de l'encadrement exact (données à vérifier)")

    def test_cho2_2021_proche_de_l_indicateur_courant_calcule_en_2023(self):
        actuel = donnees_actuelles()
        a = [self.d["communes"][c]["2021"]["indicateurs"]["Cho2"] for c in self.noms]
        b = [actuel[c]["Cho2"] for c in self.noms]
        n = len(a)
        ma, mb = sum(a) / n, sum(b) / n
        r = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
        self.assertGreater(r, 0.85)                           # mesuré : 0,894 depuis la définition BRRISE commune aux deux (0,830 avant ; millésimes 2021 et 2023, bruit des petites communes)
        self.assertTrue(all(0 <= x <= 100 for x in a))

    def test_recalcul_independant_des_scores(self):
        d = self.d
        obs = [(c, a) for a in ANNEES for c in self.noms]
        brut = {o: d["communes"][o[0]][o[1]]["indicateurs"] for o in obs}
        ks = d["indicateurs"]
        lo = {k: min(brut[o][k] for o in obs) for k in ks}
        hi = {k: max(brut[o][k] for o in obs) for k in ks}
        norm = {o: {k: (brut[o][k] - lo[k]) / (hi[k] - lo[k]) for k in ks} for o in obs}
        dims = {o: {dim: sum(norm[o][k] for k in ind) / len(ind) for dim, ind in DIMENSIONS.items()} for o in obs}
        pk = pk_betti(dims)
        self.assertEqual(list(d["p_k_betti"]), ["Opp", "Cho", "Vec"])
        for a, b in zip(pk, d["p_k_betti"].values()):
            self.assertAlmostEqual(a, b, places=12)
        idx = indice_brut(dims, pk)
        idx10 = vers_0_10(idx)
        dim10 = {dim: vers_0_10({o: dims[o][dim] for o in obs}) for dim in DIMENSIONS}
        for o in obs:
            s = d["communes"][o[0]][o[1]]["scores_0_10"]
            self.assertAlmostEqual(s["OppChoVec"], idx10[o], places=9, msg=str(o))
            for dim in DIMENSIONS:
                self.assertAlmostEqual(s[dim], dim10[dim][o], places=9, msg=f"{o} {dim}")

    @exige_libs("jenkspy")
    def test_seuils_jenks_sur_les_deux_annees_ensemble(self):
        import jenkspy
        for v in ("OppChoVec", "Opp", "Cho", "Vec"):
            vals = [self.d["communes"][c][a]["scores_0_10"][v] for a in ANNEES for c in self.noms]
            attendu = jenkspy.jenks_breaks(vals, 5)[1:-1]
            for x, y in zip(attendu, self.d["seuils_jenks"][v]):
                self.assertAlmostEqual(x, y, places=9, msg=v)

    @exige_libs("jenkspy")
    def test_seuils_jenks_de_la_carte_d_evolution_sur_les_variations(self):
        import jenkspy
        for v in ("OppChoVec", "Opp", "Cho", "Vec"):
            var = [self.d["communes"][c][ANNEES[-1]]["scores_0_10"][v] - self.d["communes"][c][ANNEES[0]]["scores_0_10"][v] for c in self.noms]
            attendu = jenkspy.jenks_breaks(var, 5)[1:-1]
            donnes = self.d["seuils_jenks_variation"][v]
            self.assertEqual(len(donnes), 4, v)
            for x, y in zip(attendu, donnes):
                self.assertAlmostEqual(x, y, places=9, msg=v)
            self.assertTrue(min(var) < donnes[0] and donnes[-1] < max(var), v)

    def test_chaque_annee_a_ses_bornes_dans_l_echelle_commune(self):
        for k, (lo, hi) in self.d["echelle"].items():
            for a in ANNEES:
                for c in self.noms:
                    x = self.d["communes"][c][a]["indicateurs"][k]
                    self.assertTrue(lo - 1e-9 <= x <= hi + 1e-9, f"{k} {a} {c}")

    @exige_libs("pandas", "openpyxl", "jenkspy", "geopandas", "xlrd")
    def test_le_script_reproduit_le_fichier_depuis_les_sources(self):
        dossier = os.environ.get("OPPCHOVEC_SERIE", "")
        if not dossier or not (Path(dossier) / "2016").exists():
            self.skipTest("définir OPPCHOVEC_SERIE = dossier avec les sous-dossiers 2016 et 2021 (fichiers INSEE et DGFiP) pour rejouer le calcul")
        sys.path.insert(0, str(PYDIR))
        import construire_serie_temporelle as m
        refait = m.calculer(dossier)
        for c in self.noms:
            for a in ANNEES:
                for k, v in refait["communes"][c][a]["indicateurs"].items():
                    self.assertAlmostEqual(v, self.d["communes"][c][a]["indicateurs"][k], places=6, msg=f"{c} {a} {k}")
                self.assertAlmostEqual(refait["communes"][c][a]["scores_0_10"]["OppChoVec"], self.d["communes"][c][a]["scores_0_10"]["OppChoVec"], places=6)


class Opp3EtFiabilite(unittest.TestCase):
    """Opp3 de la série = (v + g + h) / 3 comme l'appli (novembre 2026) : g (arrêts de 2026) et h (3 villes) identiques aux deux dates ; la variante « robuste » (seuil du drapeau d'usage) est retirée.
    Fiabilité des petites communes (RAPPORT_AUDIT_EVOLUTION)."""

    @classmethod
    def setUpClass(cls):
        cls.std = charger_json(WEB / "serie_temporelle.json")
        cls.noms = sorted(cls.std["communes"])
        cls.acces = charger_json(WEB.parent.parent / "Données" / "opp3_acces_corse.json")["communes"]

    def test_variante_robuste_retiree(self):
        self.assertFalse((WEB / "serie_temporelle_robuste.json").exists())
        self.assertNotIn("opp3_seuil_transports", self.std)

    def test_opp3_formule_de_l_article(self):
        for c in self.noms:
            code = self.std["communes"][c]["code"]
            for a in ANNEES:
                o = self.std["communes"][c][a]["composantes"]["Opp3"]
                self.assertEqual(set(o), {"part_voiture", "acces_train_car", "reseau_bus"}, c)
                self.assertEqual(o["acces_train_car"], self.acces[code]["g"], f"{c} {a}")
                self.assertEqual(o["reseau_bus"], int(code in {"2A004", "2B033", "2A247"}), f"{c} {a}")
                self.assertAlmostEqual(self.std["communes"][c][a]["indicateurs"]["Opp3"], (o["part_voiture"] / 100 + o["acces_train_car"] + o["reseau_bus"]) / 3, places=6, msg=f"{c} {a}")

    def test_opp3_n_evolue_que_par_la_motorisation(self):
        for c in self.noms:
            o0, o1 = (self.std["communes"][c][a]["composantes"]["Opp3"] for a in ANNEES)
            self.assertEqual((o0["acces_train_car"], o0["reseau_bus"]), (o1["acces_train_car"], o1["reseau_bus"]), c)

    def test_le_bruit_diminue_avec_la_taille_de_la_commune(self):
        """Écart-type de la variation de l'indice par classe de population : décroissant (1,05 sous 50 habitants ; 0,97 de 50 à 99 ; 0,88 de 100 à 999 ; 0,86 à partir de 1 000, depuis Opp3 = (v + g + h) / 3 en novembre 2026 :
        le drapeau d'usage, très bruité dans les petites communes, a disparu, si bien que les communes moyennes et grandes ont maintenant le même bruit). Opp4 (progression réelle de la connectivité) atténue l'écart : avant Opp4, 1,8 contre 0,6."""
        import statistics
        var = {c: self.std["communes"][c]["2021"]["scores_0_10"]["OppChoVec"] - self.std["communes"][c]["2016"]["scores_0_10"]["OppChoVec"] for c in self.noms}
        hab = {c: self.std["communes"][c]["2021"]["composantes"]["Cho2"]["population"] for c in self.noms}
        sd = lambda lo, hi: statistics.pstdev([var[c] for c in self.noms if lo <= hab[c] < hi])
        petites, moyennes, grandes = sd(0, 100), sd(100, 1000), sd(1000, 10 ** 9)
        self.assertGreater(petites, 1.10 * moyennes)
        self.assertGreater(moyennes, grandes)
        self.assertGreater(sum(1 for c in self.noms if hab[c] < 100), 100)                       # 121 communes de moins de 100 habitants

    def test_populations_de_la_serie_egales_aux_populations_municipales(self):
        import json
        agreg = charger_json(WEB / "epci_agregation.json")
        pop2021 = {n: c["pop_annee"]["2021"] for e in agreg["epci"] for n, c in e["communes"].items()}         # population municipale 2021 (séries historiques INSEE)
        for c in self.noms:
            self.assertAlmostEqual(self.std["communes"][c]["2021"]["composantes"]["Cho2"]["population"], pop2021[c], delta=0.51, msg=c)


class Vec4Comparable(unittest.TestCase):
    """Vec4 comparable (BPE 2016 et 2024, mêmes types d'équipements, même réseau routier) : Données/vec4_serie_temporelle.json, produit par calculer_vec4_serie.py (serveur OSRM)."""

    @classmethod
    def setUpClass(cls):
        from common import RACINE, donnees_actuelles
        cls.v = charger_json(RACINE / "stage_ambroise" / "Données" / "vec4_serie_temporelle.json")
        cls.actuel = donnees_actuelles()

    def test_structure(self):
        self.assertEqual(sorted(self.v["communes"]), sorted(self.actuel))
        self.assertEqual(self.v["annees"], [2016, 2024])
        for c, d in self.v["communes"].items():
            self.assertGreaterEqual(d["2016"], 0, c)
            self.assertGreaterEqual(d["2024"], 0, c)
            self.assertEqual(int(d["2016"]), d["2016"])

    def test_2024_restreint_ressemble_au_vec4_actuel(self):
        a = [self.v["communes"][c]["2024"] for c in sorted(self.actuel)]
        b = [self.actuel[c]["Vec4"] for c in sorted(self.actuel)]
        n = len(a)
        ma, mb = sum(a) / n, sum(b) / n
        r = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
        self.assertGreater(r, 0.99)                           # mesuré : 0,995 (105 types sur 212)
        # une commune ne peut pas avoir plus de services (types restreints) que le Vec4 actuel (tous types)
        for c in self.actuel:
            self.assertLessEqual(self.v["communes"][c]["2024"], self.actuel[c]["Vec4"], c)

    def test_types_et_effectifs_documentes(self):
        self.assertEqual(self.v["types_communs"], 105)
        self.assertEqual(self.v["equipements"], {"2016": 9611, "2024": 9409})


if __name__ == "__main__":
    unittest.main()

"""14. ELECTRE TRI (onglet « ELECTRE TRI ») : paramètres, profils de la France, et classes recalculées par une implémentation indépendante.

* Code/WEB/electre_tri_parametres.json : poids = ceux de l'indice, profils = quartiles de la France de Données/electre_tri/profils_france.json, 4 classes, calibrage de lambda cohérent ;
* tests/fixtures/electre_tri_reference.json (construire_electre_tri.py, numpy) : les classes des 360 communes sont retrouvées par une 3e implémentation, en boucles simples et sans numpy
  (la 1re est celle de py-mcda, la 2e celle du JavaScript, testée dans tests/js/electre_tri.test.js) ;
* propriétés de la méthode : la classe pessimiste ne dépasse jamais l'optimiste, et elle ne baisse pas quand lambda baisse.
"""
import math
import sys
import unittest

from common import FIXTURES, INDICATEURS, DIMENSIONS, PYDIR, STAGE, WEB, charger_json, exige_libs

Q_FRAC, P_FRAC, V_FRAC, IQR_CHO1 = 0.10, 0.30, 3.0, 1.0


def electre_tri_scalaire(valeurs, crit, lam, veto, inverser_opp2):
    """ELECTRE TRI-B en Python pur : classes pessimiste et optimiste d'une commune (liste de 10 valeurs)."""
    H, m = 3, len(crit)
    sens = [-1 if (inverser_opp2 and c["cle"] == "Opp2") else 1 for c in crit]
    a = [valeurs[j] * sens[j] for j in range(m)]
    prof = [[(c["profils"][h] if sens[j] == 1 else -c["profils"][H - 1 - h]) for j, c in enumerate(crit)] for h in range(H)]
    q = [Q_FRAC * c["iqr"] for c in crit]
    p = [max(P_FRAC * c["iqr"], q[j] + 1e-9) for j, c in enumerate(crit)]
    v = [max(V_FRAC * c["iqr"], p[j] + 1e-9) if veto else math.inf for j, c in enumerate(crit)]
    w = [c["poids"] for c in crit]

    def sigma(x, y):          # crédibilité de « x est au moins aussi bon que y »
        C, cs, ds = 0.0, [], []
        for j in range(m):
            d = x[j] - y[j]
            c = 1.0 if d >= -q[j] else 0.0 if d <= -p[j] else (d + p[j]) / (p[j] - q[j])
            e = y[j] - x[j]
            dj = 0.0 if (math.isinf(v[j]) or e <= p[j]) else 1.0 if e >= v[j] else (e - p[j]) / (v[j] - p[j])
            C += w[j] * c
            cs.append(c)
            ds.append(dj)
        f = 1.0
        for dj in ds:
            if dj > C:
                f *= (1 - dj) / max(1 - C, 1e-12)
        return C * f

    ab = [sigma(a, prof[h]) >= lam for h in range(H)]
    ba = [sigma(prof[h], a) >= lam for h in range(H)]
    pess = next((h + 1 for h in range(H - 1, -1, -1) if ab[h]), 0)
    opt = next((h for h in range(H) if ba[h] and not ab[h]), H)
    return pess, opt


class ParametresElectreTri(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = charger_json(WEB / "electre_tri_parametres.json")
        cls.profils = charger_json(STAGE / "Données" / "electre_tri" / "profils_france.json")

    def test_criteres_poids_de_l_indice_et_profils_de_la_france(self):
        crit = self.params["criteres"]
        self.assertEqual([c["cle"] for c in crit], INDICATEURS)
        dimension_de = {k: d for d, ks in DIMENSIONS.items() for k in ks}
        for c in crit:
            self.assertEqual(c["dimension"], dimension_de[c["cle"]])
            # poids de l'indice : chaque dimension pèse 1/3, ses indicateurs pèsent autant les uns que les autres
            self.assertAlmostEqual(c["poids"], 1 / 3 / len(DIMENSIONS[c["dimension"]]), places=12, msg=c["cle"])
            f = self.profils["profils"][c["cle"]]
            self.assertEqual(c["profils"], [f["q1"], f["mediane"], f["q3"]], c["cle"])
            self.assertLessEqual(c["profils"][0], c["profils"][1])
            self.assertLessEqual(c["profils"][1], c["profils"][2])
            self.assertGreater(c["iqr"], 0)
            self.assertTrue(f["provenance"] and c["provenance"] == f["provenance"], c["cle"])
            self.assertGreater(f["n"], 30000, f"{c['cle']} : quartiles calculés sur toutes les communes métropolitaines")
        self.assertAlmostEqual(sum(c["poids"] for c in crit), 1, places=12)
        # l'écart interquartile de référence est celui des quartiles, sauf Cho1 (Q1 = Q3 = 0)
        for c in crit:
            attendu = IQR_CHO1 if c["cle"] == "Cho1" else c["profils"][2] - c["profils"][0]
            self.assertAlmostEqual(c["iqr"], attendu, places=9, msg=c["cle"])

    def test_classes_seuils_lambda_et_calibrage(self):
        p = self.params
        self.assertEqual(len(p["classes"]), 4)
        self.assertEqual(len({c["couleur"] for c in p["classes"]}), 4)
        self.assertEqual(p["seuils"], {"q_frac": Q_FRAC, "p_frac": P_FRAC, "v_frac": V_FRAC, "iqr_cho1": IQR_CHO1})
        self.assertTrue(p["lambda"]["min"] <= p["lambda"]["defaut"] <= p["lambda"]["max"])
        cal = p["calibrage_france"]
        self.assertGreater(cal["communes"], 34000)
        for ligne in cal["resultats"]:
            for k in ("pessimiste", "optimiste"):
                self.assertAlmostEqual(sum(ligne[k]), 100, delta=0.5, msg=f"{k} lambda={ligne['lambda']}")
        # plus lambda est grand, plus il y a de communes incomparables (et la classe la plus basse grossit)
        inc = [r["incomparables"] for r in cal["resultats"]]
        self.assertEqual(inc, sorted(inc))
        bas = [r["pessimiste"][0] for r in cal["resultats"]]
        self.assertEqual(bas, sorted(bas))
        # le lambda par défaut est celui où la répartition nationale est équilibrée (aucune classe vide, la plus haute entre 8 % et 20 %)
        d = next(r for r in cal["resultats"] if abs(r["lambda"] - p["lambda"]["defaut"]) < 1e-9)
        self.assertTrue(all(x > 5 for x in d["pessimiste"]), d["pessimiste"])


class ClassesElectreTri(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = charger_json(WEB / "electre_tri_parametres.json")
        cls.ref = charger_json(FIXTURES / "electre_tri_reference.json")
        data = charger_json(WEB / "data_scores_0_10.json")
        if "Zone" in next(iter(data.values())):
            data = {v["Zone"]: v for v in data.values()}
        cls.valeurs = [[float(data[c][k]) for k in INDICATEURS] for c in cls.ref["communes"]]

    def test_implementation_independante_en_boucles_simples(self):
        crit = self.params["criteres"]
        for cle, g in self.ref["grille"].items():
            if "q_frac" in g:
                continue                                         # jeu avec d'autres seuils : couvert par le test du JavaScript
            ps, os_ = [], []
            for v in self.valeurs:
                p, o = electre_tri_scalaire(v, crit, g["lambda"], g["veto"] is not None, g["opp2_inverse"])
                ps.append(p)
                os_.append(o)
            ecarts = [self.ref["communes"][i] for i in range(360) if ps[i] != g["pessimiste"][i] or os_[i] != g["optimiste"][i]]
            self.assertEqual(ecarts, [], f"{cle} : {len(ecarts)} communes différentes ({ecarts[:3]})")

    def test_proprietes_de_la_methode(self):
        for cle, g in self.ref["grille"].items():
            for p, o in zip(g["pessimiste"], g["optimiste"]):
                self.assertLessEqual(p, o, cle)
        # la classe pessimiste ne baisse pas quand lambda baisse (sans veto, sens normal)
        par_lambda = {g["lambda"]: g["pessimiste"] for k, g in self.ref["grille"].items() if g["veto"] is None and not g["opp2_inverse"] and "q_frac" not in g}
        lams = sorted(par_lambda)
        for bas, haut in zip(lams, lams[1:]):
            for a, b in zip(par_lambda[bas], par_lambda[haut]):
                self.assertGreaterEqual(a, b, f"lambda {bas} -> {haut}")
        # le veto ne relève jamais une classe pessimiste
        for lam in lams:
            sans = self.ref["grille"][f"lambda={lam:.2f};veto=aucun;opp2=normal"]["pessimiste"]
            avec = self.ref["grille"][f"lambda={lam:.2f};veto={V_FRAC};opp2=normal"]["pessimiste"]
            for a, b in zip(sans, avec):
                self.assertGreaterEqual(a, b, f"veto, lambda {lam}")

    def test_resultats_attendus_au_lambda_par_defaut(self):
        g = self.ref["grille"]["lambda=0.70;veto=aucun;opp2=normal"]
        effectifs = [g["pessimiste"].count(h) for h in range(4)]
        self.assertEqual(sum(effectifs), 360)
        self.assertEqual(effectifs, [222, 108, 27, 3])          # résultat de la référence numpy (py-mcda, prototype validé le 2026-10-21), recalculé le 2026-10-29 avec le nouvel Opp2, puis le 2026-11-04 avec Cho2 (Français 18+ / 16 ans et plus) : [237, 112, 9, 2] avant
        self.assertEqual(sum(1 for p, o in zip(g["pessimiste"], g["optimiste"]) if p != o), 144)                      # 119 avant le nouveau Cho2

    @exige_libs("numpy")
    def test_la_reference_est_reproductible(self):
        """Rejouer construire_electre_tri.py (sans rien écrire) redonne exactement la référence enregistrée."""
        import numpy as np
        sys.path.insert(0, str(PYDIR))
        try:
            import construire_electre_tri as c
        finally:
            sys.path.pop(0)
        profils = charger_json(STAGE / "Données" / "electre_tri" / "profils_france.json")["profils"]
        g = np.array(self.valeurs)
        for cle, ref in self.ref["grille"].items():
            kw = {"v_frac": ref["veto"], "inverser": ("Opp2",) if ref["opp2_inverse"] else ()}
            if "q_frac" in ref:
                kw.update(q_frac=ref["q_frac"], p_frac=ref["p_frac"])
            ps, op = c.classer(g, profils, ref["lambda"], **kw)
            self.assertEqual(ps.tolist(), ref["pessimiste"], cle)
            self.assertEqual(op.tolist(), ref["optimiste"], cle)
        stab, modale = c.stabilite(g, profils)
        self.assertAlmostEqual(float(np.median(stab)), self.ref["stabilite"]["mediane"], places=12)


if __name__ == "__main__":
    unittest.main()

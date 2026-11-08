"""Chiffres du rapport « Pourquoi l'indice varie entre 2016 et 2021 » (RAPPORT_VARIATIONS_EVOLUTION), recalculés sur la série actuelle.

Méthode (celle du rapport du 19 octobre 2026) : l'indice de l'onglet Évolution est recalculé depuis les indicateurs bruts de serie_temporelle.json
(min-max commun aux deux années, dimensions = moyenne des indicateurs, p_k de Betti du fichier, alpha = 2,5, beta = 1,5, 0-10 sur les deux années).
Effet d'un indicateur pour une commune = indice 2021 - indice 2021 recalculé avec cet indicateur à sa valeur de 2016, à échelle inchangée.

Usage (racine du dépôt) : python3 analyses/variations_evolution/calculer_variations.py  ->  chiffres.json dans ce dossier.
"""
import json
import math
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
WEB = RACINE / "stage_ambroise" / "Code" / "WEB"
SORTIE = Path(__file__).resolve().parent / "chiffres.json"
ALPHA, BETA = 2.5, 1.5
A0, A1 = "2016", "2021"


def moyenne(x):
    x = list(x)
    return sum(x) / len(x)


def ecart_type(x):
    x = list(x)
    m = moyenne(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / len(x))


def correlation(a, b):
    a, b = list(a), list(b)
    ma, mb = moyenne(a), moyenne(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else float("nan")


def covariance(a, b):
    a, b = list(a), list(b)
    ma, mb = moyenne(a), moyenne(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / len(a)


class Modele:
    """Indice de l'onglet Évolution à échelle figée (bornes, p_k et passage à 0-10 de la série)."""

    def __init__(self, d):
        self.d = d
        self.ks = d["indicateurs"]
        self.dims = d["dimensions"]
        self.pk = d["p_k_betti"]
        obs = [(c, a) for a in (A0, A1) for c in d["communes"]]
        brut = {o: d["communes"][o[0]][o[1]]["indicateurs"] for o in obs}
        self.lo = {k: min(brut[o][k] for o in obs) for k in self.ks}
        self.hi = {k: max(brut[o][k] for o in obs) for k in self.ks}
        bruts = [self.brut(brut[o])[0] for o in obs]
        self.bmin, self.bmax = min(bruts), max(bruts)
        dims = [self.brut(brut[o])[1] for o in obs]
        self.dmin = {g: min(x[g] for x in dims) for g in self.dims}
        self.dmax = {g: max(x[g] for x in dims) for g in self.dims}

    def brut(self, ind):
        norm = {k: (ind[k] - self.lo[k]) / (self.hi[k] - self.lo[k]) for k in self.ks}
        dim = {g: sum(norm[k] for k in ks) / len(ks) for g, ks in self.dims.items()}
        somme = sum(self.pk[g] * dim[g] ** BETA for g in self.dims)
        return (1 / 3) * somme ** (ALPHA / BETA), dim

    def score(self, ind):
        b, dim = self.brut(ind)
        s = {"OppChoVec": (b - self.bmin) / (self.bmax - self.bmin) * 10}
        for g in self.dims:
            s[g] = (dim[g] - self.dmin[g]) / (self.dmax[g] - self.dmin[g]) * 10
        return s


def calculer():
    d = json.loads((WEB / "serie_temporelle.json").read_text(encoding="utf-8"))
    m = Modele(d)
    noms = sorted(d["communes"])
    C = d["communes"]
    ind = {a: {c: C[c][a]["indicateurs"] for c in noms} for a in (A0, A1)}
    sc = {a: {c: m.score(ind[a][c]) for c in noms} for a in (A0, A1)}
    # contrôle : les scores recalculés sont ceux du fichier
    ecart = max(abs(sc[a][c][v] - C[c][a]["scores_0_10"][v]) for a in (A0, A1) for c in noms for v in ("OppChoVec", "Opp", "Cho", "Vec"))
    assert ecart < 1e-9, ecart
    pop = {a: {c: C[c][a]["composantes"]["Cho2"]["population"] for c in noms} for a in (A0, A1)}
    var = {c: sc[A1][c]["OppChoVec"] - sc[A0][c]["OppChoVec"] for c in noms}
    R = {"controle_recalcul_ecart_max": ecart, "p_k_betti": m.pk}

    # ---- niveaux moyens et classement des variations
    R["moyennes"] = {v: [moyenne(sc[a][c][v] for c in noms) for a in (A0, A1)] for v in ("OppChoVec", "Opp", "Cho", "Vec")}
    R["progression_stable_recul_seuil_0_5"] = [sum(var[c] > 0.5 for c in noms), sum(abs(var[c]) <= 0.5 for c in noms), sum(var[c] < -0.5 for c in noms)]
    R["hausse_baisse_strictes"] = [sum(var[c] > 0 for c in noms), sum(var[c] < 0 for c in noms)]

    # ---- effet de chaque indicateur
    effets = {k: {} for k in m.ks}
    for c in noms:
        for k in m.ks:
            x = dict(ind[A1][c])
            x[k] = ind[A0][c][k]
            effets[k][c] = sc[A1][c]["OppChoVec"] - m.score(x)["OppChoVec"]
    interaction = {c: var[c] - sum(effets[k][c] for k in m.ks) for c in noms}
    vv = ecart_type(var.values()) ** 2
    lignes = []
    for k in m.ks:
        n0 = {c: (ind[A0][c][k] - m.lo[k]) / (m.hi[k] - m.lo[k]) for c in noms}
        n1 = {c: (ind[A1][c][k] - m.lo[k]) / (m.hi[k] - m.lo[k]) for c in noms}
        dn = [n1[c] - n0[c] for c in noms]
        lignes.append({
            "indicateur": k,
            "moyenne": [moyenne(ind[A0][c][k] for c in noms), moyenne(ind[A1][c][k] for c in noms)],
            "variation_normalisee": moyenne(dn),
            "hausse_baisse_0_02": [sum(x > 0.02 for x in dn), sum(x < -0.02 for x in dn)],
            "effet_moyen": moyenne(effets[k].values()),
            "part_variance": covariance(effets[k].values(), var.values()) / vv,
            "ecart_type_effet": ecart_type(effets[k].values()),
            "correlation_2016_2021": correlation((ind[A0][c][k] for c in noms), (ind[A1][c][k] for c in noms)),
        })
    R["indicateurs"] = lignes
    R["interaction"] = {"moyenne": moyenne(interaction.values()), "part_variance": covariance(interaction.values(), var.values()) / vv}
    R["variation_moyenne_indice"] = moyenne(var.values())

    # ---- sensibilité : +10 % de l'étendue d'un indicateur (2021, toutes communes, échelle figée)
    sens = {}
    for k in m.ks:
        e = []
        for c in noms:
            x = dict(ind[A1][c])
            x[k] = x[k] + 0.1 * (m.hi[k] - m.lo[k])
            e.append(m.score(x)["OppChoVec"] - sc[A1][c]["OppChoVec"])
        sens[k] = moyenne(e)
    R["effet_10pct_etendue"] = sens
    R["cho2_un_point"] = sens["Cho2"] / (0.1 * (m.hi["Cho2"] - m.lo["Cho2"]))
    R["echelle"] = {k: [m.lo[k], m.hi[k]] for k in m.ks}

    # ---- composantes d'Opp4, Cho2
    comp = lambda a, c, k, s: C[c][a]["composantes"][k][s]
    R["opp4_composantes"] = {s: [moyenne(comp(a, c, "Opp4", s) for c in noms) for a in (A0, A1)] for s in ("g4", "debit", "fibre")}
    R["opp4_g4_sous_50"] = [sum(comp(a, c, "Opp4", "g4") < 50 for c in noms) for a in (A0, A1)]
    R["cho2_etrangers_adultes_corse_pct"] = [100 * sum(comp(a, c, "Cho2", "etrangers_18_plus") for c in noms) / sum(comp(a, c, "Cho2", "pop_18_plus") for c in noms) for a in (A0, A1)]
    R["opp2_nuit_jour"] = {s: [moyenne(comp(a, c, "Opp2", s) for c in noms) for a in (A0, A1)] for s in ("nuit", "jour")}

    # ---- drapeau transports d'Opp3
    drap = {c: (comp(A0, c, "Opp3", "transport_commun") > 0, comp(A1, c, "Opp3", "transport_commun") > 0) for c in noms}
    perd = [c for c in noms if drap[c] == (True, False)]
    gagne = [c for c in noms if drap[c] == (False, True)]
    R["opp3_drapeau"] = {"changements": len(perd) + len(gagne), "perdent": len(perd), "gagnent": len(gagne),
                         "effet_perdent": moyenne(effets["Opp3"][c] for c in perd) if perd else None,
                         "effet_gagnent": moyenne(effets["Opp3"][c] for c in gagne) if gagne else None}

    # ---- par taille de commune (population 2021)
    classes = [("moins de 100", lambda p: p < 100), ("100 à 999", lambda p: 100 <= p < 1000), ("1 000 et plus", lambda p: p >= 1000)]
    tailles = []
    for lib, f in classes:
        g = [c for c in noms if f(pop[A1][c])]
        vg = [var[c] for c in g]
        vvg = ecart_type(vg) ** 2
        tailles.append({
            "classe": lib, "communes": len(g), "variation_moyenne": moyenne(vg), "ecart_type": ecart_type(vg),
            "correlation_indice_2016_2021": correlation((sc[A0][c]["OppChoVec"] for c in g), (sc[A1][c]["OppChoVec"] for c in g)),
            "part_variance_opp4": covariance((effets["Opp4"][c] for c in g), vg) / vvg,
            "part_variance_cho2": covariance((effets["Cho2"][c] for c in g), vg) / vvg,
            "ecart_type_variation_cho2": ecart_type(ind[A1][c]["Cho2"] - ind[A0][c]["Cho2"] for c in g),
            "opp4": {s: [moyenne(comp(a, c, "Opp4", s) for c in g) for a in (A0, A1)] for s in ("g4", "debit", "fibre")},
        })
    R["tailles"] = tailles

    # ---- grandes communes (plus de 6 000 habitants en 2021)
    grandes = sorted((c for c in noms if pop[A1][c] > 6000), key=lambda c: -pop[A1][c])
    R["grandes_communes"] = [{
        "commune": c, "population_2021": pop[A1][c], "indice": [sc[A0][c]["OppChoVec"], sc[A1][c]["OppChoVec"]], "variation": var[c],
        "effets_principaux": sorted(((k, effets[k][c]) for k in m.ks), key=lambda t: -abs(t[1]))[:3],
    } for c in grandes]

    # ---- EPCI (pro rata de la population de chaque année, comme l'onglet)
    epcis = json.loads((WEB / "epci_agregation.json").read_text(encoding="utf-8"))["epci"]
    lignes_epci = []
    for e in epcis:
        ns = [n for n in e["communes"] if n in C]
        s = {}
        for a in (A0, A1):
            poids = sum(pop[a][n] for n in ns)
            agr = {k: sum(pop[a][n] * ind[a][n][k] for n in ns) / poids for k in m.ks}
            s[a] = m.score(agr)
        lignes_epci.append({"epci": e["nom"], "indice": [s[A0]["OppChoVec"], s[A1]["OppChoVec"]],
                            "variation": {v: s[A1][v] - s[A0][v] for v in ("OppChoVec", "Opp", "Cho", "Vec")}})
    lignes_epci.sort(key=lambda x: -x["variation"]["OppChoVec"])
    R["epci"] = lignes_epci

    # ---- contrôles
    p300 = [c for c in noms if pop[A1][c] >= 300]
    R["controles"] = {
        "correlation_croissance_pop_variation_300_plus": correlation(((pop[A1][c] - pop[A0][c]) / pop[A0][c] for c in p300), (var[c] for c in p300)),
        "communes_300_plus": len(p300),
        "croissance_population_corse_pct": 100 * (sum(pop[A1].values()) / sum(pop[A0].values()) - 1),
        "correlation_indice_2016_2021": correlation((sc[A0][c]["OppChoVec"] for c in noms), (sc[A1][c]["OppChoVec"] for c in noms)),
        "secret_statistique_vec1": [sum(C[c][a]["vec1_departementale"] for c in noms) for a in (A0, A1)],
    }

    # ---- sensibilité à l'inflation (Vec1 2021 divisé par 1 + x, échelle figée)
    infl = []
    for x in (0.0, 0.04, 0.06, 0.08):
        v, vec = [], []
        for c in noms:
            y = dict(ind[A1][c])
            y["Vec1"] = y["Vec1"] / (1 + x)
            s = m.score(y)
            v.append(s["OppChoVec"] - sc[A0][c]["OppChoVec"])
            vec.append(s["Vec"] - sc[A0][c]["Vec"])
        infl.append({"inflation": x, "variation_indice": moyenne(v), "variation_vec": moyenne(vec), "progression_recul_0_5": [sum(t > 0.5 for t in v), sum(t < -0.5 for t in v)]})
    R["inflation"] = infl
    return R


if __name__ == "__main__":
    R = calculer()
    SORTIE.write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: R[k] for k in ("moyennes", "progression_stable_recul_seuil_0_5", "variation_moyenne_indice", "interaction", "opp3_drapeau", "controles", "opp4_composantes", "cho2_etrangers_adultes_corse_pct")}, indent=1, ensure_ascii=False))
    for l in R["indicateurs"]:
        print(f"{l['indicateur']:5s} moy {l['moyenne'][0]:10.3f} -> {l['moyenne'][1]:10.3f}  dn {l['variation_normalisee']:+.3f}  h/b {l['hausse_baisse_0_02']}  effet {l['effet_moyen']:+.3f}  var {100*l['part_variance']:5.1f} %  sd {l['ecart_type_effet']:.2f}  r {l['correlation_2016_2021']:.2f}")
    for t in R["tailles"]:
        print(t)

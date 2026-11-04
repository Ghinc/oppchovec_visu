"""
ELECTRE TRI-B (onglet « ELECTRE TRI » de l'appli) : paramètres de l'application et référence Python des tests.

Principe : chaque commune est rangée dans l'une de 4 classes ordonnées en la comparant à 3 profils (limites de classes) qui sont les quartiles Q1, médiane et Q3 de la FRANCE
métropolitaine (Données/electre_tri/profils_france.json) : on mesure la distance au niveau national, pas à la distribution corse. Méthode non compensatoire :
une commune passe un profil si une majorité pondérée d'indicateurs (niveau de coupe lambda) le passe, sans qu'un indicateur très mauvais puisse être totalement compensé (veto optionnel).
Poids = ceux de l'indice (1/12 par indicateur de Opp et Vec, 1/6 par indicateur de Cho). Seuils d'indifférence q = 0,10 et de préférence p = 0,30 fois l'écart interquartile national.
Deux règles d'affectation : pessimiste (la classe est celle du plus haut profil que la commune surclasse) et optimiste ; quand elles diffèrent, la commune est « incomparable » à un profil.

Écrit :
  Code/WEB/electre_tri_parametres.json            paramètres lus par l'appli (Code/WEB/electre_tri.js)
  tests/fixtures/electre_tri_reference.json       classes des 360 communes pour une grille de paramètres, calculées ICI (implémentation numpy indépendante du JavaScript)

Cette implémentation a été validée à 360 communes sur 360 contre la bibliothèque py-mcda (classe ElectreTri, règles pessimiste et optimiste, avec et sans veto) le 2026-10-21.

Usage (depuis stage_ambroise/Code/Python/) :
    python construire_electre_tri.py
"""

import json
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]            # stage_ambroise
WEB = RACINE / "Code" / "WEB"
DONNEES = RACINE / "Données" / "electre_tri"
FIXTURES = RACINE.parent / "tests" / "fixtures"

INDICATEURS = ["Opp1", "Opp2", "Opp3", "Opp4", "Cho1", "Cho2", "Vec1", "Vec2", "Vec3", "Vec4"]
DIMENSIONS = {"Opp": ["Opp1", "Opp2", "Opp3", "Opp4"], "Cho": ["Cho1", "Cho2"], "Vec": ["Vec1", "Vec2", "Vec3", "Vec4"]}
# poids de l'indice : 0,25 par indicateur de Opp et de Vec, 0,5 par indicateur de Cho, puis dimensions à poids égaux (1/3)
POIDS = np.array([1 / 12] * 4 + [1 / 6] * 2 + [1 / 12] * 4)
Q_FRAC, P_FRAC, V_FRAC = 0.10, 0.30, 3.0
# Noms en mots simples (fiche d'une commune) et formulation de la capacité visée (infobulle)
NOMS = {
    "Opp1": ("Éducation", "Avoir une bonne éducation"), "Opp2": ("Diversité sociale", "Être inséré dans un environnement social diversifié"),
    "Opp3": ("Mobilité", "Avoir les moyens de la mobilité minimale"), "Opp4": ("Connectivité", "Avoir accès aux technologies de l'information (4G, débit, fibre)"),
    "Cho1": ("Quartiers prioritaires", "Ne pas être discriminé (population vivant en quartier prioritaire)"), "Cho2": ("Droit de vote", "Avoir les moyens d'influencer les décisions politiques (part des Français de 18 ans et plus parmi les 16 ans et plus)"),
    "Vec1": ("Revenu", "Avoir un revenu décent"), "Vec2": ("Logement", "Avoir un logement décent"),
    "Vec3": ("Emploi stable", "Avoir un emploi stable"), "Vec4": ("Services", "Être proche des services de la vie courante (20 minutes en voiture)"),
}
IQR_CHO1 = 1.0                  # Cho1 : Q1 = médiane = Q3 = 0 ; on prend 1 point de log-population comme écart de référence
LAMBDA = {"defaut": 0.70, "min": 0.55, "max": 0.85, "pas": 0.01}
ROBUSTESSE = {"tirages": 400, "graine": 42, "concentration_poids": 40, "lambda": [0.6, 0.8], "q_frac": [0.05, 0.20], "p_sur_q": [2.0, 4.0]}
CLASSES = [
    {"cle": "tres_en_retrait", "libelle": "Bien en deçà du niveau national", "court": "Bien en deçà", "couleur": "#b2182b", "description": "sous le premier quartile national sur la majorité des indicateurs"},
    {"cle": "en_retrait", "libelle": "En deçà du niveau national", "court": "En deçà", "couleur": "#ef8a62", "description": "entre le premier quartile et la médiane nationale"},
    {"cle": "niveau_national", "libelle": "Au niveau national ou au-dessus", "court": "Niveau national", "couleur": "#67a9cf", "description": "entre la médiane et le troisième quartile nationaux"},
    {"cle": "quart_superieur", "libelle": "Quart supérieur national", "court": "Quart supérieur", "couleur": "#2166ac", "description": "au-dessus du troisième quartile national"},
]


# ------------------------------------------------------------------ ELECTRE TRI-B (numpy)
def concordance_partielle(ga, gb, q, p):
    """c_j(a, b) : « a est au moins aussi bon que b » (a : N x m, b : m)."""
    d = ga - gb
    with np.errstate(divide="ignore", invalid="ignore"):
        lin = (d + p) / (p - q)
    return np.where(d >= -q, 1.0, np.where(d <= -p, 0.0, lin))


def discordance(ga, gb, p, v):
    """d_j : veto de b contre « a au moins aussi bon que b »."""
    ecart = gb - ga
    with np.errstate(divide="ignore", invalid="ignore"):
        lin = (ecart - p) / (v - p)
    d = np.where(ecart <= p, 0.0, np.where(ecart >= v, 1.0, lin))
    return np.where(np.isinf(v), 0.0, d)


def credibilite(c, d, w):
    """sigma = C x produit sur les critères où d > C de (1 - d) / (1 - C) ; c, d : N x m."""
    C = (w * c).sum(axis=1)
    facteur = np.where(d > C[:, None], (1 - d) / np.maximum(1 - C[:, None], 1e-12), 1.0)
    return C * facteur.prod(axis=1)


def electre_tri(g, profils, w, q, p, v, lam):
    """Classes pessimiste et optimiste, de 0 (la plus basse) à H (la plus haute). g : N x m ; profils : H x m croissants."""
    N, H = g.shape[0], profils.shape[0]
    a_surclasse = np.stack([credibilite(concordance_partielle(g, profils[h], q, p), discordance(g, profils[h], p, v), w) >= lam for h in range(H)], axis=1)
    b_surclasse = np.stack([credibilite(concordance_partielle(profils[h][None, :], g, q, p), discordance(profils[h][None, :], g, p, v), w) >= lam for h in range(H)], axis=1)
    pess = np.zeros(N, dtype=int)
    for h in range(H - 1, -1, -1):
        pess = np.where((pess == 0) & a_surclasse[:, h], h + 1, pess)
    opt = np.full(N, H, dtype=int)
    trouve = np.zeros(N, dtype=bool)
    for h in range(H):
        pref = b_surclasse[:, h] & ~a_surclasse[:, h]
        opt = np.where(~trouve & pref, h, opt)
        trouve |= pref
    return pess, opt


def parametres_numeriques(profils_france, q_frac=Q_FRAC, p_frac=P_FRAC, v_frac=None, inverser=()):
    """Profils (3 x 10), seuils q, p, v et sens, comme dans l'application."""
    prof = np.array([[profils_france[k]["q1"], profils_france[k]["mediane"], profils_france[k]["q3"]] for k in INDICATEURS]).T
    iqr = np.array([profils_france[k]["q3"] - profils_france[k]["q1"] for k in INDICATEURS])
    iqr[INDICATEURS.index("Cho1")] = IQR_CHO1
    q = q_frac * iqr
    p = np.maximum(p_frac * iqr, q + 1e-9)
    v = np.full(len(INDICATEURS), np.inf) if v_frac is None else np.maximum(v_frac * iqr, p + 1e-9)
    sens = np.ones(len(INDICATEURS))
    for k in inverser:                                  # critère à minimiser : on passe à l'opposé, profils renversés pour rester croissants
        i = INDICATEURS.index(k)
        sens[i] = -1
        prof[:, i] = -prof[::-1, i]
    return prof, q, p, v, sens, iqr


def classer(g, profils_france, lam, w=POIDS, **kw):
    prof, q, p, v, sens, _ = parametres_numeriques(profils_france, **kw)
    return electre_tri(g * sens, prof, w, q, p, v, lam)


def stabilite(g, profils_france, config=ROBUSTESSE):
    """Part des tirages (poids, lambda, seuils) qui donnent à la commune sa classe pessimiste la plus fréquente."""
    rng = np.random.default_rng(config["graine"])
    cpt = np.zeros((g.shape[0], 4))
    for _ in range(config["tirages"]):
        w = rng.dirichlet(POIDS * config["concentration_poids"])
        qf = rng.uniform(*config["q_frac"])
        pf = qf * rng.uniform(*config["p_sur_q"])
        ps, _ = classer(g, profils_france, rng.uniform(*config["lambda"]), w=w, q_frac=qf, p_frac=pf)
        cpt[np.arange(g.shape[0]), ps] += 1
    return cpt.max(axis=1) / config["tirages"], cpt.argmax(axis=1)


# ------------------------------------------------------------------ fichiers
def main():
    profils_json = json.loads((DONNEES / "profils_france.json").read_text(encoding="utf-8"))
    profils_france = profils_json["profils"]
    calibrage = json.loads((DONNEES / "calibrage_france.json").read_text(encoding="utf-8"))
    data = json.loads((WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    if isinstance(data, dict) and "Zone" in next(iter(data.values())):
        data = {v["Zone"]: v for v in data.values()}
    communes = sorted(data)
    g = np.array([[float(data[c][k]) for k in INDICATEURS] for c in communes])

    prof, q, p, v, sens, iqr = parametres_numeriques(profils_france, v_frac=V_FRAC)
    poids_dim = {k: float(POIDS[i]) for i, k in enumerate(INDICATEURS)}
    dimension_de = {k: d for d, ks in DIMENSIONS.items() for k in ks}
    criteres = []
    for i, k in enumerate(INDICATEURS):
        criteres.append({
            "cle": k, "indicateur": "Indicateur_" + k, "nom": NOMS[k][0], "capacite": NOMS[k][1], "dimension": dimension_de[k], "poids": poids_dim[k], "sens": 1,
            "profils": [profils_france[k]["q1"], profils_france[k]["mediane"], profils_france[k]["q3"]], "iqr": float(iqr[i]),
            "provenance": profils_france[k]["provenance"],
        })
    parametres = {
        "version": 1,
        "description": "Paramètres de l'onglet ELECTRE TRI : profils = quartiles de la France métropolitaine, poids de l'indice, seuils proportionnels à l'écart interquartile national. Généré par Code/Python/construire_electre_tri.py.",
        "genere_a_partir_de": "Données/electre_tri/profils_france.json et calibrage_france.json",
        "criteres": criteres,
        "seuils": {"q_frac": Q_FRAC, "p_frac": P_FRAC, "v_frac": V_FRAC, "iqr_cho1": IQR_CHO1},
        "lambda": LAMBDA, "classes": CLASSES, "robustesse": ROBUSTESSE, "calibrage_france": calibrage,
        "profils_calcules_le": profils_json["calcule_le"], "population_de_reference": profils_json["population_de_reference"],
    }
    (WEB / "electre_tri_parametres.json").write_text(json.dumps(parametres, indent=1, ensure_ascii=False), encoding="utf-8")

    # référence Python pour les tests du JavaScript : grille de paramètres sur les 360 communes
    grille = {}
    for lam in (0.55, 0.60, 0.70, 0.80):
        for veto in (None, V_FRAC):
            for inv in ((), ("Opp2",)):
                ps, op = classer(g, profils_france, lam, v_frac=veto, inverser=inv)
                cle = f"lambda={lam:.2f};veto={'aucun' if veto is None else veto};opp2={'inverse' if inv else 'normal'}"
                grille[cle] = {"lambda": lam, "veto": veto, "opp2_inverse": bool(inv), "pessimiste": ps.tolist(), "optimiste": op.tolist()}
    ps, op = classer(g, profils_france, 0.70, q_frac=0.05, p_frac=0.15)
    grille["lambda=0.70;veto=aucun;opp2=normal;q=0.05;p=0.15"] = {"lambda": 0.70, "veto": None, "opp2_inverse": False, "q_frac": 0.05, "p_frac": 0.15, "pessimiste": ps.tolist(), "optimiste": op.tolist()}
    stab, modale = stabilite(g, profils_france)
    reference = {
        "description": "Classes ELECTRE TRI des 360 communes (ordre alphabétique des noms) calculées par construire_electre_tri.py (numpy), pour une grille de lambda, de veto et de sens d'Opp2. Sert à vérifier l'implémentation JavaScript.",
        "communes": communes, "grille": grille,
        "stabilite": {"config": ROBUSTESSE, "mediane": float(np.median(stab)), "part_au_moins_80_pct": float((stab >= 0.8).mean()), "classe_modale": modale.tolist()},
    }
    FIXTURES.mkdir(parents=True, exist_ok=True)
    (FIXTURES / "electre_tri_reference.json").write_text(json.dumps(reference, ensure_ascii=False), encoding="utf-8")
    ps, op = classer(g, profils_france, LAMBDA["defaut"])
    print(f"{len(communes)} communes ; lambda = {LAMBDA['defaut']} : pessimiste {np.bincount(ps, minlength=4).tolist()}, optimiste {np.bincount(op, minlength=4).tolist()}, "
          f"incomparables {int((ps != op).sum())} ; stabilité médiane {np.median(stab):.2f}")
    print("écrit :", WEB / "electre_tri_parametres.json", "et", FIXTURES / "electre_tri_reference.json")


if __name__ == "__main__":
    sys.exit(main())

"""Chiffres de l'indice OppChoVec cités dans la thèse, recalculés depuis les fichiers de l'application (version these-v1).

Mêmes formules que l'application (script.js, rang_fourchette.js) : scores de dimension 0-1 de data_scores_0_10.json, alpha = 2,5, beta = 1,5,
p_k de Betti = CV x 1 / moyenne des |corrélations| (corrélation de la dimension avec elle-même comprise), normalisés à 1 ; indice ramené à 0-10 par min-max.
Fourchettes de rang : rang_fourchette.js exécuté par Node. Seuils de Jenks : jenkspy (5 classes), comme calculer_jenks_5_classes.py ; une valeur égale à un seuil
reste dans la classe inférieure (règle de l'application).

Usage (racine du dépôt) :
    python3 analyses/chiffres_these/calculer_chiffres_these.py [--coordonnees <communes_corse_coordonnees.csv>] [--sans-reseau]
Sortie : analyses/chiffres_these/chiffres_these.json. Avec le réseau, la position des mairies est lue sur geo.api.gouv.fr (champ « mairie »).
"""
import argparse
import csv
import json
import math
import statistics
import subprocess
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
WEB = RACINE / "stage_ambroise" / "Code" / "WEB"
DONNEES = RACINE / "stage_ambroise" / "Données"
SORTIE = Path(__file__).resolve().parent / "chiffres_these.json"
COORD_DEFAUT = Path("C:/These/outil_visu_lebon/Stage Ambroise/Code/Python/communes_corse_coordonnees.csv")
ALPHA, BETA = 2.5, 1.5
DIMS = ("Opp", "Cho", "Vec")
SUIVIES = ("Ajaccio", "Bastia", "Porto-Vecchio", "Afa", "Érone")


def moyenne(x):
    x = list(x)
    return sum(x) / len(x)


def pearson(a, b):
    ma, mb = moyenne(a), moyenne(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def rangs_moyens(v):
    """Rangs avec ex æquo au rang moyen (pour Spearman)."""
    ordre = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(ordre):
        j = i
        while j + 1 < len(ordre) and v[ordre[j + 1]] == v[ordre[i]]:
            j += 1
        for k in range(i, j + 1):
            r[ordre[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    return pearson(rangs_moyens(a), rangs_moyens(b))


def rangs_competition(d):
    """1 + nombre de communes strictement au-dessus (convention de l'application)."""
    return {c: 1 + sum(1 for w in d.values() if w > v) for c, v in d.items()}


def betti(s01, noms):
    cols = {k: [s01[c][k] for c in noms] for k in DIMS}
    detail = {}
    for k in DIMS:
        m = moyenne(cols[k])
        sd = math.sqrt(sum((x - m) ** 2 for x in cols[k]) / len(noms))
        rho = {k2: pearson(cols[k], cols[k2]) for k2 in DIMS}
        detail[k] = {"moyenne": m, "ecart_type": sd, "cv": sd / m, "correlations": rho,
                     "moyenne_abs_rho": sum(abs(r) for r in rho.values()) / 3}
        detail[k]["p_brut"] = detail[k]["cv"] / detail[k]["moyenne_abs_rho"]
    tot = sum(detail[k]["p_brut"] for k in DIMS)
    for k in DIMS:
        detail[k]["p_k"] = detail[k]["p_brut"] / tot
    return detail


def indice_0_10(s01, noms, pk):
    brut = {c: (1 / 3) * sum(p * s01[c][k] ** BETA for p, k in zip(pk, DIMS)) ** (ALPHA / BETA) for c in noms}
    lo, hi = min(brut.values()), max(brut.values())
    return {c: (v - lo) / (hi - lo) * 10 for c, v in brut.items()}


def classes(valeurs, seuils):
    eff = [0] * 5
    for v in valeurs:
        k = next((i for i, s in enumerate(seuils) if v <= s), 4)
        eff[k] += 1
    return eff


def distance_km(lon1, lat1, lon2, lat2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl, dp = math.radians(lon2 - lon1), p2 - p1
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coordonnees", default=str(COORD_DEFAUT))
    ap.add_argument("--sans-reseau", action="store_true")
    args = ap.parse_args()

    data = json.loads((WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    noms = sorted(data)
    s01 = {c: {k: data[c][f"Score_{k}"] for k in DIMS} for c in noms}
    R = {"communes": len(noms)}

    # ---- poids de Betti, CV, |rho|
    b = betti(s01, noms)
    R["betti"] = b
    pk = [b[k]["p_k"] for k in DIMS]
    idx_b = indice_0_10(s01, noms, pk)
    idx_e = indice_0_10(s01, noms, [1, 1, 1])
    R["indice_fichier_correspond_a"] = {
        "betti": max(abs(idx_b[c] - data[c]["OppChoVec_0_10"]) for c in noms),
        "egaux": max(abs(idx_e[c] - data[c]["OppChoVec_0_10"]) for c in noms),
    }

    # ---- communes à 0 et à 10
    def extremes(d):
        return {"a_0": sorted(c for c in noms if abs(d[c]) < 1e-9), "a_10": sorted(c for c in noms if abs(d[c] - 10) < 1e-9)}
    R["extremes"] = {"indice_betti": extremes(idx_b), "indice_egaux": extremes(idx_e)}
    for k in DIMS:
        R["extremes"][k] = extremes({c: data[c][f"Score_{k}_0_10"] for c in noms})

    # ---- Betti contre poids égaux
    rb, re_ = rangs_competition(idx_b), rangs_competition(idx_e)
    R["spearman_betti_egaux"] = spearman([idx_b[c] for c in noms], [idx_e[c] for c in noms])
    R["deplacement_de_rang"] = {"median": statistics.median(abs(rb[c] - re_[c]) for c in noms), "max": max(abs(rb[c] - re_[c]) for c in noms),
                                "communes_qui_bougent_de_plus_de_10": sum(abs(rb[c] - re_[c]) > 10 for c in noms)}
    R["suivies_ponderations"] = {c: {"betti": [idx_b[c], rb[c]], "egaux": [idx_e[c], re_[c]]} for c in SUIVIES}

    # ---- Jenks
    import jenkspy
    fichier = json.loads((WEB / "seuils_jenks_optimal_gvf.json").read_text(encoding="utf-8"))
    jenks = {}
    series = {"indice_betti": idx_b, "indice_egaux": idx_e}
    for k in DIMS:
        series[k] = {c: data[c][f"Score_{k}_0_10"] for c in noms}
    for nom, d in series.items():
        v = [d[c] for c in noms]
        seuils = jenkspy.jenks_breaks(v, n_classes=5)[1:-1]
        jenks[nom] = {"seuils": seuils, "effectifs": classes(v, seuils)}
    for nom, cle in (("indice_betti", "OppChoVec_0_10"), ("indice_egaux", "OppChoVec_0_10"), ("Opp", "Score_Opp_0_10"), ("Cho", "Score_Cho_0_10"), ("Vec", "Score_Vec_0_10")):
        jenks[nom]["ecart_au_fichier"] = max(abs(a - b2) for a, b2 in zip(jenks[nom]["seuils"], fichier[cle]["breaks"]))
    jenks["fichier_date"] = fichier["metadata"]["date"]
    R["jenks"] = jenks

    # ---- fourchettes de rang (rang_fourchette.js)
    js = ("const f=require(process.argv[1]);const d=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "const c=f.comparerUnites(d);const o={};for(const n of c.noms){o[n]=f.fourchetteRang(c,n);o[n].effectifs=f.effectifsUnite(c,n);}"
          "process.stdout.write(JSON.stringify(o));")
    entree = json.dumps({c: {f"Score_{k}": data[c][f"Score_{k}"] for k in DIMS} for c in noms})
    out = subprocess.run(["node", "-e", js, str(WEB / "rang_fourchette.js")], input=entree, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    four = json.loads(out)
    larg = [four[c]["largeur"] for c in noms]
    R["fourchettes"] = {
        "largeur_min": min(larg), "largeur_mediane": statistics.median(larg), "largeur_max": max(larg),
        "communes_largeur_min": sorted(c for c in noms if four[c]["largeur"] == min(larg)),
        "communes_largeur_max": sorted(c for c in noms if four[c]["largeur"] == max(larg)),
        "fixes": sum(1 for x in larg if x == 0),
        "suivies": {c: {**four[c], "rang_betti": rb[c], "rang_egaux": re_[c]} for c in SUIVIES},
        "controle_rangs_dans_fourchette": all(four[c]["meilleur"] <= rb[c] <= four[c]["pire"] and four[c]["meilleur"] <= re_[c] <= four[c]["pire"] for c in noms),
    }

    # ---- série 2016-2021
    serie = json.loads((WEB / "serie_temporelle.json").read_text(encoding="utf-8"))
    S = serie["communes"]
    var = {c: S[c]["2021"]["scores_0_10"]["OppChoVec"] - S[c]["2016"]["scores_0_10"]["OppChoVec"] for c in S}
    pop21 = {c: S[c]["2021"]["composantes"]["Cho2"]["population"] for c in S}
    def sd(x):
        x = list(x)
        m = moyenne(x)
        return math.sqrt(sum((v - m) ** 2 for v in x) / len(x))
    tailles = {"moins de 100": lambda p: p < 100, "100 à 999": lambda p: 100 <= p < 1000, "1 000 et plus": lambda p: p >= 1000}
    R["serie"] = {
        "moyenne": [moyenne(S[c][a]["scores_0_10"]["OppChoVec"] for c in S) for a in ("2016", "2021")],
        "progression_stable_recul_seuil_0_5": [sum(v > 0.5 for v in var.values()), sum(abs(v) <= 0.5 for v in var.values()), sum(v < -0.5 for v in var.values())],
        "ecart_type_variation_par_taille": {t: {"communes": sum(1 for c in S if f(pop21[c])), "ecart_type": sd(var[c] for c in S if f(pop21[c]))} for t, f in tailles.items()},
        "p_k_betti": serie["p_k_betti"],
    }

    # ---- effectifs cités dans la thèse (indice courant, sources 2023-2025)
    src = json.loads((DONNEES / "indice_v2" / "sources_indice_v2.json").read_text(encoding="utf-8"))["communes"]
    opp1_pop = {c: sum(src[c]["Opp1"][f"niveau{i}"] for i in range(1, 8)) for c in src}
    vec3_actifs = {c: src[c]["Vec3"]["chomeur"] + src[c]["Vec3"]["autres"] + src[c]["Vec3"]["stable"] for c in src}
    opp2_jour = {c: sum(src[c]["Opp2"][f"j{i}"] for i in range(1, 7)) for c in src}
    g4 = {c: src[c]["Opp4"]["g4"] for c in src}
    vec4 = {c: data[c]["Vec4"] for c in noms}
    R["effectifs"] = {
        "opp1_moins_de_100_personnes_18_plus_non_scolarisees": sum(v < 100 for v in opp1_pop.values()),
        "vec3_moins_de_50_actifs": sum(v < 50 for v in vec3_actifs.values()),
        "opp2_moins_de_10_actifs_occupes_de_jour": sum(v < 10 for v in opp2_jour.values()),
        "opp4_4g_100_pct": sum(v >= 100 - 1e-9 for v in g4.values()),
        "vec4_mediane": statistics.median(vec4.values()), "vec4_max": max(vec4.values()), "vec4_commune_max": max(vec4, key=vec4.get),
        "vec4_a_zero": sum(v == 0 for v in vec4.values()),
        "vec1_secret_statistique": sorted(c for c in src if src[c]["Vec1"].get("departemental")),
    }

    # ---- point de départ de Vec4 contre mairie
    coord = {}
    with open(args.coordonnees, encoding="utf-8") as fh:
        for l in csv.DictReader(fh):
            coord[l["code_commune"]] = (l["nom_commune"], float(l["longitude"]), float(l["latitude"]))
    R["vec4_depart"] = {"fichier": args.coordonnees, "communes": len(coord)}
    if not args.sans_reseau:
        mairies = {}
        for dep in ("2A", "2B"):
            url = f"https://geo.api.gouv.fr/departements/{dep}/communes?fields=nom,code,centre,mairie&format=json"
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "oppchovec-these"}), timeout=60) as r:
                for x in json.loads(r.read().decode("utf-8")):
                    mairies[x["code"]] = x
        ecarts = {}
        for code, (nom, lon, lat) in coord.items():
            m = mairies.get(code, {}).get("mairie")
            if m:
                ecarts[nom] = distance_km(lon, lat, *m["coordinates"])
        tri = sorted(ecarts.items(), key=lambda t: -t[1])
        R["vec4_depart"].update({
            "mairies_trouvees": len(ecarts), "ecart_median_km": statistics.median(ecarts.values()), "ecart_max_km": tri[0][1], "commune_ecart_max": tri[0][0],
            "plus_de_3_km": sum(v > 3 for v in ecarts.values()), "plus_de_5_km": sum(v > 5 for v in ecarts.values()),
            "les_plus_decalees": [{"commune": n, "ecart_km": e, "vec4": vec4.get(n), "code": next(k for k, v in coord.items() if v[0] == n),
                                   "depart": coord[next(k for k, v in coord.items() if v[0] == n)][1:], "mairie": mairies[next(k for k, v in coord.items() if v[0] == n)]["mairie"]["coordinates"]}
                                  for n, e in tri[:12]],
            "date_lecture": __import__("datetime").date.today().isoformat(),
        })
    SORTIE.write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    print("écrit :", SORTIE)


if __name__ == "__main__":
    main()

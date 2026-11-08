#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figures de la thèse en PDF vectoriel, en noir et blanc : carte de l'indice et des trois dimensions (poids de Betti, sans routes), schéma d'architecture.

Les valeurs sont recalculées depuis WEB/data_scores_0_10.json avec la formule de l'appli (contrôlée à 9 décimales par tests/python/test_08_js_vs_python.py).
Usage : python figures_these/generer_figures.py [dossier_png]    (dossier_png : écrit aussi un aperçu PNG, pour contrôle)
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import jenkspy
import matplotlib
import numpy as np

matplotlib.use("pdf")
matplotlib.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans", "axes.unicode_minus": False})
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Patch, Rectangle  # noqa: E402

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
WEB = RACINE / "stage_ambroise/Code/WEB"
GEO = RACINE / "stage_ambroise/Données/Commune_Corse.geojson"
ALPHA, BETA = 2.5, 1.5
INDICATEURS = {"Opp": ["Opp1", "Opp2", "Opp3", "Opp4"], "Cho": ["Cho1", "Cho2"], "Vec": ["Vec1", "Vec2", "Vec3", "Vec4"]}
GRIS = ["#f2f2f2", "#c9c9c9", "#969696", "#5c5c5c", "#1c1c1c"]      # une seule teinte, du clair au foncé ; à lire avec la légende
VILLES = {"Ajaccio": (8.7369, 41.9267), "Bastia": (9.4503, 42.7028), "Corte": (9.1508, 42.3063), "Porto-Vecchio": (9.2795, 41.5914), "Calvi": (8.7575, 42.5677)}
DECALAGE_VILLES = {"Ajaccio": (-5, -3, "right"), "Bastia": (5, 0, "left"), "Corte": (5, 3, "left"), "Porto-Vecchio": (5, 0, "left"), "Calvi": (-5, 0, "right")}


def calculer_scores():
    """Renvoie {nom : indice sur 10}, {dimension : {nom : score sur 10}} et les poids p_k de Betti, comme l'appli au chargement."""
    d = json.loads((WEB / "data_scores_0_10.json").read_text(encoding="utf-8"))
    noms = list(d)
    normalise = {}
    for k in sum(INDICATEURS.values(), []):
        v = np.array([d[n][k] for n in noms], float)
        normalise[k] = (v - v.min()) / (v.max() - v.min())
    dims = {dk: np.mean([normalise[k] for k in ks], axis=0) for dk, ks in INDICATEURS.items()}
    A = np.array([dims[k] for k in INDICATEURS])
    cv = A.std(axis=1) / A.mean(axis=1)
    pk = cv / np.abs(np.corrcoef(A)).mean(axis=1)
    pk = pk / pk.sum()
    brut = (1 / 3) * ((pk[:, None] * A ** BETA).sum(axis=0)) ** (ALPHA / BETA)
    indice = 10 * (brut - brut.min()) / (brut.max() - brut.min())
    scores = {dk: {n: d[n][f"Score_{dk}_0_10"] for n in noms} for dk in INDICATEURS}
    return dict(zip(noms, indice)), scores, dict(zip(INDICATEURS, pk))


def virgule(x):
    return f"{x:.2f}".replace(".", ",")


def carte(valeurs, seuils, titre, sortie, apercu=None):
    communes = gpd.read_file(GEO).to_crs(2154)
    communes["valeur"] = communes["nom"].map(valeurs)
    if communes["valeur"].isna().any():
        raise ValueError("commune sans valeur : " + ", ".join(communes.loc[communes["valeur"].isna(), "nom"]))
    communes["classe"] = np.searchsorted(seuils, communes["valeur"].values, side="left")      # valeur <= seuil : même convention que l'appli
    fig, ax = plt.subplots(figsize=(5.2, 7.0))
    communes.plot(ax=ax, color=[GRIS[c] for c in communes["classe"]], edgecolor="#555555", linewidth=0.18)
    communes.dissolve().boundary.plot(ax=ax, color="black", linewidth=0.55)

    villes = gpd.GeoSeries(gpd.points_from_xy(*zip(*VILLES.values())), crs=4326).to_crs(2154)
    for (nom, (dx, dy, cote)), p in zip(DECALAGE_VILLES.items(), villes):
        ax.plot(p.x, p.y, "o", ms=3.4, mfc="white", mec="black", mew=0.7, zorder=5)
        ax.annotate(nom, (p.x, p.y), xytext=(dx, dy), textcoords="offset points", ha=cote, va="center", fontsize=7.5,
                    bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none", "alpha": 0.9}, zorder=6)

    xmin, ymin, xmax, ymax = communes.total_bounds
    ax.set_xlim(xmin - 42000, xmax + 32000)
    ax.set_ylim(ymin - 9000, ymax + 6000)
    ax.set_aspect("equal")
    ax.set_axis_off()

    bas = [f"≤ {virgule(seuils[0])}"] + [f"{virgule(a)} – {virgule(b)}" for a, b in zip(seuils, seuils[1:])] + [f"> {virgule(seuils[-1])}"]
    effectifs = np.bincount(communes["classe"], minlength=5)
    poignees = [Patch(facecolor=g, edgecolor="black", linewidth=0.4, label=f"{t}  ({n})") for g, t, n in zip(GRIS, bas, effectifs)]
    ax.legend(handles=poignees[::-1], title=titre, loc="lower left", bbox_to_anchor=(0.0, 0.0), frameon=False, fontsize=8, title_fontsize=8.5,
              alignment="left", handlelength=1.5, handleheight=1.1, labelspacing=0.35)

    # échelle (50 km) et nord
    x0, y0 = xmax - 24000, ymin + 9000
    ax.add_patch(Rectangle((x0, y0), 50000, 1100, fc="black", ec="none"))
    ax.text(x0 + 25000, y0 + 2200, "50 km", ha="center", va="bottom", fontsize=7.5)
    xn, yn = xmin - 22000, ymax - 9000
    ax.add_patch(FancyArrowPatch((xn, yn - 15000), (xn, yn + 2000), arrowstyle="-|>", mutation_scale=8, lw=0.8, color="black", shrinkA=0, shrinkB=0))
    ax.text(xn, yn + 3500, "N", ha="center", va="bottom", fontsize=8)

    fig.savefig(sortie, format="pdf", bbox_inches="tight", pad_inches=0.04)
    if apercu:
        fig.savefig(Path(apercu) / (Path(sortie).stem + ".png"), format="png", dpi=110, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    return effectifs


def schema(sortie, apercu=None):
    colonnes = [
        ("Sources", "une fois, hors dépôt", ["INSEE : recensement 2023,", "QPV 2024, BPE 2024", "ARCEP, T4 2024", "DGFiP, IRCOM 2024", "OSRM, OpenStreetMap", "Réseaux de bus", "France entière :", "34 689 communes"]),
        ("Python", "une fois, sur le poste", ["construire_indice_v2", "cho2_droit_de_vote", "regenerer_data_scores", "calculer_jenks_5_classes", "exporter_sous_composantes", "exporter_details_calcul", "construire_epci_*", "calibrer_*, poids_betti", "construire_electre_tri"]),
        ("Fichiers figés", "versionnés dans le dépôt", ["sources_indice_v2.json", "data_scores_0_10.json", "seuils_jenks_…_gvf.json", "sous_composantes.json", "details_calcul.json", "electre_tri_parametres.json", "epci_agregation.json", "serie_temporelle.json", "contours, routes, *.xlsx"]),
        ("Navigateur", "à chaque ouverture", ["script.js : scores, p_k,", "indice, Jenks, curseurs", "rang_fourchette.js,", "comparer.js : comparaison", "electre_tri.js : classes,", "400 tirages", "epci.js : agrégation", "evolution.js : 2016-2021", "Leaflet, Chart.js (CDN)"]),
        ("Interface", "sept onglets", ["OppChoVec, Opp, Cho, Vec", "Comparer ma commune", "Évolution, ELECTRE TRI", "Panneau d'une commune", "Barre latérale", "Échelle EPCI", "Téléchargements", "Provenance des données"]),
    ]
    L, E, H, H0 = 2.02, 0.5, 3.02, 1.42                  # largeur d'une colonne, espace, hauteur, bas des colonnes
    fig, ax = plt.subplots(figsize=(11.0, 5.05))
    x = [i * (L + E) for i in range(5)]
    for xi, (titre, sous, lignes) in zip(x, colonnes):
        ax.add_patch(Rectangle((xi, H0), L, H, fc="white", ec="black", lw=0.8))
        ax.text(xi + L / 2, H0 + H + 0.1, titre, ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.text(xi + L / 2, H0 + H - 0.12, sous, ha="center", va="top", fontsize=7.2, style="italic")
        for j, t in enumerate(lignes):
            ax.text(xi + 0.08, H0 + H - 0.48 - j * 0.285, t, ha="left", va="top", fontsize=6.7)
    fleche = {"arrowstyle": "-|>", "mutation_scale": 9, "lw": 0.9, "color": "black", "shrinkA": 0, "shrinkB": 0}
    for i, t in enumerate(["extrait", "écrit", "fetch"]):
        y = H0 + H / 2
        ax.add_patch(FancyArrowPatch((x[i] + L, y), (x[i + 1], y), **fleche))
        ax.text(x[i] + L + E / 2, y + 0.06, t, ha="center", va="bottom", fontsize=6.8)
    ax.add_patch(FancyArrowPatch((x[3] + L, H0 + H * 0.64), (x[4], H0 + H * 0.64), **fleche))
    ax.text(x[3] + L + E / 2, H0 + H * 0.64 + 0.06, "affiche", ha="center", va="bottom", fontsize=6.8)
    ax.add_patch(FancyArrowPatch((x[4], H0 + H * 0.36), (x[3] + L, H0 + H * 0.36), **fleche))
    ax.text(x[3] + L + E / 2, H0 + H * 0.36 + 0.06, "réglages", ha="center", va="bottom", fontsize=6.8)

    # contrôle : Python <-> navigateur
    y_t = H0 - 0.2
    ax.add_patch(FancyArrowPatch((x[1] + L / 2, H0), (x[1] + L / 2, y_t), arrowstyle="-", lw=0.8, ls=(0, (4, 3)), color="black", shrinkA=0, shrinkB=0))
    ax.add_patch(FancyArrowPatch((x[1] + L / 2, y_t), (x[3] + L / 2, y_t), arrowstyle="-", lw=0.8, ls=(0, (4, 3)), color="black", shrinkA=0, shrinkB=0))
    ax.add_patch(FancyArrowPatch((x[3] + L / 2, y_t), (x[3] + L / 2, H0), arrowstyle="-", lw=0.8, ls=(0, (4, 3)), color="black", shrinkA=0, shrinkB=0))
    ax.text((x[1] + x[3] + L) / 2, y_t - 0.05, "tests : le navigateur retrouve Python à 9 décimales", ha="center", va="top", fontsize=7.3)

    # bandes de Sprague (1980)
    ax.text(x[0], 0.82, "Correspondance avec Sprague (1980)", ha="left", va="bottom", fontsize=8.5, fontweight="bold")
    hb = 0.32
    bandes = [(x[0], x[2] + L, 0.46, "#e4e4e4", "Données : sources, préparation Python, fichiers figés"),
              (x[1], x[3] + L, 0.08, "#ffffff", "Modèles : formules et paramètres fixés en Python, exécutés dans le navigateur"),
              (x[4], x[4] + L, 0.46, "#bdbdbd", "Dialogue")]
    for a, b, y, fond, t in bandes:
        ax.add_patch(Rectangle((a, y), b - a, hb, fc=fond, ec="black", lw=0.8))
        ax.text((a + b) / 2, y + hb / 2, t, ha="center", va="center", fontsize=8)
    ax.set_xlim(-0.03, x[4] + L + 0.03)
    ax.set_ylim(0.03, H0 + H + 0.42)
    ax.set_aspect("auto")
    ax.set_axis_off()
    fig.savefig(sortie, format="pdf", bbox_inches="tight", pad_inches=0.04)
    if apercu:
        fig.savefig(Path(apercu) / (Path(sortie).stem + ".png"), format="png", dpi=120, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    apercu = sys.argv[1] if len(sys.argv) > 1 else None
    indice, scores, pk = calculer_scores()
    print("p_k :", {k: round(float(v), 4) for k, v in pk.items()})
    seuils = {k: v["breaks"] for k, v in json.loads((WEB / "seuils_jenks_optimal_gvf.json").read_text(encoding="utf-8")).items() if k != "metadata"}
    # Indice : Jenks sur les 360 valeurs, comme le navigateur ; dimensions : seuils du fichier lu par l'appli
    b_indice = jenkspy.jenks_breaks(list(indice.values()), n_classes=5)[1:-1]
    print("seuils indice :", [round(b, 2) for b in b_indice])
    for fichier, valeurs, s, titre in [
        ("carte_indice_oppchovec.pdf", indice, b_indice, "Indice OppChoVec sur 10\n(poids de Betti ; communes)"),
        ("carte_dimension_opp.pdf", scores["Opp"], seuils["Score_Opp_0_10"], "Score Opp sur 10\n(communes)"),
        ("carte_dimension_cho.pdf", scores["Cho"], seuils["Score_Cho_0_10"], "Score Cho sur 10\n(communes)"),
        ("carte_dimension_vec.pdf", scores["Vec"], seuils["Score_Vec_0_10"], "Score Vec sur 10\n(communes)"),
    ]:
        print(fichier, carte(valeurs, s, titre, ICI / fichier, apercu))
    schema(ICI / "schema_architecture.pdf", apercu)


if __name__ == "__main__":
    main()

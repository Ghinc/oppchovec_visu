"""
Construit une version COMPARABLE dans le temps de l'indice OppChoVec pour deux années (2016 et 2021), pour les 360 communes corses.
Écrit Code/WEB/serie_temporelle.json (lu par l'onglet « Évolution » de l'appli).

Principe : mêmes sources, mêmes définitions, mêmes bornes de normalisation pour les deux années. On ne garde que les indicateurs pour lesquels une
source homogène existe aux deux dates : les 10 indicateurs d'OppChoVec. Les sources ne sont pas toujours celles de l'appli (Opp1 sur 4 niveaux de diplôme, Cho1 sur la géographie 2015, Opp4 recalculé
à partir des cartes ARCEP) : voir RAPPORT_SOURCES_2016_2021_PAR_INDICATEUR.html.
Opp1 est sur 4 niveaux de diplôme (le détail à 7 niveaux n'existe pas en 2016) ; le reste suit les définitions de l'indice actuel.

Indicateurs (identiques aux deux dates ; recensement INSEE, bases « principaux indicateurs » communales, sauf mention)
  Opp1  niveau de diplôme moyen des 18 ans et plus non scolarisés, sur 4 niveaux comparables (1 aucun diplôme ou brevet, 2 CAP-BEP, 3 bac,
        4 enseignement supérieur) : le détail à 7 niveaux n'existe pas dans le millésime 2016. Les 15-17 ans non scolarisés sont retirés du niveau 1.
  Opp2  diversité sociale = (nuit + jour) / 2, chacune = 1 - Theil / ln n (Theil = Σ (x/μ) ln(x/μ) / n) ; nuit : 8 catégories socioprofessionnelles des habitants de 15 ans et plus ; jour : 6 groupes d'actifs occupés à leur commune de travail (fichier Mobilités professionnelles 2016, 2021) + retraités ; plus haut = plus diversifié
  Opp4  (4G + débit >= 30 Mbit/s + fibre) / 3, en % : 4G = population couverte par au moins un opérateur (cartes ARCEP de mars 2017 et de décembre 2021 x grille INSEE 200 m) ;
        débit = locaux éligibles à 30 Mbit/s (Observatoire THD T4 2016 ; ARCEP Ma connexion internet T4 2021, offres filaires) ; fibre = locaux raccordables FttH (mêmes fichiers) ;
        calculé par construire_opp4_serie.py -> Données/opp4_serie_2016_2021.json.
  Opp3  (v + g + h) / 3 comme l'appli (article European Planning Studies, tableau 1 ; opp3_acces.py) : v = part des ménages ayant au moins une voiture (recensement de l'année) ;
        g = accès au train ou au car : AUCUNE donnée d'arrêts datée n'existe pour 2016 ni 2021 (les premières versions des flux corses sur le Point d'accès national datent de 2022),
        g est donc celui de l'appli (arrêts de 2026, Données/opp3_acces_corse.json) aux deux dates ; h = 1 pour les 3 villes qui avaient un réseau de bus urbain aux deux dates
        (Ajaccio, Bastia, Porto-Vecchio ; A Balanina, à L'Île-Rousse, roule depuis mai 2022). g et h étant fixes, Opp3 n'évolue que par v.
        Jusqu'en novembre 2026 : % voiture + 100 si au moins un actif en transports en commun + 100 pour les 3 villes, avec une variante « robuste » du drapeau (retirée) ;
        recalcul d'Opp3 seul : recalculer_opp3_serie.py.
  Cho1  exp(- part de la population municipale vivant en quartier prioritaire), 1 sans quartier, comme l'appli (cho1_part.py), mais sur la géographie QPV de 2015 aux deux dates
        (Ajaccio, Bastia, Porto-Vecchio) : population en QPV et population municipale de 2013 pour 2016, de 2018 pour 2021 (Données/qpv2015_population.json). La géographie 2024
        de l'appli n'est pas utilisée. Jusqu'en novembre 2026 : -log(nombre de personnes en QPV), 0 sans quartier ; recalcul de Cho1 seul : recalculer_cho1_serie.py.
  Cho2  part des Français de 18 ans et plus (proxy du droit de vote) parmi la population de 16 ans et plus (%), guide BRRISE (Bourdeau-Lepage, 2020), comme l'indice courant :
        étrangers de 18-24 ans = étrangers de 15-24 ans (NAT1) x part des 18-24 ans parmi les 15-24 ans de la commune (POP1B) ; Français 18+ = population 18+ - étrangers 18+
        (cho2_droit_de_vote.py). Jusqu'en novembre 2026 : 100 - étrangers 18+ (facteur 0,7) / population totale (étiquette Git indice-courant-v2-cho2-pop-totale).
        Sources : C:/These/Données2/serie_cho2_sources (voir son LISEZ_MOI.md) ; recalcul de Cho2 seul : recalculer_cho2_serie.py.
  Vec4  nombre d'équipements de la BPE (INSEE) accessibles en 20 minutes ou moins en voiture depuis le centre de la commune (temps de trajet OSRM, même réseau routier
        aux deux dates), sur les 147 types d'équipements présents et géolocalisés en 2016 ET en 2021, après rapprochement des types recodés (pharmacie D301 -> D307, gynécologie D204 et D205 -> D214) (BPE 2016 ; BPE 2021 ensemble_xy, coordonnées Lambert-93 converties) ;
        calculé par calculer_vec4_serie.py serie2021 -> Données/vec4_serie_2016_2021.json. Corrélation avec le Vec4 de l'appli (BPE 2024) : 0,996.
  Vec1  REVENU FISCAL MOYEN PAR FOYER FISCAL de la commune (DGFiP, IRCOM : revenu fiscal de référence total / nombre de foyers fiscaux, ligne « Total »),
        pour les deux années (revenus 2016 et revenus 2021), commune par commune. La médiane Filosofi n'est pas diffusée pour 154 communes en 2021 ;
        l'IRCOM couvre 349 communes (2016) et 348 (2021). Seules les communes sous secret statistique (9 les deux années, 5 une seule) reçoivent la
        valeur moyenne de leur département et sont marquées « vec1_departementale ». Valeurs en euros courants (non corrigées de l'inflation).
  Vec2  (exp(-personnes par pièce) + part de maisons) / 2 : même définition que l'indice courant v2 (la salle de bain et le chauffage, sans donnée mesurée en 2023, en sont retirés)
  Vec3  stabilité de l'emploi : chômeurs 0, autres contrats (CDD, intérim, emplois aidés, apprentis) 0,5, CDI et non-salariés 1, pondérés par leurs effectifs ; même définition que
        l'indice courant v2 (le recensement 2023 ne distingue plus les CDD, l'intérim, les emplois aidés et les apprentis)

Pour chaque indicateur, le fichier de sortie garde aussi ses COMPOSANTES (effectifs par niveau de diplôme, par catégorie socioprofessionnelle, par statut d'emploi,
etc.) : l'onglet « Évolution » s'en sert pour montrer, au clic sur un indicateur, ce qui l'a fait monter ou baisser (clé « composantes » de chaque commune et année).

Normalisation : min-max de chaque indicateur sur les deux années ensemble (échelle commune) ; dimension = moyenne des indicateurs disponibles ;
OppChoVec = (1/3) (Σ p_k d_k^1,5)^(2,5/1,5), p_k de Betti et al. calculés sur les deux années ensemble ; mise à l'échelle 0-10 sur les deux années ensemble.
Seuils de couleur : Jenks à 5 classes sur les valeurs des deux années ensemble (mêmes seuils pour les deux cartes).

Usage (depuis stage_ambroise/Code/Python/) :
    python construire_serie_temporelle.py "<dossier>"
où <dossier> contient deux sous-dossiers « 2016 » et « 2021 » avec, sous leurs noms d'origine, les fichiers INSEE / DGFiP décrits dans
WEB/README_FICHIERS.md (section « Série temporelle »).
"""

import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from cho1_part import cho1
from opp3_acces import g_corse, opp3

from calculer_diversite_jour import effectifs_jour
from cho2_droit_de_vote import cho2, effectifs_nat1_long, effectifs_pop1b_long

RACINE = Path(__file__).resolve().parents[2]
GEOJSON = RACINE / "Données" / "Commune_Corse.geojson"
SORTIE = Path(__file__).resolve().parent.parent / "WEB" / "serie_temporelle.json"
ANNEES = (2016, 2021)
INDICATEURS = ["Opp1", "Opp2", "Opp3", "Opp4", "Cho1", "Cho2", "Vec1", "Vec2", "Vec3", "Vec4"]
DIMENSIONS = {"Opp": ["Opp1", "Opp2", "Opp3", "Opp4"], "Cho": ["Cho1", "Cho2"], "Vec": ["Vec1", "Vec2", "Vec3", "Vec4"]}
QPV = RACINE / "Données" / "qpv2015_population.json"
VEC4 = RACINE / "Données" / "vec4_serie_2016_2021.json"
OPP4 = RACINE / "Données" / "opp4_serie_2016_2021.json"
VILLES_RESEAU_BUS = {"2A004", "2B033", "2A247"}            # h d'Opp3 aux deux dates (A Balanina, L'Île-Rousse : depuis mai 2022)
ALPHA, BETA = 2.5, 1.5


def trouver(dossier, *motifs):
    fichiers = [f for f in glob.glob(str(Path(dossier) / "*")) if all(m.lower() in Path(f).name.lower() for m in motifs)
                and not Path(f).name.lower().startswith("meta")]
    if len(fichiers) != 1:
        sys.exit(f"{dossier} : attendu un fichier contenant {motifs}, trouvé {fichiers}")
    return fichiers[0]


def lire_base_cc(chemin, colonnes):
    d = pd.read_csv(chemin, sep=";", dtype=str, usecols=lambda c: c == "CODGEO" or c in colonnes, low_memory=False, encoding="latin1")
    d = d[d["CODGEO"].str.startswith(("2A", "2B"))].set_index("CODGEO")
    manquantes = set(colonnes) - set(d.columns)
    if manquantes:
        sys.exit(f"{chemin} : colonnes absentes {sorted(manquantes)}")
    return d[list(colonnes)].astype(float)


def theil(x):
    """x : DataFrame (communes x catégories). Σ (x/μ) ln(x/μ) / n, avec 0 ln 0 = 0 (formule des données actuelles)."""
    mu = x.mean(axis=1)
    r = x.div(mu, axis=0)
    return (r * np.log(r.where(r > 0))).fillna(0).sum(axis=1) / x.shape[1]


def diversite(x):
    """ln(n) - Theil. Le Theil mesure la concentration (0 = répartition équilibrée) ; plus la commune est diversifiée mieux c'est,
    donc on retourne le sens : 0 = tout dans une seule catégorie, ln(n) = répartition parfaitement équilibrée."""
    return np.log(x.shape[1]) - theil(x)


def opp2_nuit_jour(nuit, jour):
    """Opp2 = (diversité de nuit + diversité de jour) / 2, chacune = (ln n - Theil) / ln n, dans [0, 1].
    nuit : DataFrame communes x 8 (cs1..cs8, habitants de 15 ans et plus) ; jour : DataFrame communes x 7 (j1..j7, voir calculer_diversite_jour.py).
    Renvoie (indicateur, DataFrame des composantes : nuit, jour, cs1..cs8, j1..j7)."""
    dn, dj = diversite(nuit) / np.log(nuit.shape[1]), diversite(jour) / np.log(jour.shape[1])
    comp = pd.concat([pd.DataFrame({"nuit": dn, "jour": dj}), nuit, jour], axis=1)
    return ((dn + dj) / 2).rename("Opp2"), comp


def indicateur_mobilite(part_voiture):
    """Opp3 = (v + g + h) / 3 à partir de la part des ménages avec voiture (en %, Series indexée par code) ; g de l'appli (arrêts 2026), h = VILLES_RESEAU_BUS. Renvoie (valeur, composantes)."""
    g = pd.Series(g_corse()).reindex(part_voiture.index).astype(int)
    h = pd.Series(part_voiture.index.isin(VILLES_RESEAU_BUS).astype(int), index=part_voiture.index)
    return opp3(part_voiture, g, h), pd.DataFrame({"part_voiture": part_voiture, "acces_train_car": g, "reseau_bus": h}, index=part_voiture.index)


def indicateurs_recensement(dossier, an):
    """Renvoie (indicateurs, composantes) : DataFrame des indicateurs et dictionnaire {indicateur: DataFrame de ses composantes, une ligne par commune}."""
    a = str(an)[2:]
    P = lambda s: f"P{a}_{s}"
    comp = {}
    # --- Opp1 : diplômes
    f = trouver(dossier, "dipl")
    niveaux2021 = [P("NSCOL15P_DIPLMIN"), P("NSCOL15P_BEPC"), P("NSCOL15P_CAPBEP"), P("NSCOL15P_BAC"), P("NSCOL15P_SUP2"), P("NSCOL15P_SUP34"), P("NSCOL15P_SUP5")]
    niveaux2016 = [P("NSCOL15P_DIPLMIN"), P("NSCOL15P_CAPBEP"), P("NSCOL15P_BAC"), P("NSCOL15P_SUP")]
    colonnes = niveaux2016 if an < 2017 else niveaux2021
    d = lire_base_cc(f, colonnes + [P("POP1517"), P("SCOL1517")])
    n1 = d[P("NSCOL15P_DIPLMIN")] + (0 if an < 2017 else d[P("NSCOL15P_BEPC")])
    n4 = d[P("NSCOL15P_SUP")] if an < 2017 else d[P("NSCOL15P_SUP2")] + d[P("NSCOL15P_SUP34")] + d[P("NSCOL15P_SUP5")]
    n1 = n1 - (d[P("POP1517")] - d[P("SCOL1517")]).clip(lower=0).clip(upper=n1)         # 15-17 ans non scolarisés retirés du niveau 1
    effectifs = pd.concat([n1, d[P("NSCOL15P_CAPBEP")], d[P("NSCOL15P_BAC")], n4], axis=1)
    out = pd.DataFrame(index=d.index)
    out["Opp1"] = (effectifs * [1, 2, 3, 4]).sum(axis=1) / effectifs.sum(axis=1)
    comp["Opp1"] = pd.DataFrame(effectifs.to_numpy(), index=d.index, columns=["niveau1", "niveau2", "niveau3", "niveau4"])
    # --- Opp2 : Theil sur les CSP
    d = lire_base_cc(trouver(dossier, "evol-struct"), [f"C{a}_POP15P_CS{i}" for i in range(1, 9)])
    out["Opp2"] = diversite(d)
    comp["Opp2"] = pd.DataFrame(d.to_numpy(), index=d.index, columns=[f"cs{i}" for i in range(1, 9)])
    # --- Opp3 : (voiture + accès au train ou au car + bus régulier) / 3
    d = lire_base_cc(trouver(dossier, "log"), [P("RP"), P("NPER_RP"), P("NBPI_RP"), P("RP_SDB"), P("RPMAISON"), P("RP_VOIT1P")])
    ce = lire_base_cc(trouver(dossier, "carac"), [P("NSAL15P")] + [f"P{a}_{s}SAL15P_{k}" for s in "HF" for k in ("CDI", "CDD", "INTERIM", "EMPAID", "APPR")])
    out["Opp3"], comp["Opp3"] = indicateur_mobilite(100 * d[P("RP_VOIT1P")] / d[P("RP")])
    # --- Vec2
    ppp = d[P("NPER_RP")] / d[P("NBPI_RP")]
    out["Vec2"] = (np.exp(-ppp) + d[P("RPMAISON")] / d[P("RP")]) / 2
    comp["Vec2"] = pd.DataFrame({"personnes_par_piece": ppp, "part_maisons": d[P("RPMAISON")] / d[P("RP")]})
    # --- Vec3
    act = lire_base_cc(trouver(dossier, "emploi-pop"), [P("CHOM1564"), P("ACT1564")])
    H = lambda k: ce[f"P{a}_HSAL15P_{k}"] + ce[f"P{a}_FSAL15P_{k}"]
    comptes = pd.DataFrame({"chom": act[P("CHOM1564")], "autres": H("EMPAID") + H("INTERIM") + H("APPR") + H("CDD"), "stable": H("CDI") + ce[P("NSAL15P")]})
    out["Vec3"] = (comptes * [0, 0.5, 1]).sum(axis=1) / comptes.sum(axis=1)
    comp["Vec3"] = comptes
    return out, comp


def indicateur_nationalite(dossier):
    """Cho2 : part des Français de 18 ans et plus (proxy du droit de vote) parmi les 16 ans et plus (guide BRRISE 2020), comme l'indice courant (cho2_droit_de_vote.py),
    à partir des tables POP1B et NAT1 de l'année. Renvoie (Cho2, composantes)."""
    pop = pd.read_csv(trouver(dossier, "POP1B"), sep=";", dtype={"CODGEO": str, "AGED100": str}, usecols=["CODGEO", "AGED100", "NB"], encoding="latin1")
    pop = pop[pop["CODGEO"].str.startswith(("2A", "2B"))]
    nat = pd.read_csv(trouver(dossier, "NAT1"), sep=";", dtype=str, encoding="latin1")
    nat = nat[nat["CODGEO"].str.startswith(("2A", "2B"))].copy()
    eff, total = effectifs_pop1b_long(pop)
    c2 = cho2(**eff, **effectifs_nat1_long(nat, total.index))
    if c2["plafond_utilise"].any():
        print(f"ATTENTION {dossier} : Cho2 > 100 avant plafond (données à vérifier) :", ", ".join(c2.index[c2["plafond_utilise"]]))
    comp = c2.drop(columns=["valeur", "plafond_utilise"])
    comp.insert(0, "population", total)
    return c2["valeur"].rename("Cho2"), comp


def indicateur_mediane(dossier, an):
    """Vec1 : médiane du niveau de vie (Filosofi) ; non diffusée -> médiane du département de la même année. Renvoie (valeur, valeur_departementale)."""
    if an == 2021:
        com = pd.read_csv(trouver(dossier, "mediane-niveau-vie-com"), dtype=str)
        dep = pd.read_csv(trouver(dossier, "mediane-niveau-vie-dep"), dtype=str)
        med = pd.to_numeric(com.set_index("code_com")["valeur"], errors="coerce")
        med_dep = {c: float(v) for c, v in zip(dep["code_dep"], dep["valeur"]) if c in ("2A", "2B")}
    else:                                                                       # 2016 : base-cc-filosofi-2016.xls (feuilles COM et DEP)
        def feuille(nom):
            brut = pd.read_excel(trouver(dossier, "filosofi"), sheet_name=nom, header=None)
            h = next(i for i in range(15) if str(brut.iloc[i, 0]).strip() == "CODGEO")
            d = brut.iloc[h + 1:].copy()
            d.columns = brut.iloc[h]
            return d.set_index("CODGEO")
        med = pd.to_numeric(feuille("COM")["MED16"], errors="coerce")
        med_dep = {c: float(v) for c, v in pd.to_numeric(feuille("DEP")["MED16"], errors="coerce").items() if c in ("2A", "2B")}
    codes = [c for c in med.index if str(c).startswith(("2A", "2B"))]
    med = med.reindex(codes)
    return med, med_dep


def indicateur_revenu_fiscal(dossier):
    """Vec1 : revenu fiscal moyen par foyer fiscal (IRCOM, DGFiP). Renvoie (moyenne par commune [NaN si secret], moyenne par département, DataFrame nb_foyers/revenu_fiscal)."""
    brut = pd.read_excel(trouver(dossier, "ircom"), sheet_name=0, header=None)
    h = next(i for i in range(15) if str(brut.iloc[i, 1]).startswith("D") and str(brut.iloc[i, 2]).startswith("Commune"))
    d = brut.iloc[h + 1:, 1:6].copy()
    d.columns = ["dep", "com", "lib", "tranche", "nb"]
    d["rfr"] = brut.iloc[h + 1:, 6].values                                      # en milliers d'euros
    d["dep"] = d["dep"].astype(str).str.strip()
    t = d[d["dep"].isin(["2A0", "2B0"]) & (d["tranche"].astype(str).str.strip().str.lower() == "total")].copy()
    t["code"] = t["dep"].str[:2] + t["com"].astype(str).str.strip().str.replace(".0", "", regex=False).str.zfill(3)
    t["nb"] = pd.to_numeric(t["nb"], errors="coerce")
    t["rfr"] = pd.to_numeric(t["rfr"], errors="coerce") * 1000
    t = t.set_index("code")[["nb", "rfr"]]
    valide = t["nb"].gt(0) & t["rfr"].notna()
    moy = (t["rfr"] / t["nb"]).where(valide)
    moy_dep = {dep: float(t[valide & t.index.str.startswith(dep)]["rfr"].sum() / t[valide & t.index.str.startswith(dep)]["nb"].sum()) for dep in ("2A", "2B")}
    return moy, moy_dep, pd.DataFrame({"nb_foyers": t["nb"].where(valide, 0), "revenu_fiscal": t["rfr"].where(valide, 0)})


def indicateur_qpv(codes, an):
    """Cho1 = exp(- part de la population municipale vivant en quartier prioritaire), 1 sans quartier (comme l'appli) ; géographie QPV 2015 aux deux dates,
    population en QPV et population municipale de la même année (2013 pour 2016, 2018 pour 2021)."""
    q = json.loads(QPV.read_text(encoding="utf-8"))["communes"]
    pers = pd.Series([float(q[c]["personnes_qpv"][str(an)]) if c in q else 0.0 for c in codes], index=codes)
    pop = pd.Series([float(q[c]["population_municipale"][str(an)]) if c in q else float("nan") for c in codes], index=codes)
    part = (pers / pop).where(pers > 0, 0.0)
    return part.map(cho1).rename("Cho1"), pd.DataFrame({"personnes_qpv": pers, "population": pop.fillna(0.0), "part_qpv": part})


def indicateur_services(noms_par_code, codes, an):
    """Vec4 : nombre d'équipements (BPE, mêmes types d'équipements aux deux dates) accessibles en 20 minutes ou moins en voiture depuis le centre de la commune
    (temps de trajet OSRM, même réseau routier aux deux dates) ; calculé par calculer_vec4_serie.py serie2021."""
    v = json.loads(VEC4.read_text(encoding="utf-8"))["communes"]
    n = pd.Series([float(v[noms_par_code[c]][str(an)]) for c in codes], index=codes, name="Vec4")
    return n, pd.DataFrame({"services_20min": n})


def indicateur_connectivite(noms_par_code, codes, an):
    """Opp4 : (4G + débit >= 30 Mbit/s + fibre) / 3, en % ; composantes lues dans Données/opp4_serie_2016_2021.json (construire_opp4_serie.py)."""
    v = json.loads(OPP4.read_text(encoding="utf-8"))["communes"]
    comp = pd.DataFrame({k: [float(v[noms_par_code[c]][str(an)][k]) for c in codes] for k in ("g4", "debit", "fibre")}, index=codes)
    return comp.mean(axis=1).rename("Opp4"), comp


def minmax(s, lo, hi):
    return (s - lo) / (hi - lo) if hi != lo else s * 0.0


def pk_betti(scores):
    """scores : DataFrame (observations x [Opp, Cho, Vec]) en [0, 1]. p_k = cv_k / moyenne(|corrélations|), normalisé à 1 (Betti et al., 2008)."""
    cv = scores.std(ddof=0) / scores.mean()
    corr = scores.corr().abs().mean()
    brut = cv / corr
    return (brut / brut.sum()).tolist()


def calculer(source):
    source = Path(source)
    noms = {f["properties"]["code"]: f["properties"]["nom"] for f in json.loads(GEOJSON.read_text(encoding="utf-8"))["features"]}
    brut, estimees, composantes = {}, {}, {}
    for an in ANNEES:
        dossier = source / str(an)
        t, comp = indicateurs_recensement(dossier, an)
        t["Cho2"], comp["Cho2"] = indicateur_nationalite(dossier)
        cs = comp["Opp2"][[f"cs{i}" for i in range(1, 9)]]
        t["Opp2"], comp["Opp2"] = opp2_nuit_jour(cs, effectifs_jour(source, list(t.index), cs["cs7"], an))     # nuit : habitants ; jour : actifs à leur commune de travail + retraités
        t["Opp4"], comp["Opp4"] = indicateur_connectivite(noms, list(t.index), an)
        t["Cho1"], comp["Cho1"] = indicateur_qpv(list(t.index), an)
        t["Vec4"], comp["Vec4"] = indicateur_services(noms, list(t.index), an)
        med, med_dep, comp["Vec1"] = indicateur_revenu_fiscal(dossier)
        codes = list(t.index)
        diffusee = med.reindex(codes).notna()
        t["Vec1"] = [med[c] if diffusee[c] else med_dep[c[:2]] for c in codes]
        comp["Vec1"] = comp["Vec1"].reindex(codes)
        estimees[an] = ~diffusee
        t = t[INDICATEURS]
        if set(t.index) != set(noms) or t.isna().any().any():
            sys.exit(f"{an} : communes ou valeurs manquantes (écart communes {sorted(set(noms) ^ set(t.index))[:5]}, NaN {t.isna().sum().to_dict()})")
        brut[an] = t.loc[list(noms)]
        composantes[an] = {k: v.loc[list(noms)] for k, v in comp.items()}
    return assembler(noms, brut, estimees, composantes)


def assembler(noms, brut, estimees, composantes):
    """Normalisation, indice, Jenks et mise en forme à partir des indicateurs bruts de chaque année (brut[an] : DataFrame communes x indicateurs)."""
    # normalisation commune aux deux années
    tout = pd.concat(brut.values())
    lo, hi = tout.min(), tout.max()
    norm = {an: pd.DataFrame({k: minmax(brut[an][k], lo[k], hi[k]) for k in INDICATEURS}) for an in ANNEES}
    dims = {an: pd.DataFrame({d: norm[an][ks].mean(axis=1) for d, ks in DIMENSIONS.items()}) for an in ANNEES}
    pk = pk_betti(pd.concat(dims.values()))
    brut_idx = {an: (1 / 3) * sum(p * dims[an][d] ** BETA for p, d in zip(pk, DIMENSIONS)) ** (ALPHA / BETA) for an in ANNEES}
    idx_all = pd.concat(brut_idx.values())
    i_lo, i_hi = idx_all.min(), idx_all.max()
    d_lo = pd.concat(dims.values()).min()
    d_hi = pd.concat(dims.values()).max()
    resultat = {an: pd.DataFrame({"OppChoVec": minmax(brut_idx[an], i_lo, i_hi) * 10,
                                  **{d: minmax(dims[an][d], d_lo[d], d_hi[d]) * 10 for d in DIMENSIONS}}) for an in ANNEES}
    import jenkspy
    seuils = {v: [float(x) for x in jenkspy.jenks_breaks(pd.concat([resultat[an][v] for an in ANNEES]).tolist(), 5)[1:-1]] for v in ("OppChoVec", "Opp", "Cho", "Vec")}
    # carte d'évolution : Jenks à 5 classes sur les 360 variations (dernière date - première date) de chaque variable
    seuils_variation = {v: [float(x) for x in jenkspy.jenks_breaks((resultat[ANNEES[-1]][v] - resultat[ANNEES[0]][v]).tolist(), 5)[1:-1]] for v in ("OppChoVec", "Opp", "Cho", "Vec")}
    communes = {}
    for code, nom in noms.items():
        communes[nom] = {"code": code}
        for an in ANNEES:
            communes[nom][str(an)] = {"indicateurs": {k: float(brut[an].loc[code, k]) for k in INDICATEURS},
                                      "scores_0_10": {v: float(resultat[an].loc[code, v]) for v in ("OppChoVec", "Opp", "Cho", "Vec")},
                                      "vec1_departementale": bool(estimees[an][code]),
                                      "composantes": {k: {col: round(float(v.loc[code, col]), 6) for col in v.columns} for k, v in composantes[an].items()}}
    return {"annees": list(ANNEES), "indicateurs": INDICATEURS, "dimensions": DIMENSIONS,
            "p_k_betti": dict(zip(DIMENSIONS, pk)), "seuils_jenks": seuils, "seuils_jenks_variation": seuils_variation,
            "echelle": {k: [float(lo[k]), float(hi[k])] for k in INDICATEURS},
            "exclus": {},
            "communes": communes}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    donnees = calculer(sys.argv[1])
    SORTIE.write_text(json.dumps(donnees, indent=1, ensure_ascii=False), encoding="utf-8")
    c = donnees["communes"]
    for an in ANNEES:
        v = [x[str(an)]["scores_0_10"]["OppChoVec"] for x in c.values()]
        print(f"{an} : OppChoVec 0-10 min {min(v):.2f}, moyenne {sum(v) / len(v):.2f}, max {max(v):.2f}")
    print("p_k :", {k: round(v, 3) for k, v in donnees["p_k_betti"].items()})
    print("seuils de Jenks :", {k: [round(x, 2) for x in v] for k, v in donnees["seuils_jenks"].items()})
    print(f"écrit : {SORTIE}")


if __name__ == "__main__":
    main()

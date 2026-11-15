"""
ELECTRE TRI avant / après le changement de Cho1 (exp(- part) au lieu de -ln du nombre de personnes), configuration par défaut de l'onglet.

Avant = commit 9d0ffb8 ; après = dossier de travail. Les classes des 360 communes sont recalculées avec l'implémentation numpy de construire_electre_tri.py
(electre_tri), à partir des paramètres publiés (electre_tri_parametres.json : profils, q, p, poids, lambda, décalage d'Opp3) et des indicateurs de data_scores_0_10.json :
c'est ce que fait l'onglet à l'ouverture, sans curseur ni veto.

Usage (depuis ce dossier) : python3 electre_avant_apres.py  ->  electre_avant_apres.json
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.stats import kendalltau, spearmanr

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "stage_ambroise" / "Code" / "Python"))
import construire_electre_tri as ce  # noqa: E402

AVANT = "9d0ffb8"
WEB = "stage_ambroise/Code/WEB"
SUIVIES = ["Ajaccio", "Bastia", "Porto-Vecchio"]


def lire(chemin, version):
    if version == "apres":
        return json.loads((RACINE / chemin).read_text(encoding="utf-8"))
    return json.loads(subprocess.run(["git", "show", f"{AVANT}:{chemin}"], cwd=RACINE, capture_output=True, check=True).stdout.decode("utf-8"))


def etat(version):
    P = lire(f"{WEB}/electre_tri_parametres.json", version)
    data = lire(f"{WEB}/data_scores_0_10.json", version)
    cle = P["configuration_defaut"]
    c = P["configurations"][cle]
    noms = sorted(data)
    K = ce.INDICATEURS
    g = np.array([[data[n][k] for k in K] for n in noms], dtype=float)
    delta = (c.get("opp3") or {}).get("delta", {})
    g[:, K.index("Opp3")] += [delta.get(n, 0.0) for n in noms]
    prof = np.array([c["profils"][k] for k in K]).T
    q = np.array([c["q"][k] for k in K]).T
    p = np.array([c["p"][k] for k in K]).T
    w = np.array([c["poids"][k] for k in K])
    lam = c["lambda"]["defaut"]
    ps, op = ce.electre_tri(g, prof, w, q, p, np.full(len(K), np.inf), lam)
    indice = np.array([data[n]["OppChoVec_0_10"] for n in noms])
    lam_ligne = next(r for r in c["calibrage_france"]["resultats"] if abs(r["lambda"] - lam) < 1e-9)
    rep = lambda x: [int((x == h).sum()) for h in range(4)]
    return {
        "configuration": cle, "lambda": lam, "lambda_provisoire": c["lambda_provisoire"],
        "poids_dimensions": {d: float(sum(c["poids"][k] for k in ks)) for d, ks in ce.DIMENSIONS.items()},
        "cho1": {"profils": c["profils"]["Cho1"], "q": c["q"]["Cho1"], "p": c["p"]["Cho1"], "ecart_reference": c["iqr"]["Cho1"]},
        "violations_separation": c["violations_separation"],
        "france": {"communes": c["calibrage_france"]["communes"], "pessimiste_pct": lam_ligne["pessimiste"], "incomparables_pct": lam_ligne["incomparables"]},
        "corse": {"pessimiste": rep(ps), "optimiste": rep(op), "contrastes": int((ps != op).sum()),
                  "spearman_classe_indice": float(spearmanr(ps, indice).statistic), "kendall_classe_indice": float(kendalltau(ps, indice).statistic)},
        "villes": {n: {"pessimiste": int(ps[noms.index(n)]), "optimiste": int(op[noms.index(n)])} for n in SUIVIES},
        "_classes": dict(zip(noms, ps.tolist())), "_optimiste": dict(zip(noms, op.tolist())),
    }


def main():
    A, B = etat("avant"), etat("apres")
    chg = [n for n in A["_classes"] if A["_classes"][n] != B["_classes"][n] or A["_optimiste"][n] != B["_optimiste"][n]]
    R = {"avant": {k: v for k, v in A.items() if not k.startswith("_")}, "apres": {k: v for k, v in B.items() if not k.startswith("_")},
         "communes_qui_changent": [{"commune": n, "avant": [A["_classes"][n], A["_optimiste"][n]], "apres": [B["_classes"][n], B["_optimiste"][n]]} for n in chg]}
    (ICI / "electre_avant_apres.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(R, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

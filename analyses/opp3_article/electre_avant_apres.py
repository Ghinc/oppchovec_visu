"""
ELECTRE TRI (configuration par défaut de l'onglet, sans curseur ni veto) dans trois états : avant (commit 9d0ffb8), après Cho1 seul (paramètres et Opp3 d'avant le
changement d'Opp3, copies passées en argument), après Cho1 et Opp3 (dossier de travail). Classes recalculées avec construire_electre_tri.electre_tri.
L'état « Opp3 seul » n'est pas calculé : il demanderait de recalibrer toute la chaîne nationale avec l'ancien Cho1.

Usage : python3 electre_avant_apres.py <electre_tri_parametres.json après Cho1> <sources_indice_v2.json après Cho1>  ->  electre_avant_apres.json
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
sys.path.insert(0, str(RACINE / "stage_ambroise" / "Code" / "Python"))
import construire_electre_tri as ce  # noqa: E402

WEB = "stage_ambroise/Code/WEB"
SUIVIES = ["Ajaccio", "Bastia", "Porto-Vecchio", "Île-Rousse", "Corte", "Calvi", "Alata", "Afa", "Bastelicaccia"]


def git(chemin):
    return json.loads(subprocess.run(["git", "show", f"9d0ffb8:{chemin}"], cwd=RACINE, capture_output=True, check=True).stdout.decode("utf-8"))


def local(chemin):
    return json.loads((RACINE / chemin).read_text(encoding="utf-8"))


def etat(P, data):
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
    ligne = next(r for r in c["calibrage_france"]["resultats"] if abs(r["lambda"] - lam) < 1e-9)
    rep = lambda x: [int((x == h).sum()) for h in range(4)]
    return {"configuration": cle, "lambda": lam, "lambda_provisoire": c["lambda_provisoire"],
            "poids_dimensions": {d: float(sum(c["poids"][k] for k in ks)) for d, ks in ce.DIMENSIONS.items()},
            "opp3": {"profils": c["profils"]["Opp3"], "q": c["q"]["Opp3"], "p": c["p"]["Opp3"], "iqr": c["iqr"]["Opp3"]},
            "violations_separation": c["violations_separation"],
            "france": {"pessimiste_pct": ligne["pessimiste"], "incomparables_pct": ligne["incomparables"]},
            "corse": {"pessimiste": rep(ps), "optimiste": rep(op), "contrastes": int((ps != op).sum())},
            "villes": {n: [int(ps[noms.index(n)]), int(op[noms.index(n)])] for n in SUIVIES},
            "_ps": dict(zip(noms, ps.tolist())), "_op": dict(zip(noms, op.tolist()))}


def main():
    P_cho1, src_cho1 = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))["communes"]
    data_apres = local(f"{WEB}/data_scores_0_10.json")
    data_cho1 = {n: {**v, "Opp3": src_cho1[n]["Opp3"]["valeur"]} for n, v in data_apres.items()}
    E = {"avant": etat(git(f"{WEB}/electre_tri_parametres.json"), git(f"{WEB}/data_scores_0_10.json")),
         "cho1_seul": etat(P_cho1, data_cho1),
         "les_deux": etat(local(f"{WEB}/electre_tri_parametres.json"), data_apres)}
    R = {k: {a: b for a, b in v.items() if not a.startswith("_")} for k, v in E.items()}
    for a, b in (("avant", "les_deux"), ("cho1_seul", "les_deux")):
        A, B = E[a], E[b]
        R[f"changements_{a}_vers_{b}"] = [{"commune": n, a: [A["_ps"][n], A["_op"][n]], b: [B["_ps"][n], B["_op"][n]]} for n in A["_ps"] if (A["_ps"][n], A["_op"][n]) != (B["_ps"][n], B["_op"][n])]
    (ICI / "electre_avant_apres.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    for k in E:
        print(k, R[k]["configuration"], R[k]["lambda"], R[k]["corse"], R[k]["france"], R[k]["villes"])
    print({k: len(v) for k, v in R.items() if k.startswith("changements")})


if __name__ == "__main__":
    main()

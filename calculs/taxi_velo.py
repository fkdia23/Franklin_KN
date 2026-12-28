"""Calculs de la fiche Taxi ou Citi Bike. Python seul : python calculs/taxi_velo.py
Lit les résultats publiés par le pipeline ; ils grandissent à chaque collecte."""
import json
from collections import defaultdict
from urllib.request import urlopen

URL = "https://fkdia23.github.io/airflow-nyc-transportation-pipeline/data/"
TRANCHES = ["8 h - 11 h", "11 h - 16 h", "16 h - 19 h", "19 h - 22 h", "22 h - 8 h"]


def lire(nom):
    with urlopen(URL + nom, timeout=60) as reponse:
        return json.load(reponse)


def total(lignes):
    """Additionne (trajets vélo, secondes vélo, trajets taxi, secondes taxi)."""
    return [sum(l[k] for l in lignes) for k in range(4, 8)]


if __name__ == "__main__":
    print("1. Moyenne de moyennes contre moyenne exacte")
    a, b = (2, 1200), (98, 29400)  # (trajets, somme des durées en secondes)
    print(f"   moyenne des moyennes : {(a[1] / a[0] + b[1] / b[0]) / 2:.0f} s")
    print(f"   sommes puis division : {(a[1] + b[1]) / (a[0] + b[0]):.0f} s")

    resultats, zones = lire("results.json"), lire("zones.json")
    cellules = resultats["cells"]
    print(f"2. Résultats publiés le {resultats['generated_at'][:10]} : {len(cellules)} combinaisons")
    par_tranche, par_trajet = defaultdict(list), defaultdict(list)
    for c in cellules:
        par_tranche[c[3]].append(c)
        par_trajet[c[0], c[1]].append(c)
    for t, lignes in sorted(par_tranche.items()):
        gagne = sum(l[5] / l[4] < l[7] / l[6] for l in lignes)
        print(f"   {TRANCHES[t]:11s} : vélo plus rapide dans {gagne / len(lignes):.0%} des {len(lignes)} cas")
    gagne = sum(c[5] / c[4] < c[7] / c[6] for c in cellules)
    print(f"   ensemble    : {gagne / len(cellules):.0%}")
    rares = sum(min(c[4], c[6]) <= 2 for c in cellules)
    print(f"   cas où un des modes a au plus 2 trajets : {rares / len(cellules):.0%}")

    print("3. Le trajet le plus fréquent à vélo parmi ceux comparés")
    (d, f), lignes = max(par_trajet.items(), key=lambda x: total(x[1])[0])
    nv, sv, nt, st = total(lignes)
    print(f"   {zones[str(d)][0]} vers {zones[str(f)][0]}")
    print(f"   vélo {sv / nv / 60:.1f} min ({nv} trajets), taxi {st / nt / 60:.1f} min ({nt} trajets)")

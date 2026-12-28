"""Calculs de la fiche SARFish. Python seul, sans bibliothèque : python calculs/sarfish.py"""
import json
import random
from math import exp, log, log10
from pathlib import Path


def sigma0_db(dn, a):
    return 10 * log10(dn**2 / a**2)


def entree_reseau(db):
    return 1 / (1 + exp(-0.18 * (db + 20)))


def perte_focale(p, y, alpha=2, beta=4):
    if y == 1:
        return -((1 - p) ** alpha) * log(p)
    return -((1 - y) ** beta) * p**alpha * log(1 - p)


def f1(justes, fausses, manquees):
    precision = justes / (justes + fausses)
    rappel = justes / (justes + manquees)
    return precision, rappel, 2 * precision * rappel / (precision + rappel)


def note_longueur(erreurs):
    return 1 - min(1, sum(erreurs) / len(erreurs))


def intervalle(par_scene, tirages=5000, graine=0):
    """Bootstrap : on retire au sort des scènes entières, avec remise."""
    alea = random.Random(graine)
    scenes = list(par_scene.values())
    notes = sorted(
        note_longueur([e for s in alea.choices(scenes, k=len(scenes)) for e in s])
        for _ in range(tirages)
    )
    return notes[int(0.025 * tirages)], notes[int(0.975 * tirages)]


if __name__ == "__main__":
    print("1. Calibration (A = 500)")
    for dn in (25, 50, 500):
        print(f"   DN = {dn:3d}  sigma0 = {sigma0_db(dn, 500):6.1f} dB")

    print("2. Entrée du réseau")
    for nom, db in (("mer", -25.8), ("seuil", -20), ("navire", 0)):
        print(f"   {nom:6s} {db:6.1f} dB  x = {entree_reseau(db):.2f}")

    print("3. Perte focale")
    for nom, p, y in (("centre trouvé", 0.9, 1), ("centre raté", 0.1, 1),
                      ("voisin du centre", 0.5, 0.8), ("fond", 0.5, 0)):
        print(f"   {nom:16s} p = {p}  y = {y}  L = {perte_focale(p, y):.4f}")

    print("4. F1 sur la fenêtre de 20 km : 18 justes, 8 fausses, 13 manquées")
    print("   P = %.3f  R = %.3f  F1 = %.3f" % f1(18, 8, 13))
    print(f"   note de détection = (0.767 + 0.591) / 2 = {(0.767 + 0.591) / 2:.3f}")

    print("5. Longueur : taille prédite 2.36 (log de 1 + pixels)")
    print(f"   L = {(exp(2.36) - 1) * 10:.1f} m")

    print("6. Note de longueur et incertitude")
    donnees = json.loads((Path(__file__).parent / "donnees" / "sarfish_erreurs.json").read_text())
    for seuil, par_scene in donnees.items():
        erreurs = [e for s in par_scene.values() for e in s]
        bas, haut = intervalle(par_scene)
        print(f"   seuil {seuil} : {len(erreurs):3d} détections, {len(par_scene):2d} scènes, "
              f"note {note_longueur(erreurs):.3f}, IC 95 % [{bas:.3f} ; {haut:.3f}]")

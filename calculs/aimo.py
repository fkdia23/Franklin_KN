"""Calculs de la fiche AIMO. Python seul : python calculs/aimo.py"""
import random
from collections import Counter
from math import comb, sqrt


def majorite_absolue(p, n=48):
    """Probabilité que plus de la moitié des n réponses soient justes."""
    return sum(comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n // 2 + 1, n + 1))


def vote(p, n=48, fausses=20, essais=20000, graine=0):
    """La réponse la plus fréquente gagne ; les erreurs se répartissent entre `fausses` valeurs."""
    alea = random.Random(graine)
    gagnes = 0
    for _ in range(essais):
        voix = Counter(0 if alea.random() < p else alea.randint(1, fausses) for _ in range(n))
        meilleur = max(voix.values())
        gagnants = [r for r, v in voix.items() if v == meilleur]
        gagnes += alea.choice(gagnants) == 0
    return gagnes / essais


if __name__ == "__main__":
    print("1. Vote de 48 réponses indépendantes")
    print("   p juste   majorité absolue   vote, 20 erreurs possibles   vote, 1 seule erreur")
    for p in (0.1, 0.2, 0.3, 0.4, 0.6):
        print(f"   {p:.1f}       {majorite_absolue(p):.3f}              "
              f"{vote(p):.3f}                        {vote(p, fausses=1):.3f}")

    print("2. Budget de temps")
    print(f"   9 h / 50 problèmes = {9 * 3600 / 50:.0f} s par problème")

    print("3. Hasard dans un score de 29 sur 50")
    p = 29 / 50
    s = sqrt(50 * p * (1 - p))
    print(f"   écart type = {s:.1f} problèmes, soit {29 - 1.96 * s:.0f} à {29 + 1.96 * s:.0f} à 95 %")

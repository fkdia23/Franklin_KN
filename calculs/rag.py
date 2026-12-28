"""Calculs de la fiche RAG. Python seul : python calculs/rag.py"""
import re
from collections import Counter
from math import ceil, sqrt

SEUIL, TOP_K = 0.3, 5  # valeurs par défaut de similarity_search


def cosinus(a, b):
    produit = sum(x * y for x, y in zip(a, b))
    return produit / (sqrt(sum(x * x for x in a)) * sqrt(sum(y * y for y in b)))


def vecteurs(textes):
    """Comptage de mots, à la place de nomic-embed-text, pour que tout se vérifie à la main."""
    comptes = [Counter(re.findall(r"\w+", t.lower())) for t in textes]
    mots = sorted(set().union(*comptes))
    return [[c[m] for m in mots] for c in comptes]


def nombre_morceaux(longueur, taille=500, recouvrement=50):
    return max(1, ceil((longueur - recouvrement) / (taille - recouvrement)))


if __name__ == "__main__":
    question = "délai de paiement des cotisations"
    morceaux = [
        "le délai de paiement des cotisations est de quinze jours",
        "les cotisations sont calculées sur le salaire brut",
        "le télétravail est ouvert aux agents",
    ]
    q, *vs = vecteurs([question, *morceaux])
    print("1. Similarité cosinus")
    notes = sorted(((cosinus(q, v), t) for v, t in zip(vs, morceaux)), reverse=True)
    for s, t in notes:
        print(f"   {s:.3f}  {'gardé ' if s > SEUIL else 'écarté'}  {t}")
    print(f"   {sum(s > SEUIL for s, _ in notes[:TOP_K])} morceau transmis au modèle")

    print("2. Découpage d'une page de 2000 caractères")
    for r in (0, 50, 100):
        n = nombre_morceaux(2000, 500, r)
        surplus = (n - 1) * r / 2000
        print(f"   recouvrement {r:3d} : {n} morceaux, {surplus:.1%} de texte en double")

    print("3. Multiplications par question, vecteurs de 768 nombres")
    for n in (1_000, 100_000):
        # la requête Cypher recalcule le produit et les deux normes pour chaque morceau
        print(f"   {n:7,d} morceaux : {3 * 768 * n:13,d}".replace(",", " "))

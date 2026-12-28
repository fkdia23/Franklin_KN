---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-27T09:00:00.000Z
title: "Un RAG qui cite ses sources : les calculs"
slug: calculs-rag-precision-tracabilite
draft: false
category: article
lang: fr
calculsDe: rag-precision-tracabilite
tags: []
description: >
  Similarité cosinus, découpage du texte et coût d'une recherche, calculés sur un petit exemple.
---

## Mesurer la proximité de deux textes

$$
\cos(q, c) = \frac{\sum_i q_i c_i}{\sqrt{\sum_i q_i^2}\ \sqrt{\sum_i c_i^2}}
$$

Dans le prototype, les vecteurs viennent de nomic-embed-text. Pour un exemple vérifiable à la main, je compte simplement les mots. La question est « délai de paiement des cotisations ».

```python
def cosinus(a, b):
    produit = sum(x * y for x, y in zip(a, b))
    return produit / (sqrt(sum(x * x for x in a)) * sqrt(sum(y * y for y in b)))


def vecteurs(textes):
    """Comptage de mots, à la place de nomic-embed-text, pour que tout se vérifie à la main."""
    comptes = [Counter(re.findall(r"\w+", t.lower())) for t in textes]
    mots = sorted(set().union(*comptes))
    return [[c[m] for m in mots] for c in comptes]
```

```text
0.775  gardé   le délai de paiement des cotisations est de quinze jours
0.158  écarté  les cotisations sont calculées sur le salaire brut
0.000  écarté  le télétravail est ouvert aux agents
1 morceau transmis au modèle
```

La question a cinq mots différents, donc une norme de $$\sqrt{5}$$. Le premier passage en a neuf, dont « de » compté deux fois, et sa norme vaut $$\sqrt{8 + 2^2} = \sqrt{12}$$. Le produit scalaire est de 6, d'où $$6 / \sqrt{60} = 0{,}775$$. Le deuxième passage ne partage que « cotisations » et reste sous le seuil de 0,3.

Compter les mots a un défaut évident : « échéance de règlement » n'aurait aucun point commun avec « délai de paiement ». C'est la raison d'être d'un modèle comme nomic-embed-text.

## Découper une page

Avec des morceaux de taille $$s$$ qui se recouvrent de $$r$$ caractères, un texte de longueur $$L$$ donne :

$$
n = \left\lceil \frac{L - r}{s - r} \right\rceil
$$

```text
recouvrement   0 : 4 morceaux, 0.0% de texte en double
recouvrement  50 : 5 morceaux, 10.0% de texte en double
recouvrement 100 : 5 morceaux, 20.0% de texte en double
```

C'est une approximation. Mon code coupe entre les paragraphes et répète le dernier paragraphe entier, ou la dernière phrase quand un paragraphe est trop long. Le réglage de 50 caractères sert seulement à activer cette répétition.

## Le coût d'une recherche

La requête Neo4j calcule un produit scalaire et deux normes pour chaque morceau, soit $$3 \times 768 \times n$$ multiplications.

```text
  1 000 morceaux :     2 304 000
100 000 morceaux :   230 400 000
```

Le coût grandit en proportion du nombre de morceaux. Deux corrections sont possibles : enregistrer les normes à l'avance, ce qui divise le total par trois, ou créer un index vectoriel dans Neo4j pour ne plus tout parcourir.

Le script complet est dans `calculs/rag.py`. Il se lance avec Python seul, et les sorties de cette page en viennent.

[Revenir à la fiche](/posts/rag-precision-tracabilite/)

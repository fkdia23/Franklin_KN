---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-27T09:00:00.000Z
title: "AIMO 1 : les calculs"
slug: calculs-aimo-numinamath
draft: false
category: article
lang: fr
calculsDe: kaggle-aimo-numinamath
tags: []
description: >
  Pourquoi faire voter 48 réponses fonctionne, et quelle part de hasard contient un score de 29 sur 50.
---

Ces calculs sont les miens et ne viennent pas de Numina. Ils supposent 48 réponses indépendantes, ce qui est optimiste pour un même modèle interrogé 48 fois.

## Le vote

Si chaque réponse est juste avec la probabilité $$p$$, la probabilité d'avoir plus de la moitié de bonnes réponses est :

$$
P = \sum_{k=25}^{48} \binom{48}{k} p^k (1-p)^{48-k}
$$

Le vote de Numina est moins exigeant, puisqu'il suffit d'être la réponse la plus fréquente. Je le simule 20 000 fois, avec des erreurs réparties entre 20 valeurs, puis avec une seule erreur possible.

```python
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
```

```text
p juste   majorité absolue   vote, 20 erreurs possibles   vote, 1 seule erreur
0.1       0.000              0.397                        0.000
0.2       0.000              0.935                        0.000
0.3       0.001              0.998                        0.002
0.4       0.060              1.000                        0.082
0.6       0.897              1.000                        0.920
```

Avec un modèle juste une fois sur cinq, le vote trouve la bonne réponse dans 93,5 % des cas si les erreurs se dispersent. Si toutes les erreurs donnent la même valeur, il ne la trouve jamais. La réalité se situe entre les deux et change d'un problème à l'autre.

## Le temps

```text
9 h / 50 problèmes = 648 s par problème
```

Ces 648 secondes couvrent les 48 solutions et leurs exécutions de code.

## La part de hasard

Supposons que chaque problème soit réussi avec la même probabilité $$p = 0{,}58$$. L'écart type du score vaut :

$$
s = \sqrt{n\,p\,(1-p)}
$$

```text
écart type = 3.5 problèmes, soit 22 à 36 à 95 %
```

Les deuxièmes ont fini à 22. Un écart de 7 problèmes compte, mais un gain de un ou deux points sur 50 peut n'être que du bruit.

Le script complet est dans `calculs/aimo.py`. Il se lance avec Python seul, et les sorties de cette page en viennent.

[Revenir à la fiche](/posts/kaggle-aimo-numinamath/)

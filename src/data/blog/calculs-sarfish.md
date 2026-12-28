---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-27T09:00:00.000Z
title: "SARFish : les calculs"
slug: calculs-sarfish
draft: false
category: article
lang: fr
calculsDe: kaggle-sarfish
tags: []
description: >
  Calibration radar, perte focale, F1 et incertitude de la note de longueur, avec le code Python et ses résultats.
---

## Du capteur au réseau

Le fichier contient des comptes bruts $$DN$$. La table de calibration du produit donne $$A$$, et leur rapport donne la rétrodiffusion en décibels :

$$
\sigma^0_{dB} = 10 \log_{10} \frac{DN^2}{A^2}
$$

Avec $$A = 500$$, une valeur ronde choisie pour l'exemple :

```text
DN =  25  sigma0 =  -26.0 dB
DN =  50  sigma0 =  -20.0 dB
DN = 500  sigma0 =    0.0 dB
```

Doubler le compte ajoute 6 dB. Le réseau attend ensuite un nombre entre 0 et 1 :

$$
x = \frac{1}{1 + e^{-0{,}18\,(\sigma^0_{dB} + 20)}}
$$

```text
mer     -25.8 dB  x = 0.26
seuil   -20.0 dB  x = 0.50
navire    0.0 dB  x = 0.97
```

La mer, mesurée autour de −25,8 dB, tombe à 0,26. Un navire à 0 dB arrive presque à 1.

## La perte focale

Une carte de sortie compte environ un million de pixels et quelques dizaines de centres. Sans précaution, le fond écrase tout. J'ai utilisé cette perte pour entraîner un petit détecteur de démonstration :

$$
L = \begin{cases} -(1-p)^2 \log p & \text{si } y = 1 \\ -(1-y)^4\, p^2 \log(1-p) & \text{sinon} \end{cases}
$$

```python
def perte_focale(p, y, alpha=2, beta=4):
    if y == 1:
        return -((1 - p) ** alpha) * log(p)
    return -((1 - y) ** beta) * p**alpha * log(1 - p)
```

```text
centre trouvé    p = 0.9  y = 1  L = 0.0011
centre raté      p = 0.1  y = 1  L = 1.8651
voisin du centre p = 0.5  y = 0.8  L = 0.0003
fond             p = 0.5  y = 0  L = 0.1733
```

Un centre raté pèse près de 1 800 fois plus qu'un centre trouvé. Le voisin immédiat d'un centre ne coûte presque rien, ce qui tolère un pic décalé d'un pixel.

## Précision, rappel et F1

$$
P = \frac{VP}{VP + FP} \qquad R = \frac{VP}{VP + FN} \qquad F_1 = \frac{2PR}{P + R}
$$

Sur la fenêtre de 20 km affichée dans la fiche, le réseau trouve 18 objets, en invente 8 et en oublie 13.

```text
P = 0.692  R = 0.581  F1 = 0.632
note de détection = (0.767 + 0.591) / 2 = 0.679
```

## La longueur

Le réseau prédit $$t = \log(1 + \text{pixels})$$, avec des pixels de 10 m. On inverse :

$$
\hat L = 10\,(e^{t} - 1)
$$

```text
L = 95.9 m
```

La note vaut 1 moins l'erreur relative moyenne :

$$
\text{note} = 1 - \min\left(1,\ \frac{1}{n} \sum_{i=1}^{n} \frac{|\hat L_i - L_i|}{L_i}\right)
$$

Pour savoir si elle est solide, je refais le calcul 5 000 fois en tirant les scènes au sort, avec remise.

```python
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
```

```text
seuil 0.50 : 1833 détections, 25 scènes, note 0.630, IC 95 % [0.584 ; 0.664]
seuil 0.70 : 854 détections, 25 scènes, note 0.673, IC 95 % [0.620 ; 0.707]
seuil 0.82 :  63 détections, 19 scènes, note 0.742, IC 95 % [0.686 ; 0.785]
seuil 0.85 :   9 détections,  6 scènes, note 0.714, IC 95 % [0.611 ; 0.843]
```

Au seuil 0,82, il reste 138 détections, dont 63 ont une longueur de référence. L'objectif de 0,80 dépasse le haut de l'intervalle. À 0,85, il ne reste que 9 navires et l'intervalle va de 0,61 à 0,84, donc la note ne prouve plus rien. Mon recalcul donne 0,742, contre 0,745 avec la métrique officielle. Comme le seuil a été choisi sur ces mêmes scènes, la vraie note est sans doute un peu plus basse.

Le script complet est dans `calculs/sarfish.py`. Il se lance avec Python seul, et les sorties de cette page en viennent.

[Revenir à la fiche](/posts/kaggle-sarfish/)

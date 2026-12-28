---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-27T09:00:00.000Z
title: "Airbus Ship Detection : les calculs"
slug: calculs-airbus
draft: false
category: article
lang: fr
calculsDe: kaggle-airbus
tags: []
description: >
  F2, recouvrement et perte Dice sur des exemples chiffrés, avec le code Python et ses résultats.
---

## Ne rien prédire rapporte déjà 0,779

Une image vide laissée vide vaut 1, une image avec navires laissée vide vaut 0. Sur le jeu d'entraînement, un fichier sans aucune prédiction obtient donc :

```text
150000 / 192556 = 0.779
```

C'est plus que mon objectif de 0,75. La part d'images vides du jeu de test peut être différente, mais il faudra comparer ma note à ce fichier vide avant de s'en réjouir.

## Oublier coûte plus cher qu'inventer

$$
F_2 = \frac{5\,VP}{5\,VP + 4\,FN + FP}
$$

```text
9 trouvés, 1 oublié        : 0.918
10 trouvés, 1 fausse alarme : 0.980
```

## Quelques pixels d'écart

Le recouvrement entre le masque prédit $$A$$ et le vrai masque $$B$$ vaut :

$$
IoU = \frac{|A \cap B|}{|A \cup B|}
$$

Prenons un navire de 40 × 8 pixels et un masque de la bonne taille, décalé dans la longueur.

```python
def iou_decalage(longueur, largeur, dx):
    """IoU entre un rectangle et sa copie décalée de dx pixels dans la longueur."""
    commun = (longueur - dx) * largeur
    return commun / (2 * longueur * largeur - commun)


def score_un_navire(iou, fausses=0):
    """Image qui contient un navire, couvert avec cette IoU, plus d'éventuelles fausses alarmes."""
    return sum(f2(1, 0, fausses) if iou > t else f2(0, 1, 1 + fausses) for t in SEUILS) / 10
```

```text
 0 px : IoU = 1.000  score de l'image = 1.00
 2 px : IoU = 0.905  score de l'image = 0.90
 5 px : IoU = 0.778  score de l'image = 0.60
10 px : IoU = 0.600  score de l'image = 0.20
15 px : IoU = 0.455  score de l'image = 0.00
```

Cinq pixels de décalage font perdre 0,40 point. Un contour approximatif trouve le navire et rate quand même la note.

## Pourquoi ajouter le Dice

L'entropie croisée fait la moyenne sur tous les pixels, et le Dice ne regarde que le recouvrement :

$$
BCE = -\frac{1}{N} \sum_i \big[y_i \log p_i + (1-y_i) \log(1-p_i)\big]
$$

$$
Dice = \frac{2 \sum p_i y_i + 1}{\sum p_i + \sum y_i + 1}
$$

Le navire occupe ici 320 pixels sur 589 824.

```text
tout en mer    BCE = 0.0047  1 - Dice = 0.998
navire trouvé  BCE = 0.0011  1 - Dice = 0.519
```

Un réseau qui répond « mer » partout a une entropie croisée de 0,0047, déjà minuscule. Le terme $$1 - Dice$$ reste à 0,998 et le signale. Même navire trouvé, il ne descend qu'à 0,519 : les 0,001 de probabilité laissés sur chaque pixel de mer s'additionnent jusqu'à valoir presque deux navires.

## Le taux d'apprentissage

Il monte en ligne droite pendant $$c$$ pas, puis redescend en cosinus jusqu'au pas $$T$$ :

$$
\eta(t) = \frac{\eta_{max}}{2} \left(1 + \cos \frac{\pi (t - c)}{T - c}\right)
$$

```text
pas    0 : 0.00e+00
pas   25 : 1.50e-04
pas   50 : 3.00e-04
pas  525 : 1.50e-04
pas 1000 : 0.00e+00
```

Le script complet est dans `calculs/airbus.py`. Il se lance avec Python seul, et les sorties de cette page en viennent.

[Revenir à la fiche](/posts/kaggle-airbus/)

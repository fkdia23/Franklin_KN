---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-27T09:00:00.000Z
title: "Maritime Watch : les calculs"
slug: calculs-maritime-watch-empreinte-navires
draft: false
category: article
lang: fr
calculsDe: maritime-watch-empreinte-navires
tags: []
description: >
  De la vitesse d'un navire à son CO₂, puis à sa fin de vie, sur l'exemple d'un pétrolier de 274 m.
---

L'exemple est un pétrolier de 274 × 48 m. Le modèle estime sa puissance à partir de sa surface, à 1,8 kW par m², soit 23 674 kW de propulsion et 1 447 kW d'auxiliaires. Ces coefficients sont des hypothèses du prototype.

## De la vitesse au CO₂

$$
C = \frac{190\,P_{max} \left(\dfrac{v}{v_0}\right)^3 + 220\,P_{aux}}{10^6}
$$

$$C$$ est le carburant en tonnes par heure. Les moteurs brûlent 190 g par kWh pour la propulsion et 220 g pour les auxiliaires. Chaque tonne de carburant donne 3,206 t de CO₂.

```python
def carburant(longueur, largeur, v):
    """Tonnes de carburant par heure à la vitesse v, en noeuds."""
    surface = longueur * largeur
    charge = 0 if v < 1 else min(1, (v / V0) ** 3)
    return (KW * surface * charge * SFOC + AUX * surface * SFOC_AUX) / 1e6
```

```text
 0 noeuds : 0.32 t/h de carburant,  1.02 t/h de CO2, à quai
 7 noeuds : 0.88 t/h de carburant,  2.82 t/h de CO2,  403 kg/mille
10 noeuds : 1.96 t/h de carburant,  6.28 t/h de CO2,  628 kg/mille
12 noeuds : 3.15 t/h de carburant, 10.10 t/h de CO2,  842 kg/mille
14 noeuds : 4.82 t/h de carburant, 15.44 t/h de CO2, 1103 kg/mille
```

Entre 14 et 12 nœuds, le trajet dure 17 % de plus et les émissions par mille passent de 1 103 à 842 kg. Par mille, la propulsion suit le carré de la vitesse, car le cube est divisé par la distance parcourue. Les auxiliaires vont en sens inverse : plus le voyage est lent, plus ils tournent longtemps.

## Une journée à quai

Le carburant utilisé en Baltique contient au plus 0,10 % de soufre, et chaque tonne de soufre donne deux tonnes de SO₂.

```text
7.6 t de carburant, 24.5 t de CO2, 15.3 kg de SO2
```

## La fin de vie

Le poids à vide est estimé à 1,8 t par m². Jain et al. (2017) donnent 84,6 % d'acier et 1,29 % de matières dangereuses.

```text
poids lège 23674 t, acier 20028 t, matières dangereuses 305 t
```

## Ce que vaut l'estimation

Pour chaque navire, l'erreur relative compare l'intensité estimée $$\hat I$$ à celle déclarée à l'Union européenne :

$$
\varepsilon = \frac{\hat I - I}{I}
$$

Sur 173 navires, la médiane de $$|\varepsilon|$$ est de 25 %, et 59 % des navires sont à moins de 30 %. Pour les 24 ferries ro-pax, la médiane de $$\varepsilon$$ atteint 1,066. Le facteur qui les corrigerait :

```text
facteur de correction = 1 / (1 + 1.066) = 0.484
```

Une régression sur la surface, la vitesse et le type de navire ferait descendre l'erreur médiane à 14 %. Elle n'est pas encore dans l'application. [Le calcul à la main](/posts/calculs-maritime-watch-a-la-main/) détaille ces deux chiffres.

Le script complet est dans `calculs/maritime.py`. Il se lance avec Python seul, et les sorties de cette page en viennent.

[Revenir à la fiche](/posts/maritime-watch-empreinte-navires/)

---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-28T09:00:00.000Z
title: "Maritime Watch : le calcul à la main"
slug: calculs-maritime-watch-a-la-main
draft: false
category: article
lang: fr
calculsDe: maritime-watch-empreinte-navires
tags: []
description: >
  D'où viennent les 25 % d'erreur du modèle physique et les 14 % de la régression, calculés pas à pas sur de vrais navires.
---

La fiche donne deux erreurs médianes : 25 % pour le modèle physique, 14 % pour une régression. Voici d'où elles viennent. Les positions AIS couvrent 24 h, jusqu'au 18 décembre 2026, et les émissions déclarées sont celles de 2025 dans [EU THETIS-MRV](https://mrv.emsa.europa.eu/).

[Télécharger le calcul complet en PDF (3 pages)](/assets/docs/Calcul_Maritime_Watch.pdf)

## Le CO₂ d'un navire

Le modèle connaît la longueur $$L$$, la largeur $$B$$ et la vitesse $$v$$. Il en tire la puissance du moteur principal et celle des auxiliaires :

$$
P_{max} = k_p L B \qquad P_{aux} = k_a L B
$$

La part $$\lambda$$ du moteur principal utilisée varie avec le cube de la vitesse :

$$
\lambda = \min\left(1, \left(\frac{v}{v_c}\right)^3\right)
$$

Puis viennent le carburant $$C$$, en tonnes par heure, et l'intensité $$I$$, en kilos de CO₂ par mille :

$$
C = \frac{190\,P_{max}\,\lambda + 220\,P_{aux}}{10^6} \qquad I = \frac{1000 \times 3{,}206\,C}{v}
$$

Pour un cargo, $$k_p$$ vaut 2,2 kW/m², $$k_a$$ 0,11 kW/m² et $$v_c$$ 14 nœuds. Prenons un cargo de 111 × 14 m, que j'appelle F, à 11,16 nœuds de moyenne. $$P_{max}$$ vaut 3 418,8 kW, $$P_{aux}$$ 170,9 kW et $$\lambda$$ 0,5065, donc $$C_F$$ = 0,3666 t/h. Ramené au mille, cela donne :

$$
I_F = \frac{1000 \times 3{,}206 \times 0{,}3666}{11{,}16} = 105{,}3 \text{ kg/mille}
$$

L'application trouve 106,9 kg/mille, car elle refait le calcul entre deux positions successives au lieu de partir d'une vitesse moyenne.

## La valeur déclarée

THETIS-MRV publie le CO₂ de l'année $$M$$, celui émis dans les ports $$M_{port}$$ et l'intensité totale $$I_{pub}$$. On en tire d'abord la distance $$D$$ :

$$
D_F = \frac{1000\,M}{I_{pub}} = \frac{1000 \times 3\,502}{95{,}48} = 36\,678 \text{ milles}
$$

L'intensité en mer $$y$$ s'obtient en retirant les ports, soit 219 t sur 3 502 pour F :

$$
y_F = \frac{1000 \times (3\,502 - 219)}{36\,678} = 89{,}5 \text{ kg/mille}
$$

## L'erreur

$$
e_F = \frac{105{,}3}{89{,}5} - 1 = +17{,}7\,\%
$$

Le même calcul est fait pour les 173 navires, avec l'intensité trouvée par l'application. La médiane de $$|e|$$ est de 25 %, celle de $$e$$ de +18 % : le modèle est le plus souvent trop haut.

## Apprendre une droite sur cinq navires

Les coefficients du modèle physique sont fixés d'avance. On peut aussi les apprendre. Je suppose que l'intensité suit une puissance de la surface $$S = LB$$, ce qui devient une droite avec le logarithme :

$$
y = e^a S^b \iff \ln\, y = a + b \ln\, S
$$

Minimiser la somme des carrés des écarts donne, avec $$x = \ln\, S$$ et $$z = \ln\, y$$ :

$$
b = \frac{\sum_i (x_i - \bar{x})(z_i - \bar{z})}{\sum_i (x_i - \bar{x})^2} \qquad a = \bar{z} - b\,\bar{x}
$$

Les cinq navires sont pris à intervalles réguliers parmi les 73 cargos de l'échantillon, classés par surface.

```python
def droite(surfaces, declares):
    """Moindres carrés sur ln y = a + b ln S."""
    x, y = [log(s) for s in surfaces], [log(d) for d in declares]
    mx, my = mean(x), mean(y)
    b = sum((i - mx) * (j - my) for i, j in zip(x, y)) / sum((i - mx) ** 2 for i in x)
    return my - b * mx, b
```

```text
a = -3.520, b = 1.092
A : déclaré  57.5, modèle  77.3 (+34.4%), droite  65.4 (+13.8%)
B : déclaré  81.4, modèle 114.1 (+40.2%), droite  80.6 (-1.0%)
C : déclaré 102.4, modèle 113.0 (+10.4%), droite  93.2 (-9.0%)
D : déclaré 127.1, modèle  89.2 (-29.8%), droite 110.7 (-12.9%)
E : déclaré 151.8, modèle 187.1 (+23.3%), droite 170.0 (+12.0%)
médiane de |e| : 29.8% puis 12.0%
```

Ces cinq navires ont servi à l'ajustement, donc la baisse était attendue. Le navire F, lui, n'a pas été utilisé :

```text
droite : 90.3 kg/mille, erreur +0.9%
```

Le résultat est flatteur. Pour un autre cargo, la droite fait moins bien que le modèle physique : −27 % contre −20 %. Sur les 68 cargos restants, l'erreur médiane est de 11 % avec la droite et de 18 % avec le modèle physique.

## Passer à 173 navires

La régression complète ajoute la vitesse et le type de navire $$t$$. Une petite pénalité sur les effets de type $$\gamma_t$$ évite d'apprendre par cœur les types rares.

$$
\ln\, y = \beta_0 + \beta_1 (\ln\, S - 8) + \beta_2 (\ln\, v - 2{,}5) + \gamma_t
$$

Avec $$\beta_1 = 0{,}75$$, un navire dont la surface est 10 % plus grande émet environ 7 % de plus par mille, à vitesse et type égaux.

Pour l'évaluer, les navires sont répartis en cinq groupes : quatre servent à apprendre, le cinquième à mesurer l'erreur, à tour de rôle. Le tout est refait 40 fois.

| Méthode         | Erreur médiane | Intervalle à 95 % | Biais | À moins de 30 % |
| --------------- | -------------: | ----------------: | ----: | --------------: |
| Modèle physique |           25 % |         21 à 30 % | +18 % |            59 % |
| Médiane du type |           21 % |         18 à 25 % |   0 % |            67 % |
| Régression      |           14 % |         11 à 16 % |  −1 % |            84 % |

## Limites

Il n'y a qu'une journée d'AIS, en Baltique, et la vitesse de ce jour est comparée à une moyenne annuelle. Aucun navire offshore ne figure dans l'échantillon. La régression n'est pas encore dans l'application.

Le script est dans `calculs/maritime_main.py`. Il se lance avec Python seul et refait le navire F et la droite. Le PDF arrondit $$a$$ et $$b$$ avant de continuer, d'où des écarts de 0,1 avec cette page. Les résultats sur 68 et 173 navires viennent de la validation complète du projet.

[Revenir à la fiche](/posts/maritime-watch-empreinte-navires/) · [Les autres calculs](/posts/calculs-maritime-watch-empreinte-navires/)

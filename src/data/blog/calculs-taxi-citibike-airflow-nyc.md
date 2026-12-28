---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-27T09:00:00.000Z
title: "Taxi ou Citi Bike : les calculs"
slug: calculs-taxi-citibike-airflow-nyc
draft: false
category: article
lang: fr
calculsDe: taxi-citibike-airflow-nyc
tags: []
description: >
  Pourquoi additionner des moyennes trompe, et ce que disent les résultats publiés par le pipeline.
---

## Une moyenne de moyennes se trompe

Une première collecte contient 2 trajets de 600 s. Une seconde en contient 98, de 300 s en moyenne. La bonne formule additionne les durées $$S_j$$ et les effectifs $$n_j$$ avant de diviser :

$$
\bar d = \frac{\sum_j S_j}{\sum_j n_j}
$$

```text
moyenne des moyennes : 450 s
sommes puis division : 306 s
```

La moyenne des deux moyennes donne le même poids à 2 trajets qu'à 98, et se trompe de plus de deux minutes. Voilà pourquoi le pipeline enregistre $$S$$ et $$n$$.

## Compter les victoires du vélo

Un cas est une zone de départ, une zone d'arrivée, un jour de la semaine et une tranche horaire. Seuls comptent ceux où les deux modes ont au moins un trajet. Le vélo gagne quand :

$$
\frac{S_{\text{vélo}}}{n_{\text{vélo}}} < \frac{S_{\text{taxi}}}{n_{\text{taxi}}}
$$

```text
8 h - 11 h  : vélo plus rapide dans 43% des 7879 cas
11 h - 16 h : vélo plus rapide dans 38% des 10224 cas
16 h - 19 h : vélo plus rapide dans 44% des 9426 cas
19 h - 22 h : vélo plus rapide dans 32% des 7436 cas
22 h - 8 h  : vélo plus rapide dans 22% des 7443 cas
ensemble    : 36%
cas où un des modes a au plus 2 trajets : 62%
```

Le vélo fait son meilleur score entre 16 h et 19 h et son plus mauvais la nuit. Les embouteillages sont une explication plausible, que ces données ne permettent pas de vérifier.

Chaque cas pèse autant qu'un autre, même s'il ne contient qu'un trajet. Le chiffre décrit donc des trajets possibles et ne dit rien du temps gagné par un New-Yorkais moyen.

## Un trajet précis

```text
East Village vers Greenwich Village North
vélo 7.5 min (1201 trajets), taxi 6.9 min (834 trajets)
```

Sur ce trajet le taxi gagne de 36 secondes environ, sans compter l'attente, absente des deux jeux de données.

Les résultats publiés grandissent à chaque collecte. Relancer le script donnera des chiffres un peu différents de ceux du 28 décembre 2026.

Le script complet est dans `calculs/taxi_velo.py`. Il se lance avec Python seul, et les sorties de cette page en viennent.

[Revenir à la fiche](/posts/taxi-citibike-airflow-nyc/)

---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-18T08:00:00.000Z
modDatetime: 2026-12-18T08:00:00.000Z
title: "Taxi ou Citi Bike : comparer les temps de trajet à New York"
slug: taxi-citibike-airflow-nyc
featured: false
draft: false
lang: fr
tags:
  - Airflow
  - Data Engineering
  - Orchestration
  - ETL/ELT
  - Docker
github: https://github.com/fkdia23/airflow-nyc-transportation-pipeline
demo: https://fkdia23.github.io/airflow-nyc-transportation-pipeline/
cover: ../../assets/images/covers/nyc-taxi-citibike.png
coverAlt: "Architecture du pipeline : sources taxi et Citi Bike simulées, orchestration Airflow, data lake MinIO, base de résultats PostgreSQL et page de comparaison, le tout dans Docker Compose"
description: >
  Un pipeline Airflow compare les durées de trajet en taxi et à vélo entre les quartiers de New York et publie les résultats en ligne.
---

Entre deux quartiers de New York, faut-il prendre un taxi ou un vélo Citi Bike ? Dans les résultats du 28 décembre 2026, le vélo gagne dans 36 % des cas comparés. Entre 16 h et 19 h, il monte à 44 %.

Un pipeline Airflow produit ces chiffres. Toutes les 15 minutes, il récupère des trajets de 2019 rejoués comme s'ils venaient de se terminer, les range dans MinIO, calcule les durées avec pandas et charge le tout dans PostgreSQL. Douze services Docker tournent ensemble.

![DAG nyc_dag : une branche Citi Bike et une branche taxi, chacune avec les tâches collecter, transformer et charger](../../assets/images/nyc-transport/dag-nyc.svg)

La difficulté est géographique. Les taxis indiquent une zone parmi 263, Citi Bike donne les coordonnées GPS de ses stations. GeoPandas place donc chaque station dans une zone, et seules 96 zones en contiennent une.

Le code de départ est celui du chapitre 14 de _Data Pipelines with Apache Airflow_, de Bas Harenslak et Julian de Ruiter. Je l'ai remis en marche, car des images Docker avaient disparu et les formats de fichiers avaient changé. J'ai ensuite automatisé la collecte dans GitHub Actions. Un des bugs venait du calendrier : le DAG démarrait à la même minute que l'export des taxis et copiait parfois un fichier vide.

Chaque collecte garde le nombre de trajets et la somme des durées, jamais la moyenne. On peut ainsi additionner les collectes sans fausser le résultat :

$$
\bar d = \frac{\sum_j S_j}{\sum_j n_j}
$$

Les données viennent surtout de novembre 2019, avec environ un trajet sur huit. Dans 62 % des cas, l'un des deux modes n'a qu'un ou deux trajets. La page montre comment comparer les deux modes et ne remplace pas une étude de mobilité.

[Voir les calculs : moyennes, tranches horaires](/posts/calculs-taxi-citibike-airflow-nyc/)

[Carte des zones et des stations](https://fkdia23.github.io/airflow-nyc-transportation-pipeline/carte.html)

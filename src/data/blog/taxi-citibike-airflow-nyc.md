---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-18T08:00:00.000Z
modDatetime: 2026-12-18T08:00:00.000Z
title: "Taxi ou Citi Bike : un pipeline Airflow multi-services à New York"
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
  Un pipeline Apache Airflow de douze services Docker collecte toutes les
  15 minutes des trajets de taxis et de vélos Citi Bike, puis compare leurs
  temps de trajet entre les quartiers de New York. GitHub Actions automatise
  la collecte et GitHub Pages publie les résultats.
---

Entre deux quartiers de New York, à une heure donnée, vaut-il mieux prendre un taxi ou un vélo Citi Bike ? Ce projet répond à cette question avec un pipeline **Apache Airflow** de douze services **Docker**, qui collecte des trajets toutes les 15 minutes et compare les temps moyens.

- Résultats en ligne : https://fkdia23.github.io/airflow-nyc-transportation-pipeline/
- Code source : https://github.com/fkdia23/airflow-nyc-transportation-pipeline

> Projet d'apprentissage : il reprend le code du chapitre 14 du livre _Data Pipelines with Apache Airflow_ (Bas Harenslak et Julian de Ruiter, Manning). Je l'ai remis en état, documenté, puis automatisé pour publier ses résultats.

---

### Objectifs

- **Orchestrer une architecture multi-services :** sources, data lake, bases de données et page web coordonnés par Airflow.
- **Simuler du temps réel** à partir de données ouvertes publiées par lots.
- **Publier des résultats sans serveur :** faire tourner le pipeline sur GitHub et afficher ses résultats sur une page statique.

## 1. Le problème : deux sources qui ne décrivent pas les lieux de la même façon

- **Taxis :** chaque trajet indique une zone de départ et une zone d'arrivée, parmi les 263 zones de la ville.
- **Citi Bike :** chaque trajet indique les coordonnées GPS des stations.
- **Publication par lots :** les données réelles ne sont publiées que par mois ou par année. Il faut donc simuler un flux continu, puis rapprocher les deux sources sur un même découpage géographique.

Une fois chaque station située dans une zone de taxi, seules **96 zones sur 263** contiennent une station Citi Bike. La comparaison porte donc sur les trajets entre ces zones, à Manhattan, à Brooklyn et dans une partie du Queens.

<iframe
  src="https://fkdia23.github.io/airflow-nyc-transportation-pipeline/carte.html"
  title="Carte interactive des zones de taxi de New York et des stations Citi Bike"
  loading="lazy"
  style="display: block; width: 100%; height: 640px; border: 0;"
></iframe>

[Ouvrir la carte interactive en grand](https://fkdia23.github.io/airflow-nyc-transportation-pipeline/#coverage-title)

## 2. L'architecture

1. **Importer :** au premier démarrage, un échantillon des trajets de 2019 est chargé dans PostgreSQL. DuckDB convertit les fichiers Parquet des taxis.
2. **Publier :** un serveur nginx et une API Flask rejouent ces trajets comme s'ils venaient de se terminer.
3. **Collecter :** toutes les 15 minutes, le DAG `nyc_dag` dépose les nouveaux trajets dans un data lake **MinIO**.
4. **Transformer :** pandas calcule les durées et **GeoPandas** situe chaque station Citi Bike dans une zone de taxi, par jointure spatiale. Les fichiers sont rangés en Parquet.
5. **Charger :** des opérateurs Airflow personnalisés écrivent les trajets dans une base de résultats PostgreSQL.
6. **Comparer :** les temps moyens sont calculés par trajet, jour et tranche horaire, et le mode le plus rapide est mis en avant.

![DAG nyc_dag : deux branches indépendantes, Citi Bike et taxi, composées chacune des tâches collecter, transformer et charger](../../assets/images/nyc-transport/dag-nyc.svg)

## 3. Remettre en marche le code du livre

Plusieurs ressources utilisées par le code d'origine avaient changé ou disparu :

- **Formats de données :** les trajets taxi sont désormais publiés en Parquet, convertis avec DuckDB. Les trajets Citi Bike sont réunis dans une archive annuelle.
- **Images Docker introuvables :** les images MinIO d'origine ont été remplacées par des images encore disponibles.
- **Données hors périmètre :** les fichiers de Jersey City, dont aucune station n'est dans une zone de taxi, ont été remplacés par ceux de New York.
- **Synchronisation :** le DAG démarrait à la même minute que l'export des fichiers taxi et copiait parfois un fichier vide. Il tourne désormais 5 minutes après.
- **Calendrier :** la base taxi n'importait que quatre mois de l'année. Elle importe maintenant le mois en cours et ses deux voisins.
- **Windows et Linux :** le scheduler installait le code du projet en écrivant dans le dossier source. Docker Desktop l'accepte sous Windows, mais Linux le refuse : sur GitHub, Airflow redémarrait en boucle. `PYTHONPATH` remplace cette installation.

## 4. Automatiser la collecte et la publication

GitHub Pages ne sert que des pages statiques : Airflow ne peut pas y tourner. J'ai donc séparé le calcul de l'affichage.

- **Données initiales :** un script calcule d'abord un mois complet, novembre 2019, avec les règles du pipeline. La page a donc des résultats dès le départ.
- **Collecte incrémentale :** une machine GitHub de 16 Go démarre les douze services, et Airflow charge en une seule exécution les trajets terminés depuis la collecte précédente. Ils s'ajoutent aux résultats, qui grandissent avec le temps, puis la page est republiée.
- **Une collecte déclenche la suivante :** la première attend 30 minutes, puis 1 h, 2 h, et enfin 3 h 30 à chaque fois. GitHub retient la collecte pendant l'attente, sans occuper de machine.
- **Le gros import une fois par mois :** les bases sources sont gardées en cache. Les collectes suivantes les reprennent au lieu de tout télécharger.
- **Des moyennes exactes :** chaque collecte garde le nombre de trajets et la somme des durées, pour chaque combinaison. Les collectes s'additionnent donc sans fausser les moyennes.
- **GitHub Pages :** la page affiche la comparaison, avec des filtres par jour, tranche horaire et quartier, et l'historique des collectes. Une page ouverte affiche les nouveaux résultats sans être rechargée.
- **GitHub Codespaces :** tout le projet, Airflow compris, peut être relancé dans le navigateur.

## 5. Stack technique

- **Orchestration :** Apache Airflow 2.0, opérateurs personnalisés
- **Conteneurs :** Docker Compose, 12 services
- **Stockage :** PostgreSQL, MinIO (data lake compatible S3)
- **Traitement :** pandas, GeoPandas, PyArrow, DuckDB
- **Sources simulées :** Flask, nginx, cron
- **Automatisation et publication :** GitHub Actions, GitHub Pages, GitHub Codespaces

## 6. Limites et enseignements

- **Une démonstration, pas une étude de mobilité :** les moyennes reposent sur un échantillon de 2019, d'environ un trajet sur huit, pris surtout en novembre.
- **Rejouer des données décale le calendrier :** le 18 décembre 2019 était un mercredi, le 18 décembre 2026 est un vendredi. La page publiée utilise donc le jour du trajet d'origine.
- **Ce que je retiens :** séparer le calcul de la restitution, vérifier ce qu'une tâche fait quand elle échoue (un fichier déjà copié n'est jamais retraité), et documenter chaque écart avec le code source.

---
title: "Les cours de NVIDIA dans un pipeline Airflow"
description: >
  Un DAG de six tâches récupère les cours sur Yahoo Finance, les transforme avec Spark et les charge dans PostgreSQL.
pubDate: 2026-03-19
updatedDate: 2026-03-19
pubDatetime: 2026-03-19
draft: false
heroImage: "/assets/images/airflow.png"
featured: true
tags: ["Airflow", "Data Engineering", "Orchestration", "ETL/ELT"]
github: https://github.com/fkdia23/airflow-yahoo-finance-analyze-StockMarket
cover: ../../assets/images/covers/airflow-ui.jpg
coverAlt: "Interface Airflow : grille des exécutions du DAG stock_market et logs de la tâche load_to_dw"
---

Ce DAG Airflow télécharge les cours hebdomadaires de l'action NVIDIA sur Yahoo Finance et les charge dans PostgreSQL. C'est un projet d'apprentissage, qui enchaîne des outils différents dans un même pipeline.

Il compte six tâches et tourne une fois par jour. La première est un capteur qui interroge l'API toutes les 10 secondes, pendant 5 minutes au plus, et bloque la suite tant qu'elle ne répond pas. Viennent ensuite le téléchargement des cours et leur dépôt en JSON dans MinIO, un stockage compatible avec S3.

La transformation est confiée à Spark, lancé dans son propre conteneur. Yahoo renvoie une liste de dates, une liste de prix d'ouverture, une autre de prix de clôture, et ainsi de suite. Spark recolle ces listes pour obtenir une ligne par semaine, puis écrit un CSV. Les deux dernières tâches retrouvent ce fichier et le chargent dans la base.

Spark est disproportionné pour environ 260 lignes, pandas suffirait. L'intérêt de l'exercice est ailleurs : Airflow y pilote un traitement qui s'exécute dans un autre conteneur.

Il reste des choses à reprendre. La période est écrite en dur dans l'adresse de l'API, si bien que le DAG recharge chaque jour les mêmes semaines. La table est supprimée puis recréée à chaque passage, et les lignes sont insérées une par une. Je commencerais par remplacer les dates fixes par celles de l'exécution Airflow. Je pourrais alors n'ajouter que les nouvelles lignes.

J'ai utilisé Airflow à nouveau, avec une collecte incrémentale cette fois, pour [comparer taxis et vélos à New York](/posts/taxi-citibike-airflow-nyc/).

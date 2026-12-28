---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-04-08T09:00:00.000Z
modDatetime: 2026-04-08T09:00:00.000Z
title: "Un pipeline de ventes sur Azure, de SQL Server à Power BI"
slug: pipeline-ecommerce-temps-reel
featured: false
draft: false
tags:
  - Data Engineering
  - Azure
  - Databricks
  - Big Data
github: https://github.com/fkdia23/az_dataEngineer_E2E
cover: ../../assets/images/covers/azure-medallion.png
coverAlt: "Architecture Azure : Data Factory, Data Lake Bronze/Silver/Gold, Databricks, Synapse et Power BI"
description: >
  Data Factory, Databricks et Synapse préparent chaque jour les ventes d'une base d'exemple pour un tableau de bord Power BI.
---

Qui achète quoi, entre hommes et femmes, dans chaque catégorie de produits ? Ce projet d'apprentissage répond à cette question, posée par une entreprise fictive, avec un tableau de bord Power BI et un pipeline Azure complet derrière.

Les données viennent d'AdventureWorks, la base d'exemple de Microsoft, installée sur un SQL Server local. Data Factory copie ses tables chaque jour vers un Data Lake. Elles y passent par trois dossiers.

Bronze contient les tables telles quelles, en Parquet. Un notebook Databricks parcourt ensuite toutes les colonnes dont le nom contient « Date », les ramène au format année-mois-jour et enregistre le résultat en Delta dans Silver. Un second notebook renomme les colonnes pour Gold, où CustomerID devient customer_id. Synapse expose enfin chaque table de Gold sous forme de vue, que Power BI interroge.

Une procédure SQL crée ces vues à partir du nom de la table. Ajouter une table à la source ne demande donc aucune modification des notebooks, puisqu'ils parcourent les dossiers. Les mots de passe sont dans Key Vault.

Le traitement tourne une fois par jour et recopie tout à chaque passage. C'est suffisant pour une petite base d'exemple. Sur une vraie base de commandes, je ne chargerais que les lignes modifiées depuis la veille, à partir de la colonne ModifiedDate. Je déplacerais aussi le calcul des ventes par catégorie dans Gold, qui ne contient pour l'instant que des tables renommées.

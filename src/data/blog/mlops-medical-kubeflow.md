---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-03-10T09:00:00.000Z
modDatetime: 2026-03-10T09:00:00.000Z
title: "Du notebook au conteneur : classer des maisons par prix"
slug: mlops-medical-kubeflow
featured: false
draft: false
tags:
  - MLOps
  - Kubeflow
  - Jenkins
  - Monitoring
github: https://github.com/fkdia23/kubeflow
description: >
  Nettoyage et réseau de neurones sur 1 460 maisons, exécutés dans Docker. L'automatisation avec Jenkins reste à finir.
---

Ce projet d'apprentissage part d'un jeu de données de 1 460 maisons et cherche à prédire la tranche de prix de chacune. Le but était de sortir un modèle du notebook pour le faire tourner dans un conteneur.

Les données demandent d'abord du nettoyage. La colonne PoolQC, qui note la qualité de la piscine, est vide à 99,5 %. Presque aucune maison n'a de piscine : le vide est une information, et la colonne ne sert à rien pour la plupart des lignes. J'ai supprimé les quatre colonnes les plus creuses. Pour la qualité de la cheminée, j'ai remplacé le vide par « No Fireplace ».

J'ai découpé les prix en quatre tranches selon les quartiles, puis entraîné un petit réseau de neurones avec Keras, avec et sans SMOTE. Cette méthode fabrique des exemples pour les classes trop rares. Elle n'avait presque rien à corriger ici, car des quartiles donnent par construction quatre groupes de même taille. Le découpage entre entraînement et test venait en plus après SMOTE, ce qui peut gonfler les résultats. Je ferais aujourd'hui l'inverse.

Un Dockerfile convertit le notebook en script et l'exécute dans une image Jupyter. La même version de Python et des bibliothèques sert donc partout.

L'automatisation s'arrête là pour l'instant. Le dépôt contient un Jenkinsfile avec les étapes prévues, du téléchargement des données au stockage du modèle, mais il appelle des scripts que je n'ai pas encore écrits. Le déploiement sur Kubeflow n'est pas dans le dépôt non plus. La prochaine étape est de découper le notebook en trois scripts, pour que Jenkins puisse les lancer un par un.

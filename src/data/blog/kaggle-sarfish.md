---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-22T20:00:00.000Z
modDatetime: 2026-12-22T20:00:00.000Z
title: "SARFish : trouver et mesurer des navires sur des images radar"
slug: kaggle-sarfish
featured: false
draft: false
category: kaggle
lang: fr
tags:
  - Kaggle
  - Computer Vision
  - Radar SAR
  - Détection d'objets
  - PyTorch
kaggle: https://www.kaggle.com/competitions/sarfish-maritime-object-detection
cover: ../../assets/images/covers/kaggle-sarfish.png
coverAlt: "Image radar Sentinel-1 d'un archipel : les navires détectés sont entourés, les fausses alarmes marquées d'une croix"
description: >
  Deux compétitions Kaggle sur des images Sentinel-1. J'obtiens 0,679 en détection et 0,745 en longueur sur 25 scènes de validation.
---

Un navire de 96 m sur une image radar Sentinel-1 fait une dizaine de pixels. Les deux compétitions SARFish demandent de le trouver, puis de donner sa longueur, dans 150 scènes d'environ 16 700 × 26 500 pixels.

![Fenêtre de 20 × 20 km, image VH à gauche et objets réels entourés à droite](/assets/images/kaggle-sarfish/01_objectif_verite_terrain.jpg)

Je suis parti d'un réseau déjà entraîné, le CenterNet de BloodAxe qui a gagné le défi xView3. Il produit une carte où chaque pic désigne le centre d'un objet. Mon travail a porté sur ce qui l'entoure : calibrer les images, les découper en tuiles de 2048 pixels, puis convertir chaque position du produit GRD vers le produit SLC attendu par Kaggle. Cette conversion cachait un piège : les fichiers SARFish sont retournés dans le sens de la trajectoire du satellite. Sans ce retournement, les positions tombent à plus de 30 km de leur place. Avec lui, l'écart médian est de 5 à 20 m.

Mon premier passage complet ne retrouvait que 8 % des objets. Je lisais la carte « pêche » du réseau à la place de la carte des centres, et l'erreur a coûté 2 h 30 de GPU.

La note de détection est la moyenne de deux scores F1, l'un sur toute la scène, l'autre à moins de 2 km des côtes :

$$
\text{note} = \frac{F_1 + F_1^{\text{côte}}}{2} = \frac{0{,}767 + 0{,}591}{2} = 0{,}679
$$

J'obtiens 0,679 en détection et 0,745 en longueur, pour des objectifs de 0,84 et 0,80. Ces notes viennent de la métrique officielle, lancée chez moi sur 25 scènes de validation qui ont aussi servi à choisir les seuils. Kaggle rejette aujourd'hui tous les fichiers, y compris ses propres exemples, donc je n'ai pas de score public. La note de longueur est fragile : elle repose sur les 63 navires dont la vraie longueur est connue.

Les côtes restent le point faible. Je n'ai utilisé qu'un réseau, contre douze pour l'équipe gagnante d'xView3.

[Voir les calculs : calibration, perte focale, F1, incertitude](/posts/calculs-sarfish/)

Sources : [compétition](https://www.kaggle.com/competitions/sarfish-maritime-object-detection), [données et métrique](https://github.com/DIUx-xView/SARFish), [modèle de BloodAxe](https://github.com/BloodAxe/xView3-The-First-Place-Solution).

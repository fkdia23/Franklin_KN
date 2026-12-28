---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-22T20:05:00.000Z
modDatetime: 2026-12-22T20:05:00.000Z
title: "Airbus Ship Detection : dessiner chaque navire vu du ciel"
slug: kaggle-airbus
featured: false
draft: false
category: kaggle
lang: fr
tags:
  - Kaggle
  - Computer Vision
  - Segmentation
  - U-Net
  - PyTorch
kaggle: https://www.kaggle.com/competitions/airbus-ship-detection
cover: ../../assets/images/covers/kaggle-airbus.png
coverAlt: "Images satellite de mer avec un masque coloré sur chaque navire"
description: >
  Un classifieur écarte les images vides, un U-Net trace les navires. La chaîne est testée en local, la note Kaggle manque encore.
---

Sur les 192 556 images d'entraînement d'Airbus, 150 000 ne montrent aucun navire. Pour les autres, il faut dessiner le contour de chaque bateau, pixel par pixel. Une seule fausse alarme sur une image vide donne zéro à cette image.

![Dix images de validation avec un masque de couleur par navire](/assets/images/kaggle-airbus/01_objectif_verite_terrain.jpg)

J'ai donc séparé le travail. Un premier réseau, un EfficientNet-B2, regarde l'image entière et dit si elle contient un navire. S'il répond oui, un U-Net à encodeur ResNet-34 trace les masques. Le classifieur reçoit à chaque époque autant d'images vides que d'images avec navires, faute de quoi il apprendrait à répondre « vide » tout le temps.

La métrique est un F2, calculé pour dix niveaux de recouvrement entre 0,50 et 0,95, puis moyenné :

$$
F_2 = \frac{5\,VP}{5\,VP + 4\,FN + FP}
$$

Un navire oublié y pèse quatre fois plus qu'une fausse alarme.

J'ai testé la recette du U-Net sur ma carte RTX 3050, avec 500 images et 4 minutes d'entraînement. Les masques couvrent bien deux navires en pleine mer (Dice de 0,90 et 0,87), moins bien un troisième (0,59). Au port, le réseau confond le porte-avions avec le quai et le Dice tombe à 0,16.

Je n'ai pas encore de note Kaggle. Le premier entraînement complet s'est figé au bout de 28 secondes : les processus qui lisaient les images n'arrivaient plus à transmettre leurs tenseurs. Ils renvoient maintenant des tableaux numpy, et ce chargement fonctionne en local. Le passage complet reste à faire, avec un objectif de 0,75. Quelques lots testés d'abord dans un notebook sans GPU m'auraient évité cette panne.

<!-- AIRBUS-RESULTATS -->

[Voir les calculs : F2, recouvrement, Dice](/posts/calculs-airbus/)

Sources : [compétition](https://www.kaggle.com/competitions/airbus-ship-detection), [segmentation-models-pytorch](https://github.com/qubvel-org/segmentation_models.pytorch), [timm](https://github.com/huggingface/pytorch-image-models).

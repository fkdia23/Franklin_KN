---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-10-04T09:00:00.000Z
modDatetime: 2026-10-04T09:00:00.000Z
title: "AIMO 1 : comment un modèle de 7 milliards de paramètres a gagné en écrivant du Python"
slug: kaggle-aimo-numinamath
featured: false
draft: false
category: kaggle
lang: fr
tags:
  - Kaggle
  - LLM
  - Fine-tuning
  - Tool use
kaggle: https://www.kaggle.com/competitions/ai-mathematical-olympiad-prize
cover: ../../assets/images/covers/aimo-sc-tir.png
coverAlt: "Schéma SC-TIR : 48 candidats, 4 tours d'exécution de code Python, puis vote majoritaire sur la réponse"
description: >
  Lecture de la solution de l'équipe Numina, qui a résolu 29 problèmes d'olympiade sur 50 en faisant voter 48 réponses.
---

En 2024, l'équipe Numina a résolu 29 problèmes d'olympiade sur 50 avec un modèle de 7 milliards de paramètres et deux GPU T4. Je n'ai pas participé à cette compétition. J'ai lu ce que l'équipe a publié pour comprendre comment un modèle de cette taille avait pu gagner.

Numina est partie de DeepSeekMath 7B et l'a entraîné en deux temps. Le modèle a d'abord appris à rédiger des solutions pas à pas, sur plusieurs centaines de milliers de problèmes. Il a ensuite vu environ 60 000 solutions où le raisonnement alterne avec du code Python exécuté. Un modèle de langage se trompe souvent dans une multiplication, beaucoup moins en écrivant le code qui la fait. Sur le benchmark MATH, cette seconde étape fait passer la réussite de 56 à 68 % environ.

Au moment de répondre, le modèle génère 48 solutions du même problème. Chacune peut exécuter du code jusqu'à quatre fois et corriger ses erreurs. La réponse la plus fréquente l'emporte :

$$
\hat a = \arg\max_{a} \sum_{i=1}^{48} \mathbf{1}[a_i = a]
$$

Ce vote marche même avec un modèle qui se trompe souvent, à condition que ses erreurs partent dans tous les sens. Il ne sert à rien quand elles convergent.

Le temps est compté : 9 heures pour 50 problèmes, soit moins de 11 minutes chacun. Des modèles plus gros comme Mixtral 8x7B étaient trop lents. L'équipe a aussi essayé l'apprentissage par renforcement et la fusion de modèles, sans gain.

J'en retiens surtout leur façon de valider. Avec 50 problèmes publics, le classement bouge beaucoup par hasard, donc ils ont construit quatre jeux de test internes. Mon [agent SQL](/posts/agent-sql-equipes-metier/) délègue aussi le calcul : le modèle écrit la requête et la base fait le compte.

[Voir les calculs : le vote et le hasard](/posts/calculs-aimo-numinamath/)

Sources : [récit de l'équipe](https://huggingface.co/blog/winning-aimo-progress-prize), [code](https://github.com/project-numina/aimo-progress-prize), [résultats officiels](https://aimoprize.com/updates/2024-07-20-progress-prize-results).

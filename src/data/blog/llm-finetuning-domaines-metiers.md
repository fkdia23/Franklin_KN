---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-01-15T09:00:00.000Z
modDatetime: 2026-01-15T09:00:00.000Z
title: "Spécialiser un petit modèle de langage avec LoRA"
slug: llm-finetuning-domaines-metiers
featured: true
draft: false
tags:
  - LLM
  - Fine-tuning
  - LoRA
  - MLOps
huggingface: https://huggingface.co/fknguedia/qwen_2.5_coder_sqlagent_pilot
cover: ../../assets/images/covers/qwen-sql-hf.jpg
coverAlt: "Carte Hugging Face du modèle fknguedia/qwen_2.5_coder_sqlagent_pilot, fine-tuné avec Unsloth"
description: >
  Qwen2.5-Coder-0.5B adapté à l'écriture de SQL en n'apprenant que quelques pour cent de ses paramètres.
---

Qwen2.5-Coder-0.5B compte 494 millions de paramètres. Les réentraîner tous pour lui apprendre une tâche demande beaucoup de mémoire. Avec LoRA, on n'en apprend que 1 à 4 %.

J'ai utilisé cette méthode pour spécialiser ce petit modèle dans l'écriture de requêtes SQL. Le résultat est publié sur Hugging Face sous le nom qwen_2.5_coder_sqlagent_pilot. L'accès se fait sur demande.

Le principe tient en une ligne. La matrice d'origine $$W$$ reste figée, et l'on apprend à côté deux matrices étroites dont le produit la corrige :

$$
W' = W + \frac{\alpha}{r}\, B A
$$

Le rang $$r$$ fixe la taille de $$A$$ et de $$B$$. Avec un rang de 16 sur les sept matrices de chaque couche, il y aurait 8,8 millions de nombres à apprendre au lieu de 494 millions.

Je suis parti d'une version du modèle déjà réduite à 4 bits par Unsloth. Ses poids occupent environ 250 Mo, contre près d'un gigaoctet en 16 bits, et l'entraînement tient alors sur une carte graphique modeste. J'ai entraîné avec Unsloth et TRL. Pour l'usage, je fais tourner le modèle chez moi avec Ollama.

Le mot « pilot » dans le nom du modèle est à prendre au sérieux. Je n'ai pas publié de score, donc rien ne permet encore de dire que le modèle spécialisé écrit de meilleures requêtes que l'original. L'étape suivante serait d'exécuter les requêtes des deux modèles sur une même base et de compter celles qui donnent le bon résultat.

[Voir les calculs : LoRA, rang et mémoire](/posts/calculs-llm-finetuning-domaines-metiers/)

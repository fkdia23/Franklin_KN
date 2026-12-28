---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-06-26T09:00:00.000Z
modDatetime: 2026-06-26T09:00:00.000Z
title: "Quatre projets autour des modèles de langage"
slug: travaux-ia-agents-llm
featured: true
draft: false
tags:
  - AI Engineering
  - LLM
  - RAG
  - Fine-tuning
  - NextJS
github: https://github.com/fkdia23
description: >
  Un assistant local, une interface SQL en français, un petit modèle spécialisé et un RAG qui cite ses sources.
---

Quatre projets autour des modèles de langage, du plus récent au plus ancien.

## LocalMind

Un assistant conversationnel qui tourne entièrement sur ma machine, avec Ollama. Les réponses s'affichent au fur et à mesure et les conversations sont gardées dans PostgreSQL. On peut lui demander un document Word ou un PDF. L'application est écrite en TypeScript avec Next.js, et des expressions régulières suffisent à deviner si l'on veut discuter, du code ou un document.

[Code](https://github.com/fkdia23/LocalMind), [vidéo](https://drive.google.com/file/d/1QFXsXssFo9N1gCLTQYnX8AFxdLDC8t9k/preview)

## Interroger une base SQL en français

Un modèle de langage écrit la requête, l'utilisateur la relit puis l'exécute. Le prototype n'a pas encore de garde-fou contre les requêtes qui modifient la base.

[Fiche](/posts/agent-sql-equipes-metier/), [code](https://github.com/fkdia23/text-to-sql-to-text), [vidéo](https://drive.google.com/file/d/1ORayWwbPbKX1VJAoMioohyViK-akN4u8/preview)

## Spécialiser un petit modèle avec LoRA

Qwen2.5-Coder-0.5B adapté à l'écriture de SQL, en n'apprenant que quelques pour cent de ses paramètres.

[Fiche](/posts/llm-finetuning-domaines-metiers/), [modèle](https://huggingface.co/fknguedia/qwen_2.5_coder_sqlagent_pilot)

## Un RAG qui cite ses sources

Chaque affirmation de la réponse renvoie au passage du PDF dont elle vient. Neo4j stocke les textes et leurs vecteurs, Mistral rédige.

[Fiche](/posts/rag-precision-tracabilite/), [code](https://github.com/fkdia23/RAG---Deep-Linking-Search), [vidéo](https://drive.google.com/file/d/1nY6ZOGS2yOmK_jGGTtL-hnd5_0hVIVO9/preview)

---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-05-06T09:00:00.000Z
modDatetime: 2026-05-06T09:00:00.000Z
title: "Un premier RAG pour interroger un PDF"
slug: chatbot-rag-documentaire
featured: false
draft: false
tags:
  - RAG
  - LangChain
  - FastAPI
  - LLM
github: https://github.com/fkdia23/rag_project
description: >
  Chroma, LangChain et Llama 3.2 pour poser des questions à un document. Un projet d'apprentissage, avec ses limites.
---

On charge un PDF, on pose une question, et un petit modèle répond à partir du document. C'est mon premier RAG, avec les défauts d'un premier essai.

Le fichier est lu avec PyPDFLoader puis découpé en morceaux de 1 000 caractères, qui se recouvrent de 50. Le modèle all-MiniLM-L6-v2 transforme chaque morceau en vecteur et Chroma les range. Pour une question, LangChain récupère les passages les plus proches et les donne à Llama 3.2, dans sa version à un milliard de paramètres. L'interface est en Gradio et l'application se lance avec Docker.

Ce modèle a l'avantage de tourner sur une machine ordinaire. Il a aussi les limites de sa taille : il peut mal résumer un passage, ou affirmer une chose que le document ne dit pas. L'application n'affiche pas les passages utilisés, donc l'utilisateur n'a aucun moyen de s'en rendre compte.

Le code recharge le modèle et recalcule tous les vecteurs à chaque question. Pour un PDF de quelques pages l'attente reste supportable, mais il faudrait garder les deux en mémoire dès qu'on pose plusieurs questions sur un même document.

J'ai repris le sujet dans un second projet, [un RAG qui cite ses sources à la page près](/posts/rag-precision-tracabilite/). Il affiche les passages utilisés, ce qui manque ici.

---
author: Franklin KANA NGUEDIA
pubDatetime: 2025-10-29T16:52:45.934Z
modDatetime: 2025-10-29T16:52:45.934Z
title: "Un RAG qui cite ses sources à la page près"
slug: rag-precision-tracabilite
featured: true
draft: false
tags:
  - RAG
github: https://github.com/fkdia23/RAG---Deep-Linking-Search
cover: ../../assets/images/covers/rag-tracable.png
coverAlt: "Diagramme de séquence : upload d'un PDF, découpage, embeddings Ollama et stockage dans Neo4j"
description: >
  On pose une question à ses PDF. La réponse cite chaque passage utilisé et l'ouvre à la bonne page. Tout tourne en local avec Neo4j et Ollama.
---

Un agent de l'Urssaf qui cherche un délai de paiement dans un manuel de 300 pages a besoin de la réponse et de la page où la vérifier. J'ai construit ce prototype en pensant à ce cas. On dépose un PDF, on pose une question, et chaque affirmation de la réponse renvoie au passage dont elle vient.

Le texte est extrait page par page avec pypdf, puis découpé en morceaux d'environ 500 caractères qui respectent les paragraphes. Le modèle nomic-embed-text transforme chaque morceau en une liste de 768 nombres, rangée dans Neo4j avec le nom du fichier et le numéro de page. La question subit le même traitement. On garde ensuite les cinq morceaux les plus proches, à condition que leur similarité dépasse 0,3 :

$$
\cos(q, c) = \frac{q \cdot c}{\lVert q \rVert \, \lVert c \rVert}
$$

Mistral rédige la réponse à partir de ces passages et doit les citer sous la forme [1], [2]. Un clic sur une citation ouvre la visionneuse à la bonne page, avec le passage surligné. Mistral et nomic-embed-text tournent dans Ollama, sur ma machine : aucun document ne part vers un service extérieur.

Le prototype a des limites que je connais. Le programme vérifie que le numéro cité existe, sans contrôler que le passage dit bien ce que la réponse affirme. Si Mistral oublie de citer, les deux premiers passages sont ajoutés d'office comme sources. La recherche compare la question à tous les morceaux un par un, ce qui passe pour quelques documents et ralentira avec des milliers. Enfin, je n'ai pas encore mesuré la qualité des réponses. Il me faudrait un jeu de questions dont les bonnes réponses sont relues par quelqu'un du métier.

Prometheus compte les questions et mesure leur durée. L'API est en FastAPI, l'interface en React, et Docker Compose lance l'ensemble.

[Voir les calculs : similarité, découpage, coût d'une recherche](/posts/calculs-rag-precision-tracabilite/)

[Vidéo de démonstration](https://drive.google.com/file/d/1nY6ZOGS2yOmK_jGGTtL-hnd5_0hVIVO9/preview)

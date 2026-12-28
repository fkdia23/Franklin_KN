---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-02-05T09:00:00.000Z
modDatetime: 2026-02-05T09:00:00.000Z
title: "Interroger une base SQL en français"
slug: agent-sql-equipes-metier
featured: true
draft: false
tags:
  - LLM
  - Text-to-SQL
  - FastAPI
  - Data
github: https://github.com/fkdia23/text-to-sql-to-text
cover: ../../assets/images/covers/text-to-sql.png
coverAlt: "Interface Gradio : question en langage naturel, requête SQL générée et résultats"
description: >
  Un prototype Gradio où un modèle de langage écrit la requête SQL et où l'utilisateur la relit avant de l'exécuter.
---

« Quels sont les clients ayant dépensé plus de 1 000 € ? » Répondre à cette question demande une jointure, une somme et un filtre. Mon prototype laisse un modèle de langage écrire la requête SQL, puis l'exécute.

L'interface est faite avec Gradio. On tape sa question, le modèle propose une requête, on peut la relire et la corriger dans la page, puis un second bouton la lance. Cette relecture est utile, car une requête fausse peut très bien renvoyer un résultat crédible.

Le modèle est un Llama 3.1 de 70 milliards de paramètres, appelé par l'API d'OpenRouter. Il reçoit des exemples de questions avec leur requête, et sa température est réglée à 0 pour limiter les variations. Il existe aussi une version PostgreSQL, qui exécute la requête sans relecture. Les deux bases tournent dans Docker.

Pour « Liste les 5 produits les plus vendus avec leur catégorie », voici ce que le modèle a produit :

```sql
SELECT T2.Name, T1.GenreId, COUNT(T1.TrackId) AS Nombre_Vente
FROM Track AS T1
INNER JOIN Genre AS T2 ON T1.GenreId = T2.GenreId
GROUP BY T2.Name, T1.GenreId
ORDER BY Nombre_Vente DESC LIMIT 5
```

La requête s'exécute sans erreur et répond à côté. Elle compte les morceaux du catalogue par genre, alors que les ventes sont dans la table InvoiceLine.

Rien n'empêche aujourd'hui le modèle d'écrire un DELETE, et le programme l'exécuterait. Avant de confier l'outil à une équipe, il faudrait un compte de base de données en lecture seule, une liste de tables autorisées et un journal des requêtes. Il faudrait aussi mesurer la part de bonnes réponses sur un jeu de questions connues.

[Vidéo de démonstration](https://drive.google.com/file/d/1ORayWwbPbKX1VJAoMioohyViK-akN4u8/preview)

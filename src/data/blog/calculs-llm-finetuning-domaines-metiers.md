---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-27T09:00:00.000Z
title: "Spécialiser un modèle avec LoRA : les calculs"
slug: calculs-llm-finetuning-domaines-metiers
draft: false
category: article
lang: fr
calculsDe: llm-finetuning-domaines-metiers
tags: []
description: >
  Nombre de paramètres appris selon le rang et mémoire occupée, calculés pour Qwen2.5-Coder-0.5B.
---

## Corriger une matrice avec peu de nombres

$$
W' = W + \frac{\alpha}{r}\, B A \qquad B \in \mathbb{R}^{s \times r},\quad A \in \mathbb{R}^{r \times e}
$$

Prenons une matrice 3 × 3 et un rang de 1, avec $$A = (1,\ 0,\ 2)$$ et $$B = (0{,}5\,;\ 0\,;\ -1)$$.

```text
BA = [[0.5, 0.0, 1.0], [0, 0, 0], [-1, 0, -2]]  (6 nombres appris au lieu de 9)
```

Toutes les lignes du résultat sont des multiples de $$A$$ : c'est la contrepartie d'un rang de 1. L'économie est faible ici, mais elle augmente avec la taille des matrices. Pour une matrice de $$e$$ entrées et $$s$$ sorties, on apprend $$r(e + s)$$ nombres au lieu de $$e \times s$$.

## Compter pour Qwen2.5-Coder-0.5B

Le fichier de configuration public du modèle donne 24 couches, des vecteurs de 896 nombres et une couche intermédiaire de 4 864.

```python
def parametres_base():
    couche = sum(e * s for e, s in MATRICES.values()) + BIAIS + 2 * H  # + 2 RMSNorm
    return VOCAB * H + COUCHES * couche + H


def parametres_lora(r):
    return COUCHES * sum(r * (e + s) for e, s in MATRICES.values())
```

```text
rang  8 :  4 399 104 paramètres appris  0.89% du modèle
rang 16 :  8 798 208 paramètres appris  1.78% du modèle
rang 32 : 17 596 416 paramètres appris  3.56% du modèle
```

Le rang que j'ai utilisé ne figure pas dans la fiche publique du modèle, d'où les trois valeurs. Le calcul suppose que les sept matrices de chaque couche sont adaptées.

## La mémoire

$$
\text{mémoire} = \frac{\text{paramètres} \times \text{bits}}{8}\ \text{octets}
$$

```text
16 bits : 988 Mo
 4 bits : 247 Mo
```

C'est un minimum. En pratique certaines couches restent en 16 bits, et l'entraînement ajoute les gradients et l'état de l'optimiseur, mais seulement pour les paramètres de LoRA.

Le script complet est dans `calculs/lora.py`. Il se lance avec Python seul, et les sorties de cette page en viennent.

[Revenir à la fiche](/posts/llm-finetuning-domaines-metiers/)

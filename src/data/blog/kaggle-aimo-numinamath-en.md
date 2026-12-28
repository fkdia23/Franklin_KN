---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-10-04T09:00:00.000Z
modDatetime: 2026-10-04T09:00:00.000Z
title: "AIMO 1: how a 7-billion-parameter model won by writing Python"
slug: kaggle-aimo-numinamath-en
featured: false
draft: true
category: kaggle
lang: en
translationOf: kaggle-aimo-numinamath
tags:
  - Kaggle
  - LLM
  - Fine-tuning
  - Tool use
kaggle: https://www.kaggle.com/competitions/ai-mathematical-olympiad-prize
cover: ../../assets/images/covers/aimo-sc-tir.png
coverAlt: "SC-TIR diagram: 48 candidates, 4 rounds of Python execution, then a majority vote on the answer"
description: >
  A reading of the Numina solution, which solved 29 olympiad problems out of 50 by letting 48 answers vote.
---

In 2024, the Numina team solved 29 olympiad problems out of 50 with a 7-billion-parameter model and two T4 GPUs. I did not take part in this competition. I read what the team published to understand how a model this small could win.

Numina started from DeepSeekMath 7B and trained it twice. The model first learned to write step-by-step solutions, on several hundred thousand problems. It then saw about 60,000 solutions that mix reasoning with executed Python code. A language model often gets a multiplication wrong, and is far more reliable at writing the code that does it. On the MATH benchmark, this second stage raised the success rate from 56 to about 68%.

At answer time, the model writes 48 solutions to the same problem. Each one can run code up to four times and fix its own mistakes. The most frequent answer wins:

$$
\hat a = \arg\max_{a} \sum_{i=1}^{48} \mathbf{1}[a_i = a]
$$

The vote works even with a model that is often wrong, as long as its mistakes scatter. It is useless when they agree.

Time is short, with 9 hours for 50 problems, or less than 11 minutes each. Larger models such as Mixtral 8x7B were too slow. The team also tried reinforcement learning and model merging, without success.

What I remember most is how they validated. With 50 public problems, the ranking moves a lot by chance, so they built four internal test sets. My [SQL agent](/posts/agent-sql-equipes-metier/) also hands over the arithmetic: the model writes the query and the database does the counting.

[See the calculations (in French)](/posts/calculs-aimo-numinamath/)

Sources: [the team's write-up](https://huggingface.co/blog/winning-aimo-progress-prize), [code](https://github.com/project-numina/aimo-progress-prize), [official results](https://aimoprize.com/updates/2024-07-20-progress-prize-results).

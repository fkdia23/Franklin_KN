---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-18T10:00:00.000Z
modDatetime: 2026-12-18T10:00:00.000Z
title: "Maritime Watch : estimer ce qu'un navire coûte à l'environnement"
slug: maritime-watch-empreinte-navires
featured: false
draft: false
lang: fr
tags:
  - Data Engineering
  - FastAPI
  - Environnement
  - Monitoring
github: https://github.com/fkdia23/maritime-watch
demo: https://fkdia23.github.io/maritime-watch/
cover: ../../assets/images/covers/maritime-watch.png
coverAlt: "Carte sombre de la mer Baltique : environ 1 000 navires colorés selon leur phase, avec le CO₂ estimé de la flotte et la liste des plus gros émetteurs"
description: >
  Une carte suit environ 1 000 navires des eaux finlandaises et estime leur CO₂. Comparée à 173 déclarations officielles, l'erreur médiane est de 25 %.
---

Que devient un navire quand il ne navigue plus ? En 2025, 85 % du tonnage démantelé dans le monde a fini sur les plages du Bangladesh, de l'Inde et du Pakistan, selon l'[ONG Shipbreaking Platform](https://shipbreakingplatform.org/). J'ai commencé ce projet après trois reportages sur le sujet, dont [un tourné à Alang](https://www.youtube.com/watch?v=jwnMbu67eZI&t=751s), en Inde.

Maritime Watch suit environ 1 000 navires dans les eaux finlandaises. Leurs positions arrivent chaque minute de Digitraffic, et Wikidata donne parfois leur année de construction. Un clic sur un navire affiche son CO₂ estimé et les matières dangereuses qu'il contient probablement.

<video class="post-video" controls muted loop playsinline preload="metadata" poster="/assets/videos/maritime-watch-fiche-poster.jpg" aria-label="Clic sur le ferry VIKING CINDERELLA : sa fiche s'ouvre et ses cinq onglets défilent">
  <source src="/assets/videos/maritime-watch-fiche.mp4" type="video/mp4" />
  Votre navigateur ne supporte pas la lecture vidéo.
</video>

Le calcul part de la vitesse. La puissance du moteur principal varie avec son cube :

$$
P = P_{max} \left(\frac{v}{v_0}\right)^3
$$

Pour un pétrolier de 274 m, passer de 14 à 12 nœuds fait baisser les émissions par mille de 24 %. À quai, ses moteurs auxiliaires rejettent encore environ une tonne de CO₂ par heure.

J'ai comparé ces estimations aux déclarations européennes de 173 navires. L'erreur médiane est de 25 %. Le modèle surestime surtout les ferries, d'un facteur 2 environ, et je ne l'ai pas encore corrigé. La comparaison porte sur une seule journée, en Baltique.

Le direct s'arrête à la Finlande, parce que le suivi par satellite est payant. Les plages d'Asie du Sud restent donc hors de la carte. La suite prévue est de repérer les vieux navires qui changent de pavillon ou mettent le cap sur elles.

GitHub Actions refait les bilans et GitHub Pages les publie, sans serveur à payer. Le code est en Python, avec SQLite et FastAPI.

[Voir les calculs : vitesse, CO₂, fin de vie](/posts/calculs-maritime-watch-empreinte-navires/) · [Le calcul de l'erreur, à la main](/posts/calculs-maritime-watch-a-la-main/)

Données : Fintraffic / digitraffic.fi (CC BY 4.0), Wikidata (CC0), IMF PortWatch. Fond de carte : © OpenStreetMap, © CARTO.

---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-18T10:00:00.000Z
modDatetime: 2026-12-18T10:00:00.000Z
title: "Maritime Watch : suivre l'empreinte environnementale des navires"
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
  Une carte suit en direct environ 1 000 navires des eaux finlandaises et
  estime leur CO₂, leur carburant et les matières dangereuses qu'ils
  contiennent. L'objectif, à terme : suivre chaque navire de sa construction
  jusqu'à son démantèlement.
---

Que devient un navire quand il ne navigue plus ? En 2025, 85 % du tonnage démantelé dans le monde l'a été sur les plages du Bangladesh, de l'Inde et du Pakistan, selon l'[ONG Shipbreaking Platform](https://shipbreakingplatform.org/). **Maritime Watch** est un prototype qui cherche à rendre visible ce qu'un navire coûte à l'environnement, pendant qu'il navigue et jusqu'à sa dernière tôle.

- Carte en direct : https://fkdia23.github.io/maritime-watch/
- Code source : https://github.com/fkdia23/maritime-watch

> Ce projet est né de ma curiosité, après trois reportages sur le démantèlement des navires, dont [Dans l'enfer du plus grand cimetière de navires au monde](https://www.youtube.com/watch?v=jwnMbu67eZI&t=751s), tourné à Alang, en Inde.

---

### Objectifs

- **Estimer l'impact de chaque navire en service :** carburant, CO₂, soufre, temps passé moteurs tournants à quai.
- **Préparer sa fin de vie :** âge, matières dangereuses probables, pavillon et règles européennes de recyclage.
- **N'utiliser que des données ouvertes,** et afficher pour chaque chiffre sa nature, sa fourchette et sa source.

## 1. Le problème : un impact dispersé, une fin de vie peu visible

- **En mer,** la position d'un navire est publique en direct, mais pas ce qu'il consomme ni ce qu'il émet.
- **À quai,** un navire à l'arrêt continue de brûler du carburant pour ses moteurs auxiliaires.
- **En fin de vie,** un navire est aussi un stock de matières dangereuses : amiante, PCB, métaux lourds, hydrocarbures. Elles représentent environ 1,29 % de son poids à vide (Jain et al., 2017).
- **Les règles se contournent :** un navire peut changer de pavillon juste avant sa fin de vie pour échapper au règlement européen.

Le 18 décembre 2026, sur les 557 navires suivis dont l'âge est connu, **235 ont été construits avant 2002**. La présence d'amiante y est probable.

## 2. La fiche d'un navire, de sa naissance à son démantèlement

Un clic sur un navire ouvre sa fiche : un score éco indicatif, puis cinq onglets (cycle de vie, bilan CO₂, toxiques, fin de vie et règles de l'UE, archive).

<video class="post-video" controls muted loop playsinline preload="metadata" poster="/assets/videos/maritime-watch-fiche-poster.jpg" aria-label="Clic sur le ferry VIKING CINDERELLA : sa fiche s'ouvre et ses cinq onglets défilent">
  <source src="/assets/videos/maritime-watch-fiche.mp4" type="video/mp4" />
  Votre navigateur ne supporte pas la lecture vidéo.
</video>

Exemple avec le ferry VIKING CINDERELLA, construit en 1989 : le modèle estime son stock de matières dangereuses à environ 230 t, entre 162 et 302 t.

## 3. Les indicateurs éco-responsables

| Indicateur                         | Nature          | Source                                            |
| ---------------------------------- | --------------- | ------------------------------------------------- |
| Carburant, CO₂ et soufre           | estimé, à ±30 % | OMI, 4ᵉ étude sur les gaz à effet de serre (2020) |
| Temps à l'arrêt, moteurs tournants | mesuré          | positions AIS Digitraffic                         |
| Matières dangereuses et acier      | estimé          | Jain et al. (2017), convention SOLAS              |
| Pavillon et règles de recyclage    | déclaré         | règlement (UE) n° 1257/2013                       |
| Bilan depuis la mise en service    | corrélé         | rythme observé, prolongé sur l'âge du navire      |

Le calcul part de la vitesse : la puissance du moteur principal varie avec le cube de la vitesse, et les moteurs auxiliaires tournent même à l'arrêt. Le carburant donne ensuite le CO₂ et le soufre.

## 4. L'architecture

1. **Collecter :** les positions AIS arrivent chaque minute de **Digitraffic** (Finlande). L'année de construction vient de **Wikidata**.
2. **Stocker :** **SQLite** garde 24 h de positions, et un bilan par navire et par jour sans limite de durée.
3. **Calculer :** des fonctions Python déterminent la phase du navire (transit, manœuvre, arrêt), son carburant et ses émissions.
4. **Servir :** une API **FastAPI** alimente la carte et un tableau de bord **Streamlit**.
5. **Afficher :** la carte utilise **MapLibre** et **deck.gl**. Entre deux signaux, chaque navire avance selon son cap et sa vitesse, pendant 5 minutes au plus.

## 5. Les zones stratégiques du commerce mondial

La carte montre aussi le trafic de neuf passages clés, dont Ormuz, Malacca, Suez, Bab-el-Mandeb et le Bosphore.

<video class="post-video" controls muted loop playsinline preload="metadata" poster="/assets/videos/maritime-watch-zones-poster.jpg" aria-label="Vue monde, puis zoom sur le détroit d'Ormuz et sa courbe de trafic sur un an">
  <source src="/assets/videos/maritime-watch-zones.mp4" type="video/mp4" />
  Votre navigateur ne supporte pas la lecture vidéo.
</video>

Ces chiffres ne sont **pas en temps réel** : **IMF PortWatch** publie un total par jour, avec environ 5 jours de retard. Je n'ai pas trouvé de source AIS gratuite qui couvre ces zones navire par navire.

## 6. Publier sans serveur

GitHub Pages ne sert que des fichiers : ni l'API ni le collecteur ne peuvent y tourner. Le travail est donc partagé en deux.

- **Dans le navigateur :** la carte interroge directement Digitraffic. Les positions et le CO₂ instantané restent en direct.
- **Dans GitHub Actions :** un workflow planifié collecte les données, puis recalcule les bilans, les fiches et les archives avec le même code Python que l'API. Il les publie en fichiers JSON.

## 7. Stack technique

- **Données :** Digitraffic (AIS), Wikidata, IMF PortWatch
- **Traitement et API :** Python, pandas, FastAPI, SQLite
- **Interface :** MapLibre GL, deck.gl, Streamlit
- **Automatisation et publication :** GitHub Actions, GitHub Pages
- **Qualité :** 26 tests automatiques, sans accès réseau

## 8. Limites et améliorations

### Les limites actuelles

- **Une couverture limitée à la Finlande.** Le direct s'arrête aux eaux finlandaises. Ailleurs, il faudrait de l'AIS par satellite, qui est payant. Les plages de démantèlement d'Asie du Sud ne sont donc pas encore visibles.
- **Des émissions estimées, pas mesurées.** La marge est de ±30 % et le modèle n'est pas encore calibré. La consommation des grands ferries est probablement surestimée.
- **Des fiches incomplètes.** Le 18 décembre 2026, l'âge n'était connu que pour 557 des 1 016 navires suivis. Près de 120 n'avaient pas de dimensions : leur CO₂ ne peut pas être estimé.
- **Des matières dangereuses probables, pas constatées.** Elles sont déduites de l'âge et du poids du navire, sans accès à son inventaire réel.

### Les améliorations prévues

1. **Calibrer le modèle** avec les émissions déclarées par les navires dans la base européenne THETIS-MRV.
2. **Suivre les données écologiques** des sites de démantèlement, comme la qualité de l'eau, des sédiments et de l'air.
3. **Enrichir mon jeu de données** pour suivre l'impact de chaque navire démantelé :
   - **sur l'environnement :** les matières dangereuses et les polluants rejetés ;
   - **sur la population :** la santé des ouvriers et des habitants qui vivent autour des plages ;
   - **sur les fonds marins :** la destruction de la faune et de la flore.
4. **Suivre la vie du navire après son démantèlement :** l'acier recyclé, les équipements revendus et les déchets qui restent.
5. **Suivre les pavillons et les propriétaires** dans le temps, pour repérer les changements juste avant la fin de vie.
6. **Connaître la fin de vie réelle,** avec la liste des navires démantelés de l'ONG Shipbreaking Platform et la liste européenne des chantiers agréés.
7. **Donner l'alerte** quand un vieux navire met le cap sur une plage de démantèlement, surtout là où les règles sont peu appliquées.
8. **Étendre la couverture** aux zones stratégiques, navire par navire, avec de l'AIS par satellite.
9. **Industrialiser la collecte** avec Airflow et MySQL.

_Données : Fintraffic / digitraffic.fi (CC BY 4.0), Wikidata (CC0) et IMF PortWatch. Fond de carte : © OpenStreetMap, © CARTO. Captures du 18 décembre 2026._

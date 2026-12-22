---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-22T20:00:00.000Z
modDatetime: 2026-12-22T20:00:00.000Z
title: "SARFish (Kaggle) : détecter les navires et mesurer leur longueur sur des images radar Sentinel-1"
slug: kaggle-sarfish
featured: false
draft: false
category: kaggle
lang: fr
tags:
  - Kaggle
  - Computer Vision
  - Radar SAR
  - Détection d'objets
  - PyTorch
kaggle: https://www.kaggle.com/competitions/sarfish-maritime-object-detection
cover: ../../assets/images/covers/kaggle-sarfish.png
coverAlt: "Image radar Sentinel-1 d'un archipel : les navires détectés sont entourés, les fausses alarmes marquées d'une croix"
description: >
  Deux compétitions Kaggle sur 150 scènes radar Sentinel-1 : trouver chaque objet en mer
  (navire, pêcheur, structure fixe) et estimer la longueur des navires. Un CenterNet
  EfficientNet-B4 pré-entraîné, une géométrie GRD → SLC reconstruite à 5–20 m près,
  et 0,679 en détection / 0,745 en longueur avec la métrique officielle.
---

> [!NOTE]
> Projet réalisé en décembre 2026 sur deux compétitions Kaggle closes mais encore
> ouvertes aux soumissions tardives. Le correcteur de Kaggle refuse aujourd'hui
> **tous** les fichiers, y compris ses propres fichiers de référence (détails en
> section 10). Les notes ci-dessous sont donc celles de la **métrique officielle**
> du dépôt SARFish, exécutée sur 25 scènes de validation que le modèle n'a jamais vues.

**En bref :** sur des images radar satellite, il faut retrouver chaque objet en mer,
dire si c'est un navire (et s'il pêche), puis estimer sa longueur. J'ai réutilisé le
meilleur détecteur public du défi xView3 (un CenterNet à encodeur EfficientNet-B4),
reconstruit toute la chaîne autour (lecture des archives à distance, calibration
radar, géométrie GRD → SLC exacte, inférence sur 2 GPU Kaggle), trouvé et contourné
trois défauts de la métrique officielle, puis réglé un seul seuil par piste.
**Résultat : 0,679 en détection et 0,745 en longueur** (objectifs fixés : 0,84 et 0,80).

## 1. La compétition en bref

| Critère | Détail |
| --- | --- |
| **Compétitions** | SARFish — *Maritime Object Detection* et *Vessel Length Regression* (Kaggle) |
| **Capteur** | Sentinel-1, mode IW, 2 polarisations : **VH** et **VV** |
| **Produits** | **GRD** (image au sol, pixel de 10 m, ~16 700 × 26 500 pixels par scène) et **SLC** (image complexe, 3 *swaths*) |
| **Volume** | 137,7 Go de GRD et 581,5 Go de SLC pour la seule partition publique |
| **Labels** | ceux du défi xView3 : annotations manuelles + croisement avec l'AIS (balises des navires) |
| **Partitions** | 150 scènes à prédire, 50 scènes de validation avec réponses |
| **Tâche 1** | pour chaque objet : position **en coordonnées SLC**, `is_vessel`, `is_fishing` |
| **Métrique 1** | moyenne du F1 de localisation et du F1 « proche du rivage » (< 2 km) |
| **Tâche 2** | longueur de chaque navire, en mètres |
| **Métrique 2** | 1 − erreur relative moyenne, sur les détections appariées |
| **Mon objectif** | 0,84 en détection, 0,80 en longueur |
| **Mon résultat** | **0,679** et **0,745** (validation, métrique officielle) |

La difficulté vient de trois côtés à la fois : des images **énormes** (plusieurs
gigaoctets par scène), une **physique** particulière (le radar mesure une
rétrodiffusion, pas une couleur) et une **géométrie** piégeuse (les labels sont en
coordonnées SLC, alors que les détecteurs publics travaillent sur le GRD).

## 2. Ce que l'on doit obtenir

Une scène radar ressemble à ceci. La mer, lisse, renvoie peu d'énergie vers le
satellite : elle est sombre. La terre et surtout le métal (coques, quais,
plateformes) renvoient beaucoup : ils sont clairs. Un navire est un point brillant de
quelques pixels.

![Fenêtre de 20 × 20 km d'une scène de validation, à gauche l'image VH en décibels, à droite les objets réels entourés par classe](/assets/images/kaggle-sarfish/01_objectif_verite_terrain.jpg)

*Fenêtre de 2048 × 2048 pixels (20 × 20 km) d'une scène de validation. 31 objets :
12 navires et 19 objets fixes. Les deux grappes vertes sont des structures fixes
alignées le long de la côte.*

Pour chaque objet, la réponse attendue est **une ligne de CSV** :

```text
scene_id, swath_index, detect_scene_row, detect_scene_column, is_vessel, is_fishing, vessel_length_m
```

Trois classes en découlent : **navire de pêche**, **autre navire** et **objet fixe**
(bouée, éolienne, plateforme, rocher). Certains labels sont marqués « faible
confiance » (*LOW*) : la métrique les retire, avec la détection qui leur est appariée.

![Zoom de 3,2 × 3,2 km : un navire de 96 m apparaît comme une tache brillante de quelques pixels](/assets/images/kaggle-sarfish/02_objectif_zoom_longueurs.jpg)

*Zoom : un navire de 96 m. À 10 m par pixel, il ne fait qu'une dizaine de pixels de
long. La longueur doit pourtant être estimée à quelques mètres près.*

## 3. Des données brutes à l'entrée du réseau

![Chaîne complète : téléchargement, calibration, tuiles, réseau, décodage sur Kaggle, puis projection GRD vers SLC, choix du swath, métrique et fichiers CSV sur le PC](/assets/images/kaggle-sarfish/00_chaine_complete.png)

### 3.1 Lire 5 Go par scène sans les télécharger

Les données sont sur Hugging Face, dans un zip par scène (~1 Go compressé, ~5 Go
décompressé). Pour la géométrie, je n'avais besoin que des **petits fichiers** :
annotations XML (temps, polynômes), tables de calibration, traits de côte. Un zip se
termine par un répertoire central qui donne la position de chaque fichier, et le
serveur accepte les requêtes **HTTP Range** (« donne-moi les octets 1 234 567 à
1 300 000 »). J'ai donc écrit un petit lecteur de zip distant : quelques mégaoctets
par scène au lieu de plusieurs gigaoctets, et les métadonnées des 200 scènes en
quelques minutes. Seule l'inférence (sur Kaggle) télécharge les images entières.

### 3.2 Calibrer : des comptes numériques à la rétrodiffusion

Le fichier image contient des **comptes numériques** (DN) sur 16 bits. Leur valeur
dépend du capteur et de la position dans la scène : ils ne sont pas comparables d'un
endroit à l'autre. La calibration les convertit en **coefficient de rétrodiffusion**
σ⁰, une grandeur physique :

```text
σ⁰ = DN² / A²              A : table de calibration du produit, interpolée en ligne et en colonne
σ⁰_dB = 10 · log10(σ⁰)     passage en décibels : la mer ≈ −26 dB, un navire ≈ −5 à +10 dB
```

**À quoi ça sert :** rendre la même mer « aussi sombre » partout dans la scène, et
toutes les scènes comparables entre elles. C'est ce que le réseau a vu à
l'entraînement.

### 3.3 Normaliser comme à l'entraînement

Le réseau pré-entraîné attend des valeurs entre 0 et 1, obtenues par une sigmoïde :

```text
x = 1 / (1 + exp(−(σ⁰_dB + 20) × 0,18))      0 hors de la zone imagée
```

**À quoi ça sert :** −20 dB (entre la mer et un navire) tombe à 0,5 ; la mer vers
0,2 ; les objets brillants près de 1. La pente 0,18 garde de la nuance sur ~40 dB.

**La leçon du bruit thermique.** Ma première version soustrayait le bruit du
capteur, ce qui paraît « plus propre ». Sur mer calme, le signal VH est au niveau du
bruit : le soustraire mettait **la moitié des pixels de mer au plancher**, un « poivre
et sel » que le réseau n'avait jamais vu. Sans soustraction, la mer est à
−25,8 ± 2,9 dB, exactement la statistique des données d'entraînement xView3
(−26,3 ± 5,0 dB). **Un modèle pré-entraîné doit recevoir des entrées préparées comme
pendant son entraînement**, même si une préparation « meilleure » existe.

### 3.4 Découper en tuiles et recoller

Une scène fait ~16 700 × 26 500 pixels. Le réseau prend des tuiles de **2048 × 2048**
(taille figée à l'export du modèle). Je les fais se chevaucher (pas de 1536 pixels,
~190 tuiles par scène) et je recolle les cartes de sortie avec une **pondération en
pyramide** : forte au centre de la tuile, faible sur les bords, là où le réseau voit
mal le contexte.

```text
w(i, j) = d_bord / (d_centre + d_bord)       puis carte finale = Σ (w · sortie) / Σ w
```

### 3.5 Le casse-tête géométrique : du GRD au SLC

Le détecteur travaille sur l'image **GRD** ; la compétition attend des coordonnées
**SLC**. Il faut donc projeter chaque détection d'un repère à l'autre, en passant par
le **temps d'acquisition** (pour la ligne) et la **distance oblique** au radar (pour la
colonne) :

```text
t        = début_GRD + (N_GRD − 1 − ligne_GRD) × dt_GRD
oblique  = srgr⁻¹(colonne_GRD × 10 m, t)                  polynôme « sol → oblique » du produit
colonne  = (oblique + proche_GRD − proche_swath) / pas_distance
ligne    = N_swath − 1 − (t − début_swath) / dt_swath − 1,6
```

Le détail qui a tout débloqué : **les fichiers image SARFish sont stockés retournés en
azimut** par rapport à l'ordre temporel des annotations (d'où les `N − 1 − ligne`).
Je l'ai prouvé deux fois : avec les latitudes/longitudes des labels (30 à 170 km
d'erreur sans retournement, 16 à 55 m avec) et avec le trait de côte superposé à
l'image. Écart médian final : **5 à 20 m, 0 % au-delà de 200 m**.

Test ultime : projeter les vraies réponses GRD de la validation et les soumettre à la
métrique officielle comme si c'étaient mes détections. **0,987 en détection, 1,000 en
longueur** : la géométrie n'est plus un facteur limitant.

## 4. Les étapes intermédiaires, image par image

Voici ce que devient la même fenêtre de 20 × 20 km à chaque étape de la chaîne, des
octets bruts jusqu'aux détections finales (modèle BloodAxe B4, exécuté en local sur
mon GPU).

![Six étapes : comptes bruts, image calibrée en dB, entrée du réseau en fausses couleurs, carte d'objectivité, pics candidats, détections finales contre la vérité](/assets/images/kaggle-sarfish/03_etapes_intermediaires.jpg)

| Étape | Ce que l'on voit | Dimensions |
| --- | --- | --- |
| **1. Comptes bruts** | DN du canal VH : contraste écrasé, la mer et les navires se confondent | 2048 × 2048, uint16 |
| **2. Calibré** | σ⁰ en dB : mer homogène, terre et objets métalliques ressortent | 2048 × 2048, float |
| **3. Entrée du réseau** | VV (rouge) et VH (cyan) normalisés : la mer agitée est rouge, les navires blancs | 2 × 2048 × 2048 |
| **4. Objectivité** | sortie du réseau : « probabilité qu'un centre d'objet soit ici », 1 pixel = 20 m | 1 × 1024 × 1024 |
| **5. Pics** | maxima locaux 3 × 3 au-dessus de 0,05 : 128 candidats, couleur = score | liste de points |
| **6. Détections** | candidats au-dessus du seuil réglé (0,40), appariés à la vérité à 200 m | 26 détections |

Sur cette fenêtre, la plus difficile que j'ai pu trouver (côtes découpées, structures
fixes collées au rivage) : **18 justes, 8 fausses alarmes, 13 manqués**, soit une
précision de 0,69, un rappel de 0,58 et un F1 de 0,63. Les objets manqués sont
surtout les structures fixes agglutinées sur la côte (en haut à droite).

## 5. Voir un détecteur apprendre : de 0 à 100 %

Le modèle BloodAxe est arrivé déjà entraîné : je n'ai pas d'images de son
apprentissage. Pour montrer **ce qu'un CenterNet apprend**, j'ai entraîné un petit
détecteur du même type sur mon GPU et sauvegardé sa carte de chaleur sur la même
fenêtre de 20 × 20 km, **jamais vue à l'entraînement**, à 0, 25, 50, 75, 90 et 100 %.

> [!NOTE]
> Démonstration locale (RTX 3050, 26 minutes) : U-Net ResNet-18 à 2 canaux (VH, VV),
> carte de chaleur gaussienne des centres d'objets (σ = 2,5 pixels), perte focale de
> CenterNet, **310 objets d'une seule scène** de validation (la fenêtre affichée est
> exclue de l'entraînement), 2 400 pas de 8 vignettes 512 × 512, rotations et miroirs.
> Ce n'est pas le modèle soumis : il sert à rendre l'apprentissage visible.

![Six instantanés de l'apprentissage : la carte de chaleur passe d'un bruit uniforme à des pics nets sur les navires ; en dessous, les détections au seuil 0,3 contre la vérité](/assets/images/kaggle-sarfish/06_apprentissage_demo.jpg)

| Avancement | Pas | Détections (seuil 0,3) | Justes | F1 sur la fenêtre |
| --- | --- | --- | --- | --- |
| 0 % | 0 | 0 | 0 | 0,00 |
| 25 % | 600 | 0 | 0 | 0,00 |
| 50 % | 1 200 | 15 | 12 | 0,52 |
| 75 % | 1 800 | 15 | 13 | 0,57 |
| 90 % | 2 160 | 16 | 13 | 0,55 |
| 100 % | 2 400 | 15 | 13 | **0,57** |
| *BloodAxe B4 (référence)* | *xView3 complet* | *26 (seuil 0,40)* | *18* | *0,63* |

**Ce que l'on lit :**

- **0 %** : la tête est initialisée à une probabilité de 10 % partout (biais −2,19,
  l'astuce de CenterNet pour que la perte focale démarre sans exploser) ; la carte ne
  fait que refléter la texture de la mer ;
- **25 %** : le réseau a appris que **presque tout est du fond** : la carte s'éteint,
  les côtes ressortent faiblement, mais aucun pic ne dépasse encore le seuil ;
- **50 %** : des pics nets apparaissent sur les navires en pleine mer : 12 des 15
  détections sont justes ;
- **75 à 100 %** : les pics se renforcent, la perte se stabilise ; le détecteur est
  **précis** (13 justes sur 15) mais **manque** les structures fixes agglutinées sur la
  côte, exactement comme le modèle BloodAxe ;
- avec **310 objets et 26 minutes**, la démonstration atteint 0,57 de F1 sur cette
  fenêtre difficile, contre 0,63 pour BloodAxe entraîné sur tout xView3 : l'écart
  restant, c'est la côte, et c'est là que se joue la moitié de la note.

![Courbes de la démonstration : perte focale d'entraînement en échelle logarithmique, et F1 sur la fenêtre jamais vue aux six instantanés](/assets/images/kaggle-sarfish/07_courbes_demo.png)

La **perte focale** de CenterNet, utilisée ici, résout le déséquilibre extrême
(quelques pixels « centre » pour des millions de pixels de fond) :

```text
pixel centre (y = 1) :  L = −(1 − p)^α · log(p)
autre pixel        :  L = −(1 − y)^β · p^α · log(1 − p)      α = 2, β = 4
perte = somme des L / nombre de centres
```

Le facteur `(1 − p)^α` éteint la contribution des pixels déjà bien classés, et
`(1 − y)^β` pénalise moins les pixels proches d'un centre (y élevé près du pic
gaussien) : le réseau n'est pas puni pour un pic décalé d'un pixel.


## 6. L'architecture couche par couche

Le réseau est un **CenterNet** : au lieu de prédire des boîtes, il prédit en chaque
point une **carte de chaleur** dont les pics marquent le **centre** des objets, plus
quelques cartes auxiliaires (classe, taille, décalage) lues à l'emplacement de chaque
pic. Le corps est un **U-Net** : un encodeur qui comprime l'image en caractéristiques
de plus en plus abstraites, puis un décodeur qui remonte en résolution en
réutilisant les détails de l'encodeur (connexions de saut).

![Architecture du CenterNet-UNet : encodeur EfficientNet-B4 de 2048² à 64², décodeur à trois blocs jusqu'à 512², tête découplée et cinq cartes de sortie à 1024²](/assets/images/kaggle-sarfish/05_architecture.png)

Dimensions **mesurées** par un passage avant réel sur une tuile 2048 × 2048 (lot de 1) :

| # | Bloc | Entrée | Sortie | Paramètres |
| --- | --- | --- | --- | --- |
| 0 | Tuile normalisée (VH, VV) | — | 2 × 2048 × 2048 | — |
| 1 | Stem : conv 3 × 3, pas 2 + BN + SiLU | 2 × 2048² | 48 × 1024² | 960 |
| 2 | Étage MBConv 1 (k3) | 48 × 1024² | 24 × 1024² | 4 146 |
| 3 | Étage MBConv 2 (k3, pas 2) | 24 × 1024² | 32 × 512² | 66 238 |
| 4 | Étage MBConv 3 (k5, pas 2) | 32 × 512² | 56 × 256² | 197 586 |
| 5 | Étage MBConv 4 (k3, pas 2) | 56 × 256² | 112 × 128² | 1 059 898 |
| 6 | Étage MBConv 5 (k5) | 112 × 128² | 160 × 128² | 2 306 724 |
| 7 | Étage MBConv 6 (k5, pas 2) | 160 × 128² | 272 × 64² | 8 636 228 |
| 8 | Étage MBConv 7 (k3) | 272 × 64² | 448 × 64² | 4 470 004 |
| 9 | Décodeur 1 : ×2 + concat. étage 5 | 448 × 64² + 160 × 128² | 512 × 128² | 1 012 432 |
| 10 | Décodeur 2 : ×2 + concat. étage 3 | 512 × 128² + 56 × 256² | 384 × 256² | 556 184 |
| 11 | Décodeur 3 : ×2 + concat. étage 2 | 384 × 256² + 32 × 512² | 256 × 512² | 252 032 |
| 12 | Tête découplée (GroupNorm, PixelShuffle ×2) | 256 × 512² | 5 cartes à 1024² | 995 486 |
| | **Total** | | | **19 557 918** |

Les cinq cartes de la tête, toutes en 1024 × 1024 (pas de 2, 1 pixel = 20 m) :

| Sortie | Canaux | Activation | Rôle |
| --- | --- | --- | --- |
| objectivité | 1 | sigmoïde | y a-t-il un centre d'objet ici ? |
| P(navire) | 1 | sigmoïde | l'objet est-il un navire (sinon : objet fixe) ? |
| P(pêche) | 1 | sigmoïde | le navire pêche-t-il ? |
| taille | 1 | aucune | log(1 + longueur en pixels de 10 m) |
| décalage | 2 | aucune | position sous-pixel (dx, dy) du centre dans la cellule |

**Les briques, en une phrase chacune :**

- **MBConv** (EfficientNet) : conv 1 × 1 qui élargit les canaux, conv *depthwise*
  3 × 3 ou 5 × 5 (un filtre par canal, peu coûteux), *squeeze-and-excitation* (le
  réseau pondère ses propres canaux), conv 1 × 1 qui reprojette, connexion résiduelle.
- **Connexion de saut** : le décodeur concatène la carte de l'encodeur de même
  résolution ; c'est ce qui permet de localiser un point de 3 pixels après être
  descendu à 64 × 64.
- **Tête découplée** : une branche par tâche (objectivité, classes, taille, décalage),
  pour que la classification ne perturbe pas la localisation.

## 7. Les sorties et le décodage

![Quatre cartes de sortie sur la fenêtre : objectivité, probabilité navire, probabilité pêche, taille estimée](/assets/images/kaggle-sarfish/04_cartes_de_sortie.jpg)

Seule la carte d'objectivité se lit « partout ». Les autres ne veulent dire quelque
chose **qu'à l'emplacement d'un pic** : P(navire) est élevée presque partout parce que
le réseau n'a jamais été puni pour ce qu'il dit là où il n'y a rien. Le décodage :

```python
def decode(maps, threshold=0.1, max_objects=4096):
    obj = torch.from_numpy(maps["obj"])[None, None]
    pooled = F.max_pool2d(obj, 3, stride=1, padding=1)         # maximum local 3 × 3
    keep = (obj == pooled) & (obj >= threshold)                 # un pic = un objet
    ys, xs = torch.nonzero(keep[0, 0], as_tuple=True)
    ys, xs = ys.numpy(), xs.numpy()
    off = maps["offset"][:, ys, xs]
    col = (xs + off[0]) * STRIDE                                # centre sous-pixel, retour à 10 m/pixel
    row = (ys + off[1]) * STRIDE
    length_px = np.exp(np.maximum(maps["size"][ys, xs], 0)) - 1
    return pd.DataFrame(dict(detect_scene_row=row, detect_scene_column=col,
                             score=maps["obj"][ys, xs],
                             is_vessel_p=maps["vessel"][ys, xs],
                             is_fishing_p=maps["fishing"][ys, xs],
                             vessel_length_m=length_px * 10.0))
```

## 8. Les formules et à quoi elles servent

| Formule | À quoi elle sert |
| --- | --- |
| `σ⁰ = DN² / A²` | convertir les comptes du capteur en grandeur physique comparable |
| `σ⁰_dB = 10 · log10(σ⁰)` | écraser la dynamique (de 10⁻³ à 10) pour la rendre lisible |
| `x = sigmoïde((σ⁰_dB + 20) × 0,18)` | ramener l'entrée dans [0, 1] comme à l'entraînement |
| `w = d_bord / (d_centre + d_bord)` | recoller les tuiles sans couture, en se fiant au centre |
| `pic = max_pool₃ₓ₃(obj) == obj ≥ seuil` | transformer une carte de chaleur en liste d'objets |
| `centre = (cellule + décalage) × 2` | retrouver la position à 10 m près malgré la sortie à 20 m |
| `L = (e^taille − 1) × 10 m` | décoder la longueur prédite en échelle logarithmique |
| `F1 = 2PR / (P + R)` | combiner précision P et rappel R en une note |
| `note détection = (F1_loc + F1_côte) / 2` | la note de la piste 1 : la côte pèse pour moitié |
| `note longueur = 1 − min(1, moyenne(abs(L̂ − L) / L))` | la note de la piste 2, erreur relative |
| appariement hongrois, distance < 200 m | décider quelle détection correspond à quel objet |

Deux conséquences pratiques de ces formules :

- l'**échelle logarithmique** de la taille rend l'erreur relative homogène : se
  tromper de 10 m sur une barque de 10 m est aussi grave que de 100 m sur un pétrolier ;
- la note de longueur **ignore les fausses alarmes et les objets manqués** : seules
  comptent les longueurs des détections appariées. D'où une stratégie dédiée (section 10).

## 9. Le code clé

**Calibration sur GPU** (≈ 30 s par scène au lieu de 80 s sur les 4 CPU de Kaggle) :

```python
def normalized_block_torch(dn, row0, cal, device, cache):
    x = torch.from_numpy(dn.astype(np.float32)).to(device)
    valid = x > 0
    a = _grid_block_torch(cal, row0, row0 + dn.shape[0], dn.shape[1], device, cache)
    sigma0 = torch.clamp(x * x / (a * a), min=1e-5)           # σ⁰ = DN² / A², plancher −50 dB
    db = 10.0 * torch.log10(sigma0)
    out = torch.sigmoid((db + 20.0) * 0.18)                    # normalisation BloodAxe
    return torch.where(valid, out, torch.zeros_like(out)).half()
```

**Inférence par tuiles et fusion pondérée :**

```python
for y in tile_starts(ph):                     # pas de 1536 sur des tuiles de 2048
    for x in tile_starts(pw):
        t = torch.from_numpy(tile(image, y, x)).to(device).permute(2, 0, 1)[None]
        o = model(t)                          # objectivité, navire, pêche, taille, décalage
        pred = torch.cat([o[0], o[1], o[2], o[3], o[4]], 1)[0] * wt     # × poids pyramide
        acc[:, y // 2 : y // 2 + 1024, x // 2 : x // 2 + 1024] += pred.cpu().numpy()
        wsum[y // 2 : y // 2 + 1024, x // 2 : x // 2 + 1024] += wt.cpu().numpy()
acc /= np.maximum(wsum, 1e-6)[None]
```

**Kaggle :** un processus par GPU (2 × T4), et dans chaque processus un fil qui
télécharge et calibre la scène suivante pendant que le GPU infère la scène courante.
Mesures sur 200 scènes : téléchargement 8 s, calibration 34 s, inférence 77 s
(médianes) ; **140 minutes au total**.

## 10. Réglage et résultats

### Un seul seuil par piste, contrôlé sur deux moitiés

Le réseau donne une probabilité ; il faut choisir un **seuil**. Je l'ai réglé sur
**25 scènes de validation** avec la métrique officielle exécutée en local, en gardant
deux garde-fous : très peu de paramètres, et la validation coupée en deux moitiés (un
réglage n'est retenu que s'il est bon sur les deux).

**Piste détection :**

| Seuil | F1 localisation | F1 côtier | Note détection |
| --- | --- | --- | --- |
| 0,30 | 0,750 | 0,577 | 0,664 |
| 0,35 | 0,763 | 0,586 | 0,675 |
| **0,40** | **0,767** | **0,591** | **0,679** |
| 0,45 | 0,756 | 0,581 | 0,668 |
| 0,50 | 0,731 | 0,554 | 0,642 |

Moitiés : 0,696 et 0,662. Des seuils séparés côte / large ne gagnent que 0,001 : je
garde le seuil unique.

**Piste longueur : soumettre moins pour gagner plus.** Puisque les fausses alarmes
ne coûtent rien sur cette piste, je ne garde que les détections dont le réseau est le
**plus sûr** (gros navires bien visibles, mieux mesurés) :

| Seuil | Note longueur | Détections réelles | Moitiés |
| --- | --- | --- | --- |
| 0,50 | 0,632 | ≈ 5 400 | 0,667 / 0,596 |
| 0,70 | 0,674 | ≈ 2 100 | 0,708 / 0,641 |
| 0,80 | 0,717 | 312 | 0,741 / 0,693 |
| **0,82** | **0,745** | **138** | **0,798 / 0,691** |
| 0,84 | 0,694 | 39 | 0,767 / 0,601 |
| 0,85 | 0,714 | 20 | 0,722 / 0,687 |

Un réglage (seuil 0,85, longueurs × 1,2) affichait **0,801**, l'objectif exact, mais
sur **20 détections** seulement, entouré de 0,73 et 0,71 aux réglages voisins : un coup
de chance, pas un réglage. Je ne l'ai pas retenu. Une correction des longueurs apprise
en validation croisée n'a rien apporté (+0,005 au mieux).

### Trois défauts dans la métrique officielle

En lisant son code, j'ai trouvé trois pièges qui faussent la note de toute équipe qui
soumet peu de détections :

| Défaut | Effet mesuré | Parade |
| --- | --- | --- |
| détections non triées par swath | appariements attribués aux mauvaises lignes : 0,79 au lieu de 0,99 | trier par (scène, swath) |
| un swath sans aucune détection | tous les objets suivants décalés : longueur = NaN | un point factice loin de tout dans chaque swath |
| aucune détection près de la côte | le programme plante (`np.concatenate` d'une liste vide) | un point factice sur le trait de côte |

### Les scores

| Piste | Réglage | Note (validation, métrique officielle) | Objectif |
| --- | --- | --- | --- |
| Détection | seuil 0,40 | **0,679** (F1 loc 0,767, F1 côtier 0,591) | 0,84 |
| Longueur | seuil 0,82, longueurs brutes | **0,745** (138 détections) | 0,80 |

Les fichiers publics font 38 000 lignes (détection) et 1 439 lignes (longueur).

### La soumission Kaggle : un correcteur hors service

Les deux fichiers sont acceptés par Kaggle puis rejetés à la notation (*Scoring
session had non-zero exit code*). Pour isoler la cause, j'ai soumis un petit fichier,
un fichier complété à 150 scènes, puis **les fichiers de référence de Kaggle, sans
aucune modification** : tous sont rejetés. La notation des compétitions SARFish est
en panne côté Kaggle (zéro équipe classée, compétitions closes depuis janvier 2025).

## 11. Ce qui n'a pas marché, et ce que j'en retiens

- **Le bug qui coûtait tout : l'ordre des sorties.** Mon premier passage complet
  donnait **8 % de rappel**. La tête du réseau renvoie objectivité, navire, pêche,
  taille, décalage ; mon code supposait navire, pêche, objectivité. Je cherchais les
  pics de la carte « pêche ». Une fois corrigé : au-dessus de 0,6 d'objectivité,
  **96,5 %** des détections tombent sur un vrai objet. Leçon : **vérifier chaque
  hypothèse sur un modèle pré-entraîné par une mesure**, pas par un test qui « a l'air
  plausible ».
- **Valider de bout en bout sur quelques scènes étiquetées avant le passage
  complet** : ce bug a coûté 2,5 h de quota GPU (30 h par semaine).
- **Ne pas « améliorer » les entrées d'un modèle pré-entraîné** (le bruit thermique).
- **Se méfier d'un réglage qui atteint pile l'objectif** sur un petit échantillon.

**Pourquoi 0,84 et 0,80 restent hors de portée.** La moitié de la note de détection
porte sur les objets à moins de 2 km de la côte : rochers, quais, petits bateaux
collés aux structures, labels eux-mêmes incertains. La meilleure équipe d'xView3
plafonnait autour de 0,64 sur l'équivalent de cette piste, avec un ensemble de
12 réseaux. J'en ai utilisé **un seul**, sans augmentation au test, faute de quota
GPU. Pour progresser : l'ensemble complet et les miroirs au test, des seuils par
région, un affinage sur les scènes SARFish avec mes labels projetés, et un modèle de
longueur dédié sur des vignettes à pleine résolution.

## Sources

- Compétitions : [détection](https://www.kaggle.com/competitions/sarfish-maritime-object-detection),
  [longueur](https://www.kaggle.com/competitions/sarfish-vessel-length-regression)
- Données : [SARFish sur Hugging Face](https://huggingface.co/datasets/ConnorLuckettDSTG/SARFish),
  métrique et outils : [dépôt SARFish](https://github.com/DIUx-xView/SARFish)
- Modèle de départ : [solution gagnante xView3 (BloodAxe)](https://github.com/BloodAxe/xView3-The-First-Place-Solution)
- CenterNet : Zhou, Wang, Krähenbühl, *Objects as Points* (2019)

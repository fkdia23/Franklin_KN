---
author: Franklin KANA NGUEDIA
pubDatetime: 2026-12-22T20:05:00.000Z
modDatetime: 2026-12-22T20:05:00.000Z
title: "Airbus Ship Detection (Kaggle) : segmenter chaque navire sur 200 000 images satellite"
slug: kaggle-airbus
featured: false
draft: false
category: kaggle
lang: fr
tags:
  - Kaggle
  - Computer Vision
  - Segmentation
  - U-Net
  - PyTorch
kaggle: https://www.kaggle.com/competitions/airbus-ship-detection
cover: ../../assets/images/covers/kaggle-airbus.png
coverAlt: "Images satellite de mer avec un masque coloré sur chaque navire"
description: >
  Segmentation d'instances de navires sur 192 556 images satellite 768 × 768, dont 78 %
  sans navire. Un classifieur EfficientNet-B2 décide s'il y a un navire, un U-Net
  ResNet-34 dessine chaque coque, et le post-traitement est réglé avec la métrique
  exacte (F2 moyen sur les seuils d'IoU 0,5 à 0,95).
---

**En bref :** sur des images satellite optiques, il faut dessiner le **masque de
chaque navire**, séparément. Le piège est statistique : **78 % des images ne
contiennent aucun navire**, et une seule fausse alarme sur une image vide vaut zéro.
J'ai donc construit deux réseaux entraînés en parallèle sur les deux GPU de Kaggle :
un **classifieur** (EfficientNet-B2) qui répond « y a-t-il au moins un navire ? »,
puis un **U-Net** (encodeur ResNet-34) qui segmente les images retenues. Les seuils
sont réglés sur une validation avec la métrique exacte de la compétition.
**Statut :** la chaîne est complète et validée en local ; la note Kaggle viendra du
prochain passage GPU (section 9).
<!-- AIRBUS-SCORE-BREF -->

## 1. La compétition en bref

| Critère | Détail |
| --- | --- |
| **Compétition** | Airbus Ship Detection Challenge (Kaggle, 2018) |
| **Images** | satellites SPOT, RVB, 768 × 768 pixels (~1,5 m par pixel) |
| **Entraînement** | 192 556 images, 81 723 navires annotés |
| **Test** | 15 606 images |
| **Tâche** | un masque par navire, encodé en *run-length* (RLE) |
| **Métrique** | F2 moyen sur les seuils d'IoU 0,50 à 0,95, moyenné sur les images |
| **Contrainte** | GPU Kaggle : 2 × T4, 30 h par semaine |
| **Mon objectif** | 0,75 |
| **Mon résultat** | en attente du passage GPU sur Kaggle (section 9) |
<!-- AIRBUS-SCORE-TABLE -->

## 2. Ce que l'on doit obtenir

![Dix images de validation avec leurs masques vrais : une couleur et un cadre par navire, de zéro à douze navires par image](/assets/images/kaggle-airbus/01_objectif_verite_terrain.jpg)

*Vérité terrain sur des images de validation. Chaque navire a son propre masque. Les
navires à quai (4ᵉ image) et les petits bateaux (5ᵉ, 8ᵉ) sont les cas difficiles ;
les deux dernières images sont vides : la seule bonne réponse est de ne rien
prédire.*

La répartition du jeu d'entraînement explique toute la stratégie :

| Navires par image | Images | Part |
| --- | --- | --- |
| 0 | 150 000 | 77,9 % |
| 1 | 27 104 | 14,1 % |
| 2 | 7 674 | 4,0 % |
| 3 à 5 | 5 501 | 2,9 % |
| 6 à 15 | 2 277 | 1,2 % |

Un masque est décrit par un **RLE** : « à partir du pixel 12 345, 7 pixels à 1, puis
à partir du pixel 13 113, 9 pixels… », les pixels étant numérotés **colonne par
colonne**. Annotations et soumission ont le même format : une ligne par navire, et
une ligne vide pour une image sans navire (extrait réel du fichier d'annotations) :

```text
ImageId,EncodedPixels
000155de5.jpg,264661 17 265429 33 266197 33 266965 33 ...
00003e153.jpg,
```

## 3. Des données brutes au fichier de soumission

![Chaîne Airbus : annotations et images, découpage entraînement/validation, classifieur et segmenteur en parallèle, réglage sur la validation, puis test, composantes connexes et fichier de soumission](/assets/images/kaggle-airbus/A_pipeline.png)

**La stratégie, étape par étape :**

1. **Regrouper** les 231 723 lignes d'annotations par image (une liste de RLE par
   image, vide si aucun navire). Une image corrompue connue est écartée.
2. **Découper** : 5 % des images en validation, tirées séparément parmi les vides et
   les non-vides (même proportion des deux côtés), graine fixée à 42. Le découpage se
   fait **par image** : aucun navire n'est à la fois en entraînement et en validation.
3. **Classifieur** : à chaque époque, toutes les images avec navires et **autant**
   d'images vides tirées au hasard. Sans cet équilibrage, le réseau apprendrait à
   répondre « vide » partout (78 % de bonnes réponses sans rien apprendre).
4. **Segmenteur** : uniquement les images avec navires, en **recadrages 384 × 384
   centrés sur un navire** 80 % du temps (un navire occupe souvent moins de 0,1 % de
   l'image).
5. **Augmentations** : rotations de 90° et miroirs (vu d'en haut, un navire n'a pas
   d'orientation privilégiée), légère variation de luminosité et de contraste.
6. **Ingénierie** : les JPEG sont **décodés sur le GPU** (nvJPEG via torchvision) et
   augmentés sur le GPU, en précision mixte fp16. Les 4 CPU de Kaggle ne suivraient pas
   deux GPU.
7. **Réglage** : sur la validation, la métrique exacte est calculée pour une grille
   de seuils (classifieur, binarisation, aire minimale). Le meilleur réglage est
   appliqué au test.

## 4. L'architecture couche par couche

### 4.1 Le classifieur : « y a-t-il au moins un navire ? »

![EfficientNet-B2 : image réduite à 512, stem, sept étages MBConv jusqu'à 352 × 16², conv 1 × 1, pooling global et couche linéaire vers une probabilité](/assets/images/kaggle-airbus/C_architecture_classifieur.png)

Dimensions **mesurées** par un passage avant sur une image 512 × 512 :

| # | Bloc | Entrée | Sortie | Paramètres |
| --- | --- | --- | --- | --- |
| 0 | Image RVB réduite (moyenne par zones) | 3 × 768² | 3 × 512² | — |
| 1 | Stem : conv 3 × 3, pas 2 + BN + SiLU | 3 × 512² | 32 × 256² | 928 |
| 2 | Étage 1 : 2 MBConv | 32 × 256² | 16 × 256² | 2 060 |
| 3 | Étage 2 : 3 MBConv, pas 2 | 16 × 256² | 24 × 128² | 27 424 |
| 4 | Étage 3 : 3 MBConv, pas 2 | 24 × 128² | 48 × 64² | 103 134 |
| 5 | Étage 4 : 4 MBConv, pas 2 | 48 × 64² | 88 × 32² | 421 550 |
| 6 | Étage 5 : 4 MBConv | 88 × 32² | 120 × 32² | 862 768 |
| 7 | Étage 6 : 5 MBConv, pas 2 | 120 × 32² | 208 × 16² | 3 048 878 |
| 8 | Étage 7 : 2 MBConv | 208 × 16² | 352 × 16² | 2 735 820 |
| 9 | conv 1 × 1 + BN + SiLU | 352 × 16² | 1408 × 16² | 498 432 |
| 10 | Pooling moyen global | 1408 × 16² | 1408 | 0 |
| 11 | Linéaire → logit, puis sigmoïde | 1408 | 1 | 1 409 |
| | **Total** | | | **7 702 403** |

### 4.2 Le segmenteur : un masque par pixel

![U-Net ResNet-34 : encodeur de 768² à 24², décodeur à cinq blocs avec connexions de saut, tête vers une carte de logits 768²](/assets/images/kaggle-airbus/B_architecture_unet.png)

Dimensions **mesurées** sur une image entière 768 × 768 (l'entraînement utilise des
recadrages 384 × 384 : toutes les tailles sont alors divisées par deux) :

| # | Bloc | Entrée | Sortie | Paramètres |
| --- | --- | --- | --- | --- |
| 0 | Image RVB normalisée ImageNet | — | 3 × 768² | — |
| 1 | conv 7 × 7, pas 2 + BN + ReLU | 3 × 768² | 64 × 384² | 9 536 |
| 2 | max-pool 3 × 3, pas 2 | 64 × 384² | 64 × 192² | 0 |
| 3 | layer1 : 3 blocs résiduels | 64 × 192² | 64 × 192² | 221 952 |
| 4 | layer2 : 4 blocs résiduels, pas 2 | 64 × 192² | 128 × 96² | 1 116 416 |
| 5 | layer3 : 6 blocs résiduels, pas 2 | 128 × 96² | 256 × 48² | 6 822 400 |
| 6 | layer4 : 3 blocs résiduels, pas 2 | 256 × 48² | 512 × 24² | 13 114 368 |
| 7 | Décodeur 1 : ×2 + concat. layer3 + 2 conv | 512 × 24² + 256 × 48² | 256 × 48² | 2 360 320 |
| 8 | Décodeur 2 : ×2 + concat. layer2 + 2 conv | 256 × 48² + 128 × 96² | 128 × 96² | 590 336 |
| 9 | Décodeur 3 : ×2 + concat. layer1 + 2 conv | 128 × 96² + 64 × 192² | 64 × 192² | 147 712 |
| 10 | Décodeur 4 : ×2 + concat. conv 7 × 7 + 2 conv | 64 × 192² + 64 × 384² | 32 × 384² | 46 208 |
| 11 | Décodeur 5 : ×2 + 2 conv | 32 × 384² | 16 × 768² | 6 976 |
| 12 | Tête : conv 3 × 3 → 1 canal | 16 × 768² | 1 × 768² | 145 |
| | **Total** | | | **24 436 369** |

Chaque bloc résiduel de ResNet : deux conv 3 × 3 avec BN et ReLU, et l'entrée
ajoutée à la sortie (le réseau apprend une correction plutôt qu'une transformation
complète, ce qui rend les réseaux profonds entraînables). L'encodeur est
**pré-entraîné sur ImageNet** : il sait déjà reconnaître bords, textures et formes ;
l'entraînement lui apprend surtout ce qu'est une coque.

### 4.3 Enchaînement à l'inférence

```text
image 3 × 768²
  └─ classifieur (3 × 512²)  →  p = P(au moins un navire)
       ├─ p < seuil_cls  →  ligne vide : « pas de navire »
       └─ p ≥ seuil_cls  →  U-Net (3 × 768²) → probabilités 1 × 768²
                              → binarisation (> seuil_seg)
                              → composantes connexes (8-voisins), aire ≥ aire_min
                              → un RLE par composante = un navire
```

Les deux réseaux utilisent une **augmentation au test** : la prédiction est la
moyenne sur l'image et ses miroirs.

## 5. Les formules et à quoi elles servent

| Formule | À quoi elle sert |
| --- | --- |
| `BCE = −[y·log(p) + (1 − y)·log(1 − p)]` | perte du classifieur, et terme « pixel par pixel » du segmenteur |
| `Dice = (2·Σ p·y + 1) / (Σ p + Σ y + 1)` | recouvrement entre masque prédit et masque vrai, insensible au déséquilibre (un navire = 0,1 % des pixels) |
| `perte_seg = BCE + (1 − Dice)` | la BCE stabilise le début, le Dice pousse à couvrir tout le navire |
| `IoU = aire(A ∩ B) / aire(A ∪ B)` | à partir de quel recouvrement un navire prédit « compte » |
| `F2 = 5·TP / (5·TP + 4·FN + FP)` | note à un seuil d'IoU : un navire manqué coûte 4 fois plus qu'une fausse alarme |
| `score image = moyenne des F2 aux IoU 0,50 ; 0,55 ; … ; 0,95` | récompense des contours précis, pas seulement « le navire est là » |
| image vide + aucune prédiction = 1 ; une fausse alarme = 0 | d'où l'importance du classifieur |
| `lr(t) = lr_max · ½ · (1 + cos(π · progression))` après échauffement linéaire | taux d'apprentissage : monte doucement, puis décroît en cosinus |

Le **Dice** est la clé de la segmentation de petits objets : avec la BCE seule, un
réseau qui prédit « mer » partout a déjà une perte très faible, puisque 99,9 % des
pixels sont de la mer. Le Dice, lui, vaut 0 tant que le navire n'est pas couvert.

## 6. Voir le U-Net apprendre : de 0 à 100 %

Les images ci-dessous montrent la **probabilité « navire »** que le U-Net attribue à
chaque pixel, sur 4 images de validation qu'il ne voit jamais, à 0, 25, 50, 75, 90 et
100 % de l'entraînement. Le contour vert est la vérité.

> [!NOTE]
> Démonstration locale (RTX 3050), pour pouvoir sauvegarder des images en cours de
> route : **même recette** que le modèle destiné à la soumission (U-Net ResNet-34 pré-entraîné,
> recadrages 384 centrés sur les navires, rotations et miroirs, perte BCE + Dice,
> AdamW et cosinus), mais sur 500 images seulement et 992 pas (16 époques, 4 minutes).
> Le segmenteur destiné à la soumission s'entraîne, lui, sur Kaggle, sur les
> 40 429 images d'entraînement qui contiennent des navires.

![Progression de l'apprentissage sur quatre images de validation : à 0 % la carte est un bruit uniforme, à 25 % des taches floues apparaissent sur les navires, à partir de 50 % les masques épousent les coques ; la quatrième image, un port, reste difficile](/assets/images/kaggle-airbus/02_progression_entrainement.jpg)

| Avancement | Pas | Dice image 1 | Dice image 2 | Dice image 3 | Dice image 4 (port) |
| --- | --- | --- | --- | --- | --- |
| 0 % | 0 | 0,01 | 0,01 | 0,03 | 0,11 |
| 25 % | 248 | 0,39 | 0,10 | 0,80 | 0,19 |
| 50 % | 496 | 0,63 | 0,30 | 0,86 | 0,26 |
| 75 % | 744 | 0,90 | 0,76 | 0,93 | 0,14 |
| 90 % | 893 | 0,89 | 0,61 | 0,87 | 0,15 |
| 100 % | 992 | **0,90** | **0,59** | **0,87** | **0,16** |

**Ce que l'on lit :**

- **0 %** : l'encodeur connaît ImageNet, mais le décodeur et la tête sont aléatoires :
  la carte est un bruit à ~0,5 partout ;
- **25 %** : le réseau a compris « objet allongé et contrasté sur l'eau = navire »,
  mais les taches sont floues et débordent ;
- **50 à 75 %** : les contours épousent les coques, les fausses taches disparaissent ;
- **90 à 100 %** : le taux d'apprentissage tend vers 0, le modèle se stabilise ;
- **l'image 4 (un port)** montre la limite d'un petit entraînement : le porte-avions à
  quai est confondu avec le quai, et des quais sont pris pour des navires. C'est
  exactement pour ces cas que le vrai modèle a besoin des 40 000 images avec navires.

![Courbes de la démonstration : perte d'entraînement par époque et Dice de validation aux six instantanés](/assets/images/kaggle-airbus/03_courbes_demo.png)

<!-- AIRBUS-KAGGLE-CURVES -->

## 7. Le code clé

**La perte du segmenteur :**

```python
def dice_loss(logits, y):
    p = logits.sigmoid()
    inter = (p * y).sum((1, 2, 3))
    return 1 - ((2 * inter + 1) / (p.sum((1, 2, 3)) + y.sum((1, 2, 3)) + 1)).mean()

loss = F.binary_cross_entropy_with_logits(logits, y) + dice_loss(logits, y)
```

**La boucle d'entraînement** (décodage JPEG sur GPU, recadrage, augmentations, fp16) :

```python
for raw, mask, yx in loader:                                   # octets JPEG + masque recadré
    for g in opt.param_groups:
        g["lr"] = cosine_lr(step, total, CFG["seg_lr"], warmup=steps_per_epoch // 2)
    full = gpu_decode(raw, dev)                                # nvJPEG : [B, 3, 768, 768]
    x = torch.stack([full[i, :, a:a + c, b:b + c] for i, (a, b) in enumerate(yx.tolist())])
    y = mask.to(dev).float()[:, None]
    x, y = augment_batch(x, y)                                 # rotations 90°, miroirs, luminosité
    x = normalize(x).contiguous(memory_format=torch.channels_last)
    with torch.autocast("cuda", dtype=torch.float16):
        logits = model(x).float()
    loss = F.binary_cross_entropy_with_logits(logits, y) + dice_loss(logits, y)
    opt.zero_grad(set_to_none=True)
    scaler.scale(loss).backward(); scaler.step(opt); scaler.update()
```

**La métrique exacte**, pour régler les seuils sur la validation :

```python
def f2_image(pred_lbl, n_pred, gt_lbl, n_gt):
    if n_gt == 0 and n_pred == 0:
        return 1.0                                             # image vide bien prédite
    if n_gt == 0 or n_pred == 0:
        return 0.0
    k = (pred_lbl.astype(np.int64) * (n_gt + 1) + gt_lbl).ravel()
    inter = np.bincount(k, minlength=(n_pred + 1) * (n_gt + 1)).reshape(n_pred + 1, n_gt + 1)[1:, 1:]
    ap = np.bincount(pred_lbl.ravel(), minlength=n_pred + 1)[1:]
    ag = np.bincount(gt_lbl.ravel(), minlength=n_gt + 1)[1:]
    iou = inter / (ap[:, None] + ag[None, :] - inter + 1e-9)  # IoU de toutes les paires, en une passe
    s = 0.0
    for t in np.arange(0.5, 1.0, 0.05):
        m = iou > t
        tp = int(m.any(1).sum()); fn = n_gt - int(m.any(0).sum()); fp = n_pred - tp
        s += 5 * tp / (5 * tp + 4 * fn + fp)
    return s / 10
```

**Du masque aux navires, puis au RLE :**

```python
n, lbl = cv2.connectedComponents((prob > t_seg).astype(np.uint8), connectivity=8)
ships = [lbl == k for k in range(1, n) if (lbl == k).sum() >= min_area]

def rle_encode(mask):
    pixels = np.concatenate([[0], mask.T.flatten(), [0]])      # .T : numérotation colonne par colonne
    runs = np.where(pixels[1:] != pixels[:-1])[0] + 1
    runs[1::2] -= runs[::2]
    return " ".join(map(str, runs))
```

## 8. Hyperparamètres

| | Classifieur | Segmenteur |
| --- | --- | --- |
| Réseau | EfficientNet-B2 (ImageNet) | U-Net, encodeur ResNet-34 (ImageNet) |
| Entrée | image entière réduite à 512 × 512 | recadrages 384 × 384 |
| Données par époque | toutes les images avec navires + autant de vides | images avec navires |
| Époques max. / budget | 6 / 70 min | 14 / 95 min |
| Lot | 32 | 24 |
| Optimiseur | AdamW, lr 4·10⁻⁴, décroissance 10⁻⁴ | AdamW, lr 3·10⁻⁴, décroissance 10⁻⁴ |
| Planning | échauffement ¼ d'époque puis cosinus | échauffement ½ époque puis cosinus |
| Perte | BCE | BCE + Dice |
| Sauvegarde | meilleure AUC de validation | meilleur Dice de validation |
| Matériel | GPU 0 (T4) | GPU 1 (T4), en parallèle |

## 9. Résultats

<!-- AIRBUS-RESULTATS -->

**Où en est le projet :**

| Étape | Statut |
| --- | --- |
| Données, découpage, métrique exacte, post-traitement | prêts |
| Architecture des deux réseaux (dimensions mesurées) | prête |
| Recette d'entraînement, validée en local | prête : Dice 0,87 à 0,90 sur les images de pleine mer après 4 minutes sur 500 images (section 6) |
| Entraînement complet sur Kaggle (2 × T4) | **bloqué au premier lancement, cause trouvée et corrigée** |
| Note Kaggle (objectif 0,75) | au prochain passage GPU |

**Le premier lancement sur Kaggle s'est figé au bout de 28 secondes.** Les
processus qui lisent les images en parallèle (*workers* du `DataLoader`) renvoyaient
des tenseurs PyTorch au processus principal. PyTorch les fait transiter par de la
mémoire partagée identifiée par des descripteurs de fichiers. Dans le conteneur
Kaggle (Python 3.13), cette transmission échoue :

```text
File ".../torch/multiprocessing/reductions.py", line 616, in reduce_storage
    df = multiprocessing.reduction.DupFd(fd)
OSError: [Errno 9] Bad file descriptor
```

Les *workers* meurent, le processus principal attend des lots qui n'arriveront
jamais, et le notebook tourne à vide jusqu'à sa limite de 12 heures, sans rien
écrire. **Correctif :** les *workers* ne renvoient plus que des tableaux numpy (copiés
tels quels, sans mémoire partagée) ; la conversion en tenseurs se fait dans le
processus principal, juste avant le décodage sur GPU. La stratégie de partage est en
plus basculée sur `file_system`. Le chargement corrigé est testé en local pour les deux
réseaux.

```python
def __getitem__(self, i):
    data = np.fromfile(self.folder / self.ids[i], dtype=np.uint8)   # octets JPEG, en numpy
    ...
    return data, mask.copy(), np.array([y0, x0], np.int64)          # aucun tenseur dans le worker
```

Le quota GPU hebdomadaire de Kaggle (30 h) étant épuisé jusqu'au 26 décembre, la
note officielle sera ajoutée ici après le prochain passage.

## 10. Ce que j'en retiens

- **Lire la métrique avant de choisir le modèle.** Avec 78 % d'images vides et une
  note de 0 pour une seule fausse alarme, « décider s'il y a un navire » pèse autant
  que « bien le dessiner ». D'où deux réseaux spécialisés plutôt qu'un seul.
- **Régler le post-traitement avec la métrique exacte**, pas avec un substitut
  (Dice, précision) : seuils et aire minimale changent beaucoup la note finale.
- **Le goulot n'est pas toujours le GPU** : décoder les JPEG sur le processeur
  graphique a rendu possible l'entraînement de deux réseaux en parallèle sur une
  machine à 4 CPU.
- **Le Dice pour les petits objets** : sans lui, un segmenteur apprend vite à ne
  prédire que de la mer.
- **Tester le chargement des données dans le vrai conteneur avant le passage
  complet.** Quelques lots sur un notebook CPU (gratuit) auraient révélé le blocage
  des *workers* sans consommer d'heures GPU.

## Sources

- Compétition : [Airbus Ship Detection Challenge](https://www.kaggle.com/competitions/airbus-ship-detection)
- U-Net : Ronneberger, Fischer, Brox, *U-Net: Convolutional Networks for Biomedical Image Segmentation* (2015)
- EfficientNet : Tan, Le, *EfficientNet: Rethinking Model Scaling for CNNs* (2019)
- ResNet : He *et al.*, *Deep Residual Learning for Image Recognition* (2016)
- Bibliothèques : [segmentation-models-pytorch](https://github.com/qubvel-org/segmentation_models.pytorch), [timm](https://github.com/huggingface/pytorch-image-models)

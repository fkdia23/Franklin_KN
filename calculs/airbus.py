"""Calculs de la fiche Airbus. Python seul : python calculs/airbus.py"""
from math import cos, log, pi

SEUILS = [0.50 + 0.05 * k for k in range(10)]


def f2(justes, manques, fausses):
    return 5 * justes / (5 * justes + 4 * manques + fausses)


def iou_decalage(longueur, largeur, dx):
    """IoU entre un rectangle et sa copie décalée de dx pixels dans la longueur."""
    commun = (longueur - dx) * largeur
    return commun / (2 * longueur * largeur - commun)


def score_un_navire(iou, fausses=0):
    """Image qui contient un navire, couvert avec cette IoU, plus d'éventuelles fausses alarmes."""
    return sum(f2(1, 0, fausses) if iou > t else f2(0, 1, 1 + fausses) for t in SEUILS) / 10


def bce_et_dice(pixels, navire, p_mer, p_navire):
    """Pertes d'une image dont `navire` pixels sur `pixels` sont un navire."""
    mer = pixels - navire
    bce = -(navire * log(p_navire) + mer * log(1 - p_mer)) / pixels
    somme_p = navire * p_navire + mer * p_mer
    dice = (2 * navire * p_navire + 1) / (somme_p + navire + 1)
    return bce, 1 - dice


def taux(pas, total, chauffe, lr_max=3e-4):
    if pas < chauffe:
        return lr_max * pas / chauffe
    return lr_max * 0.5 * (1 + cos(pi * (pas - chauffe) / (total - chauffe)))


if __name__ == "__main__":
    print("1. Fichier vide soumis sur les images d'entraînement")
    print(f"   150000 / 192556 = {150000 / 192556:.3f}")

    print("2. F2 : un oubli contre une fausse alarme (10 navires)")
    print(f"   9 trouvés, 1 oublié        : {f2(9, 1, 0):.3f}")
    print(f"   10 trouvés, 1 fausse alarme : {f2(10, 0, 1):.3f}")

    print("3. Navire de 40 x 8 pixels, masque décalé dans la longueur")
    for dx in (0, 2, 5, 10, 15):
        iou = iou_decalage(40, 8, dx)
        print(f"   {dx:2d} px : IoU = {iou:.3f}  score de l'image = {score_un_navire(iou):.2f}")

    print("4. Navire de 320 pixels dans une image 768 x 768")
    for nom, pm, pn in (("tout en mer", 0.001, 0.001), ("navire trouvé", 0.001, 0.9)):
        bce, dice = bce_et_dice(768 * 768, 320, pm, pn)
        print(f"   {nom:14s} BCE = {bce:.4f}  1 - Dice = {dice:.3f}")

    print("5. Taux d'apprentissage, 1000 pas dont 50 d'échauffement")
    for pas in (0, 25, 50, 525, 1000):
        print(f"   pas {pas:4d} : {taux(pas, 1000, 50):.2e}")

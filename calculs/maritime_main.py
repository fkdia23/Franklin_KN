"""Le calcul à la main de Maritime Watch. Python seul : python calculs/maritime_main.py
Navires et déclarations : validation_mrv/resultats/navires_apparies.csv du dépôt maritime-watch."""
from math import exp, log
from statistics import mean, median

KP, KA, VC = 2.2, 0.11, 14        # profil "cargo" : kW/m2, kW/m2 des auxiliaires, noeuds
SM, SA, CO2 = 190, 220, 3.206     # g/kWh, g/kWh, t de CO2 par t de carburant

# navire : surface (m2), kg/mille déclaré, kg/mille du modèle physique dans l'application
NAVIRES = {
    "A": (1157, 57.5, 77.3),
    "B": (1400, 81.4, 114.1),
    "C": (1600, 102.4, 113.0),
    "D": (1872, 127.1, 89.2),
    "E": (2774, 151.8, 187.1),
}


def intensite(longueur, largeur, v):
    """kg de CO2 par mille à la vitesse v, en noeuds."""
    surface = longueur * largeur
    charge = min(1, (v / VC) ** 3)
    carburant = (KP * surface * charge * SM + KA * surface * SA) / 1e6
    return 1000 * CO2 * carburant / v


def droite(surfaces, declares):
    """Moindres carrés sur ln y = a + b ln S."""
    x, y = [log(s) for s in surfaces], [log(d) for d in declares]
    mx, my = mean(x), mean(y)
    b = sum((i - mx) * (j - my) for i, j in zip(x, y)) / sum((i - mx) ** 2 for i in x)
    return my - b * mx, b


if __name__ == "__main__":
    print("1. Navire F, 111 x 14 m, à 11,16 noeuds")
    modele = intensite(111, 14, 11.16)
    distance = 1000 * 3502 / 95.48
    declare = 1000 * (3502 - 219) / distance
    print(f"   modèle  : {modele:.1f} kg/mille")
    print(f"   déclaré : {declare:.1f} kg/mille, sur {distance:.0f} milles")
    print(f"   erreur  : {modele / declare - 1:+.1%}")

    print("2. Droite apprise sur 5 cargos")
    a, b = droite([n[0] for n in NAVIRES.values()], [n[1] for n in NAVIRES.values()])
    print(f"   a = {a:.3f}, b = {b:.3f}")
    avant, apres = [], []
    for nom, (s, y, physique) in NAVIRES.items():
        appris = exp(a + b * log(s))
        avant.append(physique / y - 1)
        apres.append(appris / y - 1)
        print(f"   {nom} : déclaré {y:5.1f}, modèle {physique:5.1f} ({avant[-1]:+.1%}), droite {appris:5.1f} ({apres[-1]:+.1%})")
    print(f"   médiane de |e| : {median(map(abs, avant)):.1%} puis {median(map(abs, apres)):.1%}")

    print("3. Test sur le navire F")
    appris = exp(a + b * log(111 * 14))
    print(f"   droite : {appris:.1f} kg/mille, erreur {appris / declare - 1:+.1%}")

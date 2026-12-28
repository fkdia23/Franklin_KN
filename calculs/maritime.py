"""Calculs de la fiche Maritime Watch. Python seul : python calculs/maritime.py
Coefficients repris de maritime_watch/references.py."""
SFOC, SFOC_AUX = 190, 220  # g de carburant par kWh, moteur principal puis auxiliaires
CO2, SOUFRE = 3.206, 0.001
DANGEREUX, ACIER = 0.0129, 0.846

# profil "petrolier" : kW/m2, vitesse de conception, kW/m2 des auxiliaires, tonnes/m2
KW, V0, AUX, LEGE = 1.8, 14, 0.11, 1.8


def carburant(longueur, largeur, v):
    """Tonnes de carburant par heure à la vitesse v, en noeuds."""
    surface = longueur * largeur
    charge = 0 if v < 1 else min(1, (v / V0) ** 3)
    return (KW * surface * charge * SFOC + AUX * surface * SFOC_AUX) / 1e6


if __name__ == "__main__":
    L, l = 274, 48
    print(f"Pétrolier de {L} x {l} m : {KW * L * l:.0f} kW de propulsion, {AUX * L * l:.0f} kW d'auxiliaires")
    print("1. CO2 selon la vitesse")
    for v in (0, 7, 10, 12, 14):
        c = carburant(L, l, v)
        par_mille = f"{c * CO2 * 1000 / v:4.0f} kg/mille" if v else "à quai"
        print(f"   {v:2d} noeuds : {c:.2f} t/h de carburant, {c * CO2:5.2f} t/h de CO2, {par_mille}")

    print("2. Une journée à quai")
    c = 24 * carburant(L, l, 0)
    print(f"   {c:.1f} t de carburant, {c * CO2:.1f} t de CO2, {c * SOUFRE * 2 * 1000:.1f} kg de SO2")

    print("3. Fin de vie")
    lege = LEGE * L * l
    print(f"   poids lège {lege:.0f} t, acier {lege * ACIER:.0f} t, matières dangereuses {lege * DANGEREUX:.0f} t")

    print("4. Validation : un biais de +107 % sur les ferries ro-pax")
    print(f"   facteur de correction = 1 / (1 + 1.066) = {1 / 2.066:.3f}")

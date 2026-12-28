"""Calculs de la fiche fine-tuning. Python seul : python calculs/lora.py
Dimensions lues dans le config.json public de Qwen2.5-Coder-0.5B-Instruct."""
H, FF, COUCHES, VOCAB = 896, 4864, 24, 151936
KV = H // 14 * 2  # 14 têtes de requête, 2 têtes clé et valeur

# (entrée, sortie) des sept matrices adaptées dans chaque couche
MATRICES = {
    "q_proj": (H, H), "k_proj": (H, KV), "v_proj": (H, KV), "o_proj": (H, H),
    "gate_proj": (H, FF), "up_proj": (H, FF), "down_proj": (FF, H),
}
BIAIS = H + KV + KV  # q, k et v ont un biais


def parametres_base():
    couche = sum(e * s for e, s in MATRICES.values()) + BIAIS + 2 * H  # + 2 RMSNorm
    return VOCAB * H + COUCHES * couche + H


def parametres_lora(r):
    return COUCHES * sum(r * (e + s) for e, s in MATRICES.values())


def produit(a, b):
    return [[sum(x * y for x, y in zip(ligne, col)) for col in zip(*b)] for ligne in a]


if __name__ == "__main__":
    print("1. Un petit exemple : W de 3 x 3, rang 1")
    A, B = [[1, 0, 2]], [[0.5], [0], [-1]]
    print(f"   BA = {produit(B, A)}  (6 nombres appris au lieu de 9)")

    base = parametres_base()
    print(f"2. Modèle de base : {base:,d} paramètres".replace(",", " "))
    for r in (8, 16, 32):
        n = parametres_lora(r)
        print(f"   rang {r:2d} : {n:10,d} paramètres appris, {n / base:.2%} du modèle".replace(",", " "))

    print("3. Mémoire des poids")
    for bits in (16, 4):
        print(f"   {bits:2d} bits : {base * bits / 8 / 1e6:.0f} Mo")

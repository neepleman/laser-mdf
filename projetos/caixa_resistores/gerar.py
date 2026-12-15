"""
Caixa modular para os saquinhos de resistores (acrílico branco 2 mm, chapa 40 x 40 cm).

Um módulo guarda uma década da série E12 (12 saquinhos em pé, numa fileira). Os módulos ficam
lado a lado. Cantos e fundo com encaixe de dedos (compensado pelo kerf do material).
Com FILEIRAS = 2, o módulo vira duas fileiras com uma divisória no meio (2 décadas).

ATENÇÃO: o rasgo/kerf do acrílico ainda é PROVISÓRIO. Cortar o teste de encaixe antes.

Gera: modulo.svg (1 módulo), chapa_cheia.svg (o máximo de módulos numa chapa), previews.
Uso:  python3 projetos/caixa_resistores/gerar.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from lib.maquina import ACRILICO2 as MAT
from lib.encaixes import painel_dedos, n_dedos, empacota, svg, check, rings

from shapely.geometry import box
from shapely.ops import unary_union

# ------------------------------------------------------------------ parâmetros (mm)
BAG_W = 70            # largura do ziplock
BAG_T = 10            # espessura de um saquinho cheio (média). Medida pelo usuário: normal ≤ 8, média 10, máx 15
N_SACOS = 12          # saquinhos por fileira (1 década E12)
FOLGA_L = 10          # folga no comprimento da fileira
FOLGA_W = 4           # folga na largura (2 mm de cada lado do saquinho)
H = 80                # altura da parede (saquinho tem 100 + aba)
FILEIRAS = 1          # 1 = uma década por módulo; 2 = duas décadas com divisória
DIV_H = H - 15        # altura da divisória (um pouco mais baixa que a parede)

T, K, SHEET = MAT.T, MAT.KERF, MAT.SHEET
OUT = os.path.dirname(os.path.abspath(__file__))

L_IN = N_SACOS * BAG_T + FOLGA_L                               # comprimento interno
W_IN = FILEIRAS * (BAG_W + FOLGA_W) + (FILEIRAS - 1) * T       # largura interna
L_OUT, W_OUT = L_IN + 2 * T, W_IN + 2 * T


def pecas():
    nL, nW, nH = n_dedos(L_IN), n_dedos(W_IN), n_dedos(H - T)
    # base: fica com os segmentos pares nas 4 bordas
    base = painel_dedos(L_OUT, W_OUT, T, K, [(nL, True), (nW, True), (nL, True), (nW, True)])
    # parede longa: fundo ímpar (complementa a base), laterais pares
    longa = painel_dedos(L_OUT, H, T, K, [(nL, False), (nH, True), None, (nH, True)])
    # parede curta: fundo ímpar, laterais ímpares (complementa a longa)
    curta = painel_dedos(W_OUT, H, T, K, [(nW, False), (nH, False), None, (nH, False)])
    lista = [("base", base), ("parede longa", longa), ("parede longa", longa),
             ("parede curta", curta), ("parede curta", curta)]
    if FILEIRAS == 2:
        ln = 30 - K + 0.2
        yc = W_OUT / 2
        slots_b = [box(x - ln / 2, yc - MAT.SLOT_W / 2, x + ln / 2, yc + MAT.SLOT_W / 2)
                   for x in (T + L_IN * 0.25, T + L_IN * 0.75)]
        base = base.difference(unary_union(slots_b))
        el = DIV_H * 0.4
        slots_c = [box(yc - MAT.SLOT_W / 2, T + DIV_H / 2 - el / 2 - K / 2, yc + MAT.SLOT_W / 2, T + DIV_H / 2 + el / 2 + K / 2)]
        curta = curta.difference(unary_union(slots_c))
        tl = 30 + K
        div = unary_union([box(0, T, L_IN, T + DIV_H)] +
                          [box(x - T - tl / 2, 0, x - T + tl / 2, T + 0.01) for x in (T + L_IN * 0.25, T + L_IN * 0.75)] +
                          [box(-T, T + DIV_H / 2 - el / 2 - K / 2, 0.01, T + DIV_H / 2 + el / 2 + K / 2),
                           box(L_IN - 0.01, T + DIV_H / 2 - el / 2 - K / 2, L_IN + T, T + DIV_H / 2 + el / 2 + K / 2)])
        lista = [("base", base), ("parede longa", longa), ("parede longa", longa),
                 ("parede curta", curta), ("parede curta", curta), ("divisória", div)]
    return lista


def main():
    print(MAT, "| kerf", K)
    if not MAT.calibrado:
        print("  ->", MAT.nota)
    ps = [g for _, g in pecas()]
    um = empacota(ps, SHEET)
    check("modulo", um, SHEET)
    svg(os.path.join(OUT, "modulo.svg"), um, SHEET, SHEET)
    n = 1
    while empacota(ps * (n + 1), SHEET):
        n += 1
    cheia = empacota(ps * n, SHEET)
    check("chapa_cheia", cheia, SHEET)
    svg(os.path.join(OUT, "chapa_cheia.svg"), cheia, SHEET, SHEET)
    print(f"módulo: {L_OUT:.0f} x {W_OUT:.0f} x {H:.0f} mm (interno {L_IN:.0f} x {W_IN:.0f}), "
          f"{FILEIRAS * N_SACOS} saquinhos de até {BAG_T} mm")
    print(f"chapa 40x40: {n} módulos")
    previews(cheia, n)


def previews(cheia, n):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Rectangle
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_patch(Rectangle((0, 0), SHEET, SHEET, fc="#eeeeee", ec="#999", ls="--"))
    for g in cheia:
        for r in rings(g):
            ax.add_patch(MP(list(r.coords), closed=True, fc="none", ec="r", lw=0.5))
    ax.set_xlim(-5, SHEET + 5); ax.set_ylim(SHEET + 5, -5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"chapa 40 × 40 cm: {n} módulos ({MAT.nome})")
    fig.savefig(os.path.join(OUT, "preview_chapa.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)

    # 3D: caixa com saquinhos
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(projection="3d")
    faces, cols = [], []
    L, Wd = L_OUT, W_OUT
    def quad(p):
        faces.append(p); cols.append("#f7f7f7")
    quad([(0, 0, 0), (L, 0, 0), (L, Wd, 0), (0, Wd, 0)])
    quad([(0, 0, 0), (L, 0, 0), (L, 0, H), (0, 0, H)])
    quad([(0, Wd, 0), (L, Wd, 0), (L, Wd, H), (0, Wd, H)])
    quad([(0, 0, 0), (0, Wd, 0), (0, Wd, H), (0, 0, H)])
    quad([(L, 0, 0), (L, Wd, 0), (L, Wd, H), (L, 0, H)])
    ax.add_collection3d(Poly3DCollection(faces, facecolors=cols, edgecolors="#888", linewidths=0.8, alpha=0.35))
    bags = []
    for f in range(FILEIRAS):
        y0 = T + FOLGA_W / 2 + f * (BAG_W + FOLGA_W + T)
        for i in range(N_SACOS):
            x = T + FOLGA_L / 2 + i * BAG_T + BAG_T / 2
            bags.append([(x, y0, T), (x, y0 + BAG_W, T), (x, y0 + BAG_W, T + 100), (x, y0, T + 100)])
            xt = (y0 + BAG_W / 2)
            bags.append([(x, xt - 15, T + 100), (x, xt + 15, T + 100), (x, xt + 15, T + 108), (x, xt - 15, T + 108)])
    ax.add_collection3d(Poly3DCollection(bags, facecolors="#cfe3f5", edgecolors="#6a8fb3", linewidths=0.4, alpha=0.6))
    m = max(L, Wd, 120)
    ax.set_xlim(0, m); ax.set_ylim(0, m); ax.set_zlim(0, m)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=25, azim=-60)
    ax.set_title(f"Módulo {L_OUT:.0f} × {W_OUT:.0f} × {H:.0f} mm, {FILEIRAS * N_SACOS} saquinhos")
    fig.savefig(os.path.join(OUT, "preview_3d.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()

"""
Caixa modular para os saquinhos de resistores (acrílico branco 2 mm, chapa 40 x 40 cm).

Um módulo por década da série E12 (12 saquinhos em pé, numa fileira; o de 1 MΩ leva também o
10 MΩ, 13 saquinhos). A década fica gravada na parede da frente. Os módulos ficam lado a lado.
Cantos e fundo com encaixe de dedos (compensado pelo kerf do material).
Com FILEIRAS = 2, o módulo vira duas fileiras com uma divisória no meio (sem gravação).

ATENÇÃO: a compensação dos dedos (MAT.KERF_DEDO) é calibrada à parte, com
teste_encaixe/teste_dedos.py. Não cortar enquanto MAT.dedo_calibrado for False.

Gera: modulos/modulo_<década>.svg (1 por década), chapas/chapa_<a>_<b>.svg (2 módulos por
chapa de 40 x 40), previews.
Uso:  python3 projetos/caixa_resistores/gerar.py              -> tudo
      python3 projetos/caixa_resistores/gerar.py 1k 100k      -> sob_demanda.svg com esses módulos
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from lib.maquina import ACRILICO2 as MAT
from lib.encaixes import painel_dedos, n_dedos, empacota, svg, check, rings, texto
from lib.resistores import valores_e12, formata, decada, parse

from shapely import affinity

from shapely.geometry import box
from shapely.ops import unary_union

# ------------------------------------------------------------------ parâmetros (mm)
BAG_W = 70            # largura do ziplock
BAG_T = 10            # espessura de um saquinho (confirmado pelo usuário: 10 mm; normal ≤ 8, máx 15)
FOLGA_L = 10          # folga no comprimento da fileira
FOLGA_W = 4           # folga na largura (2 mm de cada lado do saquinho)
H = 80                # altura da parede (saquinho tem 114 + aba)
BAG_H = 114           # altura total do saquinho (só para o preview)
FILEIRAS = 1          # 1 = uma década por módulo; 2 = duas décadas com divisória
DIV_H = H - 15        # altura da divisória (um pouco mais baixa que a parede)

T, K, SHEET = MAT.T, MAT.KERF_DEDO, MAT.SHEET    # K = compensação dos dedos
OUT = os.path.dirname(os.path.abspath(__file__))

GRAV_Y = 40           # altura (a partir de baixo) da linha de base do valor grande
GRAV_H = 14           # altura das maiúsculas do valor grande (ex.: "1 kΩ")
GRAV_H2 = 4.5         # altura da faixa da década (ex.: "1 kΩ – 8,2 kΩ")

W_IN = FILEIRAS * (BAG_W + FOLGA_W) + (FILEIRAS - 1) * T       # largura interna
W_OUT = W_IN + 2 * T

# décadas E12: expoente -> valores
DECADAS = {}
for _v in valores_e12():
    DECADAS.setdefault(min(decada(_v), 6), []).append(_v)


def nome_arq(e):
    return formata(10 ** e).replace(" ", "").replace("Ω", "").replace(",", "") or "1"


def gravacao(e):
    """Gravação da parede da frente, nas coordenadas do painel (y para cima, fundo em y = 0).
    Texto girado 180° no SVG para ficar em pé com a parede montada (fundo para baixo)."""
    vals = DECADAS[e]
    larg = W_OUT - 2 * T - 8
    def linha(txt, h, base):
        g = texto(txt, h)
        x0, _, x1, _ = g.bounds
        f = min(1, larg / (x1 - x0))
        g = affinity.scale(g, f, f, origin=(0, 0))
        x0, _, x1, _ = g.bounds
        return affinity.translate(g, -(x0 + x1) / 2, base)
    grande = linha(formata(vals[0]), GRAV_H, 0)
    faixa = linha(f"{formata(vals[0])} – {formata(vals[-1])}", GRAV_H2, GRAV_H2 + 5)
    g = affinity.rotate(grande.union(faixa), 180, origin=(0, 0))
    return affinity.translate(g, W_OUT / 2, GRAV_Y)


def pecas(e):
    """Peças de um módulo: lista de (nome, corte, gravação ou None)."""
    n_sacos = len(DECADAS[e]) if FILEIRAS == 1 else 2 * 12
    L_IN = (n_sacos // FILEIRAS) * BAG_T + FOLGA_L
    L_OUT = L_IN + 2 * T
    nL, nW, nH = n_dedos(L_IN), n_dedos(W_IN), n_dedos(H - T)
    # base: fica com os segmentos pares nas 4 bordas
    base = painel_dedos(L_OUT, W_OUT, T, K, [(nL, True), (nW, True), (nL, True), (nW, True)])
    # parede longa: fundo ímpar (complementa a base), laterais pares
    longa = painel_dedos(L_OUT, H, T, K, [(nL, False), (nH, True), None, (nH, True)])
    # parede curta: fundo ímpar, laterais ímpares (complementa a longa)
    curta = painel_dedos(W_OUT, H, T, K, [(nW, False), (nH, False), None, (nH, False)])
    frente = gravacao(e) if FILEIRAS == 1 else None
    lista = [("base", base, None), ("parede longa", longa, None), ("parede longa", longa, None),
             ("parede frente", curta, frente), ("parede curta", curta, None)]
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
        lista = [("base", base, None), ("parede longa", longa, None), ("parede longa", longa, None),
                 ("parede curta", curta, None), ("parede curta", curta, None), ("divisória", div, None)]
    return lista


def chapa(es, path):
    ps = [(g, eng) for e in es for _, g, eng in pecas(e)]
    pos = empacota(ps, SHEET)
    if pos is None:
        return None
    cortes = [g for g, _ in pos]
    gravs = [eng for _, eng in pos if eng is not None]
    check(os.path.relpath(path, OUT), cortes, SHEET)
    svg(path, cortes, SHEET, SHEET, engrave=gravs)
    return pos


def main():
    print(MAT, "| compensação dos dedos", K)
    if not MAT.calibrado:
        print("  ->", MAT.nota)
    if not MAT.dedo_calibrado:
        print("  -> NÃO CORTAR:", MAT.nota_dedo)
    if len(sys.argv) > 1:
        es = [min(decada(parse(a)), 6) for a in sys.argv[1:]]
        if chapa(es, os.path.join(OUT, "sob_demanda.svg")) is None:
            sys.exit("não cabe numa chapa de 40 x 40: use no máximo 2 módulos")
        print("sob_demanda.svg:", ", ".join(formata(10 ** e) for e in es))
        return
    os.makedirs(os.path.join(OUT, "modulos"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "chapas"), exist_ok=True)
    for e in DECADAS:
        chapa([e], os.path.join(OUT, "modulos", f"modulo_{nome_arq(e)}.svg"))
    es = sorted(DECADAS)
    grupos = [es[i:i + 2] for i in range(0, len(es), 2)]
    primeira = None
    for gp in grupos:
        nome = "_".join(nome_arq(e) for e in gp)
        pos = chapa(gp, os.path.join(OUT, "chapas", f"chapa_{nome}.svg"))
        assert pos is not None, gp
        primeira = primeira or pos
    for e in es:
        L = len(DECADAS[e]) * BAG_T + FOLGA_L + 2 * T
        print(f"  {formata(DECADAS[e][0]):>7} – {formata(DECADAS[e][-1]):<7} {len(DECADAS[e]):2d} saquinhos, "
              f"módulo {L:.0f} x {W_OUT:.0f} x {H:.0f} mm")
    print(f"{len(grupos)} chapas de 40 x 40 (2 módulos por chapa)")
    previews(primeira, es[0])


def previews(cheia, e0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Rectangle
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_patch(Rectangle((0, 0), SHEET, SHEET, fc="#eeeeee", ec="#999", ls="--"))
    for g, eng in cheia:
        if eng is not None:
            for pg in getattr(eng, "geoms", [eng]):
                ax.add_patch(MP(list(pg.exterior.coords), closed=True, fc="k", ec="none"))
                for r in pg.interiors:
                    ax.add_patch(MP(list(r.coords), closed=True, fc="#eeeeee", ec="none"))
        for r in rings(g):
            ax.add_patch(MP(list(r.coords), closed=True, fc="none", ec="r", lw=0.5))
    ax.set_xlim(-5, SHEET + 5); ax.set_ylim(SHEET + 5, -5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"chapa 40 × 40 cm: 2 módulos ({MAT.nome})")
    fig.savefig(os.path.join(OUT, "preview_chapa.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)

    # 3D: caixa com saquinhos
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(projection="3d")
    faces, cols = [], []
    N_SACOS = len(DECADAS[e0])
    L_OUT = N_SACOS * BAG_T + FOLGA_L + 2 * T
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
            bags.append([(x, y0, T), (x, y0 + BAG_W, T), (x, y0 + BAG_W, T + BAG_H), (x, y0, T + BAG_H)])
            xt = (y0 + BAG_W / 2)
            bags.append([(x, xt - 15, T + BAG_H), (x, xt + 15, T + BAG_H), (x, xt + 15, T + BAG_H + 8), (x, xt - 15, T + BAG_H + 8)])
    ax.add_collection3d(Poly3DCollection(bags, facecolors="#cfe3f5", edgecolors="#6a8fb3", linewidths=0.4, alpha=0.6))
    m = max(L, Wd, BAG_H + 15)
    ax.set_xlim(0, m); ax.set_ylim(0, m); ax.set_zlim(0, m)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=25, azim=-60)
    ax.set_title(f"Módulo {L_OUT:.0f} × {W_OUT:.0f} × {H:.0f} mm, {FILEIRAS * N_SACOS} saquinhos")
    fig.savefig(os.path.join(OUT, "preview_3d.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()

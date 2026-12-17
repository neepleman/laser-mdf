"""
Suporte de peito para o sensor MPU6050 (placa GY-521), em camadas empilhadas de acrílico preto 2 mm.

Todas as peças são planas e paralelas ao peito; 4 parafusos M3 atravessam a pilha e alinham tudo
(nada é colado a 90°). A alça de mochila (30 x 1 mm) passa num canal entre a cobertura e a tampa,
por cima da placa, e desliza livre. Quando a alça aperta, ela empurra a base contra o peito.

Camadas (de baixo para cima):
  1  base ........ lisa, encosta no peito (colada na camada 2: sem parafuso aparecendo)
  2  apoio ....... a placa cola aqui com fita dupla face; furos de passagem dos parafusos
  3  bolso ....... janela da placa + saída dos fios + bolso sextavado da porca
  4  bolso ....... igual à 3 (a porca M3 tem 2,4 mm: ocupa as camadas 3 e 4)
  5  bolso ....... janela da placa + saída dos fios (altura extra para fios e componentes)
  6  cobertura ... protege a placa da alça
  7  canal ....... duas réguas laterais; o vão de 32 mm entre elas é o canal da alça
  8  tampa ....... fecha o canal; cabeças dos parafusos e gravação

Só corte de contorno, furos e bolsos: não usa rasgo de encaixe, então não depende da calibração.

Uso:  python3 projetos/suporte_mpu6050/gerar.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from lib.maquina import ACRILICO2_PRETO as MAT, FURO_M3, MARGIN
from lib.encaixes import rounded, svg, check, empacota, texto, rings

from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
from shapely import affinity

# ------------------------------------------------------------------ parâmetros (mm)
PLACA_X, PLACA_Y = 16, 20     # GY-521 (os pinos ficam na borda de 20 mm, virada para +X)
FOLGA_PLACA = 0.5             # folga de cada lado da placa no bolso
ALCA_L, ALCA_E = 30, 1.0      # alça: largura x espessura
FOLGA_ALCA = 1.0              # folga de cada lado da alça no canal
FIOS_L = 12                   # largura da saída dos fios
T = MAT.T                     # 2 mm por camada
N_BOLSO = 3                   # camadas do bolso da placa (3 x 2 = 6 mm de altura livre)
CANTO = 4                     # raio dos cantos externos
PORCA = 5.5                   # porca M3: distância entre faces

CANAL = ALCA_L + 2 * FOLGA_ALCA                # 32
RAIL = 8                                        # largura das réguas laterais do canal
SX, SY = 14, CANAL / 2 + RAIL / 2               # posição dos parafusos (±SX, ±SY)
LX, LY = 40, CANAL + 2 * RAIL                   # 40 x 48
BX, BY = PLACA_X + 2 * FOLGA_PLACA, PLACA_Y + 2 * FOLGA_PLACA
K = MAT.KERF

OUT = os.path.dirname(os.path.abspath(__file__))
PARAFUSOS = [(sx * SX, sy * SY) for sx in (-1, 1) for sy in (-1, 1)]


def contorno():
    return rounded(box(-LX / 2, -LY / 2, LX / 2, LY / 2), CANTO)


def furos():
    return unary_union([Point(p).buffer(FURO_M3 / 2, 24) for p in PARAFUSOS])


def sextavados():
    r = PORCA / math.sqrt(3)                    # raio até o vértice
    hexs = [Polygon([(x + r * math.cos(math.radians(60 * k)), y + r * math.sin(math.radians(60 * k)))
                     for k in range(6)]) for x, y in PARAFUSOS]
    return unary_union(hexs)


def bolso():
    janela = box(-BX / 2, -BY / 2, BX / 2, BY / 2)
    fios = box(0, -FIOS_L / 2, LX, FIOS_L / 2)              # da janela até a borda +X
    return unary_union([janela, fios])


def camadas():
    """lista de (nome, geometria, quantidade) em coordenadas nominais (sem kerf)"""
    c = contorno()
    out = [("1 base", c, 1),
           ("2 apoio", c.difference(furos()), 1)]
    for i in range(N_BOLSO):
        g = c.difference(bolso())
        g = g.difference(sextavados() if i < 2 else furos())
        out.append((f"{3 + i} bolso", g, 1))
    n = 3 + N_BOLSO
    out.append((f"{n} cobertura", c.difference(furos()), 1))
    canal = box(-LX, -CANAL / 2, LX, CANAL / 2)
    reguas = c.difference(canal).difference(furos())
    out.append((f"{n + 1} canal", reguas, 1))
    out.append((f"{n + 2} tampa", c.difference(furos()), 1))
    return out


def gravacao_tampa():
    """MPU6050 e uma seta para o lado dos fios, gravados na tampa"""
    t = texto("MPU6050", 3.2)
    x0, _, x1, _ = t.bounds
    t = affinity.translate(t, -(x0 + x1) / 2 - 3, 1.6)
    seta = Polygon([(LX / 2 - 9, -1.2), (LX / 2 - 6, -1.2), (LX / 2 - 6, -2.8), (LX / 2 - 3, 0),
                    (LX / 2 - 6, 2.8), (LX / 2 - 6, 1.2), (LX / 2 - 9, 1.2)])
    f = texto("fios", 2.2)
    fx0, _, fx1, _ = f.bounds
    f = affinity.translate(f, LX / 2 - 6 - (fx0 + fx1) / 2, 6)
    return unary_union([t, seta, f])


def compensa(g):
    """kerf: contorno cresce K/2; janelas internas (bolso, fios, canal) encolhem K/2 e saem na medida"""
    return g.buffer(K / 2, join_style="mitre")


def pecas_corte():
    """peças com kerf, prontas para o SVG: lista de (corte, gravação)"""
    pecas = []
    for nome, g, n in camadas():
        if isinstance(g, Polygon) or g.geom_type == "Polygon":
            partes = [g]
        else:
            partes = list(g.geoms)
        for p in partes:
            gc = compensa(p)
            # furos e sextavados voltam ao tamanho DESENHADO (FURO_M3 e PORCA já são valores de desenho:
            # o corte alarga ~K e a porca entra com folga, sem girar)
            if "base" not in nome:
                gc = gc.difference(furos())
            if nome.startswith(("3 ", "4 ")):
                gc = gc.difference(sextavados())
            eng = None
            if "tampa" in nome:
                eng = gravacao_tampa()
            pecas.append((gc, eng))
    return pecas


# ------------------------------------------------------------------ imagens
def previews():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch, Rectangle
    from matplotlib.path import Path

    def patch(ax, g, **kw):
        polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for p in polys:
            verts, codes = [], []
            for r in [p.exterior] + list(p.interiors):
                cs = list(r.coords)
                verts += cs
                codes += [Path.MOVETO] + [Path.LINETO] * (len(cs) - 2) + [Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(verts, codes), **kw))

    lista = camadas()

    # 1) todas as camadas, de cima
    n = len(lista)
    cols = 4
    fig, axs = plt.subplots(2, cols, figsize=(13, 7.5))
    for ax, (nome, g, _) in zip(axs.flat, lista):
        ax.add_patch(Rectangle((-LX / 2 - 3, -LY / 2 - 3), LX + 6, LY + 6, fc="none", ec="none"))
        patch(ax, g, fc="#1b1b1b", ec="#666", lw=0.8)
        if "apoio" in nome:
            ax.add_patch(Rectangle((-PLACA_X / 2, -PLACA_Y / 2), PLACA_X, PLACA_Y, fc="#1f5fa8", ec="#0d3460",
                                   alpha=0.85))
            ax.text(0, 0, "GY-521\n(fita dupla\nface)", color="w", ha="center", va="center", fontsize=7)
        if "tampa" in nome:
            patch(ax, gravacao_tampa(), fc="#9a9a9a", ec="none")
        if "canal" in nome:
            ax.add_patch(Rectangle((-LX / 2 - 6, -ALCA_L / 2), LX + 12, ALCA_L, fc="#c8bfae", ec="#8a8170",
                                   alpha=0.55, hatch="////"))
            ax.text(0, 0, "alça 30 mm", ha="center", va="center", fontsize=8)
        ax.set_xlim(-LX / 2 - 7, LX / 2 + 7); ax.set_ylim(LY / 2 + 4, -LY / 2 - 4)   # y para baixo, como no SVG
        ax.set_aspect("equal"); ax.axis("off"); ax.set_title(nome, fontsize=10)
    for ax in list(axs.flat)[n:]:
        ax.axis("off")
    fig.suptitle(f"Camadas de acrílico preto 2 mm ({LX} × {LY} mm), vistas de cima", fontsize=12)
    fig.savefig(os.path.join(OUT, "preview_camadas.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)

    # 3) corte lateral (plano y = 0, olhando de lado) e corte pelo parafuso
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.6))
    for ax, yc, tit in ((a1, 0.0, "Corte pelo meio (placa e alça)"), (a2, SY, "Corte pelos parafusos")):
        for i, (nome, g, _) in enumerate(lista):
            z0 = i * T
            linha = g.intersection(box(-LX, yc - 0.01, LX, yc + 0.01))
            segs = [linha] if linha.geom_type == "Polygon" else list(getattr(linha, "geoms", []))
            for s in segs:
                if s.is_empty:
                    continue
                x0, _, x1, _ = s.bounds
                ax.add_patch(Rectangle((x0, z0), x1 - x0, T, fc="#1b1b1b", ec="#777", lw=0.5))
            ax.text(LX / 2 + 2, z0 + T / 2, nome, va="center", fontsize=7)
        top = len(lista) * T
        if yc == 0:
            zb = 2 * T
            ax.add_patch(Rectangle((-PLACA_X / 2, zb), PLACA_X, 1.0, fc="#e8e0a0", ec="none"))
            ax.add_patch(Rectangle((-PLACA_X / 2, zb + 1), PLACA_X, 1.6, fc="#1f5fa8", ec="#0d3460"))
            ax.add_patch(Rectangle((-3, zb + 2.6), 6, 0.9, fc="#333", ec="none"))
            ax.text(0, zb + 4.4, "GY-521 na fita", ha="center", fontsize=7)
            za = (3 + N_BOLSO) * T
            ax.add_patch(Rectangle((-LX / 2 - 8, za + 0.3), LX + 16, ALCA_E, fc="#c8bfae", ec="#8a8170"))
            ax.text(-LX / 2 - 8, za + 2.2, "alça", fontsize=7)
        else:
            for x in (-SX, SX):
                ax.add_patch(Rectangle((x - 1.5, top - 12), 3, 12, fc="#bbb", ec="#555", lw=0.6))
                ax.add_patch(Rectangle((x - 2.75, top), 5.5, 1.8, fc="#bbb", ec="#555", lw=0.6))
                ax.add_patch(Rectangle((x - 2.75, 3 * T + T - 2.4 + 0.6), 5.5, 2.4, fc="#c9a227", ec="k", lw=0.6))
            ax.text(0, 3 * T + 1, "porcas M3\n(camadas 3 e 4)", fontsize=7, ha="center", va="center")
        ax.add_patch(Rectangle((-LX / 2 - 10, -2.5), LX + 20, 2.5, fc="#f1d6c4", ec="none"))
        ax.text(0, -1.3, "peito", ha="center", va="center", fontsize=8, color="#7a4a2a")
        ax.set_xlim(-LX / 2 - 11, LX / 2 + 14); ax.set_ylim(-3, top + 3); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(tit, fontsize=10)
    fig.savefig(os.path.join(OUT, "preview_corte.png"), dpi=120, bbox_inches="tight")
    plt.close(fig)


def main():
    print(MAT, "| kerf", K)
    pecas = pecas_corte()
    pos = empacota(pecas, 150)          # arranjo compacto, cabe numa sobra
    cortes = [g for g, _ in pos]
    gravs = [e for _, e in pos if e is not None]
    x1, y1 = unary_union(cortes).bounds[2:]
    w, h = math.ceil(x1 + MARGIN), math.ceil(y1 + MARGIN)
    check("corte.svg", cortes, max(w, h))
    svg(os.path.join(OUT, "corte.svg"), cortes, w, h, engrave=gravs)
    alt = len(camadas()) * T
    print(f"suporte {LX} x {LY} x {alt:.0f} mm, {len(camadas())} camadas; arquivo de corte {w} x {h} mm")
    previews()


if __name__ == "__main__":
    main()

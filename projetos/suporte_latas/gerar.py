"""
Suporte de latas v1 (MDF 3 mm) - adaptado de um modelo original em acrílico 4 mm.

Base em X numa peça só (o original eram 2 peças em "I" cruzadas por rebaixo de meia espessura).
Em cada ponta do X, uma borda em arco de 3 camadas (a própria ponta do X + 2 arcos colados),
alinhadas e travadas por palitos de dente nos furos.

Mudanças em relação ao acrílico:
  - X inteiriço (sem rebaixo)
  - borda alargada de 4 para 6 mm, para fora (R78-R82 -> R78-R84): com furo de 2 mm,
    a parede de 1 mm do original racharia no MDF. O raio interno (onde a lata encaixa) não muda.
  - furos quadrados de 2 mm -> redondos para palito, diâmetro de lib/maquina.py (PALITO_FURO)
  - borda de 9 mm (3 camadas de 3 mm) em vez de 12 mm (3 de 4 mm)

Gera: chapa_1.svg, preview_topo.png, preview_chapa.png
Uso:  python3 projetos/suporte_latas/gerar.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from lib.maquina import T, SHEET, MARGIN, GAP, PALITO_FURO, MDF_KG_M2
from lib.encaixes import fillet_concave, at, rings, svg, check

from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity

# ------------------------------------------------------------------ parâmetros (mm)
R_IN = 78          # raio interno da borda (lata de até ~155 mm de diâmetro)
R_OUT = 84         # raio externo (original: 82)
HALF = 20          # meia abertura angular de cada ponta/arco (graus)
STEM = 10          # largura da haste do X
HEAD_DIAG = (11.43, 67.46)   # ponto onde a diagonal da cabeça encontra o arredondamento (do original)
FILLET = 10        # raio de concordância cabeça -> haste
HOLE_ANG = 16.4    # posição angular dos furos (graus a partir do eixo do braço)
HOLE_R = (R_IN + R_OUT) / 2
N_ARCS_PER_END = 2  # 2 arcos + a ponta do X = borda de 3 camadas (9 mm)
RES = 64           # segmentos nos arcos grandes

OUT = os.path.dirname(os.path.abspath(__file__))


def polar(r, ang_deg):
    """ponto a raio r, ângulo a partir do eixo +y (braço apontando para cima)"""
    a = math.radians(ang_deg)
    return (r * math.sin(a), r * math.cos(a))


def arc_pts(r, a0, a1, n=RES):
    return [polar(r, a0 + (a1 - a0) * k / n) for k in range(n + 1)]


def holes():
    return [Point(polar(HOLE_R, s * HOLE_ANG)).buffer(PALITO_FURO / 2, quad_segs=16) for s in (-1, 1)]


def arm():
    """um braço (do centro até a ponta) apontando para +y"""
    hx, hy = HEAD_DIAG
    c = polar(R_IN, HALF)                       # canto interno da cabeça
    slope = (c[1] - hy) / (c[0] - hx)
    y_stem = hy - (hx - STEM / 2) * slope        # diagonal prolongada até a borda da haste
    pts = [(STEM / 2, 0), (STEM / 2, y_stem), c, polar(R_OUT, HALF)]
    pts += arc_pts(R_OUT, HALF, -HALF)[1:-1]
    pts += [polar(R_OUT, -HALF), polar(R_IN, -HALF), (-STEM / 2, y_stem), (-STEM / 2, 0)]
    return Polygon(pts)


def x_base():
    arms = [affinity.rotate(arm(), 90 * k, origin=(0, 0)) for k in range(4)]
    base = fillet_concave(unary_union(arms), FILLET)
    hs = [affinity.rotate(h, 90 * k, origin=(0, 0)) for k in range(4) for h in holes()]
    return base.difference(unary_union(hs))


def rim_arc():
    ring = Polygon(arc_pts(R_OUT, -HALF, HALF) + arc_pts(R_IN, HALF, -HALF))
    return ring.difference(unary_union(holes()))


def main():
    X = x_base()
    A = rim_arc()
    # checa parede mínima em volta dos furos
    wall = min(h.distance(Polygon(arc_pts(R_OUT, -HALF, HALF) + arc_pts(R_IN, HALF, -HALF)).exterior)
               for h in holes())
    print(f"parede em volta do furo (desenhada): {wall:.2f} mm")

    xg = at(X, MARGIN, MARGIN)
    geoms = [xg]
    # arcos "em pé", concêntricos (um dentro do outro), em 2 fileiras de 4 à direita do X
    a_rot = at(affinity.rotate(A, -90, origin=(0, 0)), 0, 0)
    ah = a_rot.bounds[3]
    for row in range(2):
        y = MARGIN + row * (ah + GAP)
        x = xg.bounds[2] + GAP - a_rot.bounds[2]
        for k in range(4):
            g = affinity.translate(a_rot, x, y)
            while min(g.distance(o) for o in geoms) < GAP + 0.05:
                g = affinity.translate(g, 0.25, 0)
            geoms.append(g)
    check("chapa_1", geoms)
    svg(os.path.join(OUT, "chapa_1.svg"), geoms)
    area = sum(g.area for g in geoms)
    print(f"peças: 1 base em X + {len(geoms) - 1} arcos; peso aprox.: {area / 1e6 * MDF_KG_M2 * 1000:.0f} g")
    previews(X, A, geoms)


def previews(X, A, geoms):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Circle

    def draw(ax, geom, **kw):
        for i, r in enumerate(rings(geom)):
            if i == 0:
                ax.add_patch(MP(list(r.coords), closed=True, **kw))
            else:
                ax.add_patch(MP(list(r.coords), closed=True, fc="white", ec=kw.get("ec", "k"), lw=0.5))

    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_patch(Circle((0, 0), R_IN, fc="#dfe7ee", ec="#7a8a99", ls="--", lw=1))
    ax.text(0, -R_IN + 18, f"lata de até Ø{2 * R_IN:.0f} mm", ha="center", fontsize=9, color="#556")
    draw(ax, X, fc="#e8d3a8", ec="#6b4f2a", lw=1)
    for k in range(4):
        draw(ax, affinity.rotate(A, 90 * k, origin=(0, 0)), fc="#c49a5a", ec="#4a3418", lw=1, alpha=0.9)
    ax.set_xlim(-95, 95); ax.set_ylim(-95, 95); ax.set_aspect("equal"); ax.grid(alpha=0.2)
    ax.set_title(f"Suporte de latas v1 – vista de cima (borda {3 * T:.0f} mm = base + {N_ARCS_PER_END} arcos)")
    fig.savefig(os.path.join(OUT, "preview_topo.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.add_patch(MP([(0, 0), (SHEET, 0), (SHEET, SHEET), (0, SHEET)], fc="#f3e6cc", ec="#999", ls="--"))
    for g in geoms:
        for r in rings(g):
            ax.add_patch(MP(list(r.coords), closed=True, fc="none", ec="r", lw=0.6))
    ax.set_xlim(-5, SHEET + 5); ax.set_ylim(SHEET + 5, -5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("chapa_1 (30 × 30 cm)")
    fig.savefig(os.path.join(OUT, "preview_chapa.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()

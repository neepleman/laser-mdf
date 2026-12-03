"""
Sapateira modular v3 - MDF 3 mm, chapas 30x30 cm.
Um módulo = 2 pares empilhados (nível de baixo e nível de cima).
Calibração da máquina (espessura, rasgo, kerf, chapa) vem de lib/maquina.py.

Gera, nesta pasta:
  chapa_1.svg .. chapa_4.svg  -> arquivos de corte (vermelho 0,1 mm = corte; azul tracejado = contorno da chapa, NÃO cortar)
  preview_lateral.png / preview_3d.png / preview_chapas.png

Uso:  python3 projetos/sapateira/gerar.py

Vista lateral: x = profundidade (0 = frente), z = altura (0 = piso da estante).
Referencial de cada nível: u = ao longo da prateleira (0 = borda da frente),
v = perpendicular (0 = face de cima da prateleira).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from lib.maquina import T, KERF, SLOT_W, SLOT_CLR, SHEET, MARGIN, GAP, MDF_KG_M2
from lib.encaixes import rounded, fillet_concave, at, rings, svg, check

from shapely.geometry import Polygon, box, MultiPolygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

# ------------------------------------------------------------------ parâmetros (mm)
W = 250            # largura interna (2 pés de ~11 cm + folga)
BACK = 280         # profundidade do módulo (estante tem 300)
ANG = 12           # inclinação das prateleiras (graus)

Z0, X0 = 12, 14    # nível de baixo: altura/posição da borda da frente (face de cima)
Z1, X1 = 160, 26   # nível de cima
LIP = [20, 28]     # altura do batente frontal (baixo, cima)
LIP_U = 6          # distância do batente até a borda da frente da prateleira
RIB_H = 22         # altura da travessa traseira
RIB_IN = 20        # distância da travessa até a borda de trás da prateleira
TAB = 30           # comprimento das abas
PROT = 0.5         # quanto a aba passa da face externa da lateral

BAND = 14          # largura da faixa da lateral acima/abaixo de cada prateleira
POST = 48          # largura do montante traseiro da lateral
R_WALL = 8         # raio dos cantos da lateral
R_PIECE = 4        # raio dos cantos das prateleiras/batentes/travessas
X_W = 12           # largura das barras do X da lateral (0 = sem X)
HOLE_D = 4.2       # furos de união entre módulos (parafuso M4; 5,2 p/ parafuso Chicago 5 mm; 0 = sem furos)

ESTANTE_H, ESTANTE_D = 320, 300
OUT = os.path.dirname(os.path.abspath(__file__))

a = math.radians(ANG)
ca, sa = math.cos(a), math.sin(a)
LEVELS = [(X0, Z0), (X1, Z1)]
LS = [(BACK - 8 - x) / ca for x, _ in LEVELS]   # comprimento das prateleiras
TAB_Y = [0.2 * W, 0.5 * W, 0.8 * W]           # posição das abas ao longo da largura


def L(i, u, v):
    x0, z0 = LEVELS[i]
    return (x0 + u * ca - v * sa, z0 + u * sa + v * ca)


def u_at_x(i, x, v):
    """u do ponto da linha v=const do nível i que está na profundidade x"""
    x0, _ = LEVELS[i]
    return (x - x0 + v * sa) / ca


def lrect(i, u0, u1, v0, v1):
    return Polygon([L(i, u0, v0), L(i, u1, v0), L(i, u1, v1), L(i, u0, v1)])


def tab_u(ls):
    return [0.15 * ls, 0.5 * ls, 0.85 * ls]


# ------------------------------------------------------------------ lateral
def wall_slots():
    ln = TAB - KERF + SLOT_CLR
    holes = []
    for i in range(2):
        for uc in tab_u(LS[i]):        # prateleira
            holes.append(lrect(i, uc - ln / 2, uc + ln / 2, -T / 2 - SLOT_W / 2, -T / 2 + SLOT_W / 2))
        hl = LIP[i]                    # batente
        el = hl * 0.5 - KERF + SLOT_CLR
        uc = LIP_U + T / 2
        holes.append(lrect(i, uc - SLOT_W / 2, uc + SLOT_W / 2, hl / 2 - el / 2, hl / 2 + el / 2))
        el = RIB_H * 0.5 - KERF + SLOT_CLR   # travessa
        uc = LS[i] - RIB_IN - T / 2
        vc = -T - RIB_H / 2
        holes.append(lrect(i, uc - SLOT_W / 2, uc + SLOT_W / 2, vc - el / 2, vc + el / 2))
    return holes


def wall_shape():
    # faixa de baixo: do piso até BAND acima da prateleira, com o "poste" do batente na frente
    A = L(0, LIP_U - 8, LIP[0] + 6)
    C = L(0, LIP_U + T + 10, LIP[0] + 6)
    D = L(0, LIP_U + T + 24, BAND)
    Dz = L(0, u_at_x(0, BACK, BAND), BAND)
    lower = Polygon([(A[0], 0), A, C, D, Dz, (BACK, 0)])
    # faixa de cima
    E = L(1, LIP_U - 8, -T - BAND)
    F = L(1, LIP_U - 8, LIP[1] + 6)
    G = L(1, LIP_U + T + 10, LIP[1] + 6)
    H = L(1, LS[1], BAND)
    K = L(1, u_at_x(1, BACK, -T - BAND), -T - BAND)
    upper = Polygon([E, F, G, H, (BACK, H[1]), K])
    # montante traseiro
    post = box(BACK - POST, 0, BACK, H[1])
    shape = unary_union([lower, upper, post])
    # arco embaixo da prateleira de baixo (vira dois "pés")
    vline = -T - 12
    def zl(x):
        return L(0, u_at_x(0, x, vline), vline)[1]
    xa = next(x for x in range(0, BACK) if zl(x) >= 20)
    xb = BACK - POST
    arch = Polygon([(xa, -5), (xb, -5), (xb, zl(xb)), (xa, zl(xa))])
    shape = shape.difference(arch)
    # X entre os andares: triangula a lateral e tira o balanço da faixa de cima
    if X_W:
        xp = BACK - POST + 4
        def on_lower(x):   # ponto na borda de cima da faixa de baixo
            return L(0, u_at_x(0, x, BAND - 3), BAND - 3)
        def on_upper(x):   # ponto na borda de baixo da faixa de cima
            return L(1, u_at_x(1, x, -T - BAND + 3), -T - BAND + 3)
        bars = [LineString([on_lower(45), on_upper(xp)]), LineString([on_upper(30), on_lower(xp)])]
        shape = rounded(shape, R_WALL)
        shape = unary_union([shape] + [b.buffer(X_W / 2, cap_style="flat") for b in bars])
        return fillet_concave(shape, R_WALL)   # só arredonda as junções
    return rounded(shape, R_WALL)


def union_holes():
    """furos de união: mesmas posições nas duas laterais -> módulos vizinhos se parafusam"""
    if not HOLE_D:
        return []
    pts = [(95, 11),                                  # pé da frente
           (BACK - POST / 2, 14),                     # pé de trás
           (BACK - POST / 2, (Z0 + Z1) / 2 + 40),     # meio do montante
           L(1, 80, -T - BAND / 2 + 1)]             # faixa de cima, na frente
    return [Point(p).buffer(HOLE_D / 2, quad_segs=12) for p in pts]


def wall():
    shape = wall_shape()
    slots = wall_slots()
    holes = union_holes()
    inner = shape.buffer(-4)
    for s in slots + holes:
        assert inner.contains(s), "rasgo/furo muito perto da borda da lateral"
    for h in holes:
        assert h.distance(unary_union(slots)) >= 4, "furo muito perto de um rasgo"
    part = shape.difference(unary_union(slots + holes))
    return affinity.scale(part, 1, -1, origin=(0, 0))   # SVG tem y para baixo


# ------------------------------------------------------------------ peças retas
def plate(w, h, tabs, holes=()):
    """corpo w x h com cantos arredondados + abas (caixas) - rasgos"""
    body = rounded(box(0, 0, w, h), R_PIECE)
    return unary_union([body] + tabs).difference(unary_union(list(holes)) if holes else Polygon())


def tab_box_x(c, y_edge, outward):
    tl = TAB + KERF
    dep = T + PROT if outward != "down" else T
    if outward in ("-", "down"):
        return box(c - tl / 2, y_edge - dep, c + tl / 2, y_edge + 0.01)
    return box(c - tl / 2, y_edge - 0.01, c + tl / 2, y_edge + dep)


def shelf(i):
    ls = LS[i]
    tabs = [tab_box_x(c, 0, "-") for c in tab_u(ls)] + [tab_box_x(c, W, "+") for c in tab_u(ls)]
    ln = TAB - KERF + SLOT_CLR
    holes = []
    for uc in (LIP_U + T / 2, ls - RIB_IN - T / 2):
        for yc in TAB_Y:
            holes.append(box(uc - SLOT_W / 2, yc - ln / 2, uc + SLOT_W / 2, yc + ln / 2))
    return plate(ls, W, tabs, holes)


def strip(height):
    """batente/travessa: x = largura, y = altura. Abas embaixo (y<0) entram na prateleira;
    abas nas pontas entram nas laterais."""
    tl = TAB + KERF
    tabs = [box(c - tl / 2, -T, c + tl / 2, 0.01) for c in TAB_Y]
    el = height * 0.5 + KERF
    tabs.append(box(-(T + PROT), height / 2 - el / 2, 0.01, height / 2 + el / 2))
    tabs.append(box(W - 0.01, height / 2 - el / 2, W + T + PROT, height / 2 + el / 2))
    # sem arredondar os cantos de baixo (encostam na prateleira)
    body = unary_union([rounded(box(0, 0, W, height), R_PIECE), box(0, 0, W, height / 2)])
    return unary_union([body] + tabs)


def main():
    Wl = wall()
    S0, S1 = shelf(0), shelf(1)
    L0, L1 = strip(LIP[0]), strip(LIP[1])
    RIB = strip(RIB_H)

    sheets = {}
    w1 = at(Wl, MARGIN, MARGIN)
    sheets["chapa_1"] = [w1, at(RIB, MARGIN, w1.bounds[3] + GAP)]
    w2 = at(Wl, MARGIN, MARGIN)
    sheets["chapa_2"] = [w2, at(RIB, MARGIN, w2.bounds[3] + GAP)]
    s = at(S0, MARGIN, MARGIN)
    sheets["chapa_3"] = [s, at(L0, MARGIN, s.bounds[3] + GAP)]
    s = at(S1, MARGIN, MARGIN)
    sheets["chapa_4"] = [s, at(L1, s.bounds[2] + GAP, MARGIN, rot=90)]

    for name, geoms in sheets.items():
        check(name, geoms)
        svg(os.path.join(OUT, name + ".svg"), geoms)

    print(f"lateral: {Wl.area / 100:.0f} cm²")
    print(f"peso aprox. do módulo: {sum(g.area for gs in sheets.values() for g in gs) / 1e6 * MDF_KG_M2 * 1000:.0f} g")

    previews(sheets)


# ------------------------------------------------------------------ previews
def previews(sheets):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP

    def draw(ax, geom, **kw):
        polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
        for p in polys:
            ax.add_patch(MP(list(p.exterior.coords), closed=True, **kw))
            for r in p.interiors:
                ax.add_patch(MP(list(r.coords), closed=True, fc="white", ec=kw.get("ec", "k"), lw=0.4))

    side = wall_shape().difference(unary_union(wall_slots() + union_holes()))

    # --- vista lateral
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.add_patch(MP([(0, -15), (ESTANTE_D, -15), (ESTANTE_D, 0), (0, 0)], color="#c9b08a"))
    ax.add_patch(MP([(0, ESTANTE_H), (ESTANTE_D, ESTANTE_H), (ESTANTE_D, ESTANTE_H + 15), (0, ESTANTE_H + 15)], color="#c9b08a"))
    ax.plot([ESTANTE_D, ESTANTE_D], [0, ESTANTE_H], color="#8a7350", lw=3)
    draw(ax, side, fc="#e8d3a8", ec="#6b4f2a", lw=1.2)
    for i in range(2):
        for g in (lrect(i, 0, LS[i], -T, 0), lrect(i, LIP_U, LIP_U + T, 0, LIP[i]),
                  lrect(i, LS[i] - RIB_IN - T, LS[i] - RIB_IN, -T - RIB_H, -T)):
            draw(ax, g, fc="#a0773f", ec="k", lw=0.5)
        hh = 130 if i == 0 else 95
        shoe = [(0, 0), (270, 0), (270, 45), (200, 70), (90, hh * 0.75), (40, hh), (0, hh)]
        ax.add_patch(MP([L(i, LIP_U + T + 2 + s, t) for s, t in shoe], closed=True,
                        fc="none", ec="#2a6fb0", lw=1.5, ls="--"))
    ax.text(*L(0, 120, 40), "Sk8-Hi (13 cm)", color="#2a6fb0")
    ax.text(*L(1, 120, 40), "tênis baixo (~9,5 cm)", color="#2a6fb0")
    for h in union_holes():
        c = h.centroid
        ax.annotate("união", (c.x, c.y), (c.x + 8, c.y + 10), fontsize=7, color="#a33",
                    arrowprops=dict(arrowstyle="-", color="#a33", lw=0.6))
    def cota(x, z0, z1, txt):
        ax.annotate("", (x, z0), (x, z1), arrowprops=dict(arrowstyle="<->", color="gray"))
        ax.text(x - 4, (z0 + z1) / 2, txt, ha="right", va="center", fontsize=8, color="gray")
    cota(-10, 0, ESTANTE_H, "320"); cota(-30, 0, Z1, f"{Z1}")
    lip1_top = L(1, LIP_U, LIP[1])[1]
    ax.text(5, ESTANTE_H - 12, f"acima do batente de cima: {ESTANTE_H - lip1_top:.0f} mm livres p/ o tênis passar",
            fontsize=8, color="#a33")
    ax.set_xlim(-60, 340); ax.set_ylim(-25, 345); ax.set_aspect("equal")
    ax.set_title(f"Sapateira v3 – vista lateral (inclinação {ANG}°)")
    ax.grid(alpha=0.2)
    fig.savefig(os.path.join(OUT, "preview_lateral.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)

    # --- chapas
    fig, axs = plt.subplots(1, 4, figsize=(16, 4.4))
    for ax, (name, geoms) in zip(axs, sheets.items()):
        ax.add_patch(MP([(0, 0), (SHEET, 0), (SHEET, SHEET), (0, SHEET)], fc="#f3e6cc", ec="#999", ls="--"))
        for g in geoms:
            for r in rings(g):
                ax.add_patch(MP(list(r.coords), closed=True, fc="none", ec="r", lw=0.6))
        ax.set_xlim(-5, SHEET + 5); ax.set_ylim(SHEET + 5, -5); ax.set_aspect("equal")
        ax.set_title(name); ax.axis("off")
    fig.savefig(os.path.join(OUT, "preview_chapas.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)

    # --- 3D
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(9, 8))
    ax = fig.add_subplot(projection="3d")
    faces, cols = [], []
    outline = list(wall_shape().exterior.coords)
    for y in (-T / 2, W + T / 2):
        faces.append([(x, y, z) for x, z in outline]); cols.append("#e8d3a8")
    for i in range(2):
        for (u0, v0), (u1, v1), col in (((0, -T / 2), (LS[i], -T / 2), "#c49a5a"),
                                        ((LIP_U + T / 2, 0), (LIP_U + T / 2, LIP[i]), "#a0773f"),
                                        ((LS[i] - RIB_IN - T / 2, -T), (LS[i] - RIB_IN - T / 2, -T - RIB_H), "#a0773f")):
            p0, p1 = L(i, u0, v0), L(i, u1, v1)
            faces.append([(p0[0], 0, p0[1]), (p1[0], 0, p1[1]), (p1[0], W, p1[1]), (p0[0], W, p0[1])]); cols.append(col)
    ax.add_collection3d(Poly3DCollection(faces, facecolors=cols, edgecolors="#4a3418", linewidths=0.6, alpha=0.95))
    ax.set_xlim(0, 300); ax.set_ylim(-25, 275); ax.set_zlim(0, 300)
    ax.set_box_aspect((300, 300, 300))
    ax.view_init(elev=22, azim=-130)
    ax.set_xlabel("profundidade"); ax.set_ylabel("largura"); ax.set_zlabel("altura")
    ax.set_title("Sapateira v3 – módulo montado (2 pares)")
    fig.savefig(os.path.join(OUT, "preview_3d.png"), dpi=110, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()

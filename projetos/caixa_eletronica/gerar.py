"""
Caixa padrão para projetos de eletrônica: retângulo com cantos chanfrados (octógono irregular),
toda em acrílico preto brilhante.

Estrutura "sanduíche":
  - fundo e tampa com 4 mm (2 camadas de 2 mm), sobrando ABA mm além das paredes;
  - 8 paredes de acrílico 2 mm (4 lados + 4 diagonais), com abas que entram em rasgos do fundo
    e da tampa; as quinas são chanfradas a 22,5° (cada canto vira 45°), lixadas com gabarito;
  - 4 nervuras verticais de acrílico 4 mm, uma atrás de cada diagonal, encaixadas no fundo e na
    tampa; fundo e tampa são parafusados nelas com parafuso M3 + porca presa num "T" cortado na
    nervura (sem espaçadores);
  - fundo e tampa em 2 camadas de 2 mm coladas: a de dentro tem os rasgos, a de fora é lisa.
    Por fora só aparecem acrílico e as cabeças dos parafusos, sem depender de rebaixo.

Gera: previews (modelo) e corte/ (chapa_2mm_*.svg no acrílico preto 2 mm, nervuras_4mm.svg).
NÃO CORTAR antes das réguas de teste_encaixe/teste_caixa_eletronica.py (ACRILICO2_PRETO e
ACRILICO4 ainda sem calibração).

Uso:  python3 projetos/caixa_eletronica/gerar.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

# ------------------------------------------------------------------ parâmetros (mm)
W, D = 180, 140       # fundo/tampa: medida externa total da caixa
C = 15                # cateto do chanfro dos cantos (na placa); diagonal ~ C * 1,41
ABA = 3               # quanto fundo e tampa sobram além das paredes
T4 = 4.0              # fundo e tampa: 2 camadas de acrílico 2 mm coladas (4 mm no total)
CAM = 2.0             # espessura de cada camada (a de fora é lisa; a de dentro tem os rasgos)
DEGRAU = 1.0          # a camada de dentro fica 1 mm menor: esconde a emenda e dá uma linha de sombra
T2 = 2.0              # paredes (acrílico 2 mm)
H_IN = 70             # altura das paredes entre as placas (A CONFIRMAR); altura total = H_IN + 2*T4
NERV_L = 22           # quanto a nervura entra para dentro da caixa, a partir da diagonal
PARAF_L = 16          # parafuso M3 x 16 (atravessa a placa de 4 mm e entra 12 mm na nervura)
PORCA_PROF = 7        # distância da borda da nervura até a porca presa no "T"

OUT = os.path.dirname(os.path.abspath(__file__))
H_TOT = H_IN + 2 * T4
BEVEL = 22.5          # ângulo do chanfro em cada borda das paredes


def contorno(w, d, c):
    """vértices (sentido anti-horário) do retângulo com cantos chanfrados"""
    return [(c, 0), (w - c, 0), (w, c), (w, d - c), (w - c, d), (c, d), (0, d - c), (0, c)]


def recua(pts, dist):
    """polígono convexo deslocado para dentro (cantos em quina viva)"""
    n = len(pts)
    linhas = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L          # normal para dentro (anti-horário)
        linhas.append(((x0 + nx * dist, y0 + ny * dist), (x1 - x0, y1 - y0)))
    out = []
    for i in range(n):
        (p, u), (q, v) = linhas[i - 1], linhas[i]
        den = u[0] * v[1] - u[1] * v[0]
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        out.append((p[0] + t * u[0], p[1] + t * u[1]))
    return out


PLACA = contorno(W, D, C)
PLACA_INT = recua(PLACA, DEGRAU)        # camada de dentro do fundo e da tampa
PAREDE_EXT = recua(PLACA, ABA)          # face de fora das paredes
PAREDE_INT = recua(PAREDE_EXT, T2)      # face de dentro


def larguras_paredes():
    """largura de cada parede na face de fora e na de dentro (o chanfro come a diferença)"""
    res = []
    n = len(PAREDE_EXT)
    for i in range(n):
        a, b = PAREDE_EXT[i], PAREDE_EXT[(i + 1) % n]
        ai, bi = PAREDE_INT[i], PAREDE_INT[(i + 1) % n]
        res.append((math.dist(a, b), math.dist(ai, bi)))
    return res


def nervuras():
    """4 nervuras: (ponto na face de dentro da diagonal, direção para dentro, direção ao longo)"""
    out = []
    n = len(PAREDE_INT)
    for i in (1, 3, 5, 7):                       # arestas diagonais do contorno interno
        a, b = PAREDE_INT[i], PAREDE_INT[(i + 1) % n]
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        ux, uy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ux, uy)
        ux, uy = ux / L, uy / L
        out.append((m, (-uy, ux), (ux, uy)))      # normal para dentro (anti-horário)
    return out


def nervura_planta(m, v, u):
    """retângulo da nervura visto de cima"""
    h = T4 / 2
    return [(m[0] + u[0] * s1 + v[0] * s2, m[1] + u[1] * s1 + v[1] * s2)
            for s1, s2 in ((-h, 0), (h, 0), (h, NERV_L), (-h, NERV_L))]


def parafusos():
    """posição dos parafusos (no meio da nervura)"""
    return [(m[0] + v[0] * NERV_L / 2, m[1] + v[1] * NERV_L / 2) for m, v, u in nervuras()]


# ------------------------------------------------------------------ imagens
def prisma(pts, z0, z1):
    """faces de um prisma vertical sobre o polígono pts"""
    base = [(x, y, z0) for x, y in pts]
    topo = [(x, y, z1) for x, y in pts]
    faces = [base, topo]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        faces.append([base[i], base[j], topo[j], topo[i]])
    return faces


def cilindro(cx, cy, r, z0, z1, n=12):
    return prisma([(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n))
                   for k in range(n)], z0, z1)


def sombreia(faces, cor):
    """cor por face com luz simples (acrílico preto brilhante: tons escuros com reflexo)"""
    import numpy as np
    luz = np.array([-0.4, -0.7, 0.6]); luz /= np.linalg.norm(luz)
    cores = []
    for f in faces:
        p = np.array(f[:3], dtype=float)
        nrm = np.cross(p[1] - p[0], p[2] - p[0])
        if np.linalg.norm(nrm) == 0:
            cores.append(cor); continue
        nrm /= np.linalg.norm(nrm)
        k = abs(float(nrm @ luz))
        cores.append(tuple(min(1, c + 0.28 * k ** 4 + 0.06 * k) for c in cor))
    return cores


def cena(ax, explode=0.0):
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    preto = (0.07, 0.07, 0.08)
    grupos = []
    # fundo
    dz = -explode * 0.4
    grupos.append((prisma(PLACA, dz, CAM + dz), preto, 1.0))
    grupos.append((prisma(PLACA_INT, CAM + dz, T4 + dz), preto, 1.0))
    # paredes (trapézios no topo = chanfro de 22,5° em cada borda)
    n = len(PAREDE_EXT)
    for i in range(n):
        j = (i + 1) % n
        quad = [PAREDE_EXT[i], PAREDE_EXT[j], PAREDE_INT[j], PAREDE_INT[i]]
        if explode:
            mx = sum(p[0] for p in quad) / 4 - W / 2
            my = sum(p[1] for p in quad) / 4 - D / 2
            L = math.hypot(mx, my)
            quad = [(x + mx / L * explode * 0.5, y + my / L * explode * 0.5) for x, y in quad]
        grupos.append((prisma(quad, T4, T4 + H_IN), preto, 0.97))
    # nervuras de 4 mm (acrílico, mesmo preto) e parafusos
    for m, v, u in nervuras():
        grupos.append((prisma(nervura_planta(m, v, u), T4, T4 + H_IN), (0.13, 0.13, 0.15), 1.0))
    if explode:
        for cx, cy in parafusos():
            grupos.append((cilindro(cx, cy, 1.5, T4 + H_IN + explode * 1.1, T4 + H_IN + explode * 1.1 + PARAF_L),
                           (0.7, 0.7, 0.7), 1.0))
            grupos.append((cilindro(cx, cy, 2.75, T4 + H_IN + explode * 1.1 + PARAF_L,
                                    T4 + H_IN + explode * 1.1 + PARAF_L + 3), (0.7, 0.7, 0.7), 1.0))
    # tampa
    grupos.append((prisma(PLACA_INT, T4 + H_IN + explode, T4 + H_IN + CAM + explode), preto, 1.0))
    grupos.append((prisma(PLACA, T4 + H_IN + CAM + explode, H_TOT + explode), preto, 1.0))
    for faces, cor, a in grupos:
        pc = Poly3DCollection(faces, facecolors=sombreia(faces, cor), edgecolors=(0.45, 0.45, 0.5),
                              linewidths=0.5, alpha=a)
        ax.add_collection3d(pc)
    zmin, zmax = -explode * 0.4, H_TOT + explode * 1.3 + 4
    ax.set_xlim(0, W); ax.set_ylim(0, D); ax.set_zlim(zmin, zmax)
    ax.set_box_aspect((W, D, zmax - zmin))
    ax.view_init(elev=24, azim=-58)
    ax.set_axis_off()


def previews():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Circle

    fig = plt.figure(figsize=(8, 7))
    ax = fig.add_subplot(projection="3d")
    cena(ax)
    ax.set_title(f"Caixa {W} × {D} × {H_TOT:.0f} mm (acrílico preto: placas 4 mm, paredes 2 mm)")
    fig.savefig(os.path.join(OUT, "preview_3d.png"), dpi=120, bbox_inches="tight")
    plt.close(fig)

    fig = plt.figure(figsize=(8, 9))
    ax = fig.add_subplot(projection="3d")
    cena(ax, explode=45)
    ax.set_title("Vista explodida: fundo, 8 paredes, 4 nervuras, tampa parafusada (M3 + porca)")
    fig.savefig(os.path.join(OUT, "preview_explodida.png"), dpi=120, bbox_inches="tight")
    plt.close(fig)

    # vista de cima + detalhe da quina
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.3, 1]})
    a1.add_patch(MP(PLACA, closed=True, fc="#dddddd", ec="#555", lw=1, ls="--"))
    n = len(PAREDE_EXT)
    for i in range(n):
        j = (i + 1) % n
        a1.add_patch(MP([PAREDE_EXT[i], PAREDE_EXT[j], PAREDE_INT[j], PAREDE_INT[i]],
                        closed=True, fc="#151515", ec="#151515"))
    for m, v, u in nervuras():
        a1.add_patch(MP(nervura_planta(m, v, u), closed=True, fc="#555", ec="#222"))
    for cx, cy in parafusos():
        a1.add_patch(Circle((cx, cy), 1.6, fc="w", ec="#222"))
    a1.annotate("", (0, -8), (W, -8), arrowprops=dict(arrowstyle="<->"))
    a1.text(W / 2, -10, f"{W} mm", ha="center", va="top")
    a1.annotate("", (-8, 0), (-8, D), arrowprops=dict(arrowstyle="<->"))
    a1.text(-10, D / 2, f"{D} mm", ha="right", va="center", rotation=90)
    a1.text(W / 2, D / 2, f"fundo/tampa 4 mm (tracejado)\nparedes 2 mm (preto)\nnervuras 4 mm (cinza) com parafuso M3\n"
            f"sobra de {ABA} mm da placa além da parede", ha="center", va="center", fontsize=9)
    a1.set_xlim(-25, W + 10); a1.set_ylim(-22, D + 10); a1.set_aspect("equal"); a1.axis("off")
    a1.set_title("Vista de cima")

    # detalhe: canto inferior direito ampliado
    k = 2                                   # vértice entre a diagonal (aresta 1) e a parede direita (aresta 2)
    vx, vy = PAREDE_EXT[k]
    for i in (k - 1, k):
        j = (i + 1) % n
        a2.add_patch(MP([PAREDE_EXT[i], PAREDE_EXT[j], PAREDE_INT[j], PAREDE_INT[i]],
                        closed=True, fc="#151515", ec="#888", lw=0.8))
    a2.add_patch(MP(PLACA, closed=True, fc="none", ec="#555", lw=1, ls="--"))
    a2.plot([PAREDE_EXT[k][0], PAREDE_INT[k][0]], [PAREDE_EXT[k][1], PAREDE_INT[k][1]], color="r", lw=1.5)
    a2.text(vx + 1.2, vy - 1.5, "junta chanfrada\n22,5° + 22,5° = 45°", color="r", fontsize=9)
    a2.text(vx - 4, vy + 9, "parede lateral\n2 mm", fontsize=9, ha="right")
    a2.text(vx - 12, vy - 3, "diagonal 2 mm", fontsize=9, rotation=45, ha="center")
    a2.text(vx + 1.5, vy + 10, "borda da tampa\n(4 mm, tracejado)", fontsize=8, color="#555")
    a2.set_xlim(vx - 16, vx + 9); a2.set_ylim(vy - 9, vy + 14); a2.set_aspect("equal")
    a2.set_title("Detalhe da quina (de cima)"); a2.grid(alpha=0.25)
    fig.savefig(os.path.join(OUT, "preview_planta.png"), dpi=120, bbox_inches="tight")
    plt.close(fig)


def preview_nervura():
    """vista lateral (corte) da nervura com os "T" de parafuso e porca, fundo e tampa"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Polygon as MP

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 7), gridspec_kw={"width_ratios": [1, 1.25]})
    preto, cinza = "#1a1a1a", "#bbbbbb"
    L, H = NERV_L, H_IN
    x0 = 6                                    # diagonal (2 mm) à esquerda, nervura à direita
    # placas (corte), com rasgo passante onde entra a aba da nervura
    for y_ext, y_int in ((0, CAM), (T4 + H + CAM, T4 + H)):
        a1.add_patch(Rectangle((-4, y_ext), x0 + L + 14, CAM, fc="#444", ec="k"))
        a1.add_patch(Rectangle((-3, y_int), x0 + L + 12, CAM, fc="#5a5a5a", ec="k"))
    a1.add_patch(Rectangle((x0 - T2, T4), T2, H, fc=preto, ec="k"))            # parede diagonal
    a1.text(x0 - T2 - 1, T4 + H / 2, "parede diagonal 2 mm", rotation=90, ha="right", va="center", fontsize=8)
    # nervura com abas
    ab0, ab1 = 4, L - 4
    pts = [(x0, T4), (x0 + ab0, T4), (x0 + ab0, CAM), (x0 + ab1, CAM), (x0 + ab1, T4), (x0 + L, T4),
           (x0 + L, T4 + H), (x0 + ab1, T4 + H), (x0 + ab1, T4 + H + CAM), (x0 + ab0, T4 + H + CAM),
           (x0 + ab0, T4 + H), (x0, T4 + H)]
    a1.add_patch(MP(pts, closed=True, fc="#2b2b2b", ec="k"))
    xc = x0 + L / 2
    for topo in (True, False):
        y_borda = 2 * T4 + H if topo else 0
        s = -1 if topo else 1
        # furo na placa + rasgo do parafuso na nervura + bolso da porca
        a1.add_patch(Rectangle((xc - 1.6, min(y_borda, y_borda + s * (PARAF_L - 1))), 3.2, PARAF_L - 1,
                               fc="w", ec="none"))
        yp = y_borda + s * (T4 + PORCA_PROF)
        a1.add_patch(Rectangle((xc - 2.9, yp - 1.3), 5.8, 2.6, fc="w", ec="k", lw=0.6))
        a1.add_patch(Rectangle((xc - 2.75, yp - 1.2), 5.5, 2.4, fc="#c9a227", ec="k", lw=0.6))   # porca
        a1.add_patch(Rectangle((xc - 1.5, min(y_borda, y_borda + s * PARAF_L)), 3, PARAF_L,
                               fc=cinza, ec="k", lw=0.6, alpha=0.9))                          # parafuso
        yc = y_borda - s * 1.7
        a1.add_patch(Rectangle((xc - 2.75, min(y_borda, yc)), 5.5, 1.7, fc=cinza, ec="k", lw=0.6))  # cabeça
    a1.text(x0 + L + 11, 2 * T4 + H - 0.2, "tampa: lisa por fora\n+ camada com rasgos", fontsize=8, va="top")
    a1.text(x0 + L + 11, 0.2, "fundo: lisa por fora\n+ camada com rasgos", fontsize=8)
    a1.text(xc, T4 + H / 2, "nervura\n4 mm", color="w", ha="center", va="center", fontsize=9)
    a1.text(x0 + L + 2, 2 * T4 + H - T4 - PORCA_PROF, "porca M3 presa\nno \"T\"", fontsize=8, va="center")
    a1.set_xlim(-6, x0 + L + 30); a1.set_ylim(-4, 2 * T4 + H + 4); a1.set_aspect("equal"); a1.axis("off")
    a1.set_title("Nervura (corte): parafuso M3 x 16 + porca, em cima e embaixo", fontsize=10)

    # detalhe ampliado do "T" no topo
    a2.add_patch(Rectangle((-14, 2), 28, 2, fc="#444", ec="k"))
    a2.add_patch(Rectangle((-13, 0), 27, 2, fc="#5a5a5a", ec="k"))
    a2.add_patch(Rectangle((-L / 2, -20), L, 20, fc="#2b2b2b", ec="k"))
    a2.add_patch(Rectangle((-L / 2 + 4, 0), L - 8, 2, fc="#2b2b2b", ec="k", ls=":"))
    a2.add_patch(Rectangle((-1.6, -PARAF_L + 4 - 1), 3.2, PARAF_L - 1, fc="w", ec="k", lw=0.6))
    a2.add_patch(Rectangle((-2.9, -PORCA_PROF - 1.3), 5.8, 2.6, fc="w", ec="k", lw=0.6))
    a2.add_patch(Rectangle((-2.75, -PORCA_PROF - 1.2), 5.5, 2.4, fc="#c9a227", ec="k", lw=0.6))
    a2.add_patch(Rectangle((-1.5, -PARAF_L + 4), 3, PARAF_L, fc=cinza, ec="k", lw=0.6, alpha=0.85))
    a2.add_patch(Rectangle((-2.75, 4), 5.5, 1.7, fc=cinza, ec="k", lw=0.6))
    a2.text(14.5, 3, "camada de fora 2 mm (lisa)", fontsize=8, va="center")
    a2.text(14.5, 1, "camada de dentro 2 mm (rasgo p/ a aba)", fontsize=8, va="center")
    a2.text(4, -PORCA_PROF, "bolso da porca\n5,8 x 2,6 mm", fontsize=8, va="center")
    a2.text(2.2, -PARAF_L + 4.5, "rasgo do parafuso 3,2 mm", fontsize=8)
    a2.text(-L / 2 + 0.5, -18.5, "nervura 4 mm", color="w", fontsize=8)
    a2.set_xlim(-14, 34); a2.set_ylim(-21, 8); a2.set_aspect("equal"); a2.grid(alpha=0.2)
    a2.set_title("Detalhe do \"T\": aba escondida entre as camadas", fontsize=10)
    fig.savefig(os.path.join(OUT, "preview_nervura.png"), dpi=120, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ arquivos de corte
TAB_H = CAM - 0.2      # aba das paredes e nervuras: um pouco menor que a camada (não empurra a de fora)
TAB_W = 10             # largura das abas das paredes (diagonais: 8)
TAB_CLR = 0.2          # folga no comprimento do rasgo
NERV_AB = (4, 18)      # aba da nervura, medida a partir da parede diagonal
FENDA_L = 15           # comprimento da fenda do parafuso a partir da ponta da aba


def _abas(L):
    """centros das abas ao longo de uma parede de largura L (a partir do meio)"""
    if L > 130:
        return [-L / 3, 0, L / 3]
    if L > 60:
        return [-L / 4, L / 4]
    return [0]


def _mat():
    from lib.maquina import ACRILICO2_PRETO, ACRILICO4
    return ACRILICO2_PRETO, ACRILICO4


def parede(L):
    """parede de 2 mm: largura L (face de fora), altura H_IN, abas em cima e embaixo"""
    from shapely.geometry import box
    from shapely.ops import unary_union
    M2, _ = _mat()
    tw = TAB_W if L > 30 else 8
    partes = [box(0, 0, L, H_IN)]
    for c in _abas(L):
        x = L / 2 + c
        partes += [box(x - tw / 2, -TAB_H, x + tw / 2, 0.01), box(x - tw / 2, H_IN - 0.01, x + tw / 2, H_IN + TAB_H)]
    return unary_union(partes).buffer(M2.KERF / 2, join_style="mitre")


def nervura():
    """nervura de 4 mm (x = 0 encosta na diagonal), com fenda do parafuso e bolso da porca nas 2 pontas"""
    from shapely.geometry import box
    from shapely.ops import unary_union
    from lib.maquina import FURO_M3
    _, M4 = _mat()
    a0, a1 = NERV_AB
    g = unary_union([box(0, 0, NERV_L, H_IN), box(a0, -TAB_H, a1, 0.01), box(a0, H_IN - 0.01, a1, H_IN + TAB_H)])
    g = g.buffer(M4.KERF / 2, join_style="mitre")
    xc = NERV_L / 2
    pw, ph = M4.PORCA_M3
    furos = []
    for ponta, s in ((H_IN + TAB_H, -1), (-TAB_H, 1)):
        y1 = ponta + s * FENDA_L
        furos.append(box(xc - FURO_M3 / 2, min(ponta, y1) - 1, xc + FURO_M3 / 2, max(ponta, y1) + 1))
        yp = ponta + s * (TAB_H + PORCA_PROF)
        furos.append(box(xc - pw / 2, yp - ph / 2, xc + pw / 2, yp + ph / 2))
    return g.difference(unary_union(furos))


def _linha_meio():
    return recua(PLACA, ABA + T2 / 2)


def camada_fora():
    """camada de fora (lisa) do fundo/tampa: contorno + 4 furos M3"""
    from shapely.geometry import Polygon, Point
    from lib.maquina import FURO_M3
    M2, _ = _mat()
    g = Polygon(PLACA).buffer(M2.KERF / 2, join_style="mitre")
    for x, y in parafusos():
        g = g.difference(Point(x, y).buffer(FURO_M3 / 2, 24))
    return g


def camada_dentro():
    """camada de dentro do fundo/tampa: rasgos das paredes e das nervuras"""
    from shapely.geometry import Polygon, box
    from shapely import affinity
    M2, M4 = _mat()
    g = Polygon(PLACA_INT).buffer(M2.KERF / 2, join_style="mitre")
    meio = _linha_meio()
    n = len(meio)
    rasgos = []
    for i, (Lext, _) in enumerate(larguras_paredes()):
        a, b = meio[i], meio[(i + 1) % n]
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        tw = TAB_W if Lext > 30 else 8
        ln = tw - M2.KERF + TAB_CLR
        for c in _abas(Lext):
            r = box(c - ln / 2, -M2.SLOT_W / 2, c + ln / 2, M2.SLOT_W / 2)
            rasgos.append(affinity.translate(affinity.rotate(r, ang, origin=(0, 0)), cx, cy))
    a0, a1 = NERV_AB
    ln = (a1 - a0) - M2.KERF + TAB_CLR
    for m, v, u in nervuras():
        d = (a0 + a1) / 2
        cx, cy = m[0] + v[0] * d, m[1] + v[1] * d
        ang = math.degrees(math.atan2(v[1], v[0]))
        r = box(-ln / 2, -M4.RASGO_NO_2MM / 2, ln / 2, M4.RASGO_NO_2MM / 2)
        rasgos.append(affinity.translate(affinity.rotate(r, ang, origin=(0, 0)), cx, cy))
    for r in rasgos:
        g = g.difference(r)
    return g


def cortes():
    from lib.encaixes import empacota, svg, check
    from lib.maquina import MARGIN
    from shapely.ops import unary_union
    M2, M4 = _mat()
    os.makedirs(os.path.join(OUT, "corte"), exist_ok=True)
    # acrílico preto 2 mm: 2 camadas de fora, 2 de dentro, 8 paredes
    pecas2 = [camada_fora(), camada_fora(), camada_dentro(), camada_dentro()]
    pecas2 += [parede(L) for L, _ in larguras_paredes()]
    chapas = []
    resto = pecas2
    while resto:
        k = len(resto)
        while k and empacota(resto[:k], M2.SHEET) is None:
            k -= 1
        assert k, "peça não cabe na chapa"
        chapas.append(empacota(resto[:k], M2.SHEET))
        resto = resto[k:]
    for i, ch in enumerate(chapas, 1):
        nome = f"chapa_2mm_{i}.svg"
        check(nome, ch, M2.SHEET)
        svg(os.path.join(OUT, "corte", nome), ch, M2.SHEET, M2.SHEET)
    # acrílico 4 mm: 4 nervuras (cabe numa sobra)
    nv = empacota([nervura() for _ in range(4)], M4.SHEET)
    x1, y1 = unary_union(nv).bounds[2:]
    w, h = math.ceil(x1 + MARGIN), math.ceil(y1 + MARGIN)
    check("nervuras_4mm.svg", nv, max(w, h))
    svg(os.path.join(OUT, "corte", "nervuras_4mm.svg"), nv, w, h)
    print(f"acrílico 2 mm: {len(chapas)} chapa(s) de 40 x 40; acrílico 4 mm: nervuras em {w} x {h} mm")
    return chapas, nv


def main():
    print(f"caixa {W} x {D} x {H_TOT:.0f} mm; paredes {H_IN} mm de altura")
    nomes = ["frente", "diag", "direita", "diag", "trás", "diag", "esquerda", "diag"]
    for nm, (ext, inn) in zip(nomes, larguras_paredes()):
        print(f"  {nm:9s} face de fora {ext:6.1f} mm, face de dentro {inn:6.1f} mm")
    print("  parafusos M3 em", ", ".join(f"({x:.1f}, {y:.1f})" for x, y in parafusos()))
    previews()
    preview_nervura()
    cortes()


if __name__ == "__main__":
    main()

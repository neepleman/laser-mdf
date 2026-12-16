"""
Caixa padrão para projetos de eletrônica: retângulo com cantos chanfrados (octógono irregular),
toda em acrílico preto brilhante.

Estrutura "sanduíche":
  - fundo e tampa em acrílico 4 mm, sobrando ABA mm além das paredes;
  - 8 paredes de acrílico 2 mm (4 lados + 4 diagonais), com abas que entram em rasgos do fundo
    e da tampa; as quinas são chanfradas a 22,5° (cada canto vira 45°), lixadas com gabarito;
  - 4 colunas M3 (espaçadores ou barra roscada) por dentro, perto das diagonais, prendem a tampa.

Fase atual: MODELO (só imagens). Os arquivos de corte, o gabarito de chanfro e as réguas de
calibração do acrílico 4 mm vêm depois de aprovar o modelo.

Uso:  python3 projetos/caixa_eletronica/gerar.py
"""
import math
import os

# ------------------------------------------------------------------ parâmetros (mm)
W, D = 180, 140       # fundo/tampa: medida externa total da caixa
C = 15                # cateto do chanfro dos cantos (na placa); diagonal ~ C * 1,41
ABA = 3               # quanto fundo e tampa sobram além das paredes
T4 = 4.0              # fundo e tampa (acrílico 4 mm)
T2 = 2.0              # paredes (acrílico 2 mm)
H_IN = 70             # altura das paredes entre as placas (A CONFIRMAR); altura total = H_IN + 2*T4
COL_D = 6             # diâmetro de referência das colunas M3 (espaçador sextavado ~5,5)
COL_INSET = 10        # distância da coluna até a parede diagonal (por dentro)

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


def colunas():
    """centro das 4 colunas: na bissetriz de cada canto, COL_INSET para dentro da diagonal"""
    cx, cy = W / 2, D / 2
    pts = []
    n = len(PAREDE_INT)
    for i in (1, 3, 5, 7):                       # arestas diagonais do contorno interno
        a, b = PAREDE_INT[i], PAREDE_INT[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        vx, vy = cx - mx, cy - my
        L = math.hypot(vx, vy)
        pts.append((mx + vx / L * (COL_INSET + COL_D / 2), my + vy / L * (COL_INSET + COL_D / 2)))
    return pts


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
    grupos.append((prisma(PLACA, -explode * 0.4, T4 - explode * 0.4), preto, 1.0))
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
    # colunas M3
    for cx, cy in colunas():
        grupos.append((cilindro(cx, cy, COL_D / 2, T4, T4 + H_IN), (0.75, 0.75, 0.72), 1.0))
        if explode:
            grupos.append((cilindro(cx, cy, 2.75, T4 + H_IN + explode, T4 + H_IN + explode * 1.25 + T4 + 6),
                           (0.6, 0.6, 0.6), 1.0))
    # tampa
    grupos.append((prisma(PLACA, T4 + H_IN + explode, H_TOT + explode), preto, 1.0))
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
    ax.set_title("Vista explodida: fundo, 8 paredes, 4 colunas M3, tampa parafusada")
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
    for cx, cy in colunas():
        a1.add_patch(Circle((cx, cy), COL_D / 2, fc="#bbb", ec="#555"))
    a1.annotate("", (0, -8), (W, -8), arrowprops=dict(arrowstyle="<->"))
    a1.text(W / 2, -10, f"{W} mm", ha="center", va="top")
    a1.annotate("", (-8, 0), (-8, D), arrowprops=dict(arrowstyle="<->"))
    a1.text(-10, D / 2, f"{D} mm", ha="right", va="center", rotation=90)
    a1.text(W / 2, D / 2, f"fundo/tampa 4 mm (tracejado)\nparedes 2 mm (preto)\ncolunas M3 (cinza)\n"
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


def main():
    print(f"caixa {W} x {D} x {H_TOT:.0f} mm; paredes {H_IN} mm de altura")
    nomes = ["frente", "diag", "direita", "diag", "trás", "diag", "esquerda", "diag"]
    for nm, (ext, inn) in zip(nomes, larguras_paredes()):
        print(f"  {nm:9s} face de fora {ext:6.1f} mm, face de dentro {inn:6.1f} mm")
    print("  colunas M3 em", ", ".join(f"({x:.1f}, {y:.1f})" for x, y in colunas()))
    previews()


if __name__ == "__main__":
    main()

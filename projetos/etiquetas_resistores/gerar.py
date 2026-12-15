"""
Etiquetas para ziplock de resistores (acrílico 2 mm; serve também em MDF 3 mm).
Só corte de contorno e gravação, sem encaixes: não depende da calibração de rasgo.

A chapinha vai dentro do ziplock de 7 x 11,4 cm (10 cm do fundo até o zip); a aba passa pelo zip e fica para fora,
com o valor e as cores das faixas gravados. Série E12, de 1 Ω a 10 MΩ (85 valores).

Uso:
  python3 projetos/etiquetas_resistores/gerar.py              -> todas as chapas (chapas/chapa_01.svg ...)
  python3 projetos/etiquetas_resistores/gerar.py 4k7 10k 1M   -> sob_demanda.svg só com esses valores
     (notação: 4R7 = 4,7 Ω, 470 = 470 Ω, 4k7 = 4,7 kΩ, 1M = 1 MΩ; até 24 por chapa de 40 x 40)

Arquivo: vermelho = corte, preto preenchido = gravação, azul tracejado = contorno da chapa (não cortar).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from lib.maquina import MARGIN, GAP, ACRILICO2

SHEET = ACRILICO2.SHEET   # chapa de acrílico 40 x 40
from lib.encaixes import rounded, fillet_concave, texto, svg, check
from lib.resistores import valores_e12, formata, faixas, parse

from shapely.geometry import box
from shapely.ops import unary_union
from shapely import affinity

# ------------------------------------------------------------------ saquinho e chapinha (mm)
BAG_W, BAG_H = 70, 114   # ziplock: largura do zip x altura TOTAL (medido: 114; 100 do fundo até o zip)
ZIP_DESC = 12            # do topo do saquinho até o zip (medido: 12 mm)
ZIP_LARG = BAG_H - 100 - ZIP_DESC   # 2: largura da faixa do zip
SEAL = 3                 # solda lateral do saquinho

BODY_W = 45                             # largura do corpo (saquinho tem 70 - 2 x 3 de solda = 64 livres)
BODY_H = BAG_H - ZIP_DESC - ZIP_LARG - 3 - 3   # 94: 3 mm abaixo do zip e 3 mm do fundo
TAB_W = 30                              # largura da aba (passa pelo zip)
TAB_OUT = 8                             # quanto a aba aparece acima do saquinho (só o valor)
TAB_H = (ZIP_DESC + ZIP_LARG + 3) + TAB_OUT   # 25: da borda de cima do corpo até o topo da aba
VAL_H = 4.0                             # altura das maiúsculas do valor
COR_H = 1.8                             # altura das maiúsculas das cores (3 linhas empilhadas)
COR_LEAD = 2.8                          # distância entre as linhas das cores
R_CORNER = 3
R_JOIN = 2

OUT = os.path.dirname(os.path.abspath(__file__))


def corpo():
    body = box(0, TAB_H, BODY_W, TAB_H + BODY_H)
    x0 = (BODY_W - TAB_W) / 2
    tab = box(x0, 0, x0 + TAB_W, TAB_H + 1)
    return fillet_concave(rounded(unary_union([body, tab]), R_CORNER), R_JOIN)


def posiciona(g, x, base, w, alinha="centro"):
    """coloca o texto com a linha de base em y=base, reduzindo só se passar da largura w"""
    bx0, _, bx1, _ = g.bounds
    k = min(1.0, w / (bx1 - bx0))
    g = affinity.scale(g, k, k, origin=(0, 0))          # origem = início da linha de base
    bx0, _, bx1, _ = g.bounds
    dx = x - bx0 if alinha == "esquerda" else x + (w - (bx1 - bx0)) / 2 - bx0
    return affinity.translate(g, dx, base)


def gravacao(v):
    """valor na parte da aba que fica para fora; as 3 cores empilhadas embaixo,
    entre o topo do saquinho e o zip (lidas através do plástico)"""
    x0 = (BODY_W - TAB_W) / 2 + 1.5
    w = TAB_W - 3
    val = posiciona(texto(formata(v), VAL_H), x0, (TAB_OUT + VAL_H) / 2, w)
    topo = TAB_OUT + 1.5                               # 1,5 mm abaixo do topo do saquinho
    linhas = [posiciona(texto(c, COR_H), x0, topo + COR_H + i * COR_LEAD, w)
              for i, c in enumerate(faixas(v).split())]
    fim = topo + 2 * COR_LEAD + COR_H
    assert fim <= TAB_OUT + ZIP_DESC - 1.5, "as cores invadem a linha do zip"
    return unary_union([val] + linhas)


COLS = int((SHEET - 2 * MARGIN + GAP) // (BODY_W + GAP))
ROWS = int((SHEET - 2 * MARGIN + GAP) // (TAB_H + BODY_H + GAP))
POR_CHAPA = COLS * ROWS


def chapa(vals, nome):
    cut, eng = [], []
    cols, rows = COLS, ROWS
    assert len(vals) <= cols * rows, f"no máximo {cols * rows} etiquetas por chapa"
    base = corpo()
    for i, v in enumerate(vals):
        dx = MARGIN + (i % cols) * (BODY_W + GAP)
        dy = MARGIN + (i // cols) * (TAB_H + BODY_H + GAP)
        cut.append(affinity.translate(base, dx, dy))
        eng.append(affinity.translate(gravacao(v), dx, dy))
    check(nome, cut, SHEET)
    return cut, eng


def main():
    args = sys.argv[1:]
    per = POR_CHAPA
    if args:
        vals = [parse(a) for a in args]
        cut, eng = chapa(vals, "sob_demanda")
        svg(os.path.join(OUT, "sob_demanda.svg"), cut, SHEET, SHEET, engrave=eng)
        print("valores:", ", ".join(formata(v) for v in vals))
        return
    vals = valores_e12()
    os.makedirs(os.path.join(OUT, "chapas"), exist_ok=True)
    sheets = []
    for k in range(0, len(vals), per):
        nome = f"chapa_{k // per + 1:02d}"
        cut, eng = chapa(vals[k:k + per], nome)
        svg(os.path.join(OUT, "chapas", nome + ".svg"), cut, SHEET, SHEET, engrave=eng)
        sheets.append((nome, vals[k:k + per]))
    with open(os.path.join(OUT, "chapas", "INDICE.md"), "w") as f:
        f.write("# Índice das chapas\n\n| Chapa | Valores |\n|---|---|\n")
        for nome, vs in sheets:
            f.write(f"| `{nome}.svg` | {', '.join(formata(v) for v in vs)} |\n")
    print(f"{len(vals)} etiquetas em {len(sheets)} chapas")
    previews(vals)


def previews(vals):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Rectangle
    from lib.encaixes import rings

    def draw(ax, g, **kw):
        for r in rings(g):
            ax.add_patch(MP(list(r.coords), closed=True, **kw))

    # etiqueta no saquinho
    fig, ax = plt.subplots(figsize=(5, 7))
    bx = (BODY_W - BAG_W) / 2
    top = TAB_OUT
    draw(ax, corpo(), fc="#e8d3a8", ec="#6b4f2a", lw=1)
    v = 4700
    g = gravacao(v)
    polys = g.geoms if hasattr(g, "geoms") else [g]
    for p in polys:
        ax.add_patch(MP(list(p.exterior.coords), closed=True, fc="#3b2a17", ec="none"))
        for r in p.interiors:
            ax.add_patch(MP(list(r.coords), closed=True, fc="#e8d3a8", ec="none"))
    ax.add_patch(Rectangle((bx, top), BAG_W, BAG_H, fc="#9ec5e8", ec="#4a7fae", alpha=0.25, lw=1))
    ax.add_patch(Rectangle((bx, top + ZIP_DESC), BAG_W, ZIP_LARG, fc="#7a3fb0", ec="none", alpha=0.8))
    ax.text(bx + BAG_W + 2, top + ZIP_DESC + ZIP_LARG / 2, "zip", va="center", color="#7a3fb0", fontsize=8)
    ax.text(bx + BAG_W + 2, top + 2, "topo do\nsaquinho", va="top", color="#4a7fae", fontsize=8)
    ax.set_xlim(bx - 5, bx + BAG_W + 20); ax.set_ylim(top + BAG_H + 5, -5); ax.set_aspect("equal")
    ax.set_title(f"Etiqueta {BODY_W}×{TAB_H + BODY_H} mm no ziplock {BAG_W}×{BAG_H}", fontsize=10)
    ax.grid(alpha=0.2)
    fig.savefig(os.path.join(OUT, "preview_etiqueta.png"), dpi=130, bbox_inches="tight")
    plt.close(fig)

    # primeira chapa
    cut, eng = chapa(vals[:POR_CHAPA], "preview")
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_patch(Rectangle((0, 0), SHEET, SHEET, fc="#f3e6cc", ec="#999", ls="--"))
    for c in cut:
        draw(ax, c, fc="none", ec="r", lw=0.6)
    for e in eng:
        for p in (e.geoms if hasattr(e, "geoms") else [e]):
            ax.add_patch(MP(list(p.exterior.coords), closed=True, fc="k", ec="none"))
            for r in p.interiors:
                ax.add_patch(MP(list(r.coords), closed=True, fc="#f3e6cc", ec="none"))
    ax.set_xlim(-5, SHEET + 5); ax.set_ylim(SHEET + 5, -5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"chapa_01 ({SHEET // 10} × {SHEET // 10} cm, {POR_CHAPA} etiquetas)")
    fig.savefig(os.path.join(OUT, "preview_chapa.png"), dpi=130, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()

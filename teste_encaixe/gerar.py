"""
Régua de calibração: rasgos com larguras DESENHADAS de 2,2 a 2,9 mm.
Enfie a borda de uma sobra do mesmo MDF em cada rasgo; o mais justo que entra com pressão
de dedo é o SLOT_W. Atualize lib/maquina.py e maquina.md.

Uso:  python3 teste_encaixe/gerar.py   [larg_inicial]   [material]
      padrão: SLOT_W - 0,3, sem nome (teste_encaixe.svg)
      ex.:  python3 teste_encaixe/gerar.py 1.6 acrilico2   -> teste_encaixe_acrilico2.svg (1,6 a 2,3 mm)
Os números são gravados (preto preenchido), então saem na peça.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from shapely.geometry import box
from shapely import affinity
from shapely.ops import unary_union
from lib.maquina import SLOT_W, MARGIN
from lib.encaixes import rounded, svg, texto

start = float(sys.argv[1]) if len(sys.argv) > 1 else round(SLOT_W - 0.3, 2)
nome = sys.argv[2] if len(sys.argv) > 2 else ""
WIDTHS = [round(start + 0.1 * k, 2) for k in range(8)]
w, h = 8 + 12 * len(WIDTHS), 30
piece = rounded(box(0, 0, w, h), 3)
for k, wd in enumerate(WIDTHS):
    x = 8 + 12 * k
    piece = piece.difference(box(x, 8, x + wd, 22))
piece = affinity.translate(piece, MARGIN, MARGIN)
labels = []
for k, wd in enumerate(WIDTHS):
    t = texto(f"{wd:.1f}".replace(".", ","), 2.5)
    bx0, _, bx1, _ = t.bounds
    labels.append(affinity.translate(t, 8 + 12 * k + wd / 2 - (bx0 + bx1) / 2 + MARGIN, 27 + MARGIN))
if nome:
    t = texto(nome, 2.5)
    labels.append(affinity.translate(t, 3 + MARGIN - t.bounds[0], 5.5 + MARGIN))
fname = f"teste_encaixe_{nome}.svg" if nome else "teste_encaixe.svg"
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), fname)
svg(out, [piece], w + 2 * MARGIN, h + 2 * MARGIN, engrave=[unary_union(labels)])
print(f"{out}: rasgos de {WIDTHS[0]:.1f} a {WIDTHS[-1]:.1f} mm")

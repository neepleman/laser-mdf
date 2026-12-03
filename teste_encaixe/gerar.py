"""
Régua de calibração: rasgos com larguras DESENHADAS de 2,2 a 2,9 mm.
Enfie a borda de uma sobra do mesmo MDF em cada rasgo; o mais justo que entra com pressão
de dedo é o SLOT_W. Atualize lib/maquina.py e maquina.md.

Uso:  python3 teste_encaixe/gerar.py   [larg_inicial]   (padrão: SLOT_W - 0,3)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from shapely.geometry import box
from shapely import affinity
from lib.maquina import SLOT_W, MARGIN, REF_COLOR
from lib.encaixes import rounded, svg

start = float(sys.argv[1]) if len(sys.argv) > 1 else round(SLOT_W - 0.3, 2)
WIDTHS = [round(start + 0.1 * k, 2) for k in range(8)]
w, h = 8 + 12 * len(WIDTHS), 30
piece = rounded(box(0, 0, w, h), 3)
for k, wd in enumerate(WIDTHS):
    x = 8 + 12 * k
    piece = piece.difference(box(x, 8, x + wd, 22))
piece = affinity.translate(piece, MARGIN, MARGIN)
txt = "\n".join(f'  <text x="{8 + 12 * k + wd / 2 + MARGIN:.2f}" y="{27 + MARGIN}" font-size="3.5" '
                f'text-anchor="middle" font-family="Arial" fill="{REF_COLOR}">{wd:.1f}</text>'
                for k, wd in enumerate(WIDTHS))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "teste_encaixe.svg")
svg(out, [piece], w + 2 * MARGIN, h + 2 * MARGIN, txt + "\n")
print(f"{out}: rasgos de {WIDTHS[0]:.1f} a {WIDTHS[-1]:.1f} mm")

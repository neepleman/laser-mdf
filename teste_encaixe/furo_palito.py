"""
Régua de calibração para palito de dente (madeira, ~2 mm): furos redondos de diâmetro DESENHADO
de 1,4 a 2,1 mm. Empurre um palito em cada furo: o menor em que ele entra apertado sem rachar
o MDF é o PALITO_FURO. Atualize lib/maquina.py e maquina.md.

Uso:  python3 teste_encaixe/furo_palito.py   [diam_inicial]   (padrão: 1,4)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from shapely.geometry import box, Point
from shapely import affinity
from lib.maquina import MARGIN, REF_COLOR
from lib.encaixes import rounded, svg

start = float(sys.argv[1]) if len(sys.argv) > 1 else 1.4
DIAMS = [round(start + 0.1 * k, 2) for k in range(8)]
w, h = 8 + 10 * len(DIAMS), 22
piece = rounded(box(0, 0, w, h), 3)
for k, d in enumerate(DIAMS):
    piece = piece.difference(Point(9 + 10 * k, 9).buffer(d / 2, quad_segs=16))
piece = affinity.translate(piece, MARGIN, MARGIN)
txt = "\n".join(f'  <text x="{9 + 10 * k + MARGIN:.2f}" y="{18.5 + MARGIN}" font-size="3" '
                f'text-anchor="middle" font-family="Arial" fill="{REF_COLOR}">{d:.1f}</text>'
                for k, d in enumerate(DIAMS))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "furo_palito.svg")
svg(out, [piece], w + 2 * MARGIN, h + 2 * MARGIN, txt + "\n")
print(f"{out}: furos de {DIAMS[0]:.1f} a {DIAMS[-1]:.1f} mm")

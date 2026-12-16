"""
Réguas de calibração para a caixa de eletrônica (acrílico preto 2 mm + nervuras de acrílico 4 mm).

teste_acrilico2_preto.svg  (cortar no acrílico PRETO 2 mm)
  - rasgos de 1,4 a 1,9 mm para a aba de 2 mm das paredes: enfie a borda de uma sobra do
    acrílico preto 2 mm; o mais justo que entra com pressão de dedo é o SLOT_W do ACRILICO2_PRETO.
  - rasgos de 3,3 a 4,0 mm para a aba da nervura de 4 mm: use a aba da régua de 4 mm abaixo;
    o mais justo é o ACRILICO4.RASGO_NO_2MM.
  - furos de 2,8 / 3,0 / 3,2 mm: o menor em que o parafuso M3 passa livre é o FURO_M3.

teste_acrilico4.svg  (cortar no acrílico 4 mm)
  - 8 "T" (fenda do parafuso + bolso da porca), bolso de 5,1 x 2,0 até 5,8 x 2,7 mm (desenhado).
    O número gravado é a largura do bolso; a altura acompanha (largura - 3,1).
    Escolha o que segura a porca M3 sem ela cair e sem forçar: ACRILICO4.PORCA_M3.
  - 1 aba de 14 x 1,8 mm embaixo, para o teste do rasgo de nervura na régua de 2 mm.

Atualize lib/maquina.py e o histórico em maquina.md.
Uso:  python3 teste_encaixe/teste_caixa_eletronica.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from shapely.geometry import box, Point
from shapely.ops import unary_union
from shapely import affinity
from lib.maquina import MARGIN, FURO_M3, ACRILICO4
from lib.encaixes import rounded, svg, texto

OUT = os.path.dirname(os.path.abspath(__file__))


def rotulo(txt, cx, base, h=2.5):
    t = texto(txt, h)
    x0, _, x1, _ = t.bounds
    return affinity.translate(t, cx - (x0 + x1) / 2, base)


def num(v):
    return f"{v:.1f}".replace(".", ",")


# ------------------------------------------------------------------ régua 2 mm (preto)
PAREDE = [round(1.4 + 0.1 * i, 2) for i in range(6)]
NERV = [round(3.3 + 0.1 * i, 2) for i in range(8)]
FUROS = [2.8, 3.0, 3.2]
passo = 13
w = 8 + passo * len(NERV)
h = 62
g = rounded(box(0, 0, w, h), 3)
eng = []
# linha 1 (y-baixo no SVG): rasgos das paredes, 10 mm de comprimento
for i, s in enumerate(PAREDE):
    x = 8 + passo * i + 3
    g = g.difference(box(x - s / 2, 6, x + s / 2, 16))
    eng.append(rotulo(num(s), x, 21))
# furos M3
for i, d in enumerate(FUROS):
    x = 8 + passo * (len(PAREDE) + 0.5 * i) + 4
    g = g.difference(Point(x, 11).buffer(d / 2, 24))
    eng.append(rotulo(num(d), x, 21, 2.0))
# linha 2: rasgos da nervura (14 mm de comprimento)
for i, s in enumerate(NERV):
    x = 8 + passo * i + 3
    g = g.difference(box(x - s / 2, 28, x + s / 2, 42))
    eng.append(rotulo(num(s), x, 47))
eng.append(rotulo("preto 2 mm: paredes / furo M3 / nervura 4 mm", w / 2, 57, 2.6))
g = affinity.translate(g, MARGIN, MARGIN)
eng = [affinity.translate(e, MARGIN, MARGIN) for e in eng]
svg(os.path.join(OUT, "teste_acrilico2_preto.svg"), [g], w + 2 * MARGIN, h + 2 * MARGIN, engrave=[unary_union(eng)])
print(f"teste_acrilico2_preto.svg: {w:.0f} x {h} mm")

# ------------------------------------------------------------------ régua 4 mm
LARG = [round(5.1 + 0.1 * i, 2) for i in range(8)]
passo = 12
w = 8 + passo * len(LARG)
h = 34
ab0, ab1 = w / 2 - 7, w / 2 + 7
g = unary_union([box(0, 0, w, h), box(ab0, h - 0.01, ab1, h + 1.8)])      # aba 14 x 1,8 embaixo
g = g.buffer(ACRILICO4.KERF / 2, join_style="mitre")
eng = []
for i, pw in enumerate(LARG):
    x = 4 + passo * i + passo / 2
    ph = round(pw - 3.1, 2)
    g = g.difference(box(x - FURO_M3 / 2, -1, x + FURO_M3 / 2, 15))      # fenda do parafuso
    yp = 1.8 + 7                                                         # mesma posição da caixa
    g = g.difference(box(x - pw / 2, yp - ph / 2, x + pw / 2, yp + ph / 2))
    eng.append(rotulo(num(pw), x, 21))
eng.append(rotulo("4 mm: bolso da porca M3", w / 2, 28, 2.6))
g = affinity.translate(g, MARGIN, MARGIN)
eng = [affinity.translate(e, MARGIN, MARGIN) for e in eng]
svg(os.path.join(OUT, "teste_acrilico4.svg"), [g], w + 2 * MARGIN, h + 1.8 + 2 * MARGIN, engrave=[unary_union(eng)])
print(f"teste_acrilico4.svg: {w:.0f} x {h + 1.8:.0f} mm")

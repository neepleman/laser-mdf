"""
Teste de encaixe de DEDOS (caixas). A compensação dos dedos é calibrada à parte do rasgo:
o kerf que sai da régua de rasgos não deu certo nos dedos.

Gera pares de pecinhas com 5 dedos de 10 mm (como nas caixas), cada par com uma compensação
diferente (KERF_DEDO), gravada nas duas peças. Encaixe cada par em L (como o canto da caixa)
e escolha o que fecha justo, com pressão de dedo, sem forçar nem ficar bambo.
Atualize KERF_DEDO no perfil do material em lib/maquina.py e o histórico em maquina.md.

Quanto MAIOR o número, mais apertado (os dedos são desenhados mais largos).

Uso:  python3 teste_encaixe/teste_dedos.py [material] [inicial] [passo]
      padrão: acrilico2, de 0,00 a 0,33 de 0,03 em 0,03 -> teste_dedos_acrilico2.svg
      (no acrílico 2 mm, 0,40 ficou apertado: os dentes não entraram)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from shapely import affinity
from lib import maquina
from lib.maquina import MARGIN, GAP
from lib.encaixes import painel_dedos, svg, texto, check

nome = sys.argv[1] if len(sys.argv) > 1 else "acrilico2"
MAT = {"acrilico2": maquina.ACRILICO2, "mdf3": maquina.MDF3}[nome]
inicial = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
passo = float(sys.argv[3]) if len(sys.argv) > 3 else 0.03
N = 12
VALORES = [round(inicial + passo * i, 3) for i in range(N)]

W, H, NDEDOS = 50, 16, 5          # 5 dedos de 10 mm
T = MAT.T
POR_LINHA = 2                     # pares por linha

cortes, grav = [], []
for i, k in enumerate(VALORES):
    lin, col = divmod(i, POR_LINHA)
    y = MARGIN + lin * (H + GAP)
    rot = f"{k:.2f}".replace(".", ",")
    for lado, par in enumerate((True, False)):
        x = MARGIN + (col * 2 + lado) * (W + GAP)
        p = painel_dedos(W, H, T, k, [(NDEDOS, par), None, None, None])
        cortes.append(affinity.translate(p, x, y))
        t = texto(rot, 4)
        bx0, by0, bx1, by1 = t.bounds
        grav.append(affinity.translate(t, x + W / 2 - (bx0 + bx1) / 2, y + T + (H - T) / 2 + 2))
larg = MARGIN * 2 + POR_LINHA * 2 * (W + GAP) - GAP
alt = MARGIN * 2 + (N // POR_LINHA) * (H + GAP) - GAP
check("teste_dedos", cortes, max(larg, alt))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"teste_dedos_{nome}.svg")
svg(out, cortes, larg, alt, engrave=grav)
print(f"{out}: {MAT.nome}, compensação de {VALORES[0]:.2f} a {VALORES[-1]:.2f} mm "
      f"({larg:.0f} x {alt:.0f} mm; atual {MAT.KERF_DEDO})")

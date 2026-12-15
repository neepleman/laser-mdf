"""Série E12 e código de cores de resistores (compartilhado entre etiquetas e caixa)."""
import math
import re

SERIE = [10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82]
CORES = ["preto", "marrom", "vermelho", "laranja", "amarelo", "verde", "azul", "violeta", "cinza", "branco"]
MULT = {-2: "prata", -1: "ouro", **{i: c for i, c in enumerate(CORES)}}


def valores_e12():
    vals = [m * 10 ** e / 10 for e in range(0, 7) for m in SERIE]     # 1,0 Ω ... 8,2 MΩ
    return vals + [10e6]


def formata(v):
    for lim, esc, un in ((1e6, 1e6, "MΩ"), (1e3, 1e3, "kΩ"), (0, 1, "Ω")):
        if v >= lim:
            n = v / esc
            s = f"{n:.0f}" if abs(n - round(n)) < 1e-9 else f"{n:.1f}".replace(".", ",")
            return f"{s} {un}"


def faixas(v):
    e = math.floor(math.log10(v) + 1e-9)
    m = round(v / 10 ** (e - 1))           # 2 algarismos significativos
    return f"{CORES[m // 10]} {CORES[m % 10]} {MULT[e - 1]}"


def parse(txt):
    t = txt.strip().upper().replace(",", ".")
    m = re.fullmatch(r"(\d+)([RKM])(\d*)", t)
    if m:
        mult = {"R": 1, "K": 1e3, "M": 1e6}[m[2]]
        return float(f"{m[1]}.{m[3] or 0}") * mult
    return float(t)


def decada(v):
    """Expoente da década: 4,7 kΩ -> 3."""
    return math.floor(math.log10(v) + 1e-9)

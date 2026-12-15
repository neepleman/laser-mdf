"""
Funções reutilizáveis para projetos de corte a laser: arredondamento, nesting, conferência e SVG.
Unidades em mm. Geometria com shapely.
"""
from shapely.geometry import MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity

from functools import reduce

from .maquina import (T, KERF, SLOT_W, SLOT_CLR, SHEET, MARGIN, GAP,
                      CUT_COLOR, REF_COLOR, ENGRAVE_COLOR, STROKE)

RES = 12   # segmentos por quarto de círculo nos arredondamentos


def rounded(poly, r):
    """Arredonda cantos convexos e côncavos com raio r.
    Atenção: some com partes mais finas que 2*r."""
    kw = dict(quad_segs=RES, join_style="round")
    poly = poly.buffer(r, **kw).buffer(-r, **kw)      # côncavos
    return poly.buffer(-r, **kw).buffer(r, **kw)      # convexos


def fillet_concave(poly, r):
    """Arredonda só os cantos côncavos (junções), sem apagar partes finas."""
    kw = dict(quad_segs=RES, join_style="round")
    return poly.buffer(r, **kw).buffer(-r, **kw)


def slot_len(tab_len):
    """comprimento DESENHADO do rasgo que recebe uma aba de tab_len (já compensa o kerf)"""
    return tab_len - KERF + SLOT_CLR


def tab_len(length):
    """comprimento DESENHADO de uma aba com comprimento final `length`"""
    return length + KERF


def slot_rect(cx, cy, length, horizontal=True):
    """rasgo para chapa de espessura T, centrado em (cx, cy), recebendo aba de comprimento `length`"""
    ln = slot_len(length)
    if horizontal:
        return box(cx - ln / 2, cy - SLOT_W / 2, cx + ln / 2, cy + SLOT_W / 2)
    return box(cx - SLOT_W / 2, cy - ln / 2, cx + SLOT_W / 2, cy + ln / 2)


def at(geom, x, y, rot=0):
    """gira (graus) e posiciona a peça com o canto inferior esquerdo da caixa em (x, y)"""
    g = affinity.rotate(geom, rot, origin="centroid") if rot else geom
    minx, miny, _, _ = g.bounds
    return affinity.translate(g, x - minx, y - miny)


def rings(geom):
    if geom.is_empty:
        return
    if hasattr(geom, "geoms"):
        for g in geom.geoms:
            if g.geom_type in ("Polygon", "MultiPolygon"):
                yield from rings(g)
        return
    polys = [geom]
    for p in polys:
        yield p.exterior
        yield from p.interiors


def texto(txt, altura, bold=True):
    """Texto convertido em contornos (shapely, mm), com a altura das maiúsculas = `altura`,
    canto inferior esquerdo da linha de base em (0, 0), eixo y para baixo (como no SVG).
    Não depende de fonte instalada na máquina do laser."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    from shapely.geometry import Polygon
    fp = FontProperties(family="DejaVu Sans", weight="bold" if bold else "normal")
    ref = TextPath((0, 0), "H", size=100, prop=fp).get_extents().height
    tp = TextPath((0, 0), txt, size=100 * altura / ref, prop=fp)
    polys = [Polygon(p) for p in tp.to_polygons() if len(p) >= 3]
    polys = [p.buffer(0) for p in polys if p.area > 1e-6]
    if not polys:
        return Polygon()
    g = reduce(lambda a, b: a.symmetric_difference(b), polys)   # regra par/ímpar: furos das letras
    return affinity.scale(g, 1, -1, origin=(0, 0))


def svg(path, geoms, w=SHEET, h=SHEET, extra="", engrave=()):
    """Grava o SVG de corte (mm). `engrave` = geometrias preenchidas para gravação.
    `extra` = SVG cru adicional."""
    paths = []
    for g in engrave:
        d = " ".join("M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in r.coords) + " Z" for r in rings(g))
        if d:
            paths.append(f'  <path d="{d}" fill="{ENGRAVE_COLOR}" fill-rule="evenodd" stroke="none"/>')
    for g in geoms:
        for r in rings(g):
            pts = list(r.coords)
            paths.append('  <path d="M ' + " L ".join(f"{x:.3f},{y:.3f}" for x, y in pts) +
                         f' Z" fill="none" stroke="{CUT_COLOR}" stroke-width="{STROKE}"/>')
    with open(path, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n'
                f'  <rect x="0" y="0" width="{w}" height="{h}" fill="none" stroke="{REF_COLOR}" '
                f'stroke-width="{STROKE}" stroke-dasharray="2,2"/>\n' + "\n".join(paths) + "\n" + extra + "</svg>\n")


def check(name, geoms, sheet=SHEET):
    """confere margem da chapa e distância entre peças"""
    u = unary_union(geoms)
    x0, y0, x1, y1 = u.bounds
    ok = x0 >= MARGIN - 1e-6 and y0 >= MARGIN - 1e-6 and x1 <= sheet - MARGIN + 1e-6 and y1 <= sheet - MARGIN + 1e-6
    for i, g in enumerate(geoms):
        for h in geoms[i + 1:]:
            ok &= g.distance(h) >= GAP - 0.01
    print(f"{name}: ocupa {x1 - x0:.1f} x {y1 - y0:.1f} mm -> {'OK' if ok else 'PROBLEMA'}")
    assert ok, name


# ------------------------------------------------------------------ caixa com dedos
def n_dedos(comprimento, dedo=10):
    """número ímpar de segmentos (~`dedo` mm cada)"""
    n = max(3, int(round(comprimento / dedo)))
    return n if n % 2 else n + 1


def painel_dedos(w, h, T, kerf, arestas):
    """Painel w x h (x para a direita, y para cima) com dedos de profundidade T.
    arestas = [baixo, direita, cima, esquerda], cada uma None (lisa) ou (n, par):
      n = nº de segmentos (ímpar), par = True fica com os segmentos pares (0, 2, ...).
    O lado oposto do encaixe usa o mesmo n e a paridade contrária.
    Cada dedo é desenhado kerf/2 mais largo de cada lado, para encaixar justo depois do corte."""
    from shapely.geometry import box as _box
    j = [a is not None for a in arestas]
    x0, x1 = (T if j[3] else 0), w - (T if j[1] else 0)
    y0, y1 = (T if j[0] else 0), h - (T if j[2] else 0)
    partes = [_box(x0, y0, x1, y1)]
    for e, a in enumerate(arestas):
        if a is None:
            continue
        n, par = a
        horiz = e in (0, 2)
        a0, a1 = (x0, x1) if horiz else (y0, y1)
        seg = (a1 - a0) / n
        for i in range(n):
            if (i % 2 == 0) != par:
                continue
            s0 = max(a0, a0 + i * seg - kerf / 2)
            s1 = min(a1, a0 + (i + 1) * seg + kerf / 2)
            if e == 0:
                partes.append(_box(s0, 0, s1, T + 0.01))
            elif e == 2:
                partes.append(_box(s0, h - T - 0.01, s1, h))
            elif e == 3:
                partes.append(_box(0, s0, T + 0.01, s1))
            else:
                partes.append(_box(w - T - 0.01, s0, w, s1))
    return unary_union(partes)


def empacota(pecas, sheet=SHEET):
    """Empacotamento simples em prateleiras. pecas = lista de geometrias, ou de pares
    (corte, gravação) para a gravação acompanhar a peça (gravação pode ser None).
    Tenta cada peça deitada ou em pé. Devolve a lista posicionada no mesmo formato, ou None."""
    from shapely import affinity as _af
    util = sheet - 2 * MARGIN

    def par(p):
        return p if isinstance(p, tuple) else (p, None)

    def move(p, x, y):
        g, e = p
        minx, miny = g.bounds[:2]
        return (_af.translate(g, x - minx, y - miny),
                None if e is None else _af.translate(e, x - minx, y - miny))

    def gira(p):
        g, e = p
        c = g.centroid
        return (_af.rotate(g, 90, origin=c), None if e is None else _af.rotate(e, 90, origin=c))

    ordem = sorted(pecas, key=lambda p: -max(par(p)[0].bounds[2] - par(p)[0].bounds[0],
                                             par(p)[0].bounds[3] - par(p)[0].bounds[1]))
    x, y, alt, out = MARGIN, MARGIN, 0, []
    for p in ordem:
        tupla = isinstance(p, tuple)
        opcoes = [par(p), gira(par(p))]
        colocado = None
        for op in opcoes:
            bw, bh = op[0].bounds[2] - op[0].bounds[0], op[0].bounds[3] - op[0].bounds[1]
            if x + bw <= MARGIN + util and y + bh <= MARGIN + util:
                colocado = move(op, x, y); x += bw + GAP; alt = max(alt, bh)
                break
        if colocado is None:
            x, y, alt = MARGIN, y + alt + GAP, 0
            for op in opcoes:
                bw, bh = op[0].bounds[2] - op[0].bounds[0], op[0].bounds[3] - op[0].bounds[1]
                if bw <= util and y + bh <= MARGIN + util:
                    colocado = move(op, x, y); x += bw + GAP; alt = bh
                    break
        if colocado is None:
            return None
        out.append(colocado if tupla else colocado[0])
    return out

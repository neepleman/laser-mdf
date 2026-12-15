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


def check(name, geoms):
    """confere margem da chapa e distância entre peças"""
    u = unary_union(geoms)
    x0, y0, x1, y1 = u.bounds
    ok = x0 >= MARGIN - 1e-6 and y0 >= MARGIN - 1e-6 and x1 <= SHEET - MARGIN + 1e-6 and y1 <= SHEET - MARGIN + 1e-6
    for i, g in enumerate(geoms):
        for h in geoms[i + 1:]:
            ok &= g.distance(h) >= GAP - 0.01
    print(f"{name}: ocupa {x1 - x0:.1f} x {y1 - y0:.1f} mm -> {'OK' if ok else 'PROBLEMA'}")
    assert ok, name

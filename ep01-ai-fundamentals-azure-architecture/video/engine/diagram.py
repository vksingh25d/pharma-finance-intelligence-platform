"""One diagram spec -> animated HTML (video), static PNG, and editable draw.io XML with Azure icons."""

from __future__ import annotations

import base64
import math
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

ICON_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"
NODE_W, BOX = 170, 96

# Azure-aligned colour coding used in every episode.
COLORS = {"user": "#50e6ff", "app": "#3aa0ff", "llm": "#a78bfa", "agent": "#ff7ab8", "data": "#5ad48a",
          "security": "#ffb900", "monitor": "#ff8c42", "ml": "#00c2b2"}


@dataclass
class Group:
    id: str
    label: str
    x: int
    y: int
    w: int
    h: int
    kind: str
    step: int = 0


@dataclass
class Node:
    id: str
    label: str
    icon: str  # icon file stem in assets/icons, or a short text/emoji prefixed with "txt:"
    x: int
    y: int
    step: int = 0
    sub: str = ""
    d: float = 0.0


@dataclass
class Edge:
    src: str
    dst: str
    step: int = 0
    label: str = ""
    kind: str = "app"
    d: float = 0.3
    via: list[tuple[int, int]] = field(default_factory=list)  # elbow waypoints (diagram coordinates)


@dataclass
class Diagram:
    name: str
    title: str
    w: int
    h: int
    groups: list[Group] = field(default_factory=list)
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)


def _icon_uri(stem: str) -> str:
    return (ICON_DIR / f"{stem}.svg").as_uri()


def _center(n: Node) -> tuple[float, float]:
    return n.x + NODE_W / 2, n.y + BOX / 2


LABEL_H = 64


def _clip(cx, cy, tx, ty):
    """Point where the ray from a node centre towards (tx, ty) leaves the node's icon + label area."""
    dx, dy = tx - cx, ty - cy
    half_w, top, bottom = BOX / 2 + 8, BOX / 2 + 8, BOX / 2 + LABEL_H
    kx = half_w / abs(dx) if dx else math.inf
    ky = (bottom if dy > 0 else top) / abs(dy) if dy else math.inf
    k = min(kx, ky)
    return cx + dx * k, cy + dy * k


def _route(e: Edge, nodes: dict) -> list[tuple[float, float]]:
    (sx, sy), (tx, ty) = _center(nodes[e.src]), _center(nodes[e.dst])
    first, last = (e.via[0] if e.via else (tx, ty)), (e.via[-1] if e.via else (sx, sy))
    return [_clip(sx, sy, *first), *e.via, _clip(tx, ty, *last)]


def to_html(dg: Diagram, step_offset: int = 0, scale: float = 1.0) -> str:
    from video.engine.components import rv
    nodes = {n.id: n for n in dg.nodes}
    parts = []
    for g in dg.groups:
        c = COLORS[g.kind]
        parts.append(rv(g.step + step_offset, escape(g.label), anim="fadeIn", cls="grp",
                        style=f"left:{g.x}px;top:{g.y}px;width:{g.w}px;height:{g.h}px;border-color:{c}99;"
                              f"color:{c};background:{c}12"))
    defs = "".join(f'<marker id="m-{k}" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="18" refX="14" refY="9" '
                   f'orient="auto"><path d="M0,1 L17,9 L0,17 z" fill="{v}"/></marker>'
                   for k, v in COLORS.items())
    paths = []
    for e in dg.edges:
        pts = _route(e, nodes)
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) + 2
        c = COLORS[e.kind]
        d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
        paths.append(f'<path class="e" data-step="{e.step + step_offset}" d="{d}" '
                     f'stroke="{c}" marker-end="url(#m-{e.kind})" style="--len:{length:.0f};--d:{e.d}s"/>')
        if e.label:
            (x1, y1), (x2, y2) = pts[0], pts[1]
            paths.append(f'<text data-step="{e.step + step_offset}" class="" style="--a:fadeIn;--d:{e.d + .6}s" '
                         f'x="{(x1 + x2) / 2 - 30:.0f}" y="{(y1 + y2) / 2 - 12:.0f}">{escape(e.label)}</text>')
    svg = f'<svg width="{dg.w}" height="{dg.h}"><defs>{defs}</defs>{"".join(paths)}</svg>'
    for n in dg.nodes:
        box = (f'<div class="box txt">{n.icon[4:]}</div>' if n.icon.startswith("txt:")
               else f'<div class="box"><img src="{_icon_uri(n.icon)}"></div>')
        sub = f"<small>{escape(n.sub)}</small>" if n.sub else ""
        parts.append(rv(n.step + step_offset, f"{box}{escape(n.label)}{sub}", anim="pop", d=n.d, cls="node",
                        style=f"left:{n.x}px;top:{n.y}px"))
    return (f'<div class="dg" style="width:{dg.w}px;height:{dg.h}px;transform:scale({scale});'
            f'transform-origin:0 0">{"".join(parts[:len(dg.groups)])}{svg}{"".join(parts[len(dg.groups):])}</div>')


def to_drawio(dg: Diagram) -> str:
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>',
             f'<mxCell id="title" value="{escape(dg.title)}" style="text;html=1;fontSize=22;fontStyle=1;'
             f'fontColor=#FFFFFF;align=left;" vertex="1" parent="1"><mxGeometry x="0" y="-50" width="{dg.w}" '
             f'height="40" as="geometry"/></mxCell>']
    for g in dg.groups:
        c = COLORS[g.kind]
        cells.append(f'<mxCell id="g_{g.id}" value="{escape(g.label.upper())}" style="rounded=1;arcSize=4;'
                     f'whiteSpace=wrap;html=1;dashed=1;strokeWidth=2;strokeColor={c};fillColor={c};opacity=100;'
                     f'fillOpacity=8;fontColor={c};verticalAlign=top;align=left;spacingLeft=12;spacingTop=6;'
                     f'fontStyle=1;fontSize=13;" vertex="1" parent="1"><mxGeometry x="{g.x}" y="{g.y}" '
                     f'width="{g.w}" height="{g.h}" as="geometry"/></mxCell>')
    for n in dg.nodes:
        label = escape(n.label) + (f"&lt;br&gt;&lt;font style=&quot;font-size:10px&quot; color=&quot;#9FB3D9&quot;"
                                   f"&gt;{escape(n.sub)}&lt;/font&gt;" if n.sub else "")
        if n.icon.startswith("txt:"):
            style = ("rounded=1;arcSize=20;whiteSpace=wrap;html=1;fillColor=#0078D4;strokeColor=#50E6FF;"
                     "fontColor=#FFFFFF;fontSize=26;verticalLabelPosition=bottom;verticalAlign=top;")
            cells.append(f'<mxCell id="n_{n.id}" value="" style="{style}" vertex="1" parent="1"><mxGeometry '
                         f'x="{n.x + 37}" y="{n.y + 16}" width="64" height="64" as="geometry"/></mxCell>')
            cells.append(f'<mxCell id="t_{n.id}" value="{label}" style="text;html=1;align=center;fontStyle=1;'
                         f'fontColor=#FFFFFF;fontSize=12;" vertex="1" parent="1"><mxGeometry x="{n.x}" '
                         f'y="{n.y + 84}" width="{NODE_W}" height="36" as="geometry"/></mxCell>')
            continue
        data = base64.b64encode((ICON_DIR / f"{n.icon}.svg").read_bytes()).decode()
        style = (f"shape=image;html=1;verticalLabelPosition=bottom;verticalAlign=top;aspect=fixed;imageAspect=0;"
                 f"image=data:image/svg+xml,{data};fontColor=#FFFFFF;fontStyle=1;fontSize=12;")
        cells.append(f'<mxCell id="n_{n.id}" value="{label}" style="{style}" vertex="1" parent="1"><mxGeometry '
                     f'x="{n.x + 53}" y="{n.y + 16}" width="64" height="64" as="geometry"/></mxCell>')
    for i, e in enumerate(dg.edges):
        c = COLORS[e.kind]
        pts = ('<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in e.via) + "</Array>"
               if e.via else "")
        cells.append(f'<mxCell id="e{i}" value="{escape(e.label)}" style="endArrow=block;endFill=1;html=1;'
                     f'strokeColor={c};strokeWidth=2;fontColor=#FFFFFF;labelBackgroundColor=#081229;fontSize=11;" '
                     f'edge="1" parent="1" source="n_{e.src}" target="n_{e.dst}"><mxGeometry relative="1" '
                     f'as="geometry">{pts}</mxGeometry></mxCell>')
    return (f'<mxfile host="drawio"><diagram name="{escape(dg.name)}" id="{escape(dg.name)}">'
            f'<mxGraphModel dx="{dg.w}" dy="{dg.h}" grid="1" gridSize="10" page="1" pageWidth="{dg.w + 100}" '
            f'pageHeight="{dg.h + 100}" background="#081229" math="0" shadow="0"><root>{"".join(cells)}</root>'
            f'</mxGraphModel></diagram></mxfile>')


@dataclass
class Sequence:
    name: str
    title: str
    actors: list[tuple[str, str, str]]  # id, label, colour kind
    messages: list[tuple[str, str, str, int, bool]]  # src, dst, label, step, is_return
    w: int = 1640
    gap: int = 64
    actor_step: int = 0


def seq_html(sq: Sequence, step_offset: int = 0) -> str:
    from video.engine.components import rv
    n = len(sq.actors)
    xs = {a[0]: 110 + i * (sq.w - 220) / (n - 1) for i, a in enumerate(sq.actors)}
    h = 110 + sq.gap * (len(sq.messages) + 1)
    out = []
    for i, (aid, label, kind) in enumerate(sq.actors):
        c = COLORS[kind]
        out.append(rv(sq.actor_step + step_offset, label, anim="pop", d=0.1 * i, cls="actor",
                      style=f"left:{xs[aid] - 110:.0f}px;top:0;border-color:{c};background:{c}22;color:#fff"))
        out.append(rv(sq.actor_step + step_offset, "", anim="fadeIn", d=0.1 * i + .3, cls="life",
                      style=f"left:{xs[aid]:.0f}px;top:70px;height:{h - 70}px"))
    for i, (src, dst, label, step, ret) in enumerate(sq.messages):
        x1, x2 = xs[src], xs[dst]
        left, width = min(x1, x2), abs(x2 - x1)
        cls = "msg " + ("ret " if ret else "") + ("r" if x2 > x1 else "l")
        out.append(rv(step + step_offset, f"<span><em>{i + 1}</em>{escape(label)}</span>", anim="slideL" if x2 > x1
                      else "slideR", cls=cls, style=f"left:{left:.0f}px;width:{width:.0f}px;top:{140 + i * sq.gap}px"))
    return f'<div class="seq" style="position:relative;width:{sq.w}px;height:{h}px">{"".join(out)}</div>'


def seq_drawio(sq: Sequence) -> str:
    n = len(sq.actors)
    xs = {a[0]: 110 + i * (sq.w - 220) / (n - 1) for i, a in enumerate(sq.actors)}
    bottom = 110 + sq.gap * (len(sq.messages) + 1)
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    for aid, label, kind in sq.actors:
        c = COLORS[kind]
        cells.append(f'<mxCell id="a_{aid}" value="{escape(label)}" style="rounded=1;whiteSpace=wrap;html=1;'
                     f'fillColor={c};fillOpacity=20;strokeColor={c};fontColor=#FFFFFF;fontStyle=1;" vertex="1" '
                     f'parent="1"><mxGeometry x="{xs[aid] - 100:.0f}" y="0" width="200" height="56" '
                     f'as="geometry"/></mxCell>')
        cells.append(f'<mxCell id="l_{aid}" style="endArrow=none;dashed=1;html=1;strokeColor=#9FB3D9;" edge="1" '
                     f'parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{xs[aid]:.0f}" y="56" '
                     f'as="sourcePoint"/><mxPoint x="{xs[aid]:.0f}" y="{bottom}" as="targetPoint"/></mxGeometry>'
                     f'</mxCell>')
    for i, (src, dst, label, _step, ret) in enumerate(sq.messages):
        y = 140 + i * sq.gap
        style = ("endArrow=open;dashed=1;strokeColor=#5AD48A;" if ret else "endArrow=block;strokeColor=#50E6FF;")
        cells.append(f'<mxCell id="m{i}" value="{i + 1}. {escape(label)}" style="{style}html=1;strokeWidth=2;'
                     f'fontColor=#FFFFFF;labelBackgroundColor=#081229;verticalAlign=bottom;" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry"><mxPoint x="{xs[src]:.0f}" y="{y}" as="sourcePoint"/>'
                     f'<mxPoint x="{xs[dst]:.0f}" y="{y}" as="targetPoint"/></mxGeometry></mxCell>')
    return (f'<mxfile host="drawio"><diagram name="{escape(sq.name)}" id="{escape(sq.name)}"><mxGraphModel '
            f'grid="1" gridSize="10" page="1" pageWidth="{sq.w + 100}" pageHeight="{bottom + 100}" '
            f'background="#081229"><root>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')

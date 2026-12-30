"""Export diagram scenes as editable Draw.io files and rendered PNGs."""
import os
from xml.sax.saxutils import escape

from scenes_ep2 import SCENES

OUT = "build/diagrams"
os.makedirs(OUT, exist_ok=True)


def hexc(c):
    return "#%02x%02x%02x" % c


def drawio(spec):
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    for nid, (x, y, w, h, title, sub, color) in spec["nodes"].items():
        label = escape(f"<b>{title}</b><br><font style='font-size:11px'>{sub}</font>", {'"': "&quot;"})
        style = (f"rounded=1;whiteSpace=wrap;html=1;fillColor=#13284f;strokeColor={hexc(color)};strokeWidth=3;"
                 "fontColor=#ffffff;fontSize=14;arcSize=14;")
        cells.append(f'<mxCell id="{nid}" value="{label}" style="{style}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    for k, (a, b, lab) in enumerate(spec["edges"]):
        style = "edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;strokeColor=#5aafff;strokeWidth=3;fontColor=#00cdff;endArrow=block;"
        cells.append(f'<mxCell id="e{k}" value="{escape(lab)}" style="{style}" edge="1" parent="1" source="{a}" target="{b}">'
                     '<mxGeometry relative="1" as="geometry"/></mxCell>')
    return ('<mxfile host="app.diagrams.net"><diagram name="{}">'
            '<mxGraphModel dx="1600" dy="900" grid="1" gridSize="10" background="#050c1e" pageWidth="1920" pageHeight="1080">'
            '<root>{}</root></mxGraphModel></diagram></mxfile>').format(escape(spec["title"]), "".join(cells))


for i, s in enumerate(SCENES):
    if s["type"] == "diagram":
        name = s["title"].lower().replace(" ", "_").replace("/", "_")
        open(f"{OUT}/{name}.drawio", "w").write(drawio(s))
        print(i, f"{OUT}/{name}.drawio")

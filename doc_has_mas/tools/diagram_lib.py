#!/usr/bin/env python3
"""Minimal diagram model that emits both an editable draw.io file and an SVG preview.

Each diagram is a list of nodes (rectangles, ellipses, text) and edges (polylines with
optional arrow heads). Coordinates are in draw.io pixels, so the .drawio file and the SVG
have the same geometry.
"""
from xml.sax.saxutils import escape

PALETTE = {
    "top":   ("#dae8fc", "#6c8ebf"),
    "core":  ("#d5e8d4", "#82b366"),
    "mem":   ("#fff2cc", "#d6b656"),
    "sec":   ("#f8cecc", "#b85450"),
    "ctrl":  ("#e1d5e7", "#9673a6"),
    "ext":   ("#f5f5f5", "#666666"),
    "frame": ("none",    "#333333"),
    "state": ("#dae8fc", "#6c8ebf"),
    "init":  ("#d5e8d4", "#82b366"),
}


class Diagram:
    def __init__(self, name, width, height):
        self.name, self.w, self.h = name, width, height
        self.nodes, self.edges = [], []

    def box(self, nid, x, y, w, h, label, kind="core", shape="rect", font=12, bold=False,
            dashed=False, valign="middle"):
        self.nodes.append(dict(id=nid, x=x, y=y, w=w, h=h, label=label, kind=kind, shape=shape,
                               font=font, bold=bold, dashed=dashed, valign=valign))
        return nid

    def text(self, nid, x, y, w, h, label, font=11, bold=False, align="center"):
        self.nodes.append(dict(id=nid, x=x, y=y, w=w, h=h, label=label, kind=None, shape="text",
                               font=font, bold=bold, dashed=False, valign="middle", align=align))

    def line(self, pts, label="", arrow=True, dashed=False, color="#333333", width=1.2,
             both=False, label_at=None):
        self.edges.append(dict(pts=pts, label=label, arrow=arrow, dashed=dashed, color=color,
                               width=width, both=both, label_at=label_at))

    # ------------------------------------------------------------------ draw.io
    def to_drawio(self):
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
        for n in self.nodes:
            if n["shape"] == "text":
                style = (f"text;html=1;align={n.get('align', 'center')};verticalAlign=middle;"
                         f"whiteSpace=wrap;fontSize={n['font']};"
                         + ("fontStyle=1;" if n["bold"] else ""))
            else:
                fill, stroke = PALETTE[n["kind"]]
                shp = "ellipse;" if n["shape"] == "ellipse" else "rounded=1;arcSize=8;"
                style = (f"{shp}whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
                         f"fontSize={n['font']};verticalAlign={n['valign']};"
                         + ("fontStyle=1;" if n["bold"] else "")
                         + ("dashed=1;" if n["dashed"] else ""))
            val = escape(n["label"]).replace("\n", "&lt;br&gt;")
            cells.append(
                f'<mxCell id="{n["id"]}" value="{val}" style="{style}" vertex="1" parent="1">'
                f'<mxGeometry x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" '
                f'as="geometry"/></mxCell>')
        for i, e in enumerate(self.edges):
            (sx, sy), (tx, ty) = e["pts"][0], e["pts"][-1]
            style = (f"endArrow={'block' if e['arrow'] else 'none'};endFill=1;"
                     f"startArrow={'block' if e['both'] else 'none'};startFill=1;html=1;"
                     f"strokeColor={e['color']};strokeWidth={e['width']};fontSize=10;"
                     + ("dashed=1;" if e["dashed"] else "") + "rounded=0;")
            pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in e["pts"][1:-1])
            val = escape(e["label"]).replace("\n", "&lt;br&gt;")
            cells.append(
                f'<mxCell id="e{i}" value="{val}" style="{style}" edge="1" parent="1">'
                f'<mxGeometry relative="1" as="geometry">'
                f'<mxPoint x="{sx}" y="{sy}" as="sourcePoint"/>'
                f'<mxPoint x="{tx}" y="{ty}" as="targetPoint"/>'
                f'<Array as="points">{pts}</Array></mxGeometry></mxCell>')
        return ('<mxfile host="generator"><diagram name="{0}" id="{0}">'
                '<mxGraphModel dx="0" dy="0" grid="1" gridSize="10" page="1" pageWidth="{1}" '
                'pageHeight="{2}"><root>{3}</root></mxGraphModel></diagram></mxfile>\n'
                ).format(escape(self.name), self.w, self.h, "".join(cells))

    # ------------------------------------------------------------------ SVG
    def to_svg(self):
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
             f'viewBox="0 0 {self.w} {self.h}" font-family="Helvetica, Arial, sans-serif">',
             '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
             'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
             'fill="#333"/></marker></defs>',
             f'<rect width="{self.w}" height="{self.h}" fill="white"/>']
        frames = [n for n in self.nodes if n["kind"] == "frame"]
        others = [n for n in self.nodes if n["kind"] != "frame"]
        for n in frames + others:
            if n["shape"] != "text":
                fill, stroke = PALETTE[n["kind"]]
                dash = ' stroke-dasharray="6 4"' if n["dashed"] else ""
                if n["shape"] == "ellipse":
                    o.append(f'<ellipse cx="{n["x"] + n["w"] / 2}" cy="{n["y"] + n["h"] / 2}" '
                             f'rx="{n["w"] / 2}" ry="{n["h"] / 2}" fill="{fill}" '
                             f'stroke="{stroke}" stroke-width="1.3"{dash}/>')
                else:
                    o.append(f'<rect x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" '
                             f'height="{n["h"]}" rx="5" fill="{fill}" stroke="{stroke}" '
                             f'stroke-width="1.3"{dash}/>')
        for e in self.edges:
            d = " ".join(f"{x},{y}" for x, y in e["pts"])
            dash = ' stroke-dasharray="5 4"' if e["dashed"] else ""
            mk = ' marker-end="url(#a)"' if e["arrow"] else ""
            mk += ' marker-start="url(#a)"' if e["both"] else ""
            o.append(f'<polyline points="{d}" fill="none" stroke="{e["color"]}" '
                     f'stroke-width="{e["width"]}"{dash}{mk}/>')
            if e["label"]:
                if e["label_at"]:
                    lx, ly = e["label_at"]
                else:
                    i = (len(e["pts"]) - 1) // 2
                    (x1, y1), (x2, y2) = e["pts"][i], e["pts"][i + 1]
                    lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
                lines = e["label"].split("\n")
                bw = max(len(s) for s in lines) * 5.6 + 6
                bh = 12 * len(lines) + 2
                o.append(f'<rect x="{lx - bw / 2}" y="{ly - bh / 2}" width="{bw}" '
                         f'height="{bh}" fill="white" opacity="0.9"/>')
                for k, s in enumerate(lines):
                    yy = ly - bh / 2 + 11 + 12 * k
                    o.append(f'<text x="{lx}" y="{yy}" font-size="10" text-anchor="middle" '
                             f'fill="#222">{escape(s)}</text>')
        for n in frames + others:
            lines = n["label"].split("\n")
            fs, lh = n["font"], n["font"] * 1.25
            align = n.get("align", "center")
            anchor = {"center": "middle", "left": "start", "right": "end"}[align]
            tx = {"middle": n["x"] + n["w"] / 2, "start": n["x"] + 4,
                  "end": n["x"] + n["w"] - 4}[anchor]
            if n["valign"] == "top":
                y0 = n["y"] + fs + 4
            else:
                y0 = n["y"] + n["h"] / 2 - lh * (len(lines) - 1) / 2 + fs * 0.35
            for k, s in enumerate(lines):
                b = ' font-weight="bold"' if (n["bold"] or (k == 0 and len(lines) > 1
                                                             and n["shape"] != "text")) else ""
                o.append(f'<text x="{tx}" y="{y0 + k * lh}" font-size="{fs}" '
                         f'text-anchor="{anchor}"{b} fill="#111">{escape(s)}</text>')
        o.append("</svg>")
        return "\n".join(o)

#!/usr/bin/env python3
"""Small builder for monochrome hardware block diagrams in draw.io format.

Conventions (kept deliberately plain, black on white):
  block  - combinational logic / sub-module: white box, black border
  reg    - flip-flop / register stage: light-grey box
  mem    - RAM / storage array: white box, double-weight border
  mux    - multiplexer: trapezoid
  frame  - module boundary: no fill, thin border, title at top-left
  opt    - optional (parameter-dependent) logic: dashed border
  ellipse- FSM state
Edges are polylines with explicit way-points (no auto-routing), so the PNG rendered by the
draw.io viewer engine matches the authored geometry exactly.
"""
from xml.sax.saxutils import escape

BASE = "html=1;whiteSpace=wrap;fontFamily=Helvetica;fontColor=#000000;"
KIND = {
    "block":  "rounded=0;fillColor=#FFFFFF;strokeColor=#000000;",
    "reg":    "rounded=0;fillColor=#E6E6E6;strokeColor=#000000;",
    "mem":    "rounded=0;fillColor=#FFFFFF;strokeColor=#000000;strokeWidth=2;",
    "frame":  "rounded=0;fillColor=none;strokeColor=#000000;align=left;spacingLeft=6;",
    "group":  "rounded=0;fillColor=#F7F7F7;strokeColor=#808080;align=left;spacingLeft=6;",
    "note":   "rounded=0;fillColor=#FFFFFF;strokeColor=#808080;align=left;spacingLeft=6;",
    "state":  "ellipse;fillColor=#FFFFFF;strokeColor=#000000;",
    "init":   "ellipse;fillColor=#E6E6E6;strokeColor=#000000;strokeWidth=2;",
    "mux":    "shape=trapezoid;perimeter=trapezoidPerimeter;fixedSize=1;size=12;"
              "direction=south;fillColor=#FFFFFF;strokeColor=#000000;",
    "muxv":   "shape=trapezoid;perimeter=trapezoidPerimeter;fixedSize=1;size=12;"
              "direction=east;fillColor=#FFFFFF;strokeColor=#000000;",
    "circle": "ellipse;fillColor=#FFFFFF;strokeColor=#000000;",
    "text":   "text;strokeColor=none;fillColor=none;",
}
# Backwards-compatible aliases used by older diagram definitions.
ALIAS = {"top": "block", "core": "block", "ctrl": "block", "sec": "block", "ext": "note"}


class Diagram:
    def __init__(self, name, width, height):
        self.name, self.w, self.h = name, width, height
        self.cells, self.n = [], 0

    def _id(self, prefix):
        self.n += 1
        return f"{prefix}{self.n}"

    def box(self, nid, x, y, w, h, label, kind="block", shape=None, font=11, bold=False,
            dashed=False, valign="middle", align=None):
        kind = ALIAS.get(kind, kind)
        if shape == "ellipse" and kind not in ("state", "init"):
            kind = "state"
        style = BASE + KIND[kind] + f"fontSize={font};verticalAlign={valign};"
        if bold:
            style += "fontStyle=1;"
        if dashed:
            style += "dashed=1;"
        if align:
            style += f"align={align};"
        val = escape(label).replace("\n", "<br>")
        self.cells.append(
            f'<mxCell id="{escape(nid)}" value="{escape(val)}" style="{style}" vertex="1" '
            f'parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>'
            f'</mxCell>')
        return nid

    def frame(self, nid, x, y, w, h, title, font=12, kind="frame"):
        return self.box(nid, x, y, w, h, title, kind, font=font, bold=True, valign="top")

    def text(self, nid, x, y, w, h, label, font=10, bold=False, align="center", italic=False):
        style = (BASE + KIND["text"] + f"fontSize={font};align={align};verticalAlign=middle;"
                 "labelBackgroundColor=#FFFFFF;")
        fs = (1 if bold else 0) | (2 if italic else 0)
        if fs:
            style += f"fontStyle={fs};"
        val = escape(label).replace("\n", "<br>")
        self.cells.append(
            f'<mxCell id="{escape(nid or self._id("t"))}" value="{escape(val)}" style="{style}" '
            f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" '
            f'as="geometry"/></mxCell>')

    def line(self, pts, label="", arrow=True, dashed=False, color="#000000", width=1,
             both=False, label_at=None, bus=None):
        """Polyline through pts. bus='32' draws a width tick label near the start."""
        eid = self._id("e")
        style = (f"endArrow={'block' if arrow else 'none'};endFill=1;endSize=5;"
                 f"startArrow={'block' if both else 'none'};startFill=1;startSize=5;"
                 f"html=1;rounded=0;edgeStyle=none;strokeColor={color};strokeWidth={width};"
                 f"fontSize=9;fontFamily=Helvetica;labelBackgroundColor=#FFFFFF;jumpStyle=arc;jumpSize=8;")
        if dashed:
            style += "dashed=1;"
        (sx, sy), (tx, ty) = pts[0], pts[-1]
        mid = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts[1:-1])
        edge_label = "" if label_at else label
        self.cells.append(
            f'<mxCell id="{eid}" value="{escape(escape(edge_label))}" style="{style}" edge="1" '
            f'parent="1"><mxGeometry relative="1" as="geometry">'
            f'<mxPoint x="{sx}" y="{sy}" as="sourcePoint"/>'
            f'<mxPoint x="{tx}" y="{ty}" as="targetPoint"/>'
            f'<Array as="points">{mid}</Array></mxGeometry></mxCell>')
        if label and label_at:
            lx, ly = label_at
            w = max(len(s) for s in label.split("\n")) * 6 + 8
            h = 13 * len(label.split("\n")) + 2
            self.text(None, lx - w / 2, ly - h / 2, w, h, label, font=9)
        if bus:
            x1, y1 = pts[0]
            x2, y2 = pts[1]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if y1 == y2:
                self.line([(mx - 4, my + 5), (mx + 4, my - 5)], arrow=False)
                self.text(None, mx - 15, my - 16, 30, 11, str(bus), font=8)
            else:
                self.line([(mx - 5, my - 4), (mx + 5, my + 4)], arrow=False)
                self.text(None, mx + 4, my - 6, 30, 11, str(bus), font=8, align="left")

    def to_drawio(self):
        body = '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(self.cells)
        return ('<mxfile host="ibex-mas-generator"><diagram name="{0}" id="{1}">'
                '<mxGraphModel dx="0" dy="0" grid="1" gridSize="10" guides="1" page="1" '
                'pageWidth="{2}" pageHeight="{3}" background="#FFFFFF"><root>{4}</root>'
                '</mxGraphModel></diagram></mxfile>\n'
                ).format(escape(self.name), escape(self.name.replace(" ", "_")), self.w,
                         self.h, body)

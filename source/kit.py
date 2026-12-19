"""Rendering helpers shared by every board: node SVG markup, wires, defs and the node stylesheet.
Colors come from one CSS custom property per node (--c); every shade, tint, text color and shadow is derived from it."""
from __future__ import annotations

import json
import math
from pathlib import Path

SRC = Path(__file__).parent
SHAPES = json.loads((SRC / "shapes.json").read_text())

PALETTE = {
    "coral": "#FF6B5E", "orange": "#FF9640", "amber": "#FFC23D", "lime": "#8CCB3E", "mint": "#2CC79B",
    "cyan": "#1DB8D3", "sky": "#3D9DF5", "royal": "#5468FF", "violet": "#8E5CF7", "pink": "#F0569D",
}

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800'
         '&family=Figtree:ital,wght@0,400..800;1,400..800&display=block" rel="stylesheet">')

# finish -> where the label sits: on the node color (auto ink) or on the canvas (theme ink)
LABEL_ON = {"solid": "c", "orb": "c", "gap": "c", "window": "canvas", "line": "canvas", "glass": "canvas", "split": "canvas"}

NODE_CSS = r"""
.nd{position:absolute;overflow:visible;
  --rim:color-mix(in oklab,var(--c),#0b0d1a 30%);
  --deep:color-mix(in oklab,var(--c),#0b0d1a 58%);
  --soft:color-mix(in oklab,var(--c) 22%,transparent);
  --ink-auto:oklch(from var(--c) clamp(0.27,(0.735 - l)*1000,0.995) calc(clamp(0,(l - 0.735)*1000,1)*c*0.75) h);
  filter:var(--nd-shadow);}
.nd path{vector-effect:none}
.nd .b{fill:var(--c);stroke:var(--rim);stroke-width:2;stroke-linejoin:round}
.nd .lit{fill:url(#g-lit)}
.nd .shd{fill:url(#g-shade)}
.nd .hi{fill:#fff;opacity:.58}
.nd .lo{fill:#000;opacity:.16}
.nd .eye{fill:#fff;opacity:.95}
.nd .lbl{font:650 16px/1 Figtree,sans-serif;letter-spacing:-.01em;text-anchor:middle;dominant-baseline:central;fill:var(--ink-auto)}
.nd .lbl.on-canvas{fill:var(--canvas-ink)}
.nd .sel{fill:none;stroke:var(--sel,#fff);stroke-width:2.2}
.nd .face{fill:color-mix(in oklab,var(--c),#fff 24%)}
.nd .stitch{fill:none;stroke:#fff;stroke-opacity:.6;stroke-width:1.6;stroke-dasharray:5 5;stroke-linecap:round}
/* finishes */
.nd.f-orb .b{fill:var(--c)}
.nd.f-orb .lit{fill:url(#g-orb)}
.nd.f-glass .b{fill:color-mix(in oklab,var(--c) var(--glass,26%),transparent);stroke:var(--c);stroke-width:3}
.nd.f-glass .lit{fill:url(#g-glass)}
.nd.f-glass .hi{opacity:.92}
.nd.f-glass .lo{fill:#fff;opacity:.38}
.nd.f-split .b{fill:color-mix(in oklab,var(--c) var(--glass,20%),transparent);stroke:var(--c);stroke-width:3}
.nd.f-split .face{fill:var(--c)}
.nd.f-split .lit{fill:url(#g-glass)}
.nd.f-split .hi{opacity:.9}
.nd.f-split .lo{fill:#fff;opacity:.32}
.nd.f-line .b{stroke:var(--rim);stroke-width:1.6}
.nd.f-hex .face{fill:color-mix(in oklab,var(--c),#fff 20%)}
.nd.f-folder .face{fill:color-mix(in oklab,var(--c),#fff 30%)}
/* states */
.nd.is-muted{filter:none;opacity:.42}
.nd.is-muted .b,.nd.is-muted .face{fill:color-mix(in oklab,var(--c) 30%,#9aa3b5)}
"""

DEFS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<linearGradient id="g-lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".30"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="g-shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".14"/></linearGradient>
<linearGradient id="g-glass" x1="0" y1="0" x2="0.25" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".38" stop-color="#fff" stop-opacity=".10"/><stop offset=".39" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="g-orb" cx=".36" cy=".3" r=".78"><stop offset="0" stop-color="#fff" stop-opacity=".62"/><stop offset=".3" stop-color="#fff" stop-opacity=".16"/><stop offset=".62" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".26"/></radialGradient>
</defs></svg>"""


def finish_class(v):
    f = v["finish"]
    extra = {"hex": " f-hex", "folder": " f-folder"}.get(v["name"], "")
    return f"f-{f}{extra}"


def node(key, x, y, color, label=None, scale=1.0, cls="", selected=False, style="", show_label=True, eye=True):
    """Absolutely positioned inline SVG for one node; (x, y) = top-left of the node box in canvas px."""
    v = SHAPES[key]
    W, H, P = v["W"], v["H"], v["pad"]
    vb = f"{-P} {-P} {W + 2 * P} {H + 2 * P}"
    w, h = (W + 2 * P) * scale, (H + 2 * P) * scale
    left, top = x - P * scale, y - P * scale
    parts = []
    if selected:
        parts.append(f'<path class="sel" d="{v["sel"]}"/>')
    parts.append(f'<path class="b" fill-rule="evenodd" d="{v["body"]}"/>')
    if v["finish"] in ("split",) and "face" in v:
        parts.append(f'<path class="face" d="{v["face"]}"/>')
    elif "face" in v:
        parts.append(f'<path class="face" d="{v["face"]}"/>')
    parts.append(f'<path class="lit" fill-rule="evenodd" d="{v["body"]}"/>')
    if v["finish"] not in ("glass", "split", "orb"):
        parts.append(f'<path class="shd" fill-rule="evenodd" d="{v["body"]}"/>')
    parts.append(f'<path class="hi" d="{v["hi"]}"/>')
    parts.append(f'<path class="lo" d="{v["lo"]}"/>')
    if "stitch" in v:
        parts.append(f'<path class="stitch" d="{v["stitch"]}"/>')
    if eye:
        for px, py in v["plugs"]:
            parts.append(f'<circle class="eye" cx="{px + 3:.1f}" cy="{py:.1f}" r="3.6"/>')
    if show_label:
        text = v["label"] if label is None else label
        if text:
            lx, ly = v["label_xy"]
            on = "" if LABEL_ON[v["finish"]] == "c" else " on-canvas"
            parts.append(f'<text class="lbl{on}" x="{lx:.1f}" y="{ly:.1f}">{text}</text>')
    st = f"left:{left:.1f}px;top:{top:.1f}px;--c:{color};{style}"
    return (f'<svg class="nd {finish_class(v)} {cls}" data-shape="{v["name"]}" viewBox="{vb}" width="{w:.1f}" height="{h:.1f}" '
            f'style="{st}">' + "".join(parts) + "</svg>")


def port(key, x, y, kind, i=0, scale=1.0):
    v = SHAPES[key]
    px, py = v["ins" if kind == "in" else "outs"][i]
    return x + px * scale, y + py * scale


def plug_centre(key, x, y, i=0, scale=1.0):
    v = SHAPES[key]
    px, py = v["plugs"][i]
    return x + px * scale, y + py * scale


def wire_path(x1, y1, x2, y2, bend=0.5, start_inside=0.0):
    dx = max(60.0, abs(x2 - x1) * bend)
    return f"M{x1 - start_inside:.1f} {y1:.1f}C{x1 + dx:.1f} {y1:.1f} {x2 - dx:.1f} {y2:.1f} {x2:.1f} {y2:.1f}"


def bezier_point(x1, y1, x2, y2, t, bend=0.5):
    dx = max(60.0, abs(x2 - x1) * bend)
    p0, p1, p2, p3 = (x1, y1), (x1 + dx, y1), (x2 - dx, y2), (x2, y2)
    mt = 1 - t
    bx = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
    by = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
    return bx, by


class Graph:
    """Nodes placed on a canvas plus the wires between their ports."""

    def __init__(self, scale=1.0):
        self.s = scale
        self.nodes = {}
        self.wires = []

    def add(self, nid, key, x, y, color, **kw):
        self.nodes[nid] = dict(key=key, x=x, y=y, color=color, kw=kw)
        return self

    def link(self, a, b, out_i=0, in_i=0, **kw):
        self.wires.append(dict(a=a, b=b, o=out_i, i=in_i, kw=kw))
        return self

    def endpoints(self, w):
        A, B = self.nodes[w["a"]], self.nodes[w["b"]]
        x1, y1 = port(A["key"], A["x"], A["y"], "out", w["o"], self.s)
        x2, y2 = port(B["key"], B["x"], B["y"], "in", w["i"], self.s)
        return x1, y1, x2, y2, A["color"], B["color"]

    def wires_svg(self, width, height, theme="light", pulses=True, jack=True, extra=""):
        s = self.s
        defs, under, over, jacks = [], [], [], []
        for k, w in enumerate(self.wires):
            x1, y1, x2, y2, c1, c2 = self.endpoints(w)
            gid = f"w{k}-{id(self) % 9999}"
            defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1:.1f}" y1="0" x2="{x2:.1f}" y2="0">'
                        f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')
            d = wire_path(x1, y1, x2, y2, start_inside=6 * s)
            dash = w["kw"].get("dash")
            sw = 4.6 * s
            if theme == "dark":
                under.append(f'<path d="{d}" fill="none" stroke="url(#{gid})" stroke-width="{sw * 3.0:.1f}" stroke-opacity=".2" stroke-linecap="round"/>')
            else:
                under.append(f'<path d="{d}" fill="none" stroke="url(#{gid})" stroke-width="{sw * 2.6:.1f}" stroke-opacity=".12" stroke-linecap="round"/>')
            da = f' stroke-dasharray="{dash}"' if dash else ""
            over.append(f'<path d="{d}" fill="none" stroke="url(#{gid})" stroke-width="{sw:.1f}" stroke-linecap="round"{da}/>')
            if jack:
                ring = "var(--canvas)"
                jacks.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{7.2 * s:.1f}" fill="{c2}" stroke="{ring}" stroke-width="{2.4 * s:.1f}"/>'
                             f'<circle cx="{x2 - 1.6 * s:.1f}" cy="{y2 - 1.8 * s:.1f}" r="{2.2 * s:.1f}" fill="#fff" fill-opacity=".75"/>')
            if pulses and w["kw"].get("pulse") is not None:
                t = w["kw"]["pulse"]
                bx, by = bezier_point(x1 - 6 * s, y1, x2, y2, t)
                col = c1 if t < .5 else c2
                over.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{7.5 * s:.1f}" fill="{col}" fill-opacity=".28"/>'
                            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{3.6 * s:.1f}" fill="#fff"/>')
        return (f'<svg class="wires" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
                f'style="position:absolute;left:0;top:0;overflow:visible"><defs>{"".join(defs)}</defs>'
                + "".join(under) + "".join(over) + "".join(jacks) + extra + "</svg>")

    def nodes_html(self):
        out = []
        for nid, n in self.nodes.items():
            out.append(node(n["key"], n["x"], n["y"], n["color"], scale=self.s, **n["kw"]))
        return "".join(out)


def page(body, width, height, css="", title="SNAP node shapes"):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>{FONTS}
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{width}px;height:{height}px;overflow:hidden}}
body{{font-family:Figtree,sans-serif;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}}
{NODE_CSS}
{css}
</style></head><body>{DEFS}{body}</body></html>"""

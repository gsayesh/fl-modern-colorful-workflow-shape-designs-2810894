"""Hand-over SVGs of every shape and port variant (from shapes.json).

    python3 export_svg.py

svg/web/<shape>-<in>x<out>.svg   colours come from ONE value: change --c on the root element (browsers / the app)
svg/flat/<shape>-<in>x<out>.svg  the same artwork with every colour resolved to plain hex (Illustrator, Figma, Inkscape)
Port anchors (canvas units, origin = top-left of the node box) are stored on the root: data-inputs / data-outputs.
"""
import json
import math
from pathlib import Path

SRC = Path(__file__).parent
SHAPES = json.loads((SRC / "shapes.json").read_text())
OUT = SRC / "svg"

PALETTE = {
    "coral": "#FF6B5E", "orange": "#FF9640", "amber": "#FFC23D", "lime": "#8CCB3E", "mint": "#2CC79B",
    "cyan": "#1DB8D3", "sky": "#3D9DF5", "royal": "#5468FF", "violet": "#8E5CF7", "pink": "#F0569D",
}
COLOR = {"card": "coral", "ticket": "amber", "chamfer": "lime", "leaf": "violet", "window": "sky", "hex": "mint",
         "chevron": "royal", "folder": "orange", "diamond": "pink", "arch": "cyan", "pill": "pink", "oval": "royal",
         "orb": "sky", "badge": "amber", "square": "coral"}
INK = "#0B0D1A"

GRADIENTS = """<linearGradient id="g-lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".30"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="g-shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".14"/></linearGradient>
<linearGradient id="g-glass" x1="0" y1="0" x2="0.25" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".38" stop-color="#fff" stop-opacity=".10"/><stop offset=".39" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="g-orb" cx=".36" cy=".3" r=".78"><stop offset="0" stop-color="#fff" stop-opacity=".62"/><stop offset=".3" stop-color="#fff" stop-opacity=".16"/><stop offset=".62" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".26"/></radialGradient>"""

WEB_CSS = """
.nd{--c:#5468FF;--glass:30%;
  --rim:color-mix(in oklab,var(--c),#0b0d1a 30%);}
.nd .b{fill:var(--c);stroke:var(--rim);stroke-width:2;stroke-linejoin:round}
.nd .lit{fill:url(#g-lit)}
.nd .shd{fill:url(#g-shade)}
.nd .hi{fill:#fff;opacity:.58}
.nd .lo{fill:#000;opacity:.16}
.nd .eye{fill:#fff;opacity:.95}
.nd .face{fill:color-mix(in oklab,var(--c),#fff 24%)}
.nd .stitch{fill:none;stroke:#fff;stroke-opacity:.6;stroke-width:1.6;stroke-dasharray:5 5;stroke-linecap:round}
.nd.f-orb .lit{fill:url(#g-orb)}
.nd.f-glass .b{fill:color-mix(in oklab,var(--c) var(--glass),transparent);stroke:var(--c);stroke-width:3}
.nd.f-glass .lit{fill:url(#g-glass)}
.nd.f-glass .hi{opacity:.92}
.nd.f-glass .lo{fill:#fff;opacity:.38}
.nd.f-split .b{fill:color-mix(in oklab,var(--c) var(--glass),transparent);stroke:var(--c);stroke-width:3}
.nd.f-split .face{fill:var(--c)}
.nd.f-split .lit{fill:url(#g-glass)}
.nd.f-split .hi{opacity:.9}
.nd.f-split .lo{fill:#fff;opacity:.32}
.nd.f-line .b{stroke:var(--rim);stroke-width:1.6}
.nd.f-hex .face{fill:color-mix(in oklab,var(--c),#fff 20%)}
.nd.f-folder .face{fill:color-mix(in oklab,var(--c),#fff 30%)}
"""


# ----------------------------------------------------------------------------- OKLab mixing (same maths as CSS color-mix)
def _lin(u):
    return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4


def _gam(u):
    u = min(1.0, max(0.0, u))
    return 12.92 * u if u <= 0.0031308 else 1.055 * u ** (1 / 2.4) - 0.055


def to_oklab(hx):
    r, g, b = (_lin(int(hx[i:i + 2], 16) / 255) for i in (1, 3, 5))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def from_oklab(L, a, b):
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return "#" + "".join(f"{round(_gam(v) * 255):02X}" for v in (r, g, bb))


def mix(c1, c2, p2):
    """color-mix(in oklab, c1, c2 p2)"""
    A, B = to_oklab(c1), to_oklab(c2)
    return from_oklab(*[x + (y - x) * p2 for x, y in zip(A, B)])


# ----------------------------------------------------------------------------- markup
def layers(v):
    """(css class, path data, evenodd) in paint order — the same order the boards use."""
    out = [("b", v["body"], True)]
    if "face" in v:
        out.append(("face", v["face"], False))
    out.append(("lit", v["body"], True))
    if v["finish"] not in ("glass", "split", "orb"):
        out.append(("shd", v["body"], True))
    out += [("hi", v["hi"], False), ("lo", v["lo"], False)]
    if "stitch" in v:
        out.append(("stitch", v["stitch"], False))
    return out


def finish_class(v):
    return f"f-{v['finish']}" + {"hex": " f-hex", "folder": " f-folder"}.get(v["name"], "")


def flat_style(cls, v, c):
    f, name = v["finish"], v["name"]
    rim = mix(c, INK, .30)
    if cls == "b":
        if f in ("glass", "split"):
            return f'fill="{c}" fill-opacity=".30" stroke="{c}" stroke-width="3" stroke-linejoin="round"'
        return f'fill="{c}" stroke="{rim}" stroke-width="{1.6 if f == "line" else 2}" stroke-linejoin="round"'
    if cls == "face":
        if f == "split":
            return f'fill="{c}"'
        return f'fill="{mix(c, "#FFFFFF", .20 if name == "hex" else .30 if name == "folder" else .24)}"'
    if cls == "lit":
        return 'fill="url(#g-orb)"' if f == "orb" else 'fill="url(#g-glass)"' if f in ("glass", "split") else 'fill="url(#g-lit)"'
    if cls == "shd":
        return 'fill="url(#g-shade)"'
    if cls == "hi":
        return f'fill="#FFFFFF" fill-opacity="{.92 if f == "glass" else .9 if f == "split" else .58}"'
    if cls == "lo":
        if f == "glass":
            return 'fill="#FFFFFF" fill-opacity=".38"'
        if f == "split":
            return 'fill="#FFFFFF" fill-opacity=".32"'
        return 'fill="#000000" fill-opacity=".16"'
    if cls == "stitch":
        return 'fill="none" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="1.6" stroke-dasharray="5 5" stroke-linecap="round"'
    raise KeyError(cls)


def svg(key, v, flat):
    W, H, P = v["W"], v["H"], v["pad"]
    c = PALETTE[COLOR[v["name"]]]
    ins = ";".join(f"{x:.1f},{y:.1f}" for x, y in v["ins"])
    outs = ";".join(f"{x:.1f},{y:.1f}" for x, y in v["outs"])
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-P} {-P} {W + 2 * P} {H + 2 * P}" width="{W + 2 * P}" height="{H + 2 * P}" '
            f'data-shape="{v["name"]}" data-box="0,0,{W},{H}" data-inputs="{ins}" data-outputs="{outs}"')
    title = f'<title>Snap node shape: {v["label"]}, {v["n_in"]} in / {v["n_out"]} out</title>'
    body = []
    for cls, d, eo in layers(v):
        rule = ' fill-rule="evenodd"' if eo else ""
        attrs = flat_style(cls, v, c) if flat else f'class="{cls}"'
        body.append(f'<path {attrs}{rule} d="{d}"/>')
    for px, py in v["plugs"]:
        eye = 'fill="#FFFFFF" fill-opacity=".95"' if flat else 'class="eye"'
        body.append(f'<circle {eye} cx="{px + 3:.1f}" cy="{py:.1f}" r="3.6"/>')
    if flat:
        return f'{head}>{title}<defs>{GRADIENTS}</defs>' + "".join(body) + "</svg>\n"
    desc = "<desc>Recolor: change --c in the style attribute of this svg element. Every edge, light and shade follows.</desc>"
    return (f'{head} class="nd {finish_class(v)}" style="--c:{c}">{title}{desc}<style>{WEB_CSS}</style><defs>{GRADIENTS}</defs>'
            + "".join(body) + "</svg>\n")


ORDER = [("card", "Rounded rectangle"), ("ticket", "Inverted corners"), ("chamfer", "Cut corners"), ("leaf", "Leaf corners"),
         ("window", "Title-bar card"), ("hex", "Soft hexagon"), ("chevron", "Arrow step"), ("folder", "Tabbed card"),
         ("diamond", "Rounded rhombus"), ("arch", "Arch"), ("pill", "Stadium"), ("oval", "Ellipse"), ("orb", "Circle"),
         ("badge", "Scalloped badge"), ("square", "Squircle")]


def flat_inner(v):
    c = PALETTE[COLOR[v["name"]]]
    parts = []
    for cls, d, eo in layers(v):
        rule = ' fill-rule="evenodd"' if eo else ""
        parts.append(f'<path {flat_style(cls, v, c)}{rule} d="{d}"/>')
    for px, py in v["plugs"]:
        parts.append(f'<circle fill="#FFFFFF" fill-opacity=".95" cx="{px + 3:.1f}" cy="{py:.1f}" r="3.6"/>')
    return "".join(parts)


def sheet():
    """One vector page with the whole family (names set in Figtree): the PDF / Illustrator hand-over."""
    W, H = 1600, 1060
    cw, ch, x0, y0 = 296, 262, 60, 190
    g = []
    for i, (name, geo) in enumerate(ORDER):
        v = SHAPES[f"{name}-1x1"]
        r, col = divmod(i, 5)
        s = min(230 / (v["W"] + 30), 150 / v["H"])
        cx, top = x0 + col * cw + cw / 2, y0 + r * ch
        tx, ty = cx - v["W"] * s / 2, top + 80 - v["H"] * s / 2
        g.append(f'<g transform="translate({tx:.1f} {ty:.1f}) scale({s:.4f})">{flat_inner(v)}</g>')
        g.append(f'<text x="{cx:.1f}" y="{top + 196:.1f}" text-anchor="middle" font-family="Figtree" font-weight="700" '
                 f'font-size="21" fill="#12162B">{geo}</text>')
        fin = {"solid": "Solid", "orb": "Solid, sphere light", "glass": "Glass, see-through", "split": "Title bar, glass body",
               "window": "Window cut-out, see-through", "line": "Outline, see-through", "gap": "Double line, see-through"}[v["finish"]]
        g.append(f'<text x="{cx:.1f}" y="{top + 222:.1f}" text-anchor="middle" font-family="Figtree" font-weight="500" '
                 f'font-size="15" fill="#5D667B">{fin}</text>')
    head = ('<text x="60" y="88" font-family="Figtree" font-weight="800" font-size="40" fill="#12162B">Snap: node shape family</text>'
            '<text x="60" y="126" font-family="Figtree" font-weight="500" font-size="18" fill="#5D667B">'
            'Notch = input, tab = output. Every shade comes from one color value (--c); see svg/web for the recolorable files.</text>')
    svgtxt = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
              f'<defs>{GRADIENTS}</defs><rect width="{W}" height="{H}" fill="#F3F5F9"/>{head}{"".join(g)}</svg>\n')
    out = OUT / "snap-node-shapes-sheet.svg"
    out.write_text(svgtxt)
    return out


def main():
    for sub in ("web", "flat"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    for key, v in sorted(SHAPES.items()):
        (OUT / "web" / f"{key}.svg").write_text(svg(key, v, flat=False))
        (OUT / "flat" / f"{key}.svg").write_text(svg(key, v, flat=True))
    print("wrote", len(SHAPES), "shapes x 2 to", OUT)
    print("wrote", sheet())


if __name__ == "__main__":
    main()

"""Image 2 (the family) and the further boards of the entry."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import PALETTE as P, SHAPES, Graph, node, page, port  # noqa: E402

BUILD = Path(__file__).parents[1]

THEMES = """
.light{--canvas:#F3F5F9;--canvas-ink:#161A2E;--sel:#161A2E;--glass:30%}
.light .nd{--nd-shadow:drop-shadow(0 1px 1px rgb(20 24 50/.14)) drop-shadow(0 10px 14px color-mix(in oklab,var(--c) 30%,transparent))}
.dark{--canvas:#10142A;--canvas-ink:#EEF1FA;--sel:#fff;--glass:44%}
.dark .nd{--nd-shadow:drop-shadow(0 2px 2px rgb(0 0 0/.35)) drop-shadow(0 12px 18px rgb(0 0 0/.5))}
.dark .nd.f-glass .b,.dark .nd.f-split .b{fill:color-mix(in oklab,color-mix(in oklab,var(--c),#fff 22%) 56%,transparent)}
.dark .nd.f-glass .b{stroke:color-mix(in oklab,var(--c),#fff 25%)}
.dots-light{background:#F3F5F9 radial-gradient(circle,#C9D0DC 1.3px,transparent 1.5px) 0 0/26px 26px}
.dots-dark{background:#10142A radial-gradient(circle,#2B3356 1.3px,transparent 1.5px) 0 0/26px 26px}
.eyebrow{font:700 14px/1 Figtree,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#6A7388}
.h1{font-family:'Bricolage Grotesque',sans-serif;font-weight:760;font-variation-settings:'opsz' 96;letter-spacing:-.035em;color:#12162B}
.lead{font:450 21px/1.45 Figtree,sans-serif;color:#454E63}
.chip{display:inline-flex;align-items:center;gap:8px;height:34px;padding:0 14px;border-radius:999px;background:#fff;
  box-shadow:0 1px 2px rgb(20 24 50/.08),0 0 0 1px rgb(20 24 50/.06);font:650 15px/1 Figtree,sans-serif;color:#2A3146}
.mono{font-family:ui-monospace,'SFMono-Regular',Menlo,monospace}
"""

ORDER = [
    ("card", "coral", "Rounded rectangle", "Solid"),
    ("ticket", "amber", "Inverted corners", "Solid, stitched edge"),
    ("chamfer", "lime", "Cut corners", "Window cut-out"),
    ("leaf", "violet", "Leaf corners", "Glass"),
    ("window", "sky", "Title-bar card", "Solid bar, glass body"),
    ("hex", "mint", "Soft hexagon", "Solid, inset face"),
    ("chevron", "royal", "Arrow step", "Solid"),
    ("folder", "orange", "Tabbed card", "Solid, two-tone tab"),
    ("diamond", "pink", "Rounded rhombus", "Outline"),
    ("arch", "cyan", "Arch", "Window cut-out"),
    ("pill", "pink", "Stadium", "Glass"),
    ("oval", "royal", "Ellipse", "Outline"),
    ("orb", "sky", "Circle", "Solid, sphere light"),
    ("badge", "amber", "Scalloped badge", "Window cut-out"),
    ("square", "coral", "Squircle", "Double line, open gap"),
]
SEE_THROUGH = {"chamfer", "leaf", "window", "diamond", "arch", "pill", "oval", "badge", "square"}

EYE_ICON = ('<svg width="18" height="18" viewBox="0 0 18 18" style="flex:none"><rect x="1" y="1" width="16" height="16" rx="5" fill="none" '
            'stroke="currentColor" stroke-width="1.6" stroke-dasharray="2.6 2.4"/><circle cx="9" cy="9" r="2.2" fill="currentColor"/></svg>')


def detail():
    W, H = 1600, 1480
    cells = []
    gx0, gy0, cw, ch = 80, 300, 288, 268
    for i, (key, col, geo, fin) in enumerate(ORDER):
        r, c = divmod(i, 5)
        v = SHAPES[f"{key}-1x1"]
        s = 1.08
        cx = gx0 + c * cw + cw / 2
        top = gy0 + r * ch
        nx, ny = cx - v["W"] * s / 2 + (-3 if key in ("chevron",) else 0), top + 92 - v["H"] * s / 2
        cells.append(node(f"{key}-1x1", nx, ny, P[col], scale=s))
        see = f'<span class="see">{EYE_ICON}see-through</span>' if key in SEE_THROUGH else ""
        cells.append(f'<div class="cap" style="left:{cx - cw / 2:.0f}px;top:{top + 186:.0f}px;width:{cw}px">'
                     f'<div class="geo">{geo}</div><div class="fin">{fin}{see}</div></div>')
    # feature strip
    sc = .72
    g = Graph(sc)
    sc = .62
    g = Graph(sc)
    g.add("a", "card-1x1", 26, 36, P["coral"], label="Card")
    g.add("b", "hex-1x1", 286, 36, P["mint"], label="Hexagon")
    g.link("a", "b", pulse=.5)
    ax, ay = port("card-1x1", 26, 36, "out", 0, sc)
    bx, by = port("hex-1x1", 286, 36, "in", 0, sc)
    ann = (f'<div class="ann" style="left:{ax - 66:.0f}px;top:{ay + 46:.0f}px">↑ out · tab</div>'
           f'<div class="ann" style="left:{bx - 22:.0f}px;top:{by + 46:.0f}px">↑ in · notch</div>')
    f1 = f'<div class="mini light">{g.wires_svg(441, 170)}{g.nodes_html()}{ann}</div>'
    swatches = "".join(node("card-1x1", 26 + k * 80, 96, P[c], scale=.32, show_label=False, eye=False)
                       for k, c in enumerate(["coral", "amber", "mint", "sky", "royal"]))
    f2 = (f'<div class="mini light">'
          f'<div class="code mono"><span class="t">.node</span> {{ <span class="p">--c</span>: <span class="v">#5468FF</span>; }}</div>'
          f'{swatches}</div>')
    f3 = (f'<div class="mini">'
          f'<div class="half dots-light light"></div><div class="half r dots-dark dark"></div>'
          f'<div class="light">{node("chamfer-1x1", 34, 48, P["lime"], scale=.72, label="Cut corner")}</div>'
          f'<div class="dark">{node("chamfer-1x1", 254, 48, P["lime"], scale=.72, label="Cut corner")}</div></div>')
    feats = f"""<div class="feats">
      <div class="feat">{f1}<h3>Ports are part of the outline</h3><p>A notch takes data in, a tab sends it on. Flow reads at a glance, even zoomed out.</p></div>
      <div class="feat">{f2}<h3>One color variable per node</h3><p>Shades, edges, light and label color all come from <b class="mono">--c</b>.</p></div>
      <div class="feat">{f3}<h3>The canvas shows through</h3><p>Nine shapes are open, glass or outlined, so any canvas color comes through.</p></div>
    </div>"""
    legend = f"""<div class="legend">
      <span class="chip"><i class="sw solid"></i>Solid</span><span class="chip"><i class="sw glass"></i>Glass</span>
      <span class="chip"><i class="sw win"></i>Window</span><span class="chip"><i class="sw line"></i>Outline</span>
    </div>"""
    body = f"""<div class="board light dots-light">
      <header>
        <div class="eyebrow">Snap · node shape family for the workflow canvas</div>
        <h1 class="h1">15 shapes. The outline shows the flow.</h1>
        <p class="lead">Squares, rectangles, ovals and custom forms, each told apart by silhouette, corners, outline and cut-outs.
        Built-in ports: <b>notch = input</b>, <b>tab = output</b>.</p>
        {legend}
      </header>
      {''.join(cells)}
      {feats}
    </div>"""
    css = THEMES + """
.board{position:absolute;inset:0;overflow:hidden}
header{position:absolute;left:80px;top:64px;width:1440px}
header .h1{font-size:60px;line-height:1.02;margin-top:16px}
header .lead{margin-top:16px;max-width:930px}
header .lead b{font-weight:700;color:#12162B}
.legend{position:absolute;right:0;top:-8px;display:flex;gap:10px;align-items:center}
.sw{display:inline-block;width:22px;height:14px;border-radius:5px}
.sw.solid{background:#5468FF}
.sw.glass{background:rgb(84 104 255/.25);box-shadow:inset 0 0 0 2px #5468FF}
.sw.win{background:#fff;box-shadow:inset 0 0 0 4px #5468FF}
.sw.line{background:transparent;box-shadow:inset 0 0 0 2px #5468FF;border-radius:999px}
.cap{position:absolute;text-align:center}
.cap .geo{font-family:'Bricolage Grotesque',sans-serif;font-weight:700;font-size:23px;letter-spacing:-.02em;color:#12162B}
.cap .fin{margin-top:6px;font:500 16px/1.2 Figtree,sans-serif;color:#5D667B;display:flex;gap:8px;justify-content:center;align-items:center;flex-wrap:wrap}
.see{display:inline-flex;align-items:center;gap:5px;color:#3A7BFF;font-weight:650}
.feats{position:absolute;left:80px;top:1100px;width:1440px;display:flex;gap:40px}
.feat{width:453px;background:#fff;border-radius:26px;padding:0 0 22px;box-shadow:0 1px 2px rgb(20 24 50/.06),0 18px 40px -18px rgb(20 24 50/.18);overflow:hidden}
.feat h3{font-family:'Bricolage Grotesque',sans-serif;font-weight:700;font-size:23px;letter-spacing:-.02em;color:#12162B;margin:16px 24px 0}
.feat p{font:450 16px/1.45 Figtree,sans-serif;color:#525B70;margin:6px 24px 0}
.mini{position:relative;margin:6px 6px 0;border-radius:20px;overflow:hidden;height:170px;width:441px;background:#F3F5F9}
.mini.light{background:#F3F5F9 radial-gradient(circle,#C9D0DC 1.2px,transparent 1.4px) 0 0/22px 22px}
.mini .half{position:absolute;left:0;top:0;width:50%;height:100%}
.mini .half.r{left:50%}
.ann{position:absolute;font:700 13px/1 Figtree,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#12162B;background:#fff;padding:6px 8px;border-radius:8px;box-shadow:0 1px 3px rgb(20 24 50/.14)}
.code{position:absolute;left:24px;top:26px;font-size:17px;color:#2A3146;background:#fff;padding:8px 12px;border-radius:10px;box-shadow:0 1px 3px rgb(20 24 50/.12)}
.code .t{color:#8E5CF7}.code .p{color:#E0457B}.code .v{color:#2D6BFF}
"""
    out = BUILD / "entries" / "entry-1-detail.html"
    out.write_text(page(body, W, H, css, title="SNAP node shape family"))
    print("wrote", out)




# ----------------------------------------------------------------------------- image 3: the app, light canvas
ICON = {
    "select": '<path d="M5 3.5v12.2l3.4-3.2 2.2 5 2.3-1-2.2-4.9 4.7-.3z" fill="currentColor"/>',
    "pan": '<path d="M7 10V5.5a1.3 1.3 0 0 1 2.6 0V9m0-4.8V4a1.3 1.3 0 0 1 2.6 0v5m0-3.4a1.3 1.3 0 0 1 2.6 0V11m0-3a1.3 1.3 0 0 1 2.6 0v4.5c0 3-2.2 5.5-5.4 5.5H11c-2 0-3.3-.8-4.4-2.4L4.3 12.4a1.3 1.3 0 0 1 2.1-1.5L7 12" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
    "link": '<circle cx="5" cy="10" r="2.6" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="15" cy="10" r="2.6" fill="currentColor"/><path d="M7.6 10h4.8" stroke="currentColor" stroke-width="1.6"/>',
    "search": '<circle cx="8.5" cy="8.5" r="5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="m12.3 12.3 4 4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
    "play": '<path d="M6.5 4.5v11l9-5.5z" fill="currentColor"/>',
    "minus": '<path d="M5 10h10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "plus": '<path d="M5 10h10M10 5v10" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "fit": '<path d="M4 8V4h4M16 8V4h-4M4 12v4h4M16 12v4h-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
    "undo": '<path d="M7 6 3.5 9.5 7 13M4 9.5h7.5a4.5 4.5 0 0 1 0 9H9" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
}


def ico(name, size=20):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 20 20" aria-hidden="true">{ICON[name]}</svg>'


def logo_glyph(size=30):
    v = SHAPES["card-1x1"]
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 40 40"><rect width="40" height="40" rx="11" fill="#12162B"/>'
            f'<g transform="translate(7.5 13.2) scale(.11)"><path d="{v["body"]}" fill="#fff"/></g></svg>')


def port_icon(kind):
    if kind == "in":
        return ('<svg width="34" height="22" viewBox="0 0 34 22"><path d="M10 2h18a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4v-1.2a4.2 4.2 0 0 0 0-7.6V6a4 4 0 0 1 4-4z" fill="#5468FF"/>'
                '<circle cx="6" cy="11" r="2.6" fill="#12162B"/></svg>')
    return ('<svg width="34" height="22" viewBox="0 0 34 22"><path d="M4 2h18a4 4 0 0 1 4 4v1.4a3.8 3.8 0 0 1 0 7.2V16a4 4 0 0 1-4 4H4" fill="#5468FF"/>'
            '<circle cx="27" cy="11" r="1.6" fill="#fff"/></svg>')


def app_light():
    W, H = 1600, 1000
    s = .82
    g = Graph(s)
    g.add("orb", "orb-0x1", 300, 130, P["sky"])
    g.add("pill", "pill-0x1", 285, 400, P["violet"])
    g.add("badge", "badge-0x1", 315, 640, P["amber"])
    g.add("card", "card-2x1", 560, 250, P["coral"])
    g.add("ticket", "ticket-1x1", 560, 660, P["orange"])
    g.add("hex", "hex-2x1", 830, 430, P["mint"], selected=True)
    g.add("leaf", "leaf-1x1", 830, 150, P["pink"])
    g.add("chamfer", "chamfer-1x1", 1085, 290, P["lime"])
    g.add("window", "window-1x1", 1085, 560, P["sky"], cls="is-hover")
    g.add("diamond", "diamond-1x1", 860, 750, P["pink"])
    g.add("arch", "arch-1x1", 1110, 780, P["cyan"], cls="is-muted")
    g.link("orb", "card", 0, 0, pulse=.5)
    g.link("pill", "card", 0, 1)
    g.link("card", "hex", 0, 0, pulse=.55)
    g.link("card", "leaf", 0, 0)
    g.link("badge", "ticket", 0, 0, pulse=.45)
    g.link("ticket", "hex", 0, 1)
    g.link("hex", "chamfer", 0, 0)
    g.link("hex", "window", 0, 0, pulse=.5)
    g.link("ticket", "diamond", 0, 0)
    g.link("diamond", "arch", 0, 0, dash="2 10")
    canvas = f'<div class="cv light dots-light">{g.wires_svg(W, H)}{g.nodes_html()}</div>'
    # left: the shape library
    tiles = []
    for key, col, geo, fin in ORDER:
        v = SHAPES[f"{key}-1x1"]
        sc = min(58 / (v["W"] + 12), 40 / v["H"])
        tiles.append(f'<div class="tile"><div class="tn">{node(f"{key}-1x1", 36 - v["W"] * sc / 2, 26 - v["H"] * sc / 2, P[col], scale=sc, show_label=False, eye=False, style="filter:none")}</div>'
                     f'<span>{v["label"]}</span></div>')
    left = f"""<aside class="pnl lp">
      <div class="ph"><b>Shapes</b><span class="cnt">15</span></div>
      <div class="search">{ico('search', 18)}<span>Search shapes</span></div>
      <div class="fchips"><span class="on">All</span><span>Solid</span><span>Glass</span><span>Window</span><span>Outline</span></div>
      <div class="tiles">{''.join(tiles)}</div>
      <div class="ph sm"><b>Legend</b></div>
      <div class="lg"><span class="k">{port_icon("in")}</span>Input · notch</div>
      <div class="lg"><span class="k">{port_icon("out")}</span>Output · tab</div>
      <div class="lg"><span class="k"><svg width="34" height="14"><path d="M2 7h30" stroke="#8E95A8" stroke-width="2.4" stroke-dasharray="1 6" stroke-linecap="round"/></svg></span>Muted link</div>
      <div class="hint">Drag a shape onto the canvas</div>
    </aside>"""
    sw = "".join(f'<i style="--c:{P[c]}" class="{"on" if c == "mint" else ""}"></i>' for c in P)
    right = f"""<aside class="pnl rp light">
      <div class="ph"><b>Hexagon</b><span class="sub">Solid · 2 in · 1 out</span></div>
      <div class="prev dots-light">{node("hex-2x1", 50, 28, P["mint"], scale=.74, label="Hexagon")}</div>
      <div class="row"><label>Color</label><div class="sws">{sw}</div>
        <div class="hexin"><i style="background:{P['mint']}"></i><span class="mono">--c: {P['mint']}</span></div></div>
      <div class="row"><label>Finish</label><div class="seg"><span class="on">Solid</span><span>Glass</span><span>Window</span><span>Outline</span></div></div>
      <div class="row two"><div><label>Inputs</label><div class="step">{ico('minus', 16)}<b>2</b>{ico('plus', 16)}</div></div>
        <div><label>Outputs</label><div class="step">{ico('minus', 16)}<b>1</b>{ico('plus', 16)}</div></div></div>
      <div class="row"><label>Canvas</label><div class="seg two"><span class="on">Light</span><span>Dark</span></div></div>
      <div class="row"><label>Style</label><pre class="css mono"><span class="t">.node</span>[data-shape=<span class="s">"hex"</span>] {{
  <span class="p">--c</span>: <span class="v">{P['mint']}</span>;
}}</pre></div>
      <div class="exp"><span>Copy CSS</span><span>Export SVG</span></div>
    </aside>"""
    top = f"""<div class="top">
      <div class="brand">{logo_glyph(30)}<span class="crumb">Workflows <em>/</em> <b>Untitled workflow</b></span><span class="saved">Saved</span></div>
      <div class="tools"><span class="on">{ico('select')}</span><span>{ico('pan')}</span><span>{ico('link')}</span><i></i><span>{ico('undo')}</span></div>
      <div class="acts"><span class="ghost">Preview</span><span class="run">{ico('play', 16)}Run</span></div>
    </div>"""
    zoom = f'<div class="zoom">{ico("minus", 18)}<b>100%</b>{ico("plus", 18)}<i></i>{ico("fit", 18)}</div>'
    body = f'<div class="app">{canvas}{top}{left}{right}{zoom}</div>'
    css = THEMES + """
.app{position:absolute;inset:0;overflow:hidden;background:#F3F5F9}
.cv{position:absolute;inset:0}
.nd.nd.is-hover{--nd-shadow:drop-shadow(0 2px 2px rgb(20 24 50/.16)) drop-shadow(0 18px 22px color-mix(in oklab,var(--c) 40%,transparent));transform:translateY(-4px)}
.top{position:absolute;left:0;top:0;right:0;height:64px;background:rgb(255 255 255/.92);border-bottom:1px solid #E4E8F0;display:flex;align-items:center;justify-content:space-between;padding:0 18px}
.brand{display:flex;align-items:center;gap:12px;font:500 15px/1 Figtree,sans-serif;color:#5B6478}
.brand b{color:#12162B;font-weight:700}.brand em{font-style:normal;color:#A3AABB;margin:0 4px}
.saved{font-size:13px;color:#2E9E73;background:#E6F7EF;padding:5px 9px;border-radius:999px;font-weight:650}
.tools{display:flex;align-items:center;gap:4px;background:#F1F3F8;border-radius:12px;padding:4px}
.tools span{width:38px;height:34px;border-radius:9px;display:grid;place-items:center;color:#4A5268}
.tools span.on{background:#fff;color:#12162B;box-shadow:0 1px 2px rgb(20 24 50/.12)}
.tools i{width:1px;height:20px;background:#D9DEE8;margin:0 4px}
.acts{display:flex;gap:10px;align-items:center}
.ghost,.run{height:38px;padding:0 16px;border-radius:11px;display:flex;align-items:center;gap:8px;font:650 15px/1 Figtree,sans-serif}
.ghost{color:#2A3146;box-shadow:inset 0 0 0 1px #DCE1EA;background:#fff}
.run{color:#fff;background:#5468FF;box-shadow:0 6px 14px -6px rgb(84 104 255/.7)}
.pnl{position:absolute;top:80px;width:252px;bottom:16px;background:rgb(255 255 255/.96);border-radius:20px;box-shadow:0 1px 2px rgb(20 24 50/.06),0 20px 44px -20px rgb(20 24 50/.25);padding:18px}
.lp{left:16px}.rp{right:16px}
.ph{display:flex;align-items:baseline;justify-content:space-between;font:700 19px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em;color:#12162B}
.ph .cnt{font:700 13px/1 Figtree,sans-serif;color:#5468FF;background:#EEF0FF;padding:4px 8px;border-radius:999px}
.ph .sub{font:500 13px/1 Figtree,sans-serif;color:#6A7388}
.search{margin-top:14px;height:40px;border-radius:11px;background:#F3F5F9;display:flex;align-items:center;gap:8px;padding:0 12px;color:#8C94A7;font:500 14px/1 Figtree,sans-serif}
.fchips{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.fchips span{font:650 12.5px/1 Figtree,sans-serif;color:#4A5268;padding:7px 10px;border-radius:999px;background:#F3F5F9}
.fchips span.on{background:#12162B;color:#fff}
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:14px}
.tile{height:84px;border-radius:12px;background:#F7F8FB;box-shadow:inset 0 0 0 1px #EDF0F5;display:flex;flex-direction:column;align-items:center;padding-top:6px}
.tile .tn{position:relative;width:72px;height:52px}
.tile span{font:600 11.5px/1 Figtree,sans-serif;color:#454E63;margin-top:4px;white-space:nowrap}
.hint{position:absolute;left:18px;right:18px;bottom:16px;font:500 13px/1.3 Figtree,sans-serif;color:#8C94A7;text-align:center;border:1.5px dashed #DCE1EA;border-radius:12px;padding:12px}
.prev{position:relative;margin-top:14px;height:146px;border-radius:14px;box-shadow:inset 0 0 0 1px #E8EBF2}
.row{margin-top:18px}
.row label{display:block;font:700 12px/1 Figtree,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#7A8296;margin-bottom:9px}
.sws{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
.sws i{height:30px;border-radius:9px;background:var(--c);box-shadow:inset 0 -3px 0 rgb(0 0 0/.12)}
.sws i.on{box-shadow:0 0 0 2px #fff,0 0 0 4px #12162B}
.hexin{margin-top:10px;height:38px;border-radius:10px;background:#F3F5F9;display:flex;align-items:center;gap:10px;padding:0 10px;font-size:14px;color:#2A3146}
.hexin i{width:20px;height:20px;border-radius:6px}
.seg{display:grid;grid-template-columns:repeat(4,1fr);background:#F1F3F8;border-radius:11px;padding:3px}
.seg.two{grid-template-columns:1fr 1fr}
.seg span{font:650 12.5px/1 Figtree,sans-serif;color:#5B6478;text-align:center;padding:9px 0;border-radius:8px}
.seg span.on{background:#fff;color:#12162B;box-shadow:0 1px 2px rgb(20 24 50/.12)}
.row.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.step{display:flex;align-items:center;justify-content:space-between;height:38px;border-radius:10px;background:#F3F5F9;padding:0 10px;color:#4A5268}
.step b{font:700 16px/1 Figtree,sans-serif;color:#12162B}
.ph.sm{margin-top:20px;font-size:16px}
.lg{display:flex;align-items:center;gap:12px;margin-top:12px;font:600 14px/1 Figtree,sans-serif;color:#3A4257}
.lg .k{width:40px;display:flex;justify-content:center}
.css{margin:0;padding:12px 14px;border-radius:12px;background:#12162B;color:#C9D1E8;font-size:13px;line-height:1.55;white-space:pre}
.css .t{color:#B79BFF}.css .s{color:#7FE3C0}.css .p{color:#FF8FB5}.css .v{color:#8EC5FF}
.exp{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}
.exp span{height:38px;border-radius:11px;display:grid;place-items:center;font:650 14px/1 Figtree,sans-serif;color:#2A3146;box-shadow:inset 0 0 0 1px #DCE1EA}
.exp span:last-child{background:#12162B;color:#fff;box-shadow:none}
.zoom{position:absolute;left:50%;bottom:22px;transform:translateX(-50%);display:flex;align-items:center;gap:12px;height:44px;padding:0 14px;border-radius:14px;background:#fff;color:#4A5268;box-shadow:0 1px 2px rgb(20 24 50/.08),0 12px 28px -12px rgb(20 24 50/.3)}
.zoom b{font:700 14px/1 Figtree,sans-serif;color:#12162B}
.zoom i{width:1px;height:20px;background:#E1E5EE}
.mono{font-family:ui-monospace,Menlo,monospace}
"""
    out = BUILD / "more" / "02-app-light.html"
    out.write_text(page(body, W, H, css, title="SNAP shapes in the workflow app"))
    print("wrote", out)




# ----------------------------------------------------------------------------- image 4: color & canvas
def color():
    W, H = 1600, 1200
    bands = [
        ("White", "#FFFFFF", "#DCE1EA", "Vivid", ["#FF6B5E", "#FFC23D", "#2CC79B", "#3D9DF5", "#8E5CF7"], "#161A2E", "light"),
        ("Sand", "#F3EDE3", "#DDD3C2", "Soft", ["#EE8C7A", "#E9B44C", "#7DB892", "#6FA8DC", "#B48EDB"], "#2B2620", "light"),
        ("Slate", "#323A4F", "#465069", "Brand blues", ["#5468FF", "#3D9DF5", "#1DB8D3", "#2CC79B", "#8E5CF7"], "#EEF1FA", "dark"),
        ("Ink", "#0E1124", "#262C4A", "One hue", ["#F0569D", "#F0569D", "#F0569D", "#F0569D", "#F0569D"], "#EEF1FA", "dark"),
    ]
    chain = [("card-1x1", "Card"), ("chamfer-1x1", "Cut corner"), ("pill-1x1", "Pill"), ("oval-1x1", "Oval"), ("badge-1x1", "Scallop")]
    rows = []
    sc = .8
    for bi, (cname, cbg, cdot, pname, cols, ink, mode) in enumerate(bands):
        g = Graph(sc)
        x = 34
        for k, ((key, lab), col) in enumerate(zip(chain, cols)):
            v = SHAPES[key]
            g.add(f"n{k}", key, x, 104 - v["H"] * sc / 2, col, label=lab)
            x += v["W"] * sc + 62
        for k in range(len(chain) - 1):
            g.link(f"n{k}", f"n{k + 1}", pulse=.5 if k % 2 == 0 else None)
        dots = "".join(f'<i style="background:{c}"></i>' for c in cols)
        lab = (f'<div class="bl"><div class="cn">{cname} canvas <span class="mono">{cbg.upper()}</span></div>'
               f'<div class="pn">{pname}</div><div class="dots5">{dots}</div></div>')
        rows.append(f'<div class="band {mode}" style="top:{258 + bi * 230}px;--canvas:{cbg};--canvas-ink:{ink};'
                    f'background:{cbg} radial-gradient(circle,{cdot} 1.3px,transparent 1.5px) 0 0/24px 24px;color:{ink}">'
                    f'{lab}<div class="chain">{g.wires_svg(1160, 208)}{g.nodes_html()}</div></div>')
    body = f"""<div class="board dots-light light">
      <header><div class="eyebrow">Color system</div>
      <h1 class="h1">One value recolors a node. Any canvas shows through.</h1>
      <p class="lead">The same five shapes on four canvas colors. Only <b class="mono">--c</b> changes; outline, light, shade and label color follow on their own.</p></header>
      {''.join(rows)}
    </div>"""
    css = THEMES + """
.board{position:absolute;inset:0;overflow:hidden}
header{position:absolute;left:80px;top:64px;width:1440px}
header .h1{font-size:52px;line-height:1.04;margin-top:14px}
header .lead{margin-top:14px;max-width:1000px}
.band{position:absolute;left:80px;width:1440px;height:208px;border-radius:26px;overflow:hidden;box-shadow:0 1px 2px rgb(20 24 50/.08),0 20px 40px -24px rgb(20 24 50/.35)}
.band.light{box-shadow:0 0 0 1px rgb(20 24 50/.06),0 20px 40px -24px rgb(20 24 50/.25)}
.bl{position:absolute;left:34px;top:0;bottom:0;width:230px;display:flex;flex-direction:column;justify-content:center;gap:10px}
.cn{font:650 14px/1 Figtree,sans-serif;letter-spacing:.04em;opacity:.75}
.cn .mono{font-size:13px;opacity:.85;margin-left:4px}
.pn{font-family:'Bricolage Grotesque',sans-serif;font-weight:720;font-size:30px;letter-spacing:-.02em}
.dots5{display:flex;gap:6px}.dots5 i{width:22px;height:22px;border-radius:7px;box-shadow:inset 0 -3px 0 rgb(0 0 0/.12)}
.chain{position:absolute;left:270px;top:0;width:1160px;height:208px}
.band.dark .nd{--nd-shadow:drop-shadow(0 2px 2px rgb(0 0 0/.3)) drop-shadow(0 12px 16px rgb(0 0 0/.4))}
.band.dark{--glass:42%}
.mono{font-family:ui-monospace,Menlo,monospace}
"""
    out = BUILD / "more" / "03-color.html"
    out.write_text(page(body, W, H, css, title="SNAP color system"))
    print("wrote", out)


# ----------------------------------------------------------------------------- image 5: anatomy, ports, states, zoom
def anatomy():
    W, H = 1600, 1200
    sc = 2.45
    key = "chamfer-1x1"
    v = SHAPES[key]
    ox, oy = 104, 300                       # inside the anatomy panel
    big = node(key, ox, oy, P["lime"], scale=sc, label="Label sits here", selected=True)
    ix, iy = port(key, ox, oy, "in", 0, sc)
    tx, ty = port(key, ox, oy, "out", 0, sc)
    bot = oy + v["H"] * sc

    def lab(x, y, title, sub, anchor):
        return (f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" class="ct">{title}</text>'
                f'<text x="{x:.0f}" y="{y + 22:.0f}" text-anchor="{anchor}" class="cs">{sub}</text>')

    def dot(x, y):
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="#12162B" stroke="#fff" stroke-width="2.2"/>'

    def line(pts):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        return f'<path d="{d}" stroke="#12162B" stroke-width="1.6" fill="none"/>'

    top_y = oy - 120
    ann = []
    px, py = ox + 52 * sc, oy + 1
    ann += [line([(px, py), (px, top_y + 34)]), dot(px, py), lab(px + 10, top_y, "Outline", "deeper shade of --c", "end")]
    px2, py2 = ox + 112 * sc, oy + 2.2 * sc
    ann += [line([(px2, py2), (px2, top_y + 34)]), dot(px2, py2), lab(px2, top_y, "Top light", "white, on any color", "middle")]
    px3, py3 = ox + 176 * sc, oy - 7 * sc
    ann += [line([(px3, py3), (px3, top_y + 34)]), dot(px3, py3), lab(px3 - 10, top_y, "Selection ring", "follows the outline", "start")]
    by = bot + 112
    ann += [line([(ix + 2, iy), (ix - 42, iy), (ix - 42, by - 24)]), dot(ix + 2, iy), lab(ix - 52, by, "Input notch", "data comes in", "start")]
    ann += [line([(tx - 4, ty), (tx + 40, ty), (tx + 40, by - 24)]), dot(tx - 4, ty), lab(tx + 50, by, "Output tab", "data goes on", "end")]
    pw, ph_ = ox + 112 * sc, oy + 92 * sc
    ann += [line([(pw, ph_), (pw, by - 24)]), dot(pw, ph_), lab(pw, by, "Cut-out window", "the canvas shows through", "middle")]
    chip = f'<div class="cchip"><i style="background:{P["lime"]}"></i><span class="mono">--c: {P["lime"]}</span></div>'
    toks = (f'<div class="toks"><div class="tk"><i style="background:{P["lime"]}"></i><b class="mono">--c</b><span>body color, the one value you set</span></div>'
            f'<div class="tk"><i style="background:color-mix(in oklab,{P["lime"]},#0b0d1a 30%)"></i><b class="mono">--rim</b><span>outline, --c + 30 % ink</span></div>'
            f'<div class="tk"><i class="aa">Aa</i><b class="mono">--ink</b><span>label, picks dark or white for contrast</span></div></div>')
    left = f'<div class="ana light dots-light">{big}<svg class="ann" width="800" height="920">{"".join(ann)}</svg>{chip}{toks}</div>'
    # ports
    pv = [("card-1x1", "1 in · 1 out"), ("card-2x1", "2 in · 1 out"), ("card-1x2", "1 in · 2 out"), ("orb-1x2", "Round shapes too")]
    pcells = "".join(f'<div class="pc">{node(k, 24, 59 - SHAPES[k]["H"] * .6 / 2, P[c], scale=.6, label="")}<span>{t}</span></div>'
                     for (k, t), c in zip(pv, ["royal", "coral", "mint", "violet"]))
    # states
    st = [("Default", "", False, 0), ("Hover", "is-hover", False, -4), ("Selected", "", True, 0), ("Muted", "is-muted", False, 0)]
    scells = "".join(f'<div class="sc">{node("pill-1x1", 16, 34 + dy, P["sky"], scale=.5, label="Pill", cls=c, selected=sel)}<span>{t}</span></div>'
                     for t, c, sel, dy in st)

    # zoom: the same graph at 100 %, 50 % and 20 %
    def mini(z, ox_, oy_):
        g = Graph(z)
        pos = {"a": ("orb-1x1", 0, 0, "sky"), "c": ("pill-1x1", 0, 200, "violet"), "b": ("hex-2x1", 290, 88, "mint"),
               "d": ("chamfer-1x1", 600, 0, "lime"), "e": ("badge-1x1", 640, 180, "amber")}
        for nid, (k, x, y, col) in pos.items():
            g.add(nid, k, ox_ + x * z, oy_ + y * z, P[col], label="")
        g.link("a", "b", 0, 0); g.link("c", "b", 0, 1); g.link("b", "d"); g.link("b", "e")
        return g
    zc = []
    for z, t, ox_, oy_ in ((1.0, "100 %", -250, -70), (.5, "50 %", 12, 6), (.2, "20 %", 12, 50)):
        g = mini(z, ox_, oy_)
        zc.append(f'<div class="zc"><div class="zv light dots-light">{g.wires_svg(300, 180)}{g.nodes_html()}</div><span>{t}</span></div>')
    body = f"""<div class="board dots-light light">
      <header><div class="eyebrow">Anatomy · ports · states · zoom</div>
      <h1 class="h1">Built like a component, not a picture.</h1></header>
      {left}
      <section class="rs" style="top:210px"><h3>Any number of ports</h3><div class="pcs">{pcells}</div></section>
      <section class="rs" style="top:540px"><h3>States</h3><div class="scs">{scells}</div></section>
      <section class="rs" style="top:800px"><h3>Clear when zoomed out</h3><div class="zcs">{''.join(zc)}</div></section>
    </div>"""
    css = THEMES + """
.board{position:absolute;inset:0;overflow:hidden}
header{position:absolute;left:80px;top:64px;width:1440px}
header .h1{font-size:52px;line-height:1.04;margin-top:14px}
.ana{position:absolute;left:80px;top:210px;width:800px;height:920px;border-radius:30px;background-color:#F3F5F9;box-shadow:0 0 0 1px rgb(20 24 50/.07),0 24px 50px -30px rgb(20 24 50/.35);overflow:hidden}
.ana .nd .lbl{font-size:12px}
.ann{position:absolute;left:0;top:0;overflow:visible}
.ct{font:700 21px/1 'Bricolage Grotesque',sans-serif;fill:#12162B;letter-spacing:-.01em}
.cs{font:500 16px/1 Figtree,sans-serif;fill:#5D667B}
.toks{position:absolute;left:32px;right:32px;bottom:30px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
.tk{background:#fff;border-radius:16px;padding:14px 16px;box-shadow:0 1px 3px rgb(20 24 50/.1);display:grid;grid-template-columns:28px 1fr;gap:4px 10px;align-items:center}
.tk i{width:28px;height:28px;border-radius:8px;grid-row:span 2}
.tk i.aa{background:#12162B;color:#fff;font:700 13px/28px Figtree,sans-serif;font-style:normal;text-align:center}
.tk b{font-size:15px;color:#12162B}
.tk span{font:500 13.5px/1.3 Figtree,sans-serif;color:#5D667B;grid-column:2}
.cchip{position:absolute;left:32px;top:30px;display:flex;align-items:center;gap:10px;height:40px;padding:0 14px;border-radius:12px;background:#fff;box-shadow:0 1px 3px rgb(20 24 50/.12);font-size:15px;color:#2A3146}
.cchip i{width:20px;height:20px;border-radius:6px}
.rs{position:absolute;left:920px;width:600px}
.rs h3{font-family:'Bricolage Grotesque',sans-serif;font-weight:720;font-size:26px;letter-spacing:-.02em;color:#12162B;margin-bottom:16px}
.pcs{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.pc,.sc,.zc{position:relative;background:#fff;border-radius:20px;box-shadow:0 0 0 1px rgb(20 24 50/.06),0 14px 30px -20px rgb(20 24 50/.3);overflow:hidden}
.pc{height:118px}
.pc span{position:absolute;right:20px;top:50%;transform:translateY(-50%);text-align:right;font:650 15px/1.25 Figtree,sans-serif;color:#454E63;width:90px}
.sc span,.zc span{position:absolute;left:0;right:0;bottom:12px;text-align:center;font:650 15px/1 Figtree,sans-serif;color:#454E63}
.scs{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.sc{height:150px}
.zcs{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.zc{height:250px}
.zv{position:absolute;inset:10px 10px 40px 10px;border-radius:14px;overflow:hidden}
.nd.nd.is-hover{--nd-shadow:drop-shadow(0 2px 2px rgb(20 24 50/.16)) drop-shadow(0 16px 18px color-mix(in oklab,var(--c) 45%,transparent))}
.mono{font-family:ui-monospace,Menlo,monospace}
"""
    out = BUILD / "more" / "04-anatomy.html"
    out.write_text(page(body, W, H, css, title="SNAP anatomy and states"))
    print("wrote", out)

if __name__ == "__main__" and len(sys.argv) > 1:
    for fn in sys.argv[1:]:
        globals()[fn]()

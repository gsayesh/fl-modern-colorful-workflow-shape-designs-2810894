"""Image 1: the node family at work on a dark workflow canvas — one clear left-to-right flow (inputs merge into the selected
hexagon, then fan out), a wire being snapped into a notch by the pointer, soft camera tilt and a little depth of field.

    python3 hero.py                 # writes build/entries/entry-1.html
    python3 hero.py --variants      # also writes preview variants with other camera angles
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import PALETTE as P, Graph, page, port  # noqa: E402

S = 1.50                     # node scale on the plane
PW, PH = 1900, 1380          # plane size (px, before the 3D transform)


def build_graph():
    g = Graph(S)
    # column A — three sources
    g.add("orb", "orb-0x1", 150, 120, P["sky"])
    g.add("pill", "pill-0x1", 60, 560, P["violet"])
    g.add("badge", "badge-0x1", 150, 930, P["amber"])
    # column B
    g.add("card", "card-2x1", 560, 330, P["coral"])
    g.add("ticket", "ticket-1x1", 560, 930, P["orange"])
    # column C — the focal node
    g.add("leaf", "leaf-1x1", 1010, 70, P["pink"])
    g.add("hex", "hex-2x1", 1010, 610, P["mint"], selected=True)
    # column D — fan out
    g.add("chamfer", "chamfer-1x1", 1480, 300, P["lime"])
    g.add("window", "window-1x1", 1480, 640, P["royal"])
    g.add("arch", "arch-1x1", 1530, 1010, P["cyan"])
    g.add("diamond", "diamond-1x1", 1500, 0, P["violet"])

    g.link("orb", "card", 0, 0, pulse=.55)
    g.link("pill", "card", 0, 1, pulse=.35)
    g.link("card", "leaf", 0, 0)
    g.link("card", "hex", 0, 0, pulse=.6)
    g.link("badge", "ticket", 0, 0, pulse=.5)
    g.link("ticket", "hex", 0, 1, pulse=.42)
    g.link("hex", "chamfer", 0, 0, pulse=.5)
    g.link("hex", "window", 0, 0, pulse=.62)
    g.link("leaf", "diamond", 0, 0)
    return g


def drag_layer(g):
    """The wire being pulled right now: from the hexagon's tab towards the arch's notch, pointer on its end."""
    H = g.nodes["hex"]
    A = g.nodes["arch"]
    ax, ay = port(H["key"], H["x"], H["y"], "out", 0, S)
    fx, fy = port(A["key"], A["x"], A["y"], "in", 0, S)
    cx, cy = fx - 64, fy + 22
    dx = max(90, (cx - ax) * .5)
    c1, c2 = P["mint"], P["cyan"]
    return (f'<defs><linearGradient id="dragg" gradientUnits="userSpaceOnUse" x1="{ax:.0f}" y1="0" x2="{cx:.0f}" y2="0">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
            f'<radialGradient id="snapg"><stop offset="0" stop-color="{c2}" stop-opacity=".55"/><stop offset="1" stop-color="{c2}" stop-opacity="0"/></radialGradient></defs>'
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{58 * S:.1f}" fill="url(#snapg)"/>'
            f'<path d="M{ax - 8:.1f} {ay:.1f}C{ax + dx:.1f} {ay:.1f} {cx - dx:.1f} {cy:.1f} {cx:.1f} {cy:.1f}" fill="none" '
            f'stroke="url(#dragg)" stroke-width="{4.6 * S:.1f}" stroke-linecap="round" stroke-dasharray="0.1 {13 * S:.1f}"/>'
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{21 * S:.1f}" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="2.6"/>'
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{31 * S:.1f}" fill="none" stroke="{c2}" stroke-opacity=".55" stroke-width="2.2"/>'
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{42 * S:.1f}" fill="none" stroke="{c2}" stroke-opacity=".22" stroke-width="2"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{7.4 * S:.1f}" fill="{c2}" stroke="#0E1226" stroke-width="3"/>'
            f'<circle cx="{cx - 2:.1f}" cy="{cy - 2:.1f}" r="{2.4 * S:.1f}" fill="#fff" fill-opacity=".8"/>'), (cx, cy)


def scene_html(g):
    drag, (cx, cy) = drag_layer(g)
    cursor = (f'<svg class="cursor" width="54" height="54" viewBox="0 0 24 24" style="position:absolute;left:{cx - 9:.0f}px;top:{cy - 5:.0f}px;'
              'filter:drop-shadow(0 6px 8px rgb(0 0 0/.5))">'
              '<path d="M4.5 2.8v16.4l4.6-4.3 2.9 6.6 3-1.3-2.9-6.5 6.3-.4z" fill="#fff" stroke="#0B0E1E" stroke-width="1.3" stroke-linejoin="round"/></svg>')
    hx, hy = g.nodes["hex"]["x"] + 145, g.nodes["hex"]["y"] + 72
    glow = (f'<div class="glow" style="left:{hx - 520:.0f}px;top:{hy - 330:.0f}px;width:1040px;height:660px"></div>')
    return f'<div class="plane">{glow}{g.wires_svg(PW, PH, theme="dark", extra=drag)}{g.nodes_html()}{cursor}</div>'


def css(cam):
    return f"""
body{{background:#0b0e20}}
.stage{{position:absolute;inset:0;overflow:hidden;background:radial-gradient(120% 90% at 52% 50%,#181d40 0%,#0f1330 50%,#080a18 100%)}}
.fit{{position:absolute;left:0;top:0;width:1600px;height:1200px;transform-origin:0 0}}
.cam{{position:absolute;left:50%;top:50%;width:{PW}px;height:{PH}px;margin:-{PH // 2}px 0 0 -{PW // 2}px;
  transform:{cam};transform-origin:50% 50%}}
.plane{{position:absolute;inset:0;
  --canvas:#10142A;--canvas-ink:#F1F3FB;--sel:#fff;--glass:46%;
}}
.plane .nd{{--nd-shadow:drop-shadow(0 3px 3px rgb(0 0 0/.42)) drop-shadow(0 18px 30px color-mix(in oklab,var(--c) 34%,transparent))}}
.plane .nd.f-glass .b,.plane .nd.f-split .b{{fill:color-mix(in oklab,color-mix(in oklab,var(--c),#fff 22%) 56%,transparent)}}
.plane .nd.f-glass .b{{stroke:color-mix(in oklab,var(--c),#fff 25%)}}
.plane::before{{content:"";position:absolute;inset:-1200px -1400px;
  background:radial-gradient(circle,rgb(150 165 230/.26) 1.8px,transparent 2px) 0 0/32px 32px;
  -webkit-mask:radial-gradient(50% 52% at 50% 50%,#000 34%,transparent 100%);mask:radial-gradient(50% 52% at 50% 50%,#000 34%,transparent 100%)}}
.plane .lbl{{font-size:17px;font-weight:700}}
.blurred{{position:absolute;inset:0;filter:blur(3px);
  -webkit-mask:linear-gradient(to bottom,#000 0%,rgb(0 0 0/.7) 9%,transparent 22%);
  mask:linear-gradient(to bottom,#000 0%,rgb(0 0 0/.7) 9%,transparent 22%)}}
.vignette{{position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(100% 90% at 50% 50%,transparent 60%,rgb(4 5 12/.55) 100%)}}
.glow{{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgb(44 199 155/.20),rgb(44 199 155/.06) 60%,transparent)}}
"""


FIT = """<script>
(function(){
  function fit(){
    var fits=document.querySelectorAll('.fit');
    fits.forEach(function(f){f.style.transform='none'});
    var x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
    document.querySelectorAll('.sharp .nd').forEach(function(n){var r=n.getBoundingClientRect();
      x0=Math.min(x0,r.left);y0=Math.min(y0,r.top);x1=Math.max(x1,r.right);y1=Math.max(y1,r.bottom)});
    var T=[FITBOX];
    var s=Math.min((T[2]-T[0])/(x1-x0),(T[3]-T[1])/(y1-y0));
    var tx=(T[0]+T[2])/2-s*(x0+x1)/2, ty=(T[1]+T[3])/2-s*(y0+y1)/2;
    fits.forEach(function(f){f.style.transform='translate('+tx+'px,'+ty+'px) scale('+s+')'});
  }
  fit(); if(document.fonts&&document.fonts.ready){document.fonts.ready.then(fit)}
})();
</script>"""


def write(out, cam, fitbox="40,50,1560,1160", blur=True):
    g = build_graph()
    scene = scene_html(g)
    blurred = f'<div class="blurred"><div class="fit"><div class="cam">{scene}</div></div></div>' if blur else ""
    body = f"""<div class="stage">
  <div class="fit sharp"><div class="cam">{scene}</div></div>
  {blurred}
  <div class="vignette"></div>
</div>""" + FIT.replace("FITBOX", fitbox)
    out.write_text(page(body, 1600, 1200, css(cam), title="SNAP node shapes on a workflow canvas"))
    print("wrote", out)


if __name__ == "__main__":
    root = Path(__file__).parents[1]
    write(root / "entries" / "entry-1.html", "none", blur=False)
    if "--variants" in sys.argv:
        pv = Path(__file__).parent / "preview"
        write(pv / "hero-flat.html", "none", blur=False)
        write(pv / "hero-tilt10.html", "perspective(2400px) rotateX(10deg)")

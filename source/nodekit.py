"""SNAP node kit — parametric geometry for the workflow-canvas node shapes.

Every shape is a signed-distance field (exact primitives + smooth booleans), so the input notch and the output tab
are part of the outline itself, with rounded fillets where they meet the edge. Each field is sampled at high resolution and
traced with potrace into clean Bezier paths. Output: shapes.json (paths + port anchors) used by the boards and the demo.

    python3 nodekit.py            # writes shapes.json next to this file
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

RES = 8           # samples per unit (1 unit = 1 px at 100 % zoom)
PAD = 24          # room around the box for tabs and selection rings
SOCKET_R = 14     # input notch radius
PLUG_R = 12       # output tab radius
PORT_FILLET = 2.6   # fillet where a port meets the outline
BEVEL = 2.2       # thickness of the top light / bottom shade crescents
SEL_GAP = 7       # selection ring distance from the outline


# ----------------------------------------------------------------------------- primitives
def sd_circle(X, Y, cx, cy, r):
    return np.hypot(X - cx, Y - cy) - r


def sd_box(X, Y, x0, y0, x1, y1, r=0.0):
    cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    r = min(r, hw, hh)
    qx = np.abs(X - cx) - hw + r
    qy = np.abs(Y - cy) - hh + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_box4(X, Y, x0, y0, x1, y1, rtl, rtr, rbr, rbl):
    cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    r = np.where(X < cx, np.where(Y < cy, rtl, rbl), np.where(Y < cy, rtr, rbr)).astype(X.dtype)
    qx = np.abs(X - cx) - hw + r
    qy = np.abs(Y - cy) - hh + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_ellipse(X, Y, cx, cy, a, b):
    px, py = X - cx, Y - cy
    k0 = np.hypot(px / a, py / b)
    k1 = np.hypot(px / (a * a), py / (b * b))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def sd_poly(X, Y, pts):
    """Exact signed distance to a convex polygon (all polygons in this kit are convex)."""
    v = np.asarray(pts, np.float32)
    n = len(v)
    c = v.mean(axis=0)
    dmin, hp = None, None
    for i in range(n):
        p, q = v[i], v[(i + 1) % n]
        ex, ey = float(q[0] - p[0]), float(q[1] - p[1])
        L2 = ex * ex + ey * ey
        wx = X - float(p[0])
        wy = Y - float(p[1])
        t = np.clip((wx * ex + wy * ey) * (1.0 / L2), 0.0, 1.0)
        dx = wx - ex * t
        dy = wy - ey * t
        d2 = dx * dx + dy * dy
        dmin = d2 if dmin is None else np.minimum(dmin, d2, out=dmin)
        nx, ny = ey, -ex
        if (float(c[0]) - float(p[0])) * nx + (float(c[1]) - float(p[1])) * ny > 0:
            nx, ny = -nx, -ny
        L = math.sqrt(L2)
        h = (wx * (nx / L) + wy * (ny / L))
        hp = h if hp is None else np.maximum(hp, h, out=hp)
    d = np.sqrt(dmin)
    return np.where(hp > 0, d, -d)


def inset_poly(pts, d):
    """Move every edge of a convex polygon inward by d (a number or one per edge)."""
    v = np.asarray(pts, float)
    n = len(v)
    ds = [d] * n if np.isscalar(d) else list(d)
    c = v.mean(axis=0)
    lines = []
    for i in range(n):
        p, q = v[i], v[(i + 1) % n]
        e = q - p
        nrm = np.array([-e[1], e[0]]) / np.hypot(*e)
        if np.dot(nrm, c - p) < 0:
            nrm = -nrm
        lines.append((p + nrm * ds[i], e))
    out = []
    for i in range(n):
        (p1, e1), (p2, e2) = lines[i - 1], lines[i]
        den = e1[0] * e2[1] - e1[1] * e2[0]
        t = ((p2 - p1)[0] * e2[1] - (p2 - p1)[1] * e2[0]) / den
        out.append(p1 + t * e1)
    return [tuple(map(float, p)) for p in out]


def sd_rpoly(X, Y, pts, r, inset=0.0):
    """Convex polygon with every corner rounded by r (optionally inset first)."""
    return sd_poly(X, Y, inset_poly(pts, inset + r)) - r


def smin(a, b, r):
    """Smooth union with a circular fillet of radius r."""
    if r <= 0:
        return np.minimum(a, b)
    k = r / (1 - math.sqrt(0.5))
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - k * 0.5 * (1 + h - np.sqrt(np.maximum(1 - h * (h - 2), 0)))


def smax(a, b, r):
    return -smin(-a, -b, r)


# ----------------------------------------------------------------------------- the family
# Each entry: box size, finish, base(X, Y) field, optional hole(X, Y, f_sockets) field, extra layers, label centre.
# finish: solid | glass | window (solid frame + see-through cut-out) | line (outline only, see-through)

def _chamfer_pts(W, H, c):
    return [(c, 0), (W - c, 0), (W, c), (W, H - c), (W - c, H), (c, H), (0, H - c), (0, c)]


def _hex_pts(W, H, d):
    return [(d, 0), (W - d, 0), (W, H / 2), (W - d, H), (d, H), (0, H / 2)]


SHAPES: dict[str, dict] = {}


def shape(name, W, H, finish, label, **kw):
    def deco(fn):
        SHAPES[name] = dict(name=name, W=W, H=H, finish=finish, label=label, base=fn, **kw)
        return fn
    return deco


@shape("card", 224, 112, "solid", "Rounded card")
def _card(X, Y):
    return sd_box(X, Y, 0, 0, 224, 112, 24)


@shape("pill", 224, 96, "glass", "Pill")
def _pill(X, Y):
    return sd_box(X, Y, 0, 0, 224, 96, 48)


@shape("ticket", 224, 112, "solid", "Ticket", stitch=7)
def _ticket(X, Y):
    b = sd_box(X, Y, 0, 0, 224, 112, 2)
    bites = np.minimum.reduce([sd_circle(X, Y, x, y, 20) for x, y in ((0, 0), (224, 0), (224, 112), (0, 112))])
    return smax(b, -bites, 3)


_CH = _chamfer_pts(224, 112, 30)


@shape("chamfer", 224, 112, "window", "Cut corner",
       hole=lambda X, Y, f: sd_rpoly(X, Y, inset_poly(_CH, [14, 13, 24, 13, 14, 13, 24, 13]), 4))
def _chamfer(X, Y):
    return sd_rpoly(X, Y, _CH, 5)


_HX = _hex_pts(224, 112, 34)


@shape("hex", 224, 112, "solid", "Hexagon",
       face=lambda X, Y: sd_rpoly(X, Y, _HX, 7, inset=9))
def _hex(X, Y):
    return sd_rpoly(X, Y, _HX, 13)


@shape("orb", 144, 144, "orb", "Orb")
def _orb(X, Y):
    return sd_circle(X, Y, 72, 72, 72)


@shape("badge", 140, 140, "window", "Scallop",
       hole=lambda X, Y, f: sd_circle(X, Y, 70, 70, 45))
def _badge(X, Y):
    th = np.arctan2(Y - 70, X - 70)
    return (np.hypot(X - 70, Y - 70) - (66.2 + 3.4 * np.cos(20 * th))) / 1.12


@shape("window", 224, 128, "split", "Window", label_y=80,
       face=lambda X, Y: np.maximum(sd_box(X, Y, 0, 0, 224, 128, 18), Y - 32))
def _window(X, Y):
    return sd_box(X, Y, 0, 0, 224, 128, 18)


_CV_OUT = [(0, 0), (206, 0), (240, 52), (206, 104), (0, 104)]
_CV_TRI = [(-34, -52), (34, 52), (-34, 156)]


@shape("chevron", 240, 104, "solid", "Chevron", label_x=128)
def _chevron(X, Y):
    return smax(sd_rpoly(X, Y, _CV_OUT, 8), -sd_rpoly(X, Y, _CV_TRI, 7), 6)


_DM = [(80, 0), (160, 64), (80, 128), (0, 64)]


@shape("diamond", 160, 128, "line", "Diamond", ring=10)
def _diamond(X, Y):
    return sd_rpoly(X, Y, _DM, 14)


@shape("leaf", 224, 112, "glass", "Leaf")
def _leaf(X, Y):
    return sd_box4(X, Y, 0, 0, 224, 112, 46, 12, 46, 12)


@shape("oval", 224, 120, "line", "Oval", ring=10)
def _oval(X, Y):
    return sd_ellipse(X, Y, 112, 60, 112, 60)


@shape("square", 128, 128, "gap", "Frame", gap=(8, 6))
def _square(X, Y):
    return sd_box(X, Y, 0, 0, 128, 128, 36)


@shape("folder", 224, 120, "solid", "Folder", label_y=70, port_y=70,
       face=lambda X, Y: np.maximum(smin(sd_box(X, Y, 0, 18, 224, 120, 16), sd_box(X, Y, 0, 0, 96, 44, 13), 9), Y - 18))
def _folder(X, Y):
    return smin(sd_box(X, Y, 0, 18, 224, 120, 16), sd_box(X, Y, 0, 0, 96, 44, 13), 9)


@shape("arch", 136, 152, "window", "Arch", label_y=96, port_y=96,
       hole=lambda X, Y, f: np.minimum(sd_circle(X, Y, 68, 68, 44),
                                       sd_box4(X, Y, 24, 68, 112, 128, 0, 0, 9, 9)))
def _arch(X, Y):
    return np.minimum(sd_circle(X, Y, 68, 68, 68), sd_box4(X, Y, 0, 68, 136, 152, 0, 0, 18, 18))


# ----------------------------------------------------------------------------- build
def _grid(W, H):
    nx, ny = int(round((W + 2 * PAD) * RES)), int(round((H + 2 * PAD) * RES))
    xs = ((np.arange(nx) + 0.5) / RES - PAD).astype(np.float32)
    ys = ((np.arange(ny) + 0.5) / RES - PAD).astype(np.float32)
    return np.meshgrid(xs, ys)


def _edges(base, W, H, y):
    xs = np.linspace(-PAD, W + PAD, int((W + 2 * PAD) * 40)).astype(np.float32)
    f = base(xs, np.full_like(xs, y))
    inside = np.where(f < 0)[0]
    return float(xs[inside[0]]), float(xs[inside[-1]])


def port_ys(H, n, centre):
    if n == 1:
        return [centre]
    step = 44 if n == 2 else 36
    return [centre + (i - (n - 1) / 2) * step for i in range(n)]


def make_fields(spec, n_in=1, n_out=1, cache=None):
    """Fields of one variant. cache holds the base / face / hole fields already sampled on the grid."""
    W, H, base = spec["W"], spec["H"], spec["base"]
    cy = spec.get("port_y", H / 2)
    ins, outs = [], []
    for y in port_ys(H, n_in, cy):
        xl, _ = _edges(base, W, H, y)
        ins.append((round(xl, 2), y))
    for y in port_ys(H, n_out, cy):
        _, xr = _edges(base, W, H, y)
        outs.append((round(xr, 2), y))
    X, Y, B = cache["X"], cache["Y"], cache["B"]
    fs = B
    for x, y in ins:
        fs = smax(fs, -sd_circle(X, Y, x, y, SOCKET_R), PORT_FILLET)
    sil = B
    for x, y in outs:
        sil = smin(sil, sd_circle(X, Y, x, y, PLUG_R), PORT_FILLET)
    for x, y in ins:
        sil = smax(sil, -sd_circle(X, Y, x, y, SOCKET_R), PORT_FILLET)
    fin = spec["finish"]
    hole = None
    if "hole" in spec:
        hole = cache["HOLE"]
    elif fin == "line":
        hole = fs + spec["ring"]
    elif fin == "gap":
        a, g = spec["gap"]
        hole = np.maximum(fs + a, -(fs + a + g))
    body = sil if hole is None else np.maximum(sil, -hole)
    return dict(ins=ins, outs=outs, sil=sil, body=body, hole=hole)


def _shift(mask, dy_px):
    """mask moved down by dy_px rows (negative = up); rows that enter are empty."""
    out = np.zeros_like(mask)
    if dy_px > 0:
        out[dy_px:] = mask[:-dy_px]
    elif dy_px < 0:
        out[:dy_px] = mask[-dy_px:]
    else:
        out[:] = mask
    return out


def trace(mask: np.ndarray, W, H) -> str:
    """Trace a boolean mask (True = inside) into an SVG path in node units."""
    ny, nx = mask.shape
    img = Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)).convert("1")
    with tempfile.TemporaryDirectory() as td:
        pbm, svg = Path(td) / "m.pbm", Path(td) / "m.svg"
        img.save(pbm)
        subprocess.run(["potrace", str(pbm), "-s", "-o", str(svg), "-t", "4", "-a", "1.0", "-O", "0.25"], check=True)
        txt = svg.read_text()
    ds = re.findall(r'<path d="([^"]+)"', txt)
    out = []
    for d in ds:
        out.append(_potrace_to_units(d, ny))
    return " ".join(out)


def _potrace_to_units(d: str, ny: int) -> str:
    toks = re.findall(r"[MmLlCcZz]|-?\d+(?:\.\d+)?", d)
    i, cmd, cx, cy, sx, sy = 0, None, 0.0, 0.0, 0.0, 0.0
    parts = []

    def u(x, y):  # potrace units (0.1 px, y up) -> node units
        px, py = x * 0.1, ny - y * 0.1
        return px / RES - PAD, py / RES - PAD

    def fmt(x, y):
        a, b = u(x, y)
        return f"{a:.2f} {b:.2f}"

    while i < len(toks):
        t = toks[i]
        if re.match(r"[MmLlCcZz]", t):
            cmd = t
            i += 1
            if cmd in "Zz":
                parts.append("Z")
                cx, cy = sx, sy
            continue
        if cmd in "Mm":
            x, y = float(toks[i]), float(toks[i + 1])
            i += 2
            if cmd == "m":
                x, y = cx + x, cy + y
            cx, cy, sx, sy = x, y, x, y
            parts.append("M" + fmt(x, y))
            cmd = "l" if cmd == "m" else "L"
        elif cmd in "Ll":
            x, y = float(toks[i]), float(toks[i + 1])
            i += 2
            if cmd == "l":
                x, y = cx + x, cy + y
            cx, cy = x, y
            parts.append("L" + fmt(x, y))
        elif cmd in "Cc":
            vals = [float(v) for v in toks[i:i + 6]]
            i += 6
            if cmd == "c":
                vals = [cx + vals[0], cy + vals[1], cx + vals[2], cy + vals[3], cx + vals[4], cy + vals[5]]
            cx, cy = vals[4], vals[5]
            parts.append("C" + " ".join(fmt(vals[k], vals[k + 1]) for k in (0, 2, 4)))
    return "".join(parts)


_CACHE: dict = {}


def _cache(name):
    if _CACHE.get("name") != name:
        spec = SHAPES[name]
        X, Y = _grid(spec["W"], spec["H"])
        c = dict(name=name, X=X, Y=Y, B=spec["base"](X, Y).astype(np.float32))
        if "hole" in spec:
            c["HOLE"] = spec["hole"](X, Y, None)
        if "face" in spec:
            c["FACE"] = spec["face"](X, Y)
        _CACHE.clear()
        _CACHE.update(c)
    return _CACHE


def build_variant(name, n_in=1, n_out=1):
    spec = SHAPES[name]
    W, H = spec["W"], spec["H"]
    c = _cache(name)
    F = make_fields(spec, n_in, n_out, c)
    v = dict(name=name, W=W, H=H, finish=spec["finish"], label=spec["label"], pad=PAD,
             n_in=n_in, n_out=n_out,
             ins=[[x, y] for x, y in F["ins"]],
             outs=[[x + PLUG_R, y] for x, y in F["outs"]],
             plugs=[[x, y] for x, y in F["outs"]],
             label_xy=[spec.get("label_x", W / 2), spec.get("label_y", H / 2)])
    fsil, fbody = F["sil"], F["body"]
    mb = fbody < 0
    k = int(round(BEVEL * RES))
    v["sil"] = trace(fsil < 0, W, H)
    v["body"] = trace(mb, W, H)
    v["sel"] = trace(fsil < SEL_GAP, W, H)
    v["hi"] = trace(mb & ~_shift(mb, k), W, H)       # top-facing edges catch the light
    v["lo"] = trace(mb & ~_shift(mb, -k), W, H)      # bottom-facing edges fall into shade
    if F["hole"] is not None:
        v["hole"] = trace((F["hole"] < 0) & (fsil < 0), W, H)
    if "FACE" in c:
        v["face"] = trace((c["FACE"] < 0) & mb, W, H)
    if "stitch" in spec:
        v["stitch"] = trace(fsil < -spec["stitch"], W, H)
    return v


VARIANTS = [(n, 1, 1) for n in SHAPES] + [
    ("card", 1, 2), ("card", 2, 1), ("hex", 2, 1), ("square", 2, 1), ("chamfer", 1, 2),
    ("pill", 1, 2), ("ticket", 2, 1), ("leaf", 1, 2), ("window", 2, 1), ("orb", 1, 2), ("chevron", 1, 2),
    ("oval", 2, 1), ("badge", 1, 2), ("folder", 1, 2), ("diamond", 1, 2),
    ("orb", 0, 1), ("pill", 0, 1), ("badge", 0, 1),
]


def main(argv):
    only = set(argv[1:])
    out = Path(__file__).with_name("shapes.json")
    data = json.loads(out.read_text()) if out.exists() and only else {}
    for n, a, b in sorted(VARIANTS, key=lambda t: list(SHAPES).index(t[0])):
        key = f"{n}-{a}x{b}"
        if only and n not in only:
            continue
        data[key] = build_variant(n, a, b)
        print("built", key, flush=True)
    out.write_text(json.dumps(data, separators=(",", ":")))
    print("wrote", out, round(out.stat().st_size / 1024), "KB")


if __name__ == "__main__":
    main(sys.argv)

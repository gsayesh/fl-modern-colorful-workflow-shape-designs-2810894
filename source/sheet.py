import sys
sys.path.insert(0, '.')
from kit import *
names = list(dict.fromkeys(k.split('-')[0] for k in SHAPES))
cols = list(PALETTE.values())
def grid(theme, y0):
    out = []
    for i, n in enumerate(names):
        r, c = divmod(i, 5)
        v = SHAPES[f"{n}-1x1"]
        cx, cy = 160 + c * 310, y0 + 110 + r * 190
        out.append(node(f"{n}-1x1", cx - v["W"] / 2, cy - v["H"] / 2, cols[i % len(cols)], selected=(i == 0)))
    return "".join(out)
body = f'''<div class="light" style="position:absolute;left:0;top:0;width:1600px;height:620px">{grid("light", 0)}</div>
<div class="dark" style="position:absolute;left:0;top:620px;width:1600px;height:620px">{grid("dark", 0)}</div>'''
css = '''.light{background:#F3F5F9 radial-gradient(circle,#CBD2DE 1.2px,transparent 1.3px) 0 0/24px 24px;--canvas:#F3F5F9;--canvas-ink:#1A1F33;--nd-shadow:drop-shadow(0 1px 1px rgb(20 24 50/.16)) drop-shadow(0 8px 12px color-mix(in oklab,var(--c) 30%,transparent));--sel:#1A1F33}
.dark{background:#10142A radial-gradient(circle,#2A3152 1.2px,transparent 1.3px) 0 0/24px 24px;--canvas:#10142A;--canvas-ink:#EEF1FA;--nd-shadow:drop-shadow(0 10px 16px rgb(0 0 0/.5));--sel:#fff}'''
open('preview/sheet.html', 'w').write(page(body, 1600, 1240, css))

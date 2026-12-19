"""build/index.html — a live, self-contained demo of the node family: drag nodes, recolor with one value, switch the canvas."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kit import PALETTE as P, SHAPES, node, page  # noqa: E402
from boards import THEMES, logo_glyph  # noqa: E402

S = .8
NODES = [
    ("orb", "orb-0x1", 50, 130, "sky"), ("pill", "pill-0x1", 30, 390, "violet"), ("badge", "badge-0x1", 64, 590, "amber"),
    ("card", "card-2x1", 320, 220, "coral"), ("ticket", "ticket-1x1", 320, 600, "orange"),
    ("hex", "hex-2x1", 600, 410, "mint"), ("leaf", "leaf-1x1", 600, 120, "pink"),
    ("chamfer", "chamfer-1x1", 890, 250, "lime"), ("window", "window-1x1", 890, 480, "sky"), ("diamond", "diamond-1x1", 935, 615, "pink"),
]
LINKS = [("orb", "card", 0, 0), ("pill", "card", 0, 1), ("card", "hex", 0, 0), ("card", "leaf", 0, 0), ("badge", "ticket", 0, 0),
         ("ticket", "hex", 0, 1), ("hex", "chamfer", 0, 0), ("hex", "window", 0, 0), ("ticket", "diamond", 0, 0)]

data = {"nodes": {}, "links": [list(l) for l in LINKS], "s": S}
html_nodes = []
for nid, key, x, y, col in NODES:
    v = SHAPES[key]
    data["nodes"][nid] = {"x": x, "y": y, "pad": v["pad"], "ins": v["ins"], "outs": v["outs"], "c": P[col]}
    html_nodes.append(node(key, x, y, P[col], scale=S, selected=True).replace('<svg class="nd', f'<svg data-id="{nid}" class="nd', 1))

swatches = "".join(f'<button class="sw" data-c="{c}" style="--c:{c}" aria-label="color {n}"></button>' for n, c in P.items())

body = f"""<div id="vp"><div id="world" class="world light">
  <div id="canvas" class="canvas"></div>
  <svg id="wires" width="1200" height="760" viewBox="0 0 1200 760"><defs id="wdefs"></defs><g id="wunder"></g><g id="wover"></g><g id="wjack"></g><g id="wpulse"></g></svg>
  {''.join(html_nodes)}
  <div class="bar">
    <div class="brand">{logo_glyph(30)}<div><b>Snap node shapes</b><span>Live demo</span></div></div>
    <div class="tools"><div class="sws">{swatches}</div><i></i>
      <div class="seg" id="seg"><button data-t="light" class="on">Light</button><button data-t="sand">Sand</button><button data-t="dark">Dark</button></div></div>
  </div>
  <div class="hint" id="hint">Drag any node · click a node, then a color · notch = input, tab = output</div>
</div></div>"""

css = THEMES + """
@property --c{syntax:'<color>';inherits:true;initial-value:#5468FF}
html,body{width:100%!important;height:100%!important;background:#0b0d1a}
#vp{position:fixed;inset:0;overflow:hidden;display:grid;place-items:center}
.world{position:relative;width:1200px;height:760px;transform-origin:50% 50%;flex:none;overflow:hidden;transition:background-color .7s ease}
.canvas{position:absolute;inset:0;transition:opacity .7s ease;will-change:transform}
.world.light{background:#F3F5F9}
.world.light .canvas{background:radial-gradient(circle,#C9D0DC 1.3px,transparent 1.5px) 0 0/26px 26px}
.world.sand{background:#F3EDE3;--canvas:#F3EDE3;--canvas-ink:#2B2620;--sel:#2B2620;--glass:30%}
.world.sand .nd{--nd-shadow:drop-shadow(0 1px 1px rgb(40 30 20/.14)) drop-shadow(0 10px 14px color-mix(in oklab,var(--c) 30%,transparent))}
.world.sand .canvas{background:radial-gradient(circle,#DACFBD 1.3px,transparent 1.5px) 0 0/26px 26px}
.world.dark{background:#10142A}
.world.dark .canvas{background:radial-gradient(circle,#2B3356 1.3px,transparent 1.5px) 0 0/26px 26px}
#wires{position:absolute;left:0;top:0;overflow:visible;pointer-events:none;will-change:transform}
.nd{cursor:grab;transition:--c .7s ease;touch-action:none;will-change:transform}
.nd.nd.dragging{cursor:grabbing;--nd-shadow:drop-shadow(0 3px 4px rgb(20 24 50/.12)) drop-shadow(0 24px 30px color-mix(in oklab,var(--c) 42%,transparent))}
.nd .sel{transition:opacity .3s}
.nd:not([data-id="hex"]) .sel{opacity:0}
.bar{position:absolute;left:16px;right:16px;top:14px;height:58px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;border-radius:18px;
  background:rgb(255 255 255/.94);box-shadow:0 1px 2px rgb(20 24 50/.08),0 14px 30px -18px rgb(20 24 50/.35)}
.world.dark .bar{background:rgb(24 29 58/.88);box-shadow:0 0 0 1px rgb(255 255 255/.06),0 14px 30px -18px rgb(0 0 0/.6)}
.brand{display:flex;align-items:center;gap:12px}
.brand b{display:block;font:700 16px/1.1 'Bricolage Grotesque',sans-serif;color:#12162B;letter-spacing:-.01em}
.brand span{font:600 12px/1 Figtree,sans-serif;color:#2E9E73}
.world.dark .brand b{color:#EEF1FA}
.tools{display:flex;align-items:center;gap:14px}
.tools>i{width:1px;height:26px;background:rgb(120 130 160/.3)}
.sws{display:flex;gap:7px}
.sw{width:26px;height:26px;border-radius:8px;border:0;background:var(--c);box-shadow:inset 0 -3px 0 rgb(0 0 0/.14);cursor:pointer;transition:transform .15s,box-shadow .15s}
.sw:hover{transform:translateY(-2px)}
.sw.on{box-shadow:0 0 0 2px #fff,0 0 0 4px #12162B}
.world.dark .sw.on{box-shadow:0 0 0 2px #10142A,0 0 0 4px #fff}
.seg{display:flex;background:rgb(120 130 160/.14);border-radius:11px;padding:3px}
.seg button{border:0;background:transparent;font:650 13px/1 Figtree,sans-serif;color:#5B6478;padding:9px 13px;border-radius:8px;cursor:pointer}
.seg button.on{background:#fff;color:#12162B;box-shadow:0 1px 2px rgb(20 24 50/.12)}
.world.dark .seg button{color:#AEB6CC}.world.dark .seg button.on{background:#2B3356;color:#fff;box-shadow:none}
.sw:focus-visible,.seg button:focus-visible{outline:2px solid #5468FF;outline-offset:2px}
.hint{position:absolute;left:50%;bottom:16px;transform:translateX(-50%);font:600 13px/1 Figtree,sans-serif;color:#5B6478;background:rgb(255 255 255/.85);
  padding:10px 14px;border-radius:999px;box-shadow:0 1px 3px rgb(20 24 50/.12);white-space:nowrap}
.world.dark .hint{background:rgb(24 29 58/.9);color:#AEB6CC}
@media (prefers-reduced-motion:reduce){.nd,.world,.canvas{transition:none}}
.frame,.frame .canvas,.frame .nd{transition:none!important}
.tour .nd{transition:none}
"""

js = """<script>
const D = __DATA__;
const world = document.getElementById('world'), vp = document.getElementById('vp');
const NS = 'http://www.w3.org/2000/svg';
const el = {}; document.querySelectorAll('.nd[data-id]').forEach(n => el[n.dataset.id] = n);
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function fit(){ const k = Math.min(innerWidth/1200, innerHeight/760); world.style.transform = 'scale(' + k + ')'; world.dataset.k = k; }
addEventListener('resize', fit); fit();
function P(id, kind, i){ const n = D.nodes[id], p = n[kind][i]; return [n.x + p[0]*D.s, n.y + p[1]*D.s]; }
function curve(a, b){ const dx = Math.max(60, Math.abs(b[0]-a[0])*.5); return [a, [a[0]+dx, a[1]], [b[0]-dx, b[1]], b]; }
function bez(c, t){ const m = 1-t; return [0,1].map(k => m*m*m*c[0][k] + 3*m*m*t*c[1][k] + 3*m*t*t*c[2][k] + t*t*t*c[3][k]); }
const defs = document.getElementById('wdefs'), under = document.getElementById('wunder'), over = document.getElementById('wover'),
      jack = document.getElementById('wjack'), pulseG = document.getElementById('wpulse');
const W = D.links.map((l, k) => {
  const g = document.createElementNS(NS, 'linearGradient'); g.id = 'g' + k; g.setAttribute('gradientUnits', 'userSpaceOnUse');
  const s0 = document.createElementNS(NS, 'stop'), s1 = document.createElementNS(NS, 'stop'); s1.setAttribute('offset', '1');
  g.append(s0, s1); defs.append(g);
  const mk = (parent, attrs) => { const e = document.createElementNS(NS, parent === pulseG || parent === jack ? 'circle' : 'path'); for (const a in attrs) e.setAttribute(a, attrs[a]); parent.append(e); return e; };
  const u = mk(under, {fill:'none', stroke:'url(#g'+k+')', 'stroke-width':10, 'stroke-opacity':.13, 'stroke-linecap':'round'});
  const o = mk(over, {fill:'none', stroke:'url(#g'+k+')', 'stroke-width':3.7, 'stroke-linecap':'round'});
  const j = mk(jack, {r:5.8, 'stroke-width':2});
  const h = mk(pulseG, {r:6, 'fill-opacity':.28}), d = mk(pulseG, {r:2.9, fill:'#fff'});
  return {l, g, s0, s1, u, o, j, h, d, off: (k*0.37)%1};
});
function colorOf(id){ return getComputedStyle(el[id]).getPropertyValue('--c').trim() || D.nodes[id].c; }
function draw(){
  W.forEach(w => {
    const [a, b, oi, ii] = w.l, A = P(a, 'outs', oi), B = P(b, 'ins', ii), c = curve([A[0]-5, A[1]], B);
    const d = 'M' + c[0] + 'C' + c[1] + ' ' + c[2] + ' ' + c[3];
    w.u.setAttribute('d', d); w.o.setAttribute('d', d); w.c = c;
    w.g.setAttribute('x1', A[0]); w.g.setAttribute('x2', B[0]); w.g.setAttribute('y1', 0); w.g.setAttribute('y2', 0);
    const ca = colorOf(a), cb = colorOf(b);
    w.s0.setAttribute('stop-color', ca); w.s1.setAttribute('stop-color', cb);
    w.j.setAttribute('cx', B[0]); w.j.setAttribute('cy', B[1]); w.j.setAttribute('fill', cb);
    w.j.setAttribute('stroke', getComputedStyle(world).getPropertyValue('--canvas') || '#F3F5F9'); w.ca = ca; w.cb = cb;
  });
}
let dirtyUntil = 0, lastPulse = 0, demo = !reduce, sel = 'hex';
function dirty(ms){ dirtyUntil = Math.max(dirtyUntil, performance.now() + (ms || 0)); }
function pulsesAt(sec){
  W.forEach(w => { const p = ((sec/2.5) + w.off) % 1, q = bez(w.c, p);
    w.h.setAttribute('cx', q[0]); w.h.setAttribute('cy', q[1]); w.d.setAttribute('cx', q[0]); w.d.setAttribute('cy', q[1]);
    w.h.setAttribute('fill', p < .5 ? w.ca : w.cb); });
}
function norm(c){ c = String(c).trim().toLowerCase();
  if (c[0] === '#') { const n = parseInt(c.slice(1), 16); return 'rgb(' + (n >> 16 & 255) + ',' + (n >> 8 & 255) + ',' + (n & 255) + ')'; }
  return c.replace(/\\s/g, ''); }
// ---- the tour: one pure function of time. The live page plays it until the visitor touches anything;
// ---- renderAt(t) draws any moment of it (the GIF is made from those frames).
const LOOP = 5;
const C = {mint:'#2CC79B', royal:'#5468FF', coral:'#FF6B5E', sky:'#3D9DF5', violet:'#8E5CF7', lime:'#8CCB3E', amber:'#FFC23D'};
const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x*x*(3 - 2*x);
function track(t, keys){ let v = keys[0][2], goal = keys[0][2];
  for (const [t0, t1, a, b] of keys){
    if (t >= t1) { v = b; goal = b; }
    else if (t > t0) { goal = b; v = 'color-mix(in oklab, ' + a + ', ' + b + ' ' + (ease((t - t0)/(t1 - t0))*100).toFixed(1) + '%)'; break; }
    else break; }
  return [v, goal]; }
function num(t, keys){ let v = keys[0][2];
  for (const [t0, t1, a, b] of keys){ if (t >= t1) v = b; else if (t > t0) return a + (b - a)*ease((t - t0)/(t1 - t0)); else break; }
  return v; }
const L0 = {x: D.nodes.leaf.x, y: D.nodes.leaf.y};
function stateAt(t){ return {
  theme: t < 1.0 ? 'light' : t < 2.9 ? 'dark' : t < 4.6 ? 'sand' : 'light',
  hex: track(t, [[0.35, 0.85, C.mint, C.royal], [2.1, 2.6, C.royal, C.coral], [3.9, 4.4, C.coral, C.mint]]),
  window: track(t, [[1.3, 1.8, C.sky, C.violet], [4.0, 4.5, C.violet, C.sky]]),
  chamfer: track(t, [[3.1, 3.6, C.lime, C.amber], [4.15, 4.55, C.amber, C.lime]]),
  dx: num(t, [[1.5, 2.4, 0, 44], [3.4, 4.3, 44, 0]]),
  dy: num(t, [[1.5, 2.4, 0, 62], [3.4, 4.3, 62, 0]]),
}; }
let curTheme = '';
function moveNode(id, x, y){ const N = D.nodes[id]; N.x = x; N.y = y; el[id].style.left = (x - N.pad*D.s) + 'px'; el[id].style.top = (y - N.pad*D.s) + 'px'; }
function applyAt(t){
  const s = stateAt(t);
  if (s.theme !== curTheme) { theme(s.theme); curTheme = s.theme; }
  ['hex', 'window', 'chamfer'].forEach(id => { el[id].style.setProperty('--c', s[id][0]); D.nodes[id].c = s[id][1]; });
  moveNode('leaf', L0.x + s.dx, L0.y + s.dy);
  el.leaf.classList.toggle('dragging', s.dx > 0.5 && s.dx < 43.5);
  draw(); pulsesAt(t); markSwatch();
}
const T0 = performance.now()/1000;
function tick(now){
  if (demo) applyAt((now/1000 - T0) % LOOP);
  else { if (now <= dirtyUntil + 16) draw();
         if (!reduce && now - lastPulse > 30) { lastPulse = now; pulsesAt(now/1000); } }
  requestAnimationFrame(tick);
}
function stopDemo(){ if (!demo) return; demo = false; world.classList.remove('tour'); el.leaf.classList.remove('dragging'); }
window.renderAt = t => { world.classList.add('frame'); demo = false; applyAt(t); };
// selection + recolor by hand
function select(id){ sel = id; Object.entries(el).forEach(([k, n]) => { const r = n.querySelector('.sel'); if (r) r.style.opacity = k === id ? 1 : 0; }); markSwatch(); }
function markSwatch(){ const c = norm(D.nodes[sel].c); document.querySelectorAll('.sw').forEach(b => b.classList.toggle('on', norm(b.dataset.c) === c)); }
function recolor(id, c){ el[id].style.setProperty('--c', c); D.nodes[id].c = c; dirty(900); markSwatch(); }
document.querySelectorAll('.sw').forEach(b => b.addEventListener('click', () => { stopDemo(); recolor(sel, b.dataset.c); }));
function theme(t){ world.classList.remove('light', 'sand', 'dark'); world.classList.add(t);
  document.querySelectorAll('#seg button').forEach(b => b.classList.toggle('on', b.dataset.t === t)); dirty(900); }
document.querySelectorAll('#seg button').forEach(b => b.addEventListener('click', () => { stopDemo(); theme(b.dataset.t); }));
// drag
let drag = null;
Object.entries(el).forEach(([id, n]) => {
  n.addEventListener('pointerdown', e => { stopDemo(); const k = +world.dataset.k || 1; drag = {id, n, sx: e.clientX, sy: e.clientY, x: D.nodes[id].x, y: D.nodes[id].y, k, moved: false};
    n.setPointerCapture(e.pointerId); n.classList.add('dragging'); });
  n.addEventListener('pointermove', e => { if (!drag || drag.n !== n) return; const dx = (e.clientX - drag.sx)/drag.k, dy = (e.clientY - drag.sy)/drag.k;
    if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
    moveNode(id, drag.x + dx, drag.y + dy); dirty(0); });
  n.addEventListener('pointerup', () => { if (!drag) return; n.classList.remove('dragging'); if (!drag.moved) select(id); drag = null; });
});
if (demo) world.classList.add('tour');
draw(); select('hex');
requestAnimationFrame(tick);
</script>"""

out = Path(__file__).parents[1] / "index.html"
html = page(body, 1200, 760, css, title="Snap node shapes — live demo")
html = html.replace("</body>", js.replace("__DATA__", json.dumps(data)) + "</body>")
html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Snap: a family of 15 colorful node shapes with built-in ports for workflow canvases.">')
out.write_text(html)
print("wrote", out)

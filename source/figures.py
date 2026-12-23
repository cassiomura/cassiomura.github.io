"""Draws the three figures of the portal as SVG, computed by the code of each project (paths of the three clones as arguments)."""
import json, random, sys
import numpy as np
cae, numerical, statistical = sys.argv[1:4]
out = sys.argv[4]
sys.path[:0] = [cae, numerical, statistical]
W, H = 400, 340
SEED = 11
def path(pts, close=False): return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ("Z" if close else "")
def svg(body): return f'<svg viewBox="0 0 {W} {H}" aria-hidden="true">{body}</svg>'

# Newton's method on the course's equation
from numerical_fundamentals.roots import newton
f, df = lambda x: x**3 - 2*x - 5, lambda x: 3*x*x - 2
it = newton(f, df, 1.3, 1e-10)
it = it[0] if isinstance(it, tuple) else it
print("newton", it)
X = lambda x: (x - 1.1) / (3.4 - 1.1) * W
Y = lambda y: 272 - y * 8.6
b = f'<path class="axis" d="M0 {Y(0)}H{W}"/>'
b += '<path class="curve" d="' + path([(X(x), Y(f(x))) for x in np.linspace(1.05, 3.45, 90)]) + '"/>'
steps = list(zip(it[:4], it[1:5]))
b += '<path class="drop" d="' + "".join(f"M{X(a):.1f} {Y(0):.1f}V{Y(f(a)):.1f}" for a, c in steps) + '"/>'
b += '<path class="tangent" d="' + "".join(f"M{X(a):.1f} {Y(f(a)):.1f}L{X(c):.1f} {Y(0):.1f}" for a, c in steps) + '"/>'
b += f'<circle class="answer" cx="{X(it[-1]):.1f}" cy="{Y(0)}" r="6"/>'
b += f'<circle class="start" cx="{X(it[0]):.1f}" cy="{Y(f(it[0])):.1f}" r="5"/>'
open(out + "/numerical.svg", "w", encoding="utf-8").write(svg(b))

# The cantilever plate of the CAE, solved by its own solver
from cae_lab.fixed_case import scene_model
from cae_fundamentals.analysis import run_linear_static_analysis
m = scene_model("ShellQuadrilateral4", "shell_membrane")
r = run_linear_static_analysis(m)
n = len(m.nodes); u = np.asarray(r.displacements)
nodes = list(m.nodes.values()) if isinstance(m.nodes, dict) else list(m.nodes)
els = list(m.elements.values()) if isinstance(m.elements, dict) else list(m.elements)
print(nodes[0], els[0], n, u.shape, abs(u).max())
xy = np.array([[p.x, p.y] for p in nodes]); d = np.stack([u[:n], u[n:2*n]], 1)
idx = {p.node_id: i for i, p in enumerate(nodes)}
s = 340 / np.ptp(xy[:, 0]); g = 120 / abs(d[:, 1]).max()
P0 = lambda q: ((q[0] - xy[:, 0].min()) * s, 66 + (xy[:, 1].max() - q[1]) * s)
def P1(i): a, c = P0(xy[i]); return a + d[i, 0] * g, c - d[i, 1] * g
lo, hi = xy.min(0), xy.max(0)
b = '<path class="ghost" d="' + path([P0(q) for q in ((lo[0], hi[1]), (hi[0], hi[1]), (hi[0], lo[1]), (lo[0], lo[1]))]) + '"/>'
b += '<path class="mesh" d="' + "".join(path([P1(idx[k]) for k in e.node_ids], True) for e in els) + '"/>'
tip = int(np.argmin(np.hypot(*(xy - [hi[0], lo[1]]).T))); t = P1(tip)
b += f'<path class="force" d="M{t[0]:.1f} {t[1]+8:.1f}v32m-7 -9l7 10l7 -10"/>'
b += f'<circle class="start" cx="{t[0]:.1f}" cy="{t[1]:.1f}" r="5"/>'
open(out + "/cae.svg", "w", encoding="utf-8").write(svg(b))
print("loads", m.nodal_loads if hasattr(m, "nodal_loads") else [k for k in vars(m)])
# What the page needs to bend the plate: the response is linear, so a fraction of the load gives that fraction of {u}
r1 = lambda q: [round(float(v), 1) for v in q]
json.dump({"at": [r1(P0(q)) for q in xy], "move": [r1((a * g, -c * g)) for a, c in d], "tip": tip, "drop": round(float(-d[tip, 1]), 4),
           "elements": [[idx[k] for k in e.node_ids] for e in els]}, open(out + "/plate.json", "w"), separators=(",", ":"))

# Branin's function and a Latin hypercube of the Statistical
from statistical_fundamentals.functions import branin
from statistical_fundamentals.sampling import latin_hypercube
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
x1, x2 = np.meshgrid(np.linspace(-5, 10, 121), np.linspace(0, 15, 81))
z = np.array([[branin(a, c) for a, c in zip(p, q)] for p, q in zip(x1, x2)])
SX = lambda v: (v + 5) / 15 * W; SY = lambda v: H - v / 15 * H
b = ""
for seg in plt.contour(x1, x2, z, levels=[3, 12, 28, 55, 100, 170]).allsegs:
    b += '<path class="level" d="' + "".join(path([(SX(a), SY(c)) for a, c in q[::2]] + [(SX(q[-1][0]), SY(q[-1][1]))]) for q in seg) + '"/>'
unit = latin_hypercube(12, 2, random.Random(SEED))
pts = [(-5 + 15*a, 15*c) for a, c in unit]
b += "".join(f'<circle class="design" cx="{SX(a):.1f}" cy="{SY(c):.1f}" r="3.8"/>' for a, c in pts)
b += '<path class="descent" pathLength="1" d=""/>'
b += "".join(f'<circle class="minimum" cx="{SX(a):.1f}" cy="{SY(c):.1f}" r="6"/>' for a, c in ((-np.pi, 12.275), (np.pi, 2.275), (9.42478, 2.475)))
b += '<circle class="start" r="5"/>'
open(out + "/statistical.svg", "w", encoding="utf-8").write(svg(b))
json.dump([[round(v, 4) for v in q] for q in pts], open(out + "/designs.json", "w"), separators=(",", ":"))
# What the page's own copies of the formulas must give (check.js)
json.dump({"newton": {str(x0): newton(f, df, x0, 1e-10)[0] if isinstance(newton(f, df, x0, 1e-10), tuple) else newton(f, df, x0, 1e-10) for x0 in (1.25, 1.3, 2.0, 3.3)},
           "branin": [branin(*q) for q in pts]}, open(out + "/check.json", "w"))

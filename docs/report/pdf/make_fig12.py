"""Figures 1 and 2 of the final report (method loop and a B*-tree example)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

OUT = sys.argv[1]
INK = "#1f2933"
EDGE = "#52606d"
ACCENT = "#c2410c"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def box(ax, x, y, w, h, title, lines, accent=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#fdecdf" if accent else "white", ec=ACCENT if accent else EDGE,
                                lw=1.8 if accent else 1.2))
    ax.text(x, y + h / 2 - 0.22, title, ha="center", va="center", fontweight="bold", color=INK, fontsize=10.5)
    for i, ln in enumerate(lines):
        ax.text(x, y + h / 2 - 0.55 - 0.27 * i, ln, ha="center", va="center", color="#3e4c59", fontsize=9)


def arrow(ax, p, q, label=None, lpos=None, style="-|>", conn="arc3"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=12, color=EDGE, lw=1.2,
                                 connectionstyle=conn))
    if label:
        ax.text(*lpos, label, ha="center", va="center", fontsize=9, color="#3e4c59")


# ---------- Figure 1: one SA step ----------
fig, ax = plt.subplots(figsize=(8.6, 3.6))
ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
W, H = 2.6, 1.35
box(ax, 1.7, 3.4, W, H, "B*-tree", ["current solution", "(Annealer state)"])
box(ax, 5.0, 3.4, W, H, "Random move", ["rotate, swap,", "move leaf / subtree"])
box(ax, 8.3, 3.4, W, H, "Packing", ["pre-order + contour", "-> x, y of each block"])
box(ax, 8.3, 1.1, W + 1.0, H, "Cost", ["area, HPWL, outline,", "Tmax (grid thermal model)"])
box(ax, 4.2, 1.1, W + 0.6, H, "Metropolis", ["accept if better, else", "with prob. exp(-Δ/T)"], accent=True)
arrow(ax, (3.0, 3.4), (3.7, 3.4))
arrow(ax, (6.3, 3.4), (7.0, 3.4))
arrow(ax, (8.3, 2.72), (8.3, 1.78))
arrow(ax, (6.7, 1.1), (5.8, 1.1))
arrow(ax, (2.7, 1.1), (1.7, 2.72), label="accept: new state\nreject: keep old", lpos=(3.15, 2.2),
      conn="angle,angleA=180,angleB=90,rad=0")
ax.text(10.9, 4.55, "every 10·n moves: T ← 0.95·T", ha="right", fontsize=9, color="#3e4c59")
ax.text(6.0, 0.12, "Benchmark (blocks, nets, outline) and synthetic power are read once, before the loop.",
        ha="center", fontsize=8.5, color="#616e7c")
fig.savefig(f"{OUT}/fig1_method_loop.png", dpi=220, bbox_inches="tight")
plt.close(fig)

# ---------- Figure 2: a B*-tree and its packing ----------
# Blocks (w, h) and tree: index -> (left, right). Same rules as BStarTree::pack.
blocks = {"A": (4, 2), "B": (2, 3), "C": (3, 1), "D": (2, 1), "E": (5, 1)}
tree = {"A": ("B", "C"), "B": ("D", None), "C": (None, "E"), "D": (None, None), "E": (None, None)}
parent = {c: p for p, (l, r) in tree.items() for c in (l, r) if c}
pos, segs = {}, []


def max_h(x1, x2):
    return max([t for a, b, t in segs if a < x2 and x1 < b] + [0])


stack = ["A"]
while stack:
    n = stack.pop()
    w, h = blocks[n]
    p = parent.get(n)
    if p is None:
        x = 0
    elif tree[p][0] == n:
        x = pos[p][0] + blocks[p][0]
    else:
        x = pos[p][0]
    y = max_h(x, x + w)
    pos[n] = (x, y)
    segs.append((x, x + w, y + h))
    l, r = tree[n]
    if r: stack.append(r)
    if l: stack.append(l)

fig, (at, af) = plt.subplots(1, 2, figsize=(8.6, 3.4), gridspec_kw={"width_ratios": [1, 1.25]})
at.set_xlim(-0.5, 4.5); at.set_ylim(-0.4, 3.6); at.axis("off")
node_xy = {"A": (2, 3.0), "B": (0.9, 1.9), "C": (3.1, 1.9), "D": (0.2, 0.8), "E": (3.8, 0.8)}
for p, (l, r) in tree.items():
    for c, lab in ((l, "left"), (r, "right")):
        if c:
            (x1, y1), (x2, y2) = node_xy[p], node_xy[c]
            at.plot([x1, x2], [y1, y2], color=EDGE, lw=1.2, zorder=1)
            at.text((x1 + x2) / 2 + (-0.28 if lab == "left" else 0.3), (y1 + y2) / 2 + 0.08, lab,
                    fontsize=8.5, color="#616e7c", ha="center")
for n, (x, y) in node_xy.items():
    at.add_patch(plt.Circle((x, y), 0.32, fc="#fdecdf" if n == "A" else "white",
                            ec=ACCENT if n == "A" else EDGE, lw=1.4, zorder=2))
    at.text(x, y, n, ha="center", va="center", fontweight="bold", zorder=3)
at.set_title("B*-tree", fontsize=10.5, fontweight="bold")
at.text(2, -0.3, "left child → to the right of its parent\nright child → on top, same x",
        ha="center", fontsize=8.5, color="#3e4c59")

colors = {"A": "#fdecdf", "B": "#e3f2fd", "C": "#e8f5e9", "D": "#fff8e1", "E": "#f3e5f5"}
for n, (x, y) in pos.items():
    w, h = blocks[n]
    af.add_patch(Rectangle((x, y), w, h, fc=colors[n], ec=INK, lw=1.2))
    af.text(x + w / 2, y + h / 2, f"{n}  ({w}×{h})", ha="center", va="center", fontsize=9.5)
W_ = max(x + blocks[n][0] for n, (x, y) in pos.items())
H_ = max(y + blocks[n][1] for n, (x, y) in pos.items())
af.set_xlim(-0.3, W_ + 0.3); af.set_ylim(-0.3, H_ + 0.4); af.set_aspect("equal")
af.set_xticks(range(0, W_ + 1)); af.set_yticks(range(0, H_ + 1))
af.tick_params(labelsize=8, colors="#616e7c")
for s in af.spines.values(): s.set_color("#9aa5b1")
af.grid(color="#e4e7eb", lw=0.6); af.set_axisbelow(True)
af.set_title("Packed floorplan", fontsize=10.5, fontweight="bold")
fig.tight_layout()
fig.savefig(f"{OUT}/fig2_bstar_example.png", dpi=220, bbox_inches="tight")
print(pos)

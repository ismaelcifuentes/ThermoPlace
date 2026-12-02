"""ThermoPlace - checks a floorplan prepared for HotSpot by `j15_tool ... filled`.

OWNER: Jose. Used by tools/test_j15_tools.sh; see tools/README.md.

usage: python3 tools/check_filled.py <best.flp> <prefix>_filled.flp <prefix>_filled.ptrace

Checks that:
  1. every real block of <best.flp> is in the filled floorplan, at the same place and size;
  2. no two rectangles overlap and all of them are inside the die;
  3. the rectangles cover the whole die (HotSpot does not accept gaps);
  4. the .ptrace lists the same names as the .flp, fillers have 0 W and real blocks more than 0 W.
Prints one line per check and exits with 1 if any check fails.
"""
import sys

TOL = 1e-12  # m^2 for areas, m for lengths (the .flp is in metres)


def read_flp(path):
    rects = {}
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 5 and not line.startswith("#"):
                name = parts[0]
                w, h, x, y = (float(v) for v in parts[1:5])
                rects[name] = (x, y, w, h)
    return rects


def read_ptrace(path):
    with open(path) as f:
        names = f.readline().split()
        powers = [float(v) for v in f.readline().split()]
    return names, powers


def main(best_path, filled_path, ptrace_path):
    best = read_flp(best_path)
    filled = read_flp(filled_path)
    names, powers = read_ptrace(ptrace_path)
    failures = []

    def check(ok, label):
        print(("PASS " if ok else "FAIL ") + label)
        if not ok:
            failures.append(label)

    # 1. Real blocks kept as they are.
    moved = [n for n, r in best.items()
             if n not in filled or any(abs(a - b) > 1e-9 for a, b in zip(r, filled[n]))]
    check(not moved, f"real blocks kept: {len(best)} of {len(best)}" if not moved
          else f"real blocks kept: {len(moved)} missing or moved, e.g. {moved[:3]}")

    # 2. Inside the die and no overlaps.
    die_w = max(x + w for x, y, w, h in filled.values())
    die_h = max(y + h for x, y, w, h in filled.values())
    outside = [n for n, (x, y, w, h) in filled.items() if x < -1e-9 or y < -1e-9 or w <= 0 or h <= 0]
    check(not outside, f"all {len(filled)} rectangles inside the die")
    items = list(filled.items())
    overlaps = []
    for i in range(len(items)):
        n1, (x1, y1, w1, h1) = items[i]
        for j in range(i + 1, len(items)):
            n2, (x2, y2, w2, h2) = items[j]
            ox = min(x1 + w1, x2 + w2) - max(x1, x2)
            oy = min(y1 + h1, y2 + h2) - max(y1, y2)
            if ox > 1e-9 and oy > 1e-9:
                overlaps.append((n1, n2))
    check(not overlaps, "no overlaps" if not overlaps else f"{len(overlaps)} overlaps, e.g. {overlaps[:3]}")

    # 3. Full coverage: with no overlaps, the areas must add up to the die area.
    area = sum(w * h for x, y, w, h in filled.values())
    cover = area / (die_w * die_h)
    check(abs(cover - 1.0) < 1e-6, f"die covered: {100 * cover:.6f} %")

    # 4. Power trace consistent with the floorplan.
    check(sorted(names) == sorted(filled) and len(names) == len(powers),
          f"ptrace has the same {len(filled)} names as the flp")
    by_name = dict(zip(names, powers))
    bad_fill = [n for n in names if n.startswith("_fill") and by_name[n] != 0.0]
    bad_real = [n for n in best if by_name.get(n, 0.0) <= 0.0]
    check(not bad_fill and not bad_real,
          f"fillers 0 W, real blocks > 0 W (total {sum(powers):.4f} W)")

    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))

"""Assemble the final ThermoPlace PDF source (Markdown) from the report sections.

- Part I (part1.md) + Part II (docs/report sections 1-7).
- One reference list for the whole document, numbered by first citation.
- Figures renumbered in order of appearance.
"""
import re
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
OUT = Path(sys.argv[2])
R = REPO / "docs" / "report"

REFS = {
    "esmaeil": 'H. Esmaeilzadeh, E. Blem, R. St. Amant, K. Sankaralingam and D. Burger, "Dark silicon and the end of multicore scaling," in *Proc. 38th Int. Symp. Computer Architecture (ISCA)*, 2011, pp. 365–376, doi:10.1145/2000064.2000108.',
    "skadron03": 'K. Skadron, M. R. Stan, W. Huang, S. Velusamy, K. Sankaranarayanan and D. Tarjan, "Temperature-aware microarchitecture," in *Proc. 30th ISCA*, 2003, pp. 2–13, doi:10.1109/ISCA.2003.1206984.',
    "adya": 'S. N. Adya and I. L. Markov, "Fixed-outline floorplanning: enabling hierarchical design," *IEEE Trans. VLSI Syst.*, vol. 11, no. 6, pp. 1120–1135, Dec. 2003, doi:10.1109/TVLSI.2003.817546.',
    "tap25d": 'Y. Ma, L. Delshadtehrani, C. Demirkiran, J. L. Abellán and A. Joshi, "TAP-2.5D: A thermally-aware chiplet placement methodology for 2.5D systems," in *Proc. Design, Automation & Test in Europe (DATE)*, 2021, doi:10.23919/DATE51398.2021.9474011.',
    "hotspot": 'W. Huang, S. Ghosh, S. Velusamy, K. Sankaranarayanan, K. Skadron and M. R. Stan, "HotSpot: A compact thermal modeling methodology for early-stage VLSI design," *IEEE Trans. VLSI Syst.*, vol. 14, no. 5, pp. 501–513, May 2006.',
    "bstar": 'Y.-C. Chang, Y.-W. Chang, G.-M. Wu and S.-W. Wu, "B\\*-Trees: A new representation for non-slicing floorplans," in *Proc. 37th ACM/IEEE Design Automation Conf. (DAC)*, 2000, pp. 458–463, doi:10.1109/DAC.2000.855354.',
    "wong": 'D. F. Wong and C. L. Liu, "A new algorithm for floorplan design," in *Proc. 23rd ACM/IEEE DAC*, 1986, pp. 101–107, doi:10.1145/318013.318030.',
    "seqpair": 'H. Murata, K. Fujiyoshi, S. Nakatake and Y. Kajitani, "VLSI module placement based on rectangle-packing by the sequence-pair," *IEEE Trans. Computer-Aided Design*, vol. 15, no. 12, pp. 1518–1524, Dec. 1996, doi:10.1109/43.552084.',
    "otree": 'P.-N. Guo, C.-K. Cheng and T. Yoshimura, "An O-tree representation of non-slicing floorplan and its applications," in *Proc. 36th DAC*, 1999, pp. 268–273, doi:10.1145/309847.309928.',
    "fastsa": 'T.-C. Chen and Y.-W. Chang, "Modern floorplanning based on B\\*-tree and fast simulated annealing," *IEEE Trans. Computer-Aided Design*, vol. 25, no. 4, pp. 637–650, Apr. 2006.',
    "ice3d": 'A. Sridhar, A. Vincenzi, M. Ruggiero, T. Brunschwiler and D. Atienza, "3D-ICE: Fast compact transient thermal modeling for 3D ICs with inter-tier liquid cooling," in *Proc. ICCAD*, 2010, pp. 463–470, doi:10.1109/ICCAD.2010.5653749.',
    "xiao": 'L. Xiao, S. Sinha, J. Xu and E. F. Y. Young, "Fixed-outline thermal-aware 3D floorplanning," in *Proc. 15th Asia and South Pacific Design Automation Conf. (ASP-DAC)*, 2010, pp. 561–567, doi:10.1109/ASPDAC.2010.5419822.',
    "rlplanner": 'Y. Duan, X. Liu, Z. Yu, H. Wu, L. Shao and X. Zhu, "RLPlanner: Reinforcement learning based floorplanning for chiplets with fast thermal analysis," arXiv:2312.16895, 2023.',
    "sank05": 'K. Sankaranarayanan, S. Velusamy, M. Stan and K. Skadron, "A case for thermal-aware floorplanning at the microarchitectural level," *J. Instruction-Level Parallelism*, vol. 7, 2005.',
    "hung": 'W.-L. Hung, Y. Xie, N. Vijaykrishnan, C. Addo-Quaye, T. Theocharides and M. J. Irwin, "Thermal-aware floorplanning using genetic algorithms," in *Proc. 6th Int. Symp. Quality Electronic Design (ISQED)*, 2005, pp. 634–639, doi:10.1109/ISQED.2005.122.',
    "han": 'Y. Han and I. Koren, "Simulated annealing based temperature aware floorplanning," *J. Low Power Electronics*, vol. 3, no. 2, pp. 141–155, 2007, doi:10.1166/jolpe.2007.128.',
    "cong": 'J. Cong, J. Wei and Y. Zhang, "A thermal-driven floorplanning algorithm for 3D ICs," in *Proc. ICCAD*, 2004, pp. 306–313, doi:10.1109/ICCAD.2004.1382591.',
    "kirk": 'S. Kirkpatrick, C. D. Gelatt and M. P. Vecchi, "Optimization by simulated annealing," *Science*, vol. 220, no. 4598, pp. 671–680, 1983.',
    "mcnc": 'K. Kozminski, "Benchmarks for layout synthesis — evolution and current status," in *Proc. 28th ACM/IEEE DAC*, 1991, pp. 265–270.',
    "gsrc": 'GSRC Bookshelf, "Floorplanning benchmarks (n10–n300)," Gigascale Systems Research Center, http://vlsicad.eecs.umich.edu/BK/GSRCbench/.',
}

LOCAL = {
    "INTRODUCTION": {1: "esmaeil", 2: "skadron03", 3: "adya", 4: "tap25d", 5: "hotspot", 6: "bstar"},
    "RELATED_WORK": {1: "wong", 2: "seqpair", 3: "otree", 4: "bstar", 5: "fastsa", 6: "adya", 7: "skadron03",
                     8: "hotspot", 9: "ice3d", 10: "xiao", 11: "rlplanner", 12: "sank05", 13: "hung",
                     14: "han", 15: "cong", 16: "tap25d"},
    "METHOD": {1: "bstar", 2: "fastsa", 3: "kirk", 4: "hotspot"},
    "PART1": {1: "bstar", 2: "kirk", 3: "hotspot"},
}
LABELS = {"[HotSpot]": "hotspot", "[Adya]": "adya", "[B\\*-tree]": "bstar", "[Fast-SA]": "fastsa"}


def cite_local(text, table):
    def rep(m):
        keys = [table[int(n)] for n in re.split(r"\s*,\s*", m.group(1))]
        return "[" + ", ".join("{{" + k + "}}" for k in keys) + "]"
    return re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\](?!\()", rep, text)


def cite_labels(text):
    for lab, key in LABELS.items():
        text = text.replace(lab, "[{{" + key + "}}]")
    return text


def body(name):
    """Section text without its draft title, draft note and local reference list."""
    t = (R / f"{name}.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    lines = t.split("\n")
    assert lines[0].startswith("#"), name
    lines = lines[1:]
    while lines and (not lines[0].strip() or lines[0].startswith(">")):
        lines = lines[1:]
    t = "\n".join(lines)
    t = re.split(r"\n## References[^\n]*\n", t)[0]
    return t.rstrip() + "\n"


def must(t, a, b, count=1):
    assert t.count(a) == count, (a[:60], t.count(a))
    return t.replace(a, b)


FIG = {}  # placeholder name -> markdown


def fig(key, src, caption):
    FIG[key] = f'<figure><img src="{src}"><figcaption>Figure @@{key}@@. {caption}</figcaption></figure>'
    return f"\n\n%%FIG:{key}%%\n\n"


# ---------------- Part II ----------------
intro = cite_local(body("INTRODUCTION"), LOCAL["INTRODUCTION"])
related = cite_local(body("RELATED_WORK"), LOCAL["RELATED_WORK"])

method = body("METHOD")
method = cite_local(method, LOCAL["METHOD"])
# Figure 1: replace the ASCII sketch.
method = re.sub(r"```\n benchmark.*?```\n\*Figure 1\.[^\n]*\*",
                fig("loop", "fig/fig1_method_loop.png",
                    "One SA step. A random move changes the B\\*-tree, packing turns it into coordinates, the cost "
                    "(with the thermal model when the thermal weight is above 0) scores it, and the Metropolis rule "
                    "accepts or rejects it.").strip(),
                method, flags=re.S)
assert "%%FIG:loop%%" in method
# Section numbers inside Method become 3.x.
method = re.sub(r"^## (\d)\. ", lambda m: f"## 3.{m.group(1)} ", method, flags=re.M)
method = re.sub(r"^### (\d)\.(\d) ", lambda m: f"### 3.{m.group(1)}.{m.group(2)} ", method, flags=re.M)
method = must(method, "peak temperature rise (Section 6).", "peak temperature rise (Section 3.6).")
# The old §7 is now Section 4; §8 becomes 3.7.
method = re.sub(r"## 3\.7 Validation against HotSpot\n\n[^\n]*\n\n", "", method)
method = must(method, "## 3.8 Implementation", "## 3.7 Implementation")
# Figure 2 after the packing paragraph, figure 3 after the grid model.
method = must(method, "Every tree therefore gives a legal, overlap-free floorplan compacted to the bottom-left.",
              "Every tree therefore gives a legal, overlap-free floorplan compacted to the bottom-left (Figure @@bstar@@)."
              + fig("bstar", "fig/fig2_bstar_example.png",
                    "A B\\*-tree with five blocks and its packing. B is the left child of A, so it starts at the right "
                    "edge of A; C is the right child of A, so it sits on top of A. E, the right child of C, starts at "
                    "x = 0 and falls until it touches the highest block under it, B, at y = 3."))
method = must(method, "### 3.6.3 Solver",
              fig("heat", "fig/fig3_ami33_floorplan_heatmap.png",
                  "ami33 after SA with thermal weight 0.25 (seed 5, 0.1–10 W/mm², 6.91 W). Left: blocks coloured by "
                  "power density. Right: our temperature map (32 × 32). The peak, 80.1 °C, sits on the densest block.").strip()
              + "\n\n### 3.6.3 Solver")

valid = cite_labels(body("VALIDATION_SECTION"))
valid = must(valid, "*Table 4.2. Error against HotSpot and solve time by grid size",
             "*Table 4.2. Error against HotSpot and solve time by grid size")
valid = re.sub(r"(\*Table 4\.2\.[^\n]*\n)",
               lambda m: m.group(1) + fig("grid", "fig/fig4_error_vs_grid.png",
                                          "Error against HotSpot per block (left) and time of one thermal solve "
                                          "(right) against the grid size: 16 × 16 has the same error as 64 × 64."),
               valid, count=1)
valid = re.sub(r"(\*Table 4\.4\.[^\n]*\n)",
               lambda m: m.group(1) + fig("weight", "fig/fig3b_ami33_thermal_weight.png",
                                          "ami33 (seed 5, 0.1–10 W/mm²) with thermal weight 0 and 0.25, same colour "
                                          "scale: the peak drops from 84.2 to 80.1 °C in our model."),
               valid, count=1)
assert "%%FIG:grid%%" in valid and "%%FIG:weight%%" in valid

setup = cite_labels(body("SETUP"))
setup = must(setup, "We use two MCNC benchmarks with a fixed outline and three GSRC benchmarks without one (Table 5.1).",
             "We use two MCNC benchmarks [{{mcnc}}] with a fixed outline and three GSRC benchmarks [{{gsrc}}] without one (Table 5.1).")

results = cite_labels(body("RESULTS_SECTION"))
r63 = body("RESULTS_63")
results = re.sub(r"## 6\.3 Power sensitivity\n\n[^\n]*\n", "## 6.3 Power sensitivity\n\n" + r63, results)
assert "Table 6.4. Thermal weight with strongly uneven power" in results
results = re.sub(r"!\[Figure 5\]\([^)]*\)\n\n\*Figure 5\. ([^*]*)\*",
                 lambda m: fig("pareto", "fig/pareto_e13.png", m.group(1)).strip(), results)
results = re.sub(r"!\[Figure 7\]\([^)]*\)\n\n\*Figure 7\. ([^*]*)\*",
                 lambda m: fig("gsrc", "fig/gsrc_time.png", m.group(1)).strip(), results)
assert "%%FIG:pareto%%" in results and "%%FIG:gsrc%%" in results
results = re.sub(r"(\*Table 6\.1\.[^\n]*\n\n(?:\|[^\n]*\n)+)",
                 lambda m: m.group(1) + fig("conv", "fig/fig6_ami33_convergence.png",
                                            "Convergence of SA on ami33 (seed 1): the best cost falls from 2.42 to "
                                            "0.34 over 180 temperatures."),
                 results, count=1)
assert "%%FIG:conv%%" in results

concl = body("CONCLUSIONS")

part2 = "\n\n".join([
    '<div class="pagebreak"></div>\n\n# Part II. Technical report',
    "# 1. Introduction\n\n" + intro,
    "# 2. Related work\n\n" + related,
    "# 3. Method\n\n" + method,
    "# 4. Validation against HotSpot\n\n" + valid,
    "# 5. Experimental setup\n\n" + setup,
    "# 6. Results\n\n" + results,
    "# 7. Conclusions and limitations\n\n" + concl,
])

part1 = (OUT / "part1.md").read_text(encoding="utf-8")
part1 = cite_local(part1, LOCAL["PART1"])
part1 = part1.replace('<img src="fig/fig3b_ami33_thermal_weight.png">',
                      '<img src="fig/fig3b_ami33_thermal_weight.png">')
doc = part1 + "\n\n" + part2

# Figures: number by order of appearance (Part I's figure is unnumbered).
order = re.findall(r"%%FIG:(\w+)%%", doc)
num = {k: i + 1 for i, k in enumerate(order)}
for k in order:
    doc = doc.replace(f"%%FIG:{k}%%", FIG[k])
for k, n in num.items():
    doc = doc.replace(f"@@{k}@@", str(n))
assert "@@" not in doc and "%%" not in doc

# References: number by first citation.
seen = []
for k in re.findall(r"\{\{(\w+)\}\}", doc):
    if k not in seen:
        seen.append(k)
missing = [k for k in seen if k not in REFS]
assert not missing, missing
for i, k in enumerate(seen, 1):
    doc = doc.replace("{{" + k + "}}", str(i))
unused = [k for k in REFS if k not in seen]
doc += "\n\n# References\n\n" + "\n".join(f"{i}. {REFS[k]}" for i, k in enumerate(seen, 1)) + "\n"

leftover = re.findall(r"\[(?:CHECK|TODO)[^\]]*\]|draft|\{\{", doc, flags=re.I)
doc = re.sub(r"^\*(Table [0-9][^\n]*?)\*$", lambda m: '<p class="cap"><em>' + m.group(1) + "</em></p>", doc, flags=re.M)
(OUT / "ThermoPlace_final.md").write_text(doc, encoding="utf-8")
print("figures:", num)
print("refs:", len(seen), "unused:", unused)
print("leftover markers:", leftover[:10])

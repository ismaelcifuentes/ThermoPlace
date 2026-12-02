<div class="titlepage">

<div class="course">Advanced Programming · Yachay Tech University · Final project</div>

<h1 class="title">ThermoPlace</h1>

<div class="subtitle">Thermal-aware chip floorplanning with a B*-tree, simulated annealing and a fast grid thermal model, in C++17</div>

<table class="meta">
<tr><th>Team members</th><td><b>Ismael Xavier Cifuentes Carvajal</b> (team lead) · GitHub <code>ismaelcifuentes</code><br><b>Eimi Stefany Sevilla Flores</b> · GitHub <code>Stefy0oos</code><br><b>José Fernando Reinoso Hernández</b> · GitHub <code>gato09sa</code></td></tr>
<tr><th>GitHub repository</th><td><a href="https://github.com/ismaelcifuentes/ThermoPlace">https://github.com/ismaelcifuentes/ThermoPlace</a></td></tr>
<tr><th>Version</th><td>Tag <code>v1.0</code> (commit <code>3a1ca55</code>, code freeze 24 November 2026); documentation up to pull request #46</td></tr>
<tr><th>License</th><td>MIT (file <code>LICENSE</code> in the repository)</td></tr>
<tr><th>Date</th><td>December 2026</td></tr>
</table>

<div class="contents">
<b>Contents</b><br>
<b>Part I. Project summary</b>: A. Project description · B. Implemented components · C. Building and running · D. Main results · E. Repository<br>
<b>Part II. Technical report</b>: 1. Introduction · 2. Related work · 3. Method · 4. Validation against HotSpot · 5. Experimental setup · 6. Results · 7. Conclusions and limitations · References
</div>

</div>

# Part I. Project summary

## A. Project description

A chip is designed as a set of large rectangular blocks (cores, caches, controllers) that must be placed inside a fixed rectangle of silicon. This step, *floorplanning*, decides how much area the chip needs, how long its wires are and where heat builds up: when blocks of high power end up side by side they create a hot spot, and one hot spot can force the whole chip to run slower or to need a bigger cooler.

**ThermoPlace** is a floorplanner that takes temperature into account. Given a benchmark (blocks, nets, I/O pads and a fixed outline), it searches for a placement with small area, short wires, no overlaps, that fits the outline and, optionally, has a low peak temperature. It combines three pieces:

1. a **B\*-tree** [1], a binary tree that encodes the relative position of the blocks, so that every tree packs into a legal, overlap-free floorplan;
2. **simulated annealing** (SA) [2], which changes the tree at random and accepts or rejects each change with the Metropolis rule, returning the best floorplan that fits the outline;
3. a **steady-state grid thermal model**, with a two-part package calibrated against the HotSpot simulator [3], that solves in under 0.4 ms and can therefore be evaluated on every SA move.

The project answers one question: *how simple can a thermal model be and still be trusted inside the optimizer?* With a 16 × 16 grid, our block temperatures differ from HotSpot by 0.53 °C on average, and the model is at least 40 times faster than a HotSpot run. On ami33 with uneven power, adding the temperature to the cost lowers the peak temperature by 3.7 °C as measured by HotSpot, at the price of 5.2 points of dead space; on ami49, whose outline leaves only 13.4 % free space, it does not.

The program is written in standard C++17 with no external libraries, is checked by 57 automated tests, and is reproducible: the same seed gives the same floorplan on any compiler. Part II is the full technical report.

## B. Implemented components

The code is split into modules with fixed interfaces (`include/thermoplace/*.hpp`), agreed before each module was written so that the three members could work in parallel. Each change went through its own branch and pull request (46 in total).

<div class="components">

| Module | Files (lines) | What it does | Author | Tests |
|---|---|---|---|---|
| Benchmark readers | `Parser.cpp` (236) | Reads MCNC (`.block`, `.nets`) and GSRC (`.hardblocks`, `.pl`, `.nets`) benchmarks; errors report file and line | Eimi | 7 |
| Contour | `Contour.cpp` (32) | Skyline of placed blocks: height under an interval, insert a segment | Ismael | 2 |
| B\*-tree | `BStarTree.cpp` (163) | Initial tree, packing in pre-order with an explicit stack, swap, move a leaf or a whole subtree, validity check | Ismael | 11 |
| Simulated annealing | `Annealer.cpp` (158) | Automatic initial temperature, Metropolis acceptance, geometric cooling, best *feasible* solution, convergence trace, reproducible random numbers | Ismael | 7 |
| Metrics and validator | `Metrics.cpp` (83), `Validator.cpp` (44) | Chip area, dead space, half-perimeter wirelength (HPWL); independent overlap check of every floorplan | José | 7 |
| Cost function | `Cost.cpp` (65) | Normalized area + HPWL + linear outline penalty + peak temperature rise | José | 4 |
| Synthetic power | `Power.cpp` (26) | Power density per block from a seeded uniform range; power = density × area | José | 1 |
| Thermal model | `Thermal.cpp` (170) | Power grid, two-part package (per-area *h* + lumped *R*<sub>pkg</sub>), Gauss–Seidel with automatic SOR factor, warm-started evaluator for SA, block temperatures | Ismael | 10 |
| Exporters | `Exporters.cpp` (341) | SVG floorplan, heat map and convergence plots; HotSpot `.flp` and `.ptrace`; CSV | José | 5 |
| Reports and program | `Report.cpp` (65), `app/main.cpp` (480) | Command-line program that connects all modules; one CSV line per run for the experiments | Eimi | 3 |
| HotSpot validation | `tools/` (573) | Fills the gaps of a floorplan with 0 W blocks, runs HotSpot, compares block temperatures, calibrates the package | José | 9 checks¹ |

</div>

¹ `tools/test_j15_tools.sh`, run without HotSpot: the floorplan given to HotSpot keeps every block in place, has no overlaps and covers the whole die; the power matches the report; the comparison script gives the right error on a case with a known answer. The tools were also run end to end with HotSpot (Section 4).

In total the program has about 1,900 lines of C++ in `src/` and `app/`, plus the interfaces and 57 tests (all passing on `v1.0`). Figure scripts in Python (matplotlib, Pillow) and HotSpot are used only to make figures and to validate; the program itself uses only the C++ standard library.

**Main design decisions.** Tree nodes are stored in a vector and linked by indices, so SA can copy a whole tree with one assignment. Each random number is drawn in its own statement, because C++ does not fix the order in which function arguments are evaluated. The die of the thermal model is the whole fixed outline, so a floorplan cannot look cooler just by spreading out. The package has a lumped resistance because a per-area conductance alone could not fit two dies whose areas differ by a factor of 26. The outline penalty is linear because a quadratic one let SA stay just outside tight outlines (0 of 5 runs fitted on GSRC n100 with 15 % free space; 5 of 5 with the linear one).

## C. Building and running

```bash
git clone https://github.com/ismaelcifuentes/ThermoPlace
cd ThermoPlace && git checkout v1.0
./build.sh                         # build.bat on Windows (MinGW g++), or CMake
build/thermoplace_tests            # 57 tests
bash tools/test_j15_tools.sh       # 9 checks of the HotSpot tools (no HotSpot needed)
build/thermoplace benchmarks/mcnc/ami33.block --out results --sa \
      --outline-weight 5 --thermal --thermal-weight 0.25 --seed 1
```

The last command reads ami33, assigns synthetic power, runs SA with the thermal term and writes the initial and best floorplans (SVG, HotSpot `.flp`/`.ptrace`, CSV), the heat map and the convergence curve. Other options set the cost weights, the cooling schedule, the power range, the grid size and the package values (`thermoplace` with no arguments prints them all).

## D. Main results

All numbers come from the tag `v1.0`, seeds 1–5 (Sections 4–6 of Part II).

| Result | Value |
|---|---|
| Error of the 16 × 16 thermal model against HotSpot (10 floorplans) | 0.53 °C mean per block; worst block 2.0 °C |
| Time of one thermal solve | < 0.4 ms (HotSpot run: 16–177 ms) |
| Best ami33 area, fits the outline | 1.245 mm² (published B\*-tree result [1]: 1.27 mm², area only) |
| SA against greedy random search, ami33 | 11.7 % vs 23.3 % mean dead space; 5/5 vs 0/5 fit the outline |
| Peak temperature with the thermal term, ami33, 0.1–10 W/mm² | −5.7 °C in our model; **−3.7 °C in HotSpot**, 5 of 5 seeds |
| Same on ami49 (13.4 % free space) | no gain in either model |
| Runtime on GSRC n100 / n200 / n300 | 7.8 s / 52.5 s / 155 s (≈ n<sup>2.7</sup>) |

<figure><img src="fig/fig3b_ami33_thermal_weight.png"><figcaption>ami33 without (left) and with (right) the thermal term, same colour scale: the peak drops from 84.2 to 80.1 °C in our model; HotSpot confirms −3.7 °C on average over 5 seeds (Section 4.5).</figcaption></figure>

## E. Repository

**https://github.com/ismaelcifuentes/ThermoPlace** (public). The tag `v1.0` marks the code used for every result.

| Folder | Content |
|---|---|
| `include/thermoplace/`, `src/`, `app/` | Interfaces, modules and the command-line program |
| `tests/` | 57 unit and integration tests, no external framework |
| `benchmarks/` | MCNC (ami33, ami49, …) and GSRC (n100–n300) |
| `tools/` | Validation against HotSpot (Section 4) and its tests (`test_j15_tools.sh`) |
| `docs/` | This report (`ThermoPlace_final_report.pdf`), results and validation tables (`RESULTS.md`, `VALIDATION.md`), figures and their scripts, the report sections and the plan |

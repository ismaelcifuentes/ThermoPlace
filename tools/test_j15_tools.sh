#!/usr/bin/env bash
# ThermoPlace - tests of the HotSpot validation tools (tools/). They do NOT need
# HotSpot: they check what our tools prepare for it and how they compare results.
# OWNER: Jose. See tools/README.md.
#
#   ./build.sh && bash tools/test_j15_tools.sh
#
# Run it from the repository root (Linux, WSL or MSYS2 with g++ and python3).
# Writes to build/j15_test/ and prints PASS/FAIL per check; exits with 1 on a failure.
set -u

OUT=build/j15_test
rm -rf "$OUT"
mkdir -p "$OUT"
fails=0
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1"; fails=$((fails + 1)); }

if [ ! -x build/thermoplace ] && [ ! -x build/thermoplace.exe ]; then
    echo "build/thermoplace not found: run ./build.sh first"
    exit 1
fi

# The helper, built exactly as tools/run_j15.sh builds it.
if g++ -std=c++17 -O2 -Iinclude tools/j15_tool.cpp src/Parser.cpp src/Power.cpp \
       src/Exporters.cpp src/Metrics.cpp src/Thermal.cpp -o "$OUT/j15_tool"; then
    pass "j15_tool builds"
else
    fail "j15_tool builds"
    exit 1
fi

# 1. Gap filling: for an SA floorplan of each benchmark, the floorplan for HotSpot
#    keeps the real blocks, has no overlaps and covers the whole die.
for bench in ami33 ami49; do
    dir="$OUT/$bench"
    mkdir -p "$dir"
    ./build/thermoplace "benchmarks/mcnc/$bench.block" --out "$dir" --sa --outline-weight 5 \
        --seed 1 > "$dir/run.log"
    "$OUT/j15_tool" "benchmarks/mcnc/$bench.block" "$dir/${bench}_best.flp" "$dir/j15" filled \
        > "$dir/filled.log"
    echo "-- $bench: $(cat "$dir/filled.log")"
    if python3 -I tools/check_filled.py "$dir/${bench}_best.flp" "$dir/j15_filled.flp" \
           "$dir/j15_filled.ptrace"; then
        pass "$bench: floorplan for HotSpot is valid"
    else
        fail "$bench: floorplan for HotSpot is valid"
    fi
done

# 2. Power: the helper assigns the same power as the main program (seed 1).
#    Expected totals are the ones of the report (Table 5.2).
check_power() {
    local bench="$1" lo="$2" hi="$3" expected="$4"
    local got
    got=$(POWER_MIN="$lo" POWER_MAX="$hi" "$OUT/j15_tool" "benchmarks/mcnc/$bench.block" \
          "$OUT/$bench/${bench}_best.flp" "$OUT/$bench/p" filled | sed -n 's/.*power \([0-9.]*\) W.*/\1/p')
    if python3 -I -c "import sys; sys.exit(abs($got - $expected) > 0.01 * $expected)"; then
        pass "$bench power $lo-$hi W/mm^2: $got W (expected $expected)"
    else
        fail "$bench power $lo-$hi W/mm^2: $got W (expected $expected)"
    fi
}
check_power ami33 0.5 2 1.61
check_power ami49 0.5 2 50.5
check_power ami33 0.1 10 6.91
check_power ami49 0.1 10 220.1

# 3. Our model in "grids" mode: one row per block and grid, temperatures above
#    the 45 C ambient and below a sane limit.
"$OUT/j15_tool" benchmarks/mcnc/ami33.block "$OUT/ami33/ami33_best.flp" "$OUT/ami33/j15" grids 1.4e5 0.20
if python3 -I - "$OUT/ami33/j15_grids.csv" <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
grids = sorted({int(r["grid"]) for r in rows})
temps = [float(r["temp_c"]) for r in rows]
ok = grids == [8, 16, 32, 64] and len(rows) == 4 * 33 and all(45.0 < t < 150.0 for t in temps)
print(f"   {len(rows)} rows, grids {grids}, temperatures {min(temps):.2f} to {max(temps):.2f} C")
sys.exit(0 if ok else 1)
PY
then pass "grids mode: 4 grids x 33 blocks, 45 C < T < 150 C"; else fail "grids mode output"; fi

# 4. Comparison script on a case with a known answer: two blocks, ours 50 and 60 C,
#    HotSpot 51 and 58 C (in kelvin, as HotSpot writes it) -> MAE 1.5 C, max 2 C.
case="$OUT/fake/tiny_s1"
mkdir -p "$case"
cat > "$case/j15_grids.csv" <<'CSV'
grid,heat_sink_h,package_r,block,temp_c,seconds
32,140000,0.2,a,50,0.001
32,140000,0.2,b,60,0.001
CSV
printf 'a\t324.15\nb\t331.15\n_fill0\t320.00\n' > "$case/j15_filled.steady"
result=$(python3 -I tools/j15_compare.py grids "$OUT/fake")
echo "$result" | sed 's/^/   /'
if echo "$result" | grep -q "joint MAE per grid: 32: 1.500" && echo "$result" | grep -q "| 2.000 |"; then
    pass "j15_compare: MAE 1.5 C and max error 2 C on the known case"
else
    fail "j15_compare on the known case"
fi

echo
if [ "$fails" -eq 0 ]; then
    echo "tools tests: all PASS"
else
    echo "tools tests: $fails FAIL"
    exit 1
fi

#!/usr/bin/env bash
# ThermoPlace - builds docs/ThermoPlace_final_report.pdf from the report sections.
#   bash docs/report/pdf/build.sh        (from the repository root)
# Needs: python3, matplotlib (figures 1 and 2), pandoc, and node with playwright (Chromium) for the PDF.
set -e
cd "$(dirname "$0")"
REPO=../../..
mkdir -p fig
if [ ! -f "$REPO/docs/figures/fig1_method_loop.png" ]; then  # figures 1 and 2, only if missing
    python3 make_fig12.py "$REPO/docs/figures"
fi
cp "$REPO"/docs/figures/*.png fig/              # every figure the report uses
python3 assemble.py "$REPO" .                   # Part I + Part II, one reference list
pandoc ThermoPlace_final.md -f markdown+tex_math_dollars+raw_html -t html5 --standalone --mathml \
    --css style.css --metadata pagetitle="ThermoPlace" -o ThermoPlace_final.html
python3 -c "import re; p='ThermoPlace_final.html'; s=open(p).read(); open(p,'w').write(re.sub(r'<colgroup>.*?</colgroup>', '', s, flags=re.S))"
node render.js "$PWD/ThermoPlace_final.html" "$PWD/$REPO/docs/ThermoPlace_final_report.pdf"
echo "wrote docs/ThermoPlace_final_report.pdf"

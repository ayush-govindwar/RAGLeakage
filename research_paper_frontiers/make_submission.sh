#!/bin/sh
# Assemble the Frontiers upload package (default: ~/Desktop/Afterimage_Frontiers_submission):
#   main.tex        one self-contained file (sections and word count inlined)
#   main.pdf        built from that file
#   references.bib
#   Figures.zip     Figure 1-3 as 600-dpi RGB TIFF, in order of appearance
#   latex_source.zip  everything needed to compile main.tex (official class, unmodified)
#   SUBMISSION_CHECKLIST.txt
# Rerun after any edit to the paper; figure TIFFs come from scripts/make_figures.py (Figures 2-3)
# and figures/pipeline.tif (Figure 1, rendered from pipeline.pdf at 180 mm).
set -e
cd "$(dirname "$0")"
OUT="${1:-$HOME/Desktop/Afterimage_Frontiers_submission}"

./build.sh >/dev/null
rm -rf "$OUT"
mkdir -p "$OUT/latex_source/figures"

python3 - "$OUT/latex_source/main.tex" <<'EOF'
import re, sys
from pathlib import Path
s = Path("main.tex").read_text()
def inline(m):
    p = Path(m.group(1) if m.group(1).endswith(".tex") else m.group(1) + ".tex")
    body = p.read_text()
    return body.rstrip("\n") if p.name == "wordcount.tex" else f"% ---- {p} ----\n{body.rstrip()}\n"
s = re.sub(r"\\input\{([^}]+)\}", inline, s)
assert "\\input{" not in s
Path(sys.argv[1]).write_text(s)
EOF

cp references.bib FrontiersinHarvard.cls Frontiers-Harvard.bst logo1.eps logo1.pdf "$OUT/latex_source/"
cp figures/pipeline.pdf figures/overforgetting.pdf figures/repair_cost.pdf "$OUT/latex_source/figures/"

# Compile the single file (tectonic cannot read the class's EPS logo: build on a patched copy).
B=$(mktemp -d)
cp -R "$OUT/latex_source/." "$B/"
sed 's#\./logo1\.eps#./logo1.pdf#' FrontiersinHarvard.cls > "$B/FrontiersinHarvard.cls"
(cd "$B" && tectonic -X compile --keep-logs main.tex >build.out 2>&1) || { tail -40 "$B/build.out"; exit 1; }
if grep -q "undefined" "$B/main.log"; then grep "undefined" "$B/main.log"; exit 1; fi
cp "$B/main.pdf" "$OUT/main.pdf"
rm -rf "$B"

cp "$OUT/latex_source/main.tex" references.bib SUBMISSION_CHECKLIST.txt "$OUT/"

F=$(mktemp -d)
cp figures/pipeline.tif "$F/Figure 1.tif"
cp figures/overforgetting.tif "$F/Figure 2.tif"
cp figures/repair_cost.tif "$F/Figure 3.tif"
(cd "$F" && zip -q -X "$OUT/Figures.zip" "Figure 1.tif" "Figure 2.tif" "Figure 3.tif")
rm -rf "$F"
(cd "$OUT/latex_source" && zip -q -X -r "$OUT/latex_source.zip" .)
rm -rf "$OUT/latex_source"

ls -1 "$OUT"

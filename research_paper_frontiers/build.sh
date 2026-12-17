#!/bin/sh
# Local preview build with tectonic. Tectonic cannot read EPS, and the official Frontiers class loads
# ./logo1.eps for the first-page header, so the build runs on a copy whose class loads logo1.pdf.
# The class in this folder stays the unmodified official file; Overleaf/pdflatex builds use it as is.
set -e
cd "$(dirname "$0")"
B=$(mktemp -d)
cp -R main.tex sections figures references.bib Frontiers-Harvard.bst logo1.pdf wordcount.tex "$B"/
sed 's#\./logo1\.eps#./logo1.pdf#' FrontiersinHarvard.cls > "$B/FrontiersinHarvard.cls"
(cd "$B" && tectonic -X compile --keep-logs main.tex >"$B/build.out" 2>&1) || { tail -40 "$B/build.out"; exit 1; }
cp "$B/main.pdf" main.pdf
cp "$B/main.log" main.log
cp "$B/main.blg" main.blg 2>/dev/null || true
grep -E "^(! |LaTeX Warning: (Reference|Citation|There were undefined))|undefined" "$B/main.log" | sort | uniq -c || true
grep -c "Overfull" "$B/main.log" | sed 's/^/overfull boxes: /'
rm -rf "$B"

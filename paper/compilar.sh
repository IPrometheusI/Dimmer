#!/usr/bin/env bash
# Compila el esquematico, las vistas de la PCB, las figuras TikZ/PGFPlots y el articulo IEEE.
set -euo pipefail
cd "$(dirname "$0")"

KICAD_CLI="/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
PCB="../KiCad/Dimmer.kicad_pcb"
SCH="../KiCad/Dimmer.kicad_sch"

mkdir -p figuras datos

# 1. Generar datos CSV desde ngspice si no existen
if [ ! -f datos/reg_sweep.csv ]; then
    python3 generar_datos.py
fi

# 2. Exportar esquematico y vistas 2D/3D de la PCB desde KiCad si no existen
if [ -x "$KICAD_CLI" ] && [ ! -f figuras/pcb_3d_sup.png ]; then
    "$KICAD_CLI" sch export pdf -o figuras/esquematico.pdf "$SCH" >/dev/null 2>&1 || true
    "$KICAD_CLI" pcb export pdf --layers "F.SilkS,Edge.Cuts" --mode-single --black-and-white -o figuras/pcb_serigrafia.pdf "$PCB" >/dev/null 2>&1 || true
    "$KICAD_CLI" pcb export pdf --layers "F.Cu,Edge.Cuts" --mode-single --black-and-white -o figuras/pcb_F.pdf "$PCB" >/dev/null 2>&1 || true
    "$KICAD_CLI" pcb export pdf --layers "B.Cu,Edge.Cuts" --mode-single --black-and-white -o figuras/pcb_B.pdf "$PCB" >/dev/null 2>&1 || true
    "$KICAD_CLI" pcb render --side top --width 1600 --height 1350 --background opaque --quality high --floor -o figuras/pcb_3d_sup.png "$PCB" >/dev/null 2>&1 || true
    "$KICAD_CLI" pcb render --rotate '-35,0,20' --zoom 0.95 --width 1700 --height 1300 --background opaque --quality high --floor -o figuras/pcb_3d_iso.png "$PCB" >/dev/null 2>&1 || true
fi

# 3. Compilar figuras standalone en TikZ / PGFPlots si cambiaron
for f in bloques curva_regulacion ondas_spice termico_gate; do
    if [ ! -f "figuras/$f.pdf" ] || [ "figuras/$f.tex" -nt "figuras/$f.pdf" ]; then
        (cd figuras && pdflatex -interaction=nonstopmode -halt-on-error "$f.tex" >/dev/null)
    fi
done
rm -f figuras/*.aux figuras/*.log figuras/*.out

# 4. Compilar el documento principal IEEEtran con BibTeX
pdflatex -interaction=nonstopmode -halt-on-error paper.tex >/dev/null
bibtex paper >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error paper.tex >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error paper.tex >/dev/null
rm -f paper.aux paper.log paper.out paper.bbl paper.blg

echo "Listo: $(pwd)/paper.pdf"

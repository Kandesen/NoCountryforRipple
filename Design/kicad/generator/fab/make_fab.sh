#!/bin/bash
# Gerbers, drill files, docs and renders for Rev B (KiCad 7.0.11 CLI)
set -e
cd /home/claude/fab
cp /home/claude/pcbgen/NoCountryforRipple_Buck.kicad_pcb .
cp /home/claude/schgen/NoCountryforRipple_Buck.kicad_sch .
B=NoCountryforRipple_Buck.kicad_pcb
rm -rf gerbers docs && mkdir -p gerbers docs
kicad-cli pcb export gerbers -o gerbers/ -l F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask $B >/dev/null
kicad-cli pcb export drill -o gerbers/ --format excellon --excellon-separate-th --generate-map --map-format pdf $B >/dev/null
rm -f NoCountryforRipple_Buck_RevB_gerbers.zip
(cd gerbers && zip -q ../NoCountryforRipple_Buck_RevB_gerbers.zip *.g* *.drl)
# docs
kicad-cli sch export pdf -o docs/NoCountryforRipple_Buck_schematic.pdf NoCountryforRipple_Buck.kicad_sch >/dev/null
r() { kicad-cli pcb export svg --exclude-drawing-sheet --page-size-mode 2 $3 -l "$2" -o /tmp/doc.svg $B >/dev/null 2>&1; rsvg-convert -b white -z 8 /tmp/doc.svg -o "docs/$1"; }
r pcb_top.png "F.Cu,F.Silkscreen,Edge.Cuts"
r pcb_in1_gnd.png "In1.Cu,Edge.Cuts"
r pcb_in2.png "In2.Cu,Edge.Cuts"
r pcb_bottom.png "B.Cu,B.Silkscreen,Edge.Cuts" "--mirror"
kicad-cli pcb export pdf -o docs/assembly_top.pdf -l "F.Paste,F.Fab,F.Silkscreen,Edge.Cuts" --ibt $B >/dev/null
python3 nets_plot.py
ls -la gerbers docs

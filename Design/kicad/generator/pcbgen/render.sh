#!/bin/bash
# render.sh board.kicad_pcb out.png layers [scale]
kicad-cli pcb export svg --exclude-drawing-sheet --page-size-mode 2 -l "$3" -o /tmp/r.svg "$1" >/dev/null 2>&1
rsvg-convert -b white -z ${4:-6} /tmp/r.svg -o "$2"

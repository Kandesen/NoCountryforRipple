# Generator: rebuilds the schematic, board, BOM and fab files from scripts

The Rev B schematic and board in `Design/kicad/` were not drawn by hand. These scripts generate them, so a change (a part value, a position, a net) means editing the scripts and running them again, not editing the KiCad files. They are kept here so the design can be rebuilt from the repository alone.

**Requirements:** KiCad **7.x** (its `pcbnew` Python module and `kicad-cli`; tested with 7.0.11 on Linux, KiCad's 7.x symbol and footprint libraries under `/usr/share/kicad/`), Python 3 with numpy, scipy, matplotlib and Pillow, and `rsvg-convert` and `zip`. KiCad 8 and later changed the Python API, so the scripts will not run there. Their output opens in KiCad 10, which converts it on save.

**Paths:** the scripts use absolute paths under `/home/claude/` (that is where they were written). Copy the four folders there before running: `cp -r pcbgen schgen bomb fab /home/claude/`, or change the paths (`grep -rn /home/claude .`).

## Run order
```bash
# 1. Schematic: writes NoCountryforRipple_Buck.kicad_sch and uuids.json (deterministic symbol UUIDs)
cd /home/claude/schgen
python3 emit.py
kicad-cli sch export netlist -o net.net NoCountryforRipple_Buck.kicad_sch
python3 cmpnet.py            # KiCad's netlist vs parts.py, pin by pin: must print "bad 0"

# 2. Board: place + route (about 75 s), then GND vias, net names from the schematic, zone fill, DRC, title block
cd /home/claude/pcbgen
python3 run_b2.py            # -> routed.kicad_pcb, must print "fails []"
bash finalize.sh             # -> NoCountryforRipple_Buck.kicad_pcb, must print "0 unconnected"

# 3. BOM
cd /home/claude/bomb && python3 make_bom.py

# 4. Gerbers, drill files, schematic PDF, layer plots
cd /home/claude/fab && ./make_fab.sh
```
Then copy the results into `Design/kicad/`: the `.kicad_sch` and `.kicad_pcb`, `bomb/BOM_NoCountryforRipple_Buck.csv` to `bom/`, and `fab/docs`, `fab/gerbers` and the gerber zip to `docs/` and `fab/`. Do not overwrite `.kicad_pro` / `.kicad_prl`. Then, in KiCad 10, open the project, run *Update PCB from Schematic* (it should change only metadata such as "do not populate" flags), refill zones (B), run DRC and save.

## What lives where
| File | Contents |
|---|---|
| `pcbgen/parts.py` | Every part: value, footprint, MPN, manufacturer, fit (Base / Add-on 1 / DNP) and its pad-to-net map. The single source for schematic, board and BOM |
| `pcbgen/place_b2.json` | Board placement: `ref: [x mm, y mm, rotation]` (board outline 100–182.5 × 100–179.5 mm, set in `gen_pcb.py`) |
| `pcbgen/gen_pcb.py` | Builds the board from `base.kicad_pcb` (stack-up and rules), the outline and the footprints |
| `pcbgen/route_board.py` | Power pours (`POWER_ZONES`), U1 pin escapes (`PRE`), the hand-drawn Kelvin pair (`KELVIN_MAN`), the routing order (`NETS`), GND via arrays, silkscreen call |
| `pcbgen/router.py` | Grid A* router (0.1 mm grid, three routing layers; In2 is penalised so the outer layers are preferred) |
| `pcbgen/silk.py`, `deco.py` | Reference / test-point label placement; title, connector marks and labels |
| `pcbgen/add_vias.py`, `rename_nets.py`, `check.py`, `finalize.sh` | Extra GND vias where DRC allows, PCB nets renamed to the schematic's names, zone fill + DRC |
| `pcbgen/place_c.py`, `fpinfo.py` | Helpers: the first automatic controller placement, courtyard/pad table of each footprint (`fpinfo.json`) |
| `pcbgen/lib/` | Project footprints (DEGSON 2EDGRC, LTC7801 FE24 hand-solder) and symbols; same as `Design/kicad/lib/` |
| `schgen/layout.py` | Schematic: symbol positions and every wire (direct wiring, no net labels) |
| `schgen/gen_sch.py`, `emit.py`, `symlib.py` | Symbol loading, pin geometry, S-expression output, field placement |
| `bomb/make_bom.py` | BOM with suppliers, stock and prices |
| `fab/make_fab.sh`, `nets_plot.py` | Gerbers (Protel names), Excellon drill, PDFs and PNG plots |

**Moving parts:** the pours, the U1 escapes and the Kelvin pair in `route_board.py` and the via arrays use fixed coordinates. If you move Q1/Q2, the input capacitors, L1, R5 or U1 in `place_b2.json`, update those coordinates too, then check the DRC result and look at the plots.

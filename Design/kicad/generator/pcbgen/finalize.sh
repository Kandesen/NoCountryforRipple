set -e
cd /home/claude/pcbgen
python3 add_vias.py routed.kicad_pcb routed_v.kicad_pcb > /tmp/vias.log && python3 rename_nets.py routed_v.kicad_pcb final.kicad_pcb /home/claude/schgen/net.net > /tmp/rename.log
python3 check.py final.kicad_pcb > /tmp/check.log 2>&1
python3 - <<'PY'
import pcbnew
b=pcbnew.LoadBoard('final_filled.kicad_pcb')
tb=b.GetTitleBlock()
tb.SetTitle('No Country for Ripple – 90 W synchronous buck (LTC7801)')
tb.SetDate('2026-11-29'); tb.SetRevision('B'); tb.SetCompany('METU EE463 Hardware Project – Aykut Özmen, Yunus Kağan Yağcılar')
tb.SetComment(0,'Rev B: TO-252 FETs, built-in current limit (R5 = 7 mOhm), no add-on 2, hand-solder footprints, labelled test points')
tb.SetComment(1,'4-layer: F.Cu / In1 GND / In2 / B.Cu, board 82.5 x 79.5 mm')
b.SetTitleBlock(tb)
pcbnew.SaveBoard('NoCountryforRipple_Buck.kicad_pcb', b)
PY
python3 check.py NoCountryforRipple_Buck.kicad_pcb 2>&1 | grep "unconnected\|Found\|DRC {"

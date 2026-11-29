import sys, json
from layout import *
from gen_sch import PLACED, PINS, LIBTXT, WIRES, NOTES, ROOT, U, xf, PARTS, FP

def fp_of(ref):
    if ref not in PARTS: return ''
    lib, name = FP[PARTS[ref]['fp']]
    return f'{lib}:{name}'

# all connection points of pins
pinpts = []
for ref, (lid, X, Y, rot, mir) in PLACED.items():
    for num, (px, py, ang, nm) in PINS[lid].items():
        pinpts.append(xf(lid, X, Y, rot, mir, px, py))

# split wires at endpoints / pin points lying inside other segments
def on_seg(p, a, b):
    (x, y), (x1, y1), (x2, y2) = p, a, b
    if p == a or p == b: return False
    if x1 == x2 == x and min(y1, y2) < y < max(y1, y2): return True
    if y1 == y2 == y and min(x1, x2) < x < max(x1, x2): return True
    return False
segs = list(dict.fromkeys(WIRES))
pts = set([p for s in segs for p in s] + pinpts)
changed = True
while changed:
    changed = False
    out = []
    for a, b in segs:
        cut = sorted([p for p in pts if on_seg(p, a, b)], key=lambda p: abs(p[0] - a[0]) + abs(p[1] - a[1]))
        if cut:
            changed = True
            chain = [a] + cut + [b]
            out += list(zip(chain, chain[1:]))
        else:
            out.append((a, b))
    segs = out
for a, b in segs:
    assert a[0] == b[0] or a[1] == b[1], ('non-orthogonal', a, b)
# junctions: points touched by >=3 wire ends/pins
from collections import Counter
cnt = Counter()
for a, b in segs:
    cnt[a] += 1; cnt[b] += 1
for p in pinpts:
    if p in cnt: cnt[p] += 1
junc = [p for p, n in cnt.items() if n >= 3]

uuids = {}
LEFTLAB = set()
TPLEFT = {'TP8', 'TP14'}
LABPOS = {'R6': ((0, -4.57), (0, -2.54)), 'R7': ((0, 2.54), (0, 4.57)),
          'C22': ((1.9, -2.54), (-1.27, 3.3)), 'Q3': ((-2.54, 3.81), (-2.54, 6.35)),
          'TP6': ((1.27, -3.81), (1.27, -1.27)), 'TP7': ((-4.57, 2.54), (-4.57, 0)),
          'TP15': ((0, 6.35), (0, 8.89)), 'TP16': ((0, 6.35), (0, 8.89)),
          'TP17': ((5.08, -1.27), (5.08, 1.27)), 'TP18': ((2.54, 2.54), (2.54, 5.08))}
LABJUST = {'C22': '', 'Q3': 'right', 'TP6': 'left', 'TP7': 'right', 'TP15': '', 'TP16': '', 'TP17': 'left', 'TP18': 'left'}
SMALLVAL = {'Q1', 'Q2', 'C2', 'C3', 'C4', 'C5', 'C11', 'C12', 'C6', 'C7', 'C8', 'C9', 'C22', 'TP6', 'TP7'}
BELOWLAB = set()
o = []
o.append(f'(kicad_sch (version 20230121) (generator eeschema)\n  (uuid {ROOT})\n  (paper "A3")')
o.append('''  (title_block
    (title "No Country for Ripple – 90 W synchronous buck (LTC7801)")
    (date "2026-11-29")
    (rev "B")
    (company "METU EE463 Hardware Project – Aykut Özmen, Yunus Kağan Yağcılar")
    (comment 1 "Rev B: add-on 2 removed, LTC7801 built-in current limit with R5 = 7 mOhm")
    (comment 2 "Rev B: TO-252 MOSFETs (IPD135N08N3G, IPD040N08NF2S); 0R Vout trim parts R29/R30")
    (comment 3 "Rev B: hand-solder footprints, DEGSON 2EDGRC terminals, test points TP1-TP19 for debugging")
    (comment 4 "Fields: MPN, Manufacturer, Fit (Base / Add-on 1 / DNP)")
  )''')
o.append('  (lib_symbols')
for lid, t in LIBTXT.items():
    o.append('    ' + t.replace('\n', '\n    '))
o.append('  )')
for p in junc:
    o.append(f'  (junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid {U()}))')
for a, b in segs:
    o.append(f'  (wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid {U()}))')
for (txt, x, y, size) in NOTES:
    o.append(f'  (text "{txt}" (at {x} {y} 0) (effects (font (size {size} {size}) bold) (justify left bottom)) (uuid {U()}))')

def prop(name, val, x, y, hide=False, ang=0, size=1.27, just=''):
    h = ' hide' if hide else ''
    j = f' (justify {just})' if just else ''
    return f'    (property "{name}" "{val}" (at {x} {y} {ang}) (effects (font (size {size} {size})){j}{h}))'

for ref, (lid, X, Y, rot, mir) in PLACED.items():
    u = U('sym-' + ref); uuids[ref] = u
    is_pwr = ref.startswith('#')
    p = PARTS.get(ref, {})
    if is_pwr:
        val = {'power:GND': 'GND', 'power:PWR_FLAG': 'PWR_FLAG', 'NCFR:VIN': 'VIN', 'NCFR:VOUT': 'VOUT', 'NCFR:INTVCC': 'INTVCC'}[lid]
    else:
        val = p['value']
    mirtxt = f' (mirror {mir})' if mir else ''
    dnp = 'yes' if p.get('dnp') else 'no'
    inbom = 'no' if is_pwr or ref.startswith('H') else 'yes'
    o.append(f'  (symbol (lib_id "{lid}") (at {X} {Y} {rot}){mirtxt} (unit 1)\n    (in_bom {inbom}) (on_board {"no" if is_pwr else "yes"}) (dnp {dnp}) (fields_autoplaced)\n    (uuid {u})')
    # property positions; `just` is the justification as it should DISPLAY
    fang = 90 if rot in (90, 270) else 0          # field angle is relative to the symbol: 90 on a rotated part reads horizontal
    just = ''
    vsize = 1.27
    if lid in ('Device:R', 'Device:C', 'Device:C_Polarized', 'Device:L'):
        if rot in (0, 180):
            side = -1 if ref in LEFTLAB else 1
            rp, vp = (X + side * 2.54, Y - 1.27), (X + side * 2.54, Y + 1.27)
            just = ('left' if side > 0 else 'right')
        else:
            d = 3.81 if lid.startswith('Device:C') else 2.54
            rp, vp = (X, Y - d), (X, Y + d)
    elif lid.startswith('power') or lid.startswith('NCFR:V') or lid == 'NCFR:INTVCC':
        d = 3.81
        rp = (X, Y + 6.35)
        vp = {0: (X, Y - d), 180: (X, Y + d), 90: (X - 2.794, Y), 270: (X + 2.794, Y)}[rot]
        just = {90: 'right', 270: 'left'}.get(rot, '')
    elif lid == 'NCFR:LTC7801':
        rp, vp = (X - 7.62, Y - 19.05), (X + 5.08, Y - 19.05)
    elif lid == 'Device:Q_NMOS_GDS':
        rp, vp = (X + 5.08, Y - 1.27), (X + 5.08, Y + 1.27); just = 'left'
    elif lid.startswith('Connector:TestPoint'):
        rp, vp = (X + 1.27, Y - 3.81), (X + 1.27, Y - 6.35); just = 'left'
        if ref in TPLEFT: rp, vp, just = (X - 1.27, Y - 3.81), (X - 1.27, Y - 6.35), 'right'
    elif lid.startswith('Device:D'):
        rp, vp = (X + 2.54, Y - 1.27), (X + 2.54, Y + 1.27); just = 'left'
    elif lid.startswith('Connector:Screw'):
        sgn = -1 if mir == 'y' else 1
        rp, vp = (X + sgn * 3.81, Y - 3.81), (X + sgn * 3.81, Y + 5.08); just = 'left' if sgn > 0 else 'right'
    else:
        rp, vp = (X, Y - 5.08), (X, Y + 5.08)
    if ref in LABPOS:
        (rdx, rdy), (vdx, vdy) = LABPOS[ref]; rp, vp = (X + rdx, Y + rdy), (X + vdx, Y + vdy)
        just = LABJUST.get(ref, just)
    if ref in SMALLVAL: vsize = 1.0
    if just and (rot + fang) % 360 in (180, 270):   # KiCad turns such text upright and mirrors the justification
        just = {'left': 'right', 'right': 'left'}[just]
    o.append(prop('Reference', ref, *rp, hide=is_pwr, just=just, ang=fang))
    o.append(prop('Value', val, *vp, hide=(lid == 'power:GND') or (lid == 'power:PWR_FLAG' and (X, Y) == (205.74, 154.94)), just=just, ang=fang, size=vsize))
    o.append(prop('Footprint', fp_of(ref), X, Y, hide=True))
    o.append(prop('Datasheet', '', X, Y, hide=True))
    if not is_pwr:
        for k, kk in (('MPN', 'mpn'), ('Manufacturer', 'mfr'), ('Fit', 'fit')):
            o.append(prop(k, p.get(kk, ''), X, Y, hide=True))
    for num in PINS[lid]:
        o.append(f'    (pin "{num}" (uuid {U()}))')
    o.append(f'    (instances\n      (project "NoCountryforRipple_Buck"\n        (path "/{ROOT}"\n          (reference "{ref}") (unit 1)\n        )\n      )\n    )\n  )')
o.append('  (sheet_instances\n    (path "/" (page "1"))\n  )\n)')
open('NoCountryforRipple_Buck.kicad_sch', 'w', encoding='utf-8').write('\n'.join(o) + '\n')
json.dump({k: v for k, v in uuids.items() if not k.startswith('#')}, open('uuids.json', 'w'), indent=0)
missing = [r for r in PARTS if r not in PLACED]
print('segments', len(segs), 'junctions', len(junc), 'missing', missing)

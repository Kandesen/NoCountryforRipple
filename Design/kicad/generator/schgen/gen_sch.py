import sys, uuid, re, math, json
sys.path.insert(0, '/home/claude/schgen'); sys.path.insert(0, '/home/claude/pcbgen')
from symlib import get_sym, pins_of
from parts import PARTS, FP

KL = '/usr/share/kicad/symbols/'
NCFR = '/home/claude/pcbgen/lib/NCFR.kicad_sym'
ROOT = 'b7a1e5d2-3c4f-4a6b-9d8e-0f1a2b3c4d5e'
_ucount = [0]
_NS = uuid.UUID('6f1c2b4e-9a77-4d0e-8a51-4e43ca5e7b01')
def U(key=None):
    # deterministic uuids so re-generating keeps the schematic <-> PCB links
    if key is None:
        _ucount[0] += 1; key = f'auto-{_ucount[0]}'
    return str(uuid.uuid5(_NS, key))

# ---------- symbols ----------
SYMSRC = {
    'Device:R': (KL + 'Device.kicad_sym', 'R'), 'Device:C': (KL + 'Device.kicad_sym', 'C'),
    'Device:C_Polarized': (KL + 'Device.kicad_sym', 'C_Polarized'), 'Device:L': (KL + 'Device.kicad_sym', 'L'),
    'Device:D_Zener': (KL + 'Device.kicad_sym', 'D_Zener'), 'Device:D_Schottky': (KL + 'Device.kicad_sym', 'D_Schottky'),
    'Device:Q_NMOS_GDS': (KL + 'Device.kicad_sym', 'Q_NMOS_GDS'),
    'Connector:Screw_Terminal_01x02': (KL + 'Connector.kicad_sym', 'Screw_Terminal_01x02'),
    'Connector:TestPoint': (KL + 'Connector.kicad_sym', 'TestPoint'),
    'Mechanical:MountingHole': (KL + 'Mechanical.kicad_sym', 'MountingHole'),
    'power:GND': (KL + 'power.kicad_sym', 'GND'), 'power:PWR_FLAG': (KL + 'power.kicad_sym', 'PWR_FLAG'),
    'NCFR:LTC7801': (NCFR, 'LTC7801'),
}
LIBTXT = {}
PINS = {}
for lid, (path, name) in SYMSRC.items():
    t = get_sym(path, name)
    t = t.replace(f'(symbol "{name}"', f'(symbol "{lid}"', 1)
    LIBTXT[lid] = t; PINS[lid] = pins_of(t)
# custom rail symbols from +VDC
base = get_sym(KL + 'power.kicad_sym', '+12V')
from symlib import sexp_block
_i = base.find('(property "ki_description"')
if _i >= 0:
    base = base[:_i] + base[_i + len(sexp_block(base, _i)):]
for rail in ('VIN', 'VOUT', 'INTVCC'):
    t = base.replace('(symbol "+12V"', f'(symbol "NCFR:{rail}"', 1).replace('"+12V_', f'"{rail}_')
    t = t.replace('(property "Value" "+12V"', f'(property "Value" "{rail}"').replace('(name "+12V"', f'(name "{rail}"')
    LIBTXT[f'NCFR:{rail}'] = t; PINS[f'NCFR:{rail}'] = pins_of(t)

def symfor(ref):
    v = PARTS[ref]['value']
    if ref in ('C1', 'C10'): return 'Device:C_Polarized'
    if ref.startswith('C'): return 'Device:C'
    if ref.startswith('R') or ref == 'JP1': return 'Device:R'
    if ref == 'L1': return 'Device:L'
    if ref == 'D1': return 'Device:D_Zener'
    if ref == 'D3': return 'Device:D_Schottky'
    if ref.startswith('Q'): return 'Device:Q_NMOS_GDS'
    if ref.startswith('J'): return 'Connector:Screw_Terminal_01x02'
    if ref.startswith('TP'): return 'Connector:TestPoint'
    if ref.startswith('H'): return 'Mechanical:MountingHole'
    if ref == 'U1': return 'NCFR:LTC7801'

def xf(lid, X, Y, rot, mirror, px, py):
    if mirror == 'y': px = -px
    if mirror == 'x': py = -py
    a = math.radians(rot)
    qx = px * math.cos(a) - py * math.sin(a); qy = px * math.sin(a) + py * math.cos(a)
    return (round(X + qx, 2), round(Y - qy, 2))

PLACED = {}   # ref -> (lid, X, Y, rot, mirror)
def pin(ref, num):
    lid, X, Y, rot, mir = PLACED[ref]
    px, py, _, _ = PINS[lid][str(num)]
    return xf(lid, X, Y, rot, mir, px, py)

SYMS = []     # emitted symbol instances
WIRES = []
NOTES = []
_pwr = [0]
def place(ref, X, Y, rot=0, mirror=None):
    PLACED[ref] = (symfor(ref), X, Y, rot, mirror)

def rail(lid, X, Y, rot=0):
    _pwr[0] += 1
    r = f'#PWR0{_pwr[0]:02d}'
    PLACED[r] = (lid, X, Y, rot, None)
    return r

def GND(x, y, rot=0): return rail('power:GND', x, y, rot)
def VIN(x, y, rot=0): return rail('NCFR:VIN', x, y, rot)
def VOUT(x, y, rot=0): return rail('NCFR:VOUT', x, y, rot)
def INTV(x, y, rot=0): return rail('NCFR:INTVCC', x, y, rot)
def FLAG(x, y, rot=0):
    _pwr[0] += 1; r = f'#FLG0{_pwr[0]:02d}'; PLACED[r] = ('power:PWR_FLAG', x, y, rot, None); return r

def W(*pts):
    pts = [p if isinstance(p, tuple) else p for p in pts]
    for a, b in zip(pts, pts[1:]):
        if a != b:
            WIRES.append((tuple(map(lambda v: round(v, 2), a)), tuple(map(lambda v: round(v, 2), b))))

def note(txt, x, y, size=2.0):
    NOTES.append((txt, x, y, size))

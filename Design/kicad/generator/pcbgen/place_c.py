"""Rev B2 placement: fixed power stage + automatic grid placement of the controller parts."""
import json, math, numpy as np
from scipy.optimize import linear_sum_assignment
from parts import PARTS, LTC_PINS
FPI = json.load(open('/home/claude/pcbgen/fpinfo.json'))

BX0, BY0, BX1, BY1 = 100.0, 100.0, 182.5, 187.0
FIXED = {
    'J1': (110.0, 117.0, 270), 'TP1': (126.0, 115.0, 0), 'C1': (118.0, 121.0, 270),
    'Q1': (129.5, 127.0, 180), 'Q2': (145.5, 127.0, 180),
    'C2': (132.0, 119.5, 90), 'C3': (135.7, 119.5, 90), 'C4': (139.4, 119.5, 90),
    'C5': (143.1, 119.5, 90), 'C11': (146.8, 119.5, 90), 'C12': (150.5, 119.5, 90),
    'TP3': (138.3, 127.2, 0),
    'L1': (165.0, 127.0, 0), 'R5': (173.25, 141.6, 270),
    'C6': (148.0, 149.2, 270), 'C7': (151.8, 149.2, 270), 'C8': (155.6, 149.2, 270), 'C9': (159.4, 149.2, 270),
    'C10': (165.0, 150.8, 270), 'J2': (172.5, 155.0, 90),
    'TP2': (167.5, 144.2, 0), 'TP11': (163.0, 158.6, 0),
    'R2': (134.5, 134.2, 90), 'TP4': (130.5, 134.5, 0),
    'R3': (151.0, 134.2, 90), 'TP5': (147.8, 138.4, 0),
    'R4': (144.0, 134.6, 270), 'C13': (144.0, 139.6, 270), 'TP12': (156.0, 113.2, 0),
    'Q3': (110.0, 135.0, 180), 'JP1': (107.0, 143.5, 0), 'R1': (120.5, 134.5, 270), 'D1': (120.5, 140.0, 90),
    'U1': (129.5, 153.0, 180),
    'H1': (104.0, 104.0, 0), 'H2': (178.5, 104.0, 0), 'H3': (104.0, 183.0, 0), 'H4': (178.5, 183.0, 0),
}
AUTO = ['C15', 'C16', 'C17', 'C18', 'C19', 'C20', 'C21', 'C22', 'C24', 'D3', 'R6', 'R7', 'R8', 'R9', 'R10', 'R11',
        'R12', 'R13', 'R14', 'R16', 'R17', 'R18', 'R19', 'R29', 'R30',
        'TP6', 'TP7', 'TP8', 'TP9', 'TP13', 'TP14', 'TP15', 'TP16', 'TP17', 'TP18', 'TP19', 'TP10']
# keep-out rectangles (besides fixed courtyards): output copper area, title text, VIN_N copper
KEEPOUT = [(145.6, 141.0, 182.5, 160.6), (100.0, 100.0, 182.5, 112.0)]

def rot(x, y, r):
    r %= 360
    if r == 0: return x, y
    if r == 90: return y, -x
    if r == 180: return -x, -y
    return -y, x

def crt(ref, X, Y, r, m=0.0):
    c = FPI[PARTS[ref]['fp']]['crtyd']
    pts = [rot(c[0], c[1], r), rot(c[2], c[3], r)]
    xs = sorted(p[0] for p in pts); ys = sorted(p[1] for p in pts)
    return (X + xs[0] - m, Y + ys[0] - m, X + xs[1] + m, Y + ys[1] + m)

def pads(ref, X, Y, r):
    out = []
    for (num, px, py, w, h) in FPI[PARTS[ref]['fp']]['pads']:
        if not num or not num.isdigit():
            continue
        dx, dy = rot(px, py, r)
        out.append((int(num), X + dx, Y + dy))
    return out

def inter(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

POUR = {'VIN': (128.0, 131.0), 'VOUT': (147.0, 146.0), 'SW': (143.0, 131.0)}   # nearest-point anchors for pours
WEIGHT = {('C15', 'VIN'): 12, ('C16', 'DRVCC'): 12, ('C17', 'INTVCC'): 10, ('C22', 'BOOST'): 12, ('C22', 'SW'): 4,
          ('C24', 'CS_P'): 8, ('C24', 'CS_N'): 8, ('C21', 'ITH'): 6, ('R16', 'ITH'): 6, ('R9', 'FB'): 8, ('R29', 'FB'): 8,
          ('C19', 'SS'): 4, ('R6', 'CS_P'): 6, ('R7', 'CS_N'): 6, ('C18', 'EXTVCC'): 4, ('R18', 'DRVSET'): 3, ('R17', 'FREQ'): 3}

def anchors(placed):
    A = {}
    for ref, (X, Y, r) in placed.items():
        for (num, x, y) in pads(ref, X, Y, r):
            n = PARTS[ref]['nets'].get(num)
            if n: A.setdefault(n, []).append((x, y, ref))
    return A

def cost_fn(ref, X, Y, r, A):
    c = 0.0
    for (num, x, y) in pads(ref, X, Y, r):
        n = PARTS[ref]['nets'].get(num)
        if not n or n == 'GND':
            continue
        if ref in ('C15',) and n == 'VIN':
            pts = [(a[0], a[1]) for a in A.get('VIN', []) if a[2] == 'U1']
        elif n in POUR and ref not in ('C22',):
            pts = [(a[0], a[1]) for a in A.get(n, []) if a[2] != ref] + [POUR[n]]
        else:
            pts = [(a[0], a[1]) for a in A.get(n, []) if a[2] != ref]
        if not pts:
            continue
        d = min(math.hypot(x - px, y - py) for px, py in pts)
        w = WEIGHT.get((ref, n), 1.0 if not ref.startswith('TP') else 0.6)
        c += w * d
    return c

def run():
    fixed_boxes = [crt(r, *FIXED[r], m=0.9) for r in FIXED]
    slots = []
    for y in np.arange(BY0 + 43.0, BY1 - 3.0, 4.6):
        for x in [104, 110, 116, 122, 129.5, 137, 143, 149, 155, 161, 167, 173, 179]:
            slots.append((round(float(x), 2), round(float(y), 2)))
    placed = dict(FIXED)
    # initial: place AUTO parts at U1 to compute anchors
    for it in range(4):
        A = anchors({k: v for k, v in placed.items() if k in FIXED or it > 0})
        C = np.full((len(AUTO), len(slots)), 1e6)
        R = np.zeros((len(AUTO), len(slots)), int)
        for i, ref in enumerate(AUTO):
            for j, (x, y) in enumerate(slots):
                best = None
                for r in (0, 180):
                    b = crt(ref, x, y, r)
                    if b[0] < BX0 + 0.8 or b[2] > BX1 - 0.8 or b[1] < BY0 + 0.8 or b[3] > BY1 - 0.8:
                        continue
                    if any(inter(b, fb) for fb in fixed_boxes) or any(inter(b, k) for k in KEEPOUT):
                        continue
                    cst = cost_fn(ref, x, y, r, A)
                    if best is None or cst < best[0]:
                        best = (cst, r)
                if best:
                    C[i, j] = best[0]; R[i, j] = best[1]
        ri, ci = linear_sum_assignment(C)
        for i, j in zip(ri, ci):
            placed[AUTO[i]] = (slots[j][0], slots[j][1], int(R[i, j]))
        print('iter', it, 'total cost', round(C[ri, ci].sum(), 1))
    return placed

if __name__ == '__main__':
    P = run()
    json.dump(P, open('place_c.json', 'w'), indent=0)
    for k in AUTO: print(k, P[k])

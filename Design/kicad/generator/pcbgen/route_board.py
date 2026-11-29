import pcbnew, math, sys, json, numpy as np
import gen_pcb
from gen_pcb import V, MM, BX0, BY0, BX1, BY1
from parts import PARTS
import router as R
from scipy import ndimage

# Rev B2 geometry (board 100..182.5 x 100..179.5). All power pours are on F.Cu; In1 is a solid GND plane,
# In2 / B.Cu carry signals plus GND pours.
POWER_ZONES = [
    # VIN: J1 pin 1 -> C1 -> Q1 tab, then a strip under the input caps' VIN pads (Z-feed from the left)
    ('VIN', [(106.5, 108.4), (128.3, 108.4), (128.3, 115.4), (149.0, 115.4), (149.0, 119.2), (131.6, 119.2),
             (131.6, 125.6), (123.0, 125.6), (123.0, 115.8), (106.5, 115.8)]),
    # input-cap GND strip along the top edge, dropping onto Q2's source on the right (Z-return)
    ('GND', [(128.6, 110.4), (150.5, 110.4), (150.5, 106.8), (158.2, 106.8), (158.2, 118.5), (152.95, 118.5),
             (152.95, 120.82), (149.3, 120.82), (149.3, 115.1), (128.6, 115.1)]),
    # VIN- : J1 pin 2 -> Q3 drain -> JP1
    ('VIN_N', [(101.0, 116.1), (113.6, 116.1), (113.6, 134.0), (106.0, 134.0), (106.0, 141.0), (101.0, 141.0)]),
    # switch node: Q1 source -> Q2 tab -> between Q2's source and gate pins -> L1 pad 1; tongue down to the snubber R4
    ('SW', [(133.2, 119.6), (147.7, 119.6), (147.7, 121.12), (153.25, 121.12), (153.25, 118.8), (160.5, 118.8),
            (160.5, 126.3), (153.25, 126.3), (153.25, 123.88), (147.7, 123.88), (147.7, 125.65), (145.1, 125.65),
            (145.1, 129.5), (142.9, 129.5), (142.9, 125.65), (136.0, 125.65), (136.0, 123.85), (133.2, 123.85)]),
    # L1 pad 2 -> R5 pad 1 (left edge of R5 kept free for the Kelvin tap)
    ('SNSP', [(169.5, 118.7), (177.0, 118.7), (177.0, 136.85), (171.55, 136.85), (171.55, 126.3), (169.5, 126.3)]),
    # R5 pad 2 -> output caps, C10, J2 pin 2
    ('VOUT', [(146.3, 139.4), (171.55, 139.4), (171.55, 137.15), (177.0, 137.15), (177.0, 147.0), (170.4, 147.0),
              (170.4, 145.65), (163.9, 145.65), (163.9, 144.1), (146.3, 144.1)]),
    # output GND: output caps, C10, J2 pin 1, TP11
    ('GND', [(146.0, 144.4), (163.6, 144.4), (163.6, 145.95), (170.1, 145.95), (170.1, 147.3), (177.0, 147.3),
             (177.0, 155.5), (146.0, 155.5)]),
]
ZONE_NETS = {n for n, _ in POWER_ZONES}

# U1 (LTC7801, rot 180 at 129.5, 148.5): left pins 13..24 top to bottom at x 126.45, right pins 12..1 at x 132.55
UX, UY = 129.5, 148.5
XL, XR = UX - 3.05, UX + 3.05
XA, XB = XL - 1.8, XL - 2.8          # left via columns (staggered)
XA2, XB2 = XR + 1.8, XR + 2.8        # right via columns
def _ly(p): return UY - 3.575 + (p - 13) * 0.65
def _ry(p): return UY - 3.575 + (12 - p) * 0.65
PRE = [
    ('U1.13', 'TG', 0.3, [(XL, _ly(13)), (124.1, _ly(13)), (124.1, 141.6)], False),
    ('U1.14', 'SW', 0.3, [(XL, _ly(14)), (XB, _ly(14))], True),
    ('U1.15', 'BOOST', 0.3, [(XL, _ly(15)), (XA, _ly(15))], True),
    ('U1.16', 'BG', 0.3, [(XL, _ly(16)), (XB, _ly(16))], True),
    ('U1.17', 'DRVCC', 0.4, [(XL, _ly(18)), (125.3, _ly(18)), (125.3, _ly(17)), (XL, _ly(17))], False),
    ('U1.17', 'DRVCC', 0.4, [(125.3, 147.85), (122.06, 147.85)], False),
    ('U1.19', 'VIN', 0.3, [(XL, _ly(19)), (XA, _ly(19))], True),
    ('U1.20', 'EXTVCC', 0.3, [(XL, _ly(20)), (XB, _ly(20))], True),
    ('U1.21', 'RUN', 0.25, [(XL, _ly(21)), (XA, _ly(21))], True),
    ('U1.22', 'INTVCC', 0.25, [(XL, _ly(22)), (XB, _ly(22))], True),
    ('U1.23', 'OVLO', 0.25, [(XL, _ly(23)), (XA, _ly(23))], True),
    ('U1.24', 'CS_P', 0.25, [(XL, _ly(24)), (XL, 157.0)], False),
    ('U1.24', 'CS_P', 0.25, [(125.4, 157.0), (128.46, 157.0)], False),
    ('U1.12', 'INTVCC', 0.3, [(XR, _ry(12)), (135.0, _ry(12)), (136.96, 143.1)], False),
    ('U1.11', 'DRVSET', 0.25, [(XR, _ry(11)), (XB2, _ry(11))], True),
    ('U1.10', 'FREQ', 0.25, [(XR, _ry(10)), (XA2, _ry(10))], True),
    ('U1.9', 'PGOOD', 0.25, [(XR, _ry(9)), (XB2, _ry(9))], True),
    ('U1.8', 'GND', 0.3, [(XR, _ry(8)), (130.6, _ry(8))], False),
    ('U1.7', 'INTVCC', 0.25, [(XR, _ry(7)), (XA2, _ry(7))], True),
    ('U1.6', 'GND', 0.3, [(XR, _ry(6)), (130.6, _ry(6))], False),
    ('U1.5', 'INTVCC', 0.25, [(XR, _ry(5)), (XB2, _ry(5))], True),
    ('U1.4', 'ITH', 0.25, [(XR, _ry(4)), (XA2, _ry(4))], True),
    ('U1.3', 'FB', 0.25, [(XR, _ry(3)), (XB2, _ry(3))], True),
    ('U1.2', 'SS', 0.25, [(XR, _ry(2)), (XA2, _ry(2))], True),
    ('U1.1', 'CS_N', 0.25, [(XR, _ry(1)), (XR, 157.0)], False),
    ('U1.1', 'CS_N', 0.25, [(130.54, 157.0), (133.6, 157.0)], False),
    # Kelvin taps at R5 (left ends of its pads) down to In2, and at the RC filter R6 / R7
    ('R5.1', 'SNSP', 0.3, [(172.3, 136.25), (169.9, 136.25)], True),
    ('R5.2', 'VOUT', 0.3, [(172.3, 138.0), (169.2, 138.0)], True),
    ('R6.1', 'SNSP', 0.3, [(123.4, 157.0), (123.4, 158.75)], True),
    ('R7.1', 'VOUT', 0.3, [(135.6, 157.0), (135.6, 158.75)], True),
]

# Kelvin pair on In2 (between the In1 GND plane and the B.Cu GND pour), drawn by hand as a tight parallel pair:
# 45-degree run from R5 down-left, then left to the RC filter (0.64 mm pitch on the diagonal, 0.7 mm on the straight)
KELVIN_MAN = [
    ('VOUT', 0.3, [(169.2, 138.0), (148.45, 158.75), (135.6, 158.75)]),
    ('SNSP', 0.3, [(169.9, 136.25), (148.1, 158.05), (124.1, 158.05), (123.4, 158.75)]),
]

# net: [root, sources...]  ('ZONE' = power zone). Sources are routed, in order, to the root's growing copper.
NETS = [
    ('TG', ['R2.1', 'U1.13', 'TP4.1'], 0.3), ('TG_G', ['Q1.1', 'R2.2'], 0.6),
    ('BG', ['R3.1', 'U1.16', 'TP5.1'], 0.3), ('BG_G', ['Q2.1', 'R3.2'], 0.6),
    ('SW', ['ZONE', 'U1.14', 'C22.2'], 0.4),
    ('BOOST', ['C22.1', 'U1.15', 'D3.1', 'TP6.1'], 0.3),
    ('DRVCC', ['C16.1', 'U1.17', 'D3.2', 'TP7.1'], 0.4),
    ('CS_P', ['C24.1', 'U1.24', 'R6.2', 'TP17.1'], 0.25), ('CS_N', ['C24.2', 'U1.1', 'R7.2', 'TP18.1'], 0.25),
    ('INTVCC', ['C17.1', 'U1.12', 'U1.7', 'U1.5', 'U1.22', 'R19.2', 'TP13.1'], 0.3),
    ('DRVSET', ['R18.1', 'U1.11'], 0.25), ('FREQ', ['R17.1', 'U1.10'], 0.25), ('PGOOD', ['R19.1', 'U1.9', 'TP8.1'], 0.25),
    ('ITH', ['C21.1', 'U1.4', 'R16.1', 'TP15.1'], 0.25), ('ITH_RC', ['C20.1', 'R16.2'], 0.25),
    ('FB', ['R29.2', 'U1.3', 'R9.1', 'TP16.1'], 0.25), ('FB_T', ['R29.1', 'R8.2'], 0.25), ('FB_B', ['R30.1', 'R9.2'], 0.25),
    ('SS', ['C19.1', 'U1.2', 'TP9.1'], 0.25),
    ('VIN', ['ZONE', 'U1.19', 'C15.1', 'R12.1', 'R1.1'], 0.3),
    ('EXTVCC', ['R10.2', 'U1.20', 'C18.1', 'R11.1'], 0.3),
    ('RUN', ['R12.2', 'U1.21', 'R13.1', 'TP14.1'], 0.25), ('OVLO', ['R14.1', 'U1.23', 'R13.2'], 0.25),
    ('VOUT', ['ZONE', 'R8.1', 'R10.1'], 0.3),
    ('Q3_G', ['Q3.1', 'R1.2', 'D1.1'], 0.3), ('SNUB', ['C13.1', 'R4.2'], 0.4),
]


def run(out='routed.kicad_pcb', uuids=None, report=True):
    state = {}

    def routes(b, net, fps):
        G = R.Grid(BX0, BY0, BX1, BY1)
        code = {}
        for n in b.GetNetsByName().items():
            pass
        def nc(name):
            n = net(name); code[name] = n.GetNetCode(); return n.GetNetCode()
        for name in set(sum([list(p['nets'].values()) for p in PARTS.values()], [])):
            nc(name)
        # board edge keepout (copper 0.5 mm from edge)
        for (x0, y0, x1, y1) in [(BX0, BY0, BX1, BY0 + 0.5), (BX0, BY1 - 0.5, BX1, BY1), (BX0, BY0, BX0 + 0.5, BY1), (BX1 - 0.5, BY0, BX1, BY1)]:
            G.mark_rect([0, 1, 2], x0, y0, x1, y1, -1)
        # pads
        padinfo = {}
        for ref, fp in fps.items():
            for p in fp.Pads():
                bb = p.GetBoundingBox()
                x0, y0, x1, y1 = bb.GetX() / 1e6, bb.GetY() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6
                c = p.GetNetCode()
                th = p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) or p.GetDrillSize().x > 0
                layers = [0, 1, 2] if th else [i for i, L in enumerate(R.LAYERS) if p.IsOnLayer(L)]
                if c == 0 and not th:
                    continue
                if p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE:
                    G.mark_disk(layers, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, c if c else -1)
                    if c: G.solid_disk(layers, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - 0.15, c)
                else:
                    G.mark_rect(layers, x0, y0, x1, y1, c if c else -1)
                    if c: G.solid_rect(layers, x0, y0, x1, y1, c, shrink=min(0.2, (min(x1 - x0, y1 - y0)) * 0.3))
                if th and p.GetDrillSize().x > 0 and c == 0:
                    G.mark_disk([0, 1, 2], (x0 + x1) / 2, (y0 + y1) / 2, p.GetDrillSize().x / 2e6 + 0.3, -1)
                if p.GetNumber():
                    padinfo.setdefault(f'{ref}.{p.GetNumber()}', []).append((x0, y0, x1, y1, layers, c))
        # power zones
        zones = []
        for name, pts in POWER_ZONES:
            G.mark_poly(0, pts, code[name])
        state['G'] = G
        from scipy import ndimage
        # routing
        fails = []
        def draw(nname, w, items):
            c = code[nname]
            for it in items:
                if it[0] == 'seg':
                    _, L, a, bpt = it
                    G.mark_seg(L, a[0], a[1], bpt[0], bpt[1], w, c)
                    t = pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*bpt)); t.SetWidth(MM(w))
                    t.SetLayer(R.LAYERS[L]); t.SetNet(net(nname)); b.Add(t)
                else:
                    x, y = it[1]
                    G.mark_disk([0, 1, 2], x, y, R.VIA_D / 2, c)
                    G.solid_disk([0, 1, 2], x, y, 0.22, c)
                    i_, j_ = G.c2(x, y); G.vias[j_, i_] = True
                    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(MM(R.VIA_D)); v.SetDrill(MM(R.VIA_DR))
                    v.SetNet(net(nname)); b.Add(v)
        def padmask(key):
            m = np.zeros(G.owner.shape, bool)
            for (x0, y0, x1, y1, layers, cc) in padinfo[key]:
                i0, j0 = G.c2(x0, y0); i1, j1 = G.c2(x1, y1)
                for L in layers:
                    m[L, j0:j1 + 1, i0:i1 + 1] = True
            return m
        # manual escapes
        pre_mask = {}
        for (key, nname, w, pts, via) in PRE:
            c = code[nname]
            S0 = (G.solid == c)
            items = [('seg', 0, p, q) for p, q in zip(pts, pts[1:])]
            if via:
                items.append(('via', pts[-1]))
            draw(nname, w, items)
            pre_mask[key] = pre_mask.get(key, np.zeros(G.owner.shape, bool)) | ((G.solid == c) & ~S0)
        def route(nname, src_mask, tgt, w, extra=None, layers=(0, 1, 2)):
            c = code[nname]
            ii = np.argwhere(src_mask)
            L0, sj, si = ii[len(ii) // 2]
            srcs = [(int(L), int(i), int(j)) for (L, j, i) in ii[::max(1, len(ii) // 400)]]
            ti = np.argwhere(tgt)
            if len(ti) == 0:
                return None
            d = np.abs(ti[:, 2] - si) + np.abs(ti[:, 1] - sj); k = d.argmin(); ni, nj = ti[k, 2], ti[k, 1]
            for marg in (5, 12, 40):
                box = (min(si, ni) - int(marg / R.RES), min(sj, nj) - int(marg / R.RES), max(si, ni) + int(marg / R.RES), max(sj, nj) + int(marg / R.RES))
                path = R.astar(G, c, srcs, tgt, w, box, layers_ok=layers, extra_block=extra, src_free=src_mask)
                if path:
                    return path
            return None
        for (nname, w, pts) in KELVIN_MAN:
            draw(nname, w, [('seg', 1, p, q) for p, q in zip(pts, pts[1:])])
        for (nname, keys, w) in NETS:
            c = code[nname]
            comp = np.zeros(G.owner.shape, bool)
            root = keys[0]
            if root == 'ZONE':
                fo = (G.owner[0] != 0) & (G.owner[0] != c)
                comp[0] = ndimage.binary_erosion(G.zone[c], R.disk(0.6)) & ~ndimage.binary_dilation(fo, R.disk(0.8))
                for key, lst in padinfo.items():      # pads lying inside the zone belong to it
                    if any(cc == c for (*_, cc) in lst) and key not in keys and key not in ('R6.1', 'R7.1', 'R5.1', 'R5.2'):
                        comp |= padmask(key) & (G.solid == c)
            else:
                comp |= padmask(root) & (G.solid == c)
                if root in pre_mask: comp |= pre_mask[root]
            for key in keys[1:]:
                sm = (padmask(key) & (G.solid == c)) | pre_mask.get(key, np.zeros(G.owner.shape, bool))
                if (sm & comp).any():
                    comp |= sm; continue
                path = route(nname, sm, comp & ~sm, w)
                if not path:
                    fails.append((nname, key)); print('FAIL', nname, key); continue
                items = R.path_to_items(G, path)
                S0 = (G.solid == c)
                draw(nname, w, items)
                comp |= ((G.solid == c) & ~S0) | sm
                print('ok', nname, key, len(items))
        # drop vias that ended up connected on one layer only
        gcode = code['GND']
        dropped = []
        tr = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T]
        for v in [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]:
            if v.GetNetCode() == gcode:
                continue
            p = v.GetPosition(); lay = set()
            for t in tr:
                if t.GetNetCode() != v.GetNetCode():
                    continue
                for e in (t.GetStart(), t.GetEnd()):
                    if (e.x - p.x) ** 2 + (e.y - p.y) ** 2 <= MM(0.35) ** 2:
                        lay.add(t.GetLayer())
            for fp in b.GetFootprints():
                for pd in fp.Pads():
                    if pd.GetNetCode() == v.GetNetCode() and pd.GetBoundingBox().Contains(p):
                        lay.add(pcbnew.F_Cu)
            for nm, pts in POWER_ZONES:
                if code[nm] == v.GetNetCode():
                    from matplotlib.path import Path as _P
                    if _P(pts).contains_point((p.x / 1e6, p.y / 1e6)):
                        lay.add(pcbnew.F_Cu)
            if len(lay) < 2:
                for t in tr:
                    if t.GetNetCode() != v.GetNetCode():
                        continue
                    for e in (t.GetStart(), t.GetEnd()):
                        if 0 < (e.x - p.x) ** 2 + (e.y - p.y) ** 2 <= MM(0.35) ** 2:
                            nt = pcbnew.PCB_TRACK(b); nt.SetStart(e); nt.SetEnd(p); nt.SetWidth(t.GetWidth())
                            nt.SetLayer(t.GetLayer()); nt.SetNet(t.GetNet()); b.Add(nt)
                dropped.append((p.x / 1e6, p.y / 1e6, v.GetNetCode()))
                b.Remove(v)
                print('removed one-layer via', v.GetNetname(), p.x / 1e6, p.y / 1e6)
        trim_dangling(b, dropped)
        state['fails'] = fails
        state['padinfo'] = padinfo
        state['code'] = code
        # zones (power first, then GND on every layer)
        for name, pts in POWER_ZONES:
            add_zone(b, net(name), pcbnew.F_Cu, pts, prio=2, clr=0.3, full=True)
        outline = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
        for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            add_zone(b, net('GND'), L, outline, prio=0, clr=0.3, full=False)
        gnd_stitch(b, net, fps, G, code['GND'], padinfo)
        import silk, deco
        deco.decorate(b)
        fails = silk.place_refs(b, (BX0, BY0, BX1, BY1))
        print('silk label fails', fails)

    b = gen_pcb.build(out, uuids=uuids, routes=routes)
    return b, state


def add_zone(b, n, layer, pts, prio, clr, full):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(n); z.SetAssignedPriority(prio) if hasattr(z, 'SetAssignedPriority') else z.SetPriority(prio)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts:
        ol.Append(MM(x), MM(y))
    z.SetLocalClearance(MM(clr))
    z.SetMinThickness(MM(0.25))
    # power pours: solid; GND pours: solid to SMD pads (reflow), thermal spokes only on through-hole pins (hand soldering)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if full else pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.8))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(z)
    return z


def gnd_stitch(b, net, fps, G, gcode, padinfo):
    """GND via next to every GND SMD pad (through a short track), plus arrays under the power parts."""
    import router as R
    vf = None
    def via_ok(x, y):
        i, j = G.c2(x, y); n = int(math.ceil((R.VIA_D / 2 + R.CLR + 0.05) / R.RES))
        sl = G.owner[:, max(j - n, 0):j + n + 1, max(i - n, 0):i + n + 1]
        m = int(math.ceil(0.62 / R.RES))
        if G.vias[max(j - m, 0):j + m + 1, max(i - m, 0):i + m + 1].any():
            return False
        return not ((sl != 0) & (sl != gcode)).any()
    zone_any = np.zeros(G.owner.shape[1:], bool)
    for c, m in G.zone.items():
        if c != gcode:
            zone_any |= m
    big = ndimage_dilate(zone_any, 0.7)
    def free(x, y):
        i, j = G.c2(x, y)
        if big[j, i]:
            return False
        return via_ok(x, y)
    def add_via(x, y):
        G.mark_disk([0, 1, 2], x, y, R.VIA_D / 2, gcode)
        i_, j_ = G.c2(x, y); G.vias[j_, i_] = True
        v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(MM(R.VIA_D)); v.SetDrill(MM(R.VIA_DR))
        v.SetNet(net('GND')); b.Add(v)
    def add_trk(a, c, w=0.4):
        G.mark_seg(0, a[0], a[1], c[0], c[1], w, gcode)
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(w)); t.SetLayer(pcbnew.F_Cu)
        t.SetNet(net('GND')); b.Add(t)
    nvia = 0
    for key, lst in padinfo.items():
        for (x0, y0, x1, y1, layers, c) in lst:
            if c != gcode or layers != [0]:
                continue
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            wpad, hpad = x1 - x0, y1 - y0
            if key.startswith('U1.'):
                continue
            # big pads get an array of vias inside / beside them
            cands = []
            for r in np.arange(0.9, 2.6, 0.3):
                for a in range(0, 360, 30):
                    cands.append((cx + (wpad / 2 + r - 0.5) * math.cos(math.radians(a)) if wpad > 1.6 else cx + r * math.cos(math.radians(a)),
                                  cy + (hpad / 2 + r - 0.5) * math.sin(math.radians(a)) if hpad > 1.6 else cy + r * math.sin(math.radians(a))))
            for (x, y) in cands:
                if free(x, y):
                    # path from pad centre to via must not cross foreign copper on F.Cu
                    ok = True
                    for t in np.linspace(0, 1, 12):
                        px, py = cx + (x - cx) * t, cy + (y - cy) * t
                        i, j = G.c2(px, py); n = 4
                        sl = G.owner[0, max(j - n, 0):j + n + 1, max(i - n, 0):i + n + 1]
                        if ((sl != 0) & (sl != gcode)).any():
                            ok = False; break
                    if ok:
                        add_trk((cx, cy), (x, y)); add_via(x, y); nvia += 1
                        break
    # via arrays: input-cap GND strip, Q2 source drop, under L1's GND tongue, Q3 source, C1-, C13-, JP1, output caps, C10-
    arrays = []
    for r in ('C2', 'C3', 'C4', 'C5', 'C11', 'C12'):
        x, y = gen_pcb.PLACE[r][:2]
        arrays += [(x - 0.8, y - 3.4), (x + 0.8, y - 3.4)]
    arrays += [(150.1, 116.0), (151.9, 116.0), (150.1, 117.5), (151.9, 117.5), (150.1, 119.0), (151.9, 119.0),
               (154.2, 113.5), (156.2, 113.5), (154.2, 116.0), (156.2, 116.0), (153.8, 110.6), (158.0, 108.2), (151.6, 107.6)]
    arrays += [(117.1, 127.4), (117.1, 129.0), (115.0, 126.3), (116.6, 125.0),
               (117.6, 123.6), (119.0, 123.6), (120.4, 123.6), (121.8, 123.6),
               (142.6, 136.9), (144.0, 137.8), (145.4, 136.9),
               (111.7, 137.8), (111.7, 139.4), (111.7, 141.0)]
    for r in ('C6', 'C7', 'C8', 'C9'):
        x, y = gen_pcb.PLACE[r][:2]
        arrays += [(x - 0.8, y + 3.4), (x + 0.8, y + 3.4)]
    arrays += [(163.0, 149.0), (167.0, 149.0), (163.0, 151.2), (167.0, 151.2), (168.6, 153.0), (170.4, 153.0)]
    for (x, y) in arrays:
        if via_ok(x, y):
            add_via(x, y); nvia += 1
        else:
            print('array via skipped', x, y)
    # stitching grid
    for x in np.arange(104, BX1 - 2, 6.0):
        for y in np.arange(104, BY1 - 2, 6.0):
            if free(x, y):
                add_via(x, y); nvia += 1
    print('GND vias', nvia)


def ndimage_dilate(m, r):
    from scipy import ndimage
    return ndimage.binary_dilation(m, R.disk(r))


if __name__ == '__main__':
    run()


def trim_dangling(b, points):
    """Tracks left ending at a dropped escape via: cut them back to the last point where something attaches."""
    import math
    def near_seg(p, a, c, tol):
        dx, dy = c.x - a.x, c.y - a.y; L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else max(0.0, min(1.0, ((p.x - a.x) * dx + (p.y - a.y) * dy) / L2))
        return math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy) <= tol, t
    for (px, py, n) in points:
        for it in range(10):
            tracks = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetCode() == n]
            others = [t for t in b.GetTracks() if t.GetNetCode() == n]
            pads = [p for fp in b.GetFootprints() for p in fp.Pads() if p.GetNetCode() == n]
            todo = None
            for t in tracks:
                for k, E in enumerate((t.GetStart(), t.GetEnd())):
                    if math.hypot(E.x - MM(px), E.y - MM(py)) > MM(0.02):
                        continue
                    L = t.GetLayer()
                    tid = t.m_Uuid.AsString()
                    att = any(o.m_Uuid.AsString() != tid and o.Type() == pcbnew.PCB_TRACE_T and o.GetLayer() == L and
                              near_seg(E, o.GetStart(), o.GetEnd(), MM(0.02))[0] for o in others)
                    att = att or any(p.IsOnLayer(L) and p.HitTest(E) for p in pads)
                    if not att:
                        todo = (t, k); break
                if todo: break
            if not todo:
                break
            t, k = todo
            S = t.GetEnd() if k == 0 else t.GetStart(); E = t.GetStart() if k == 0 else t.GetEnd()
            best = None
            tid = t.m_Uuid.AsString()
            for o in others:
                if o.m_Uuid.AsString() == tid: continue
                if o.Type() == pcbnew.PCB_TRACE_T and o.GetLayer() != t.GetLayer(): continue
                for q in ((o.GetStart(), o.GetEnd()) if o.Type() == pcbnew.PCB_TRACE_T else (o.GetPosition(),)):
                    hit, tt = near_seg(q, S, E, MM(0.05))
                    if hit and 0 < tt < 0.999 and (best is None or tt > best[0]): best = (tt, pcbnew.VECTOR2I(q.x, q.y))
            for p in pads:   # a pad crossed by the stub also counts as an attachment point
                if p.IsOnLayer(t.GetLayer()):
                    c = p.GetPosition(); hit, tt = near_seg(c, S, E, MM(0.3))
                    if hit and 0 <= tt < 0.999 and (best is None or tt > best[0]): best = (tt, pcbnew.VECTOR2I(c.x, c.y))
            if best is None:
                print('trim: removed', t.GetNetname(), px, py); b.Remove(t)
            else:
                if k == 0: t.SetStart(best[1])
                else: t.SetEnd(best[1])
                print('trim: shortened', t.GetNetname(), px, py)

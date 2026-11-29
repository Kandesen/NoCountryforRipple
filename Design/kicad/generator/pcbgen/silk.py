import pcbnew
MM = lambda v: pcbnew.FromMM(float(v))

def bbox_mm(bb):
    return (bb.GetX() / 1e6, bb.GetY() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6)

def inter(a, b, m=0.0):
    return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])

def place_refs(b, board_box, size=0.9, thick=0.15, hide=('H1', 'H2', 'H3', 'H4'), tp_size=0.9, keepout=()):
    """Reference designators (and, for test points, a bold net-name label) placed next to each part
    without touching pads, other silk or the board edge."""
    pads = []
    tppads = []
    silk = list(keepout)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            pads.append(bbox_mm(p.GetBoundingBox()))
            if fp.GetReference().startswith('TP'):
                tppads.append(bbox_mm(p.GetBoundingBox()))
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and g.Type() != pcbnew.PCB_FP_TEXT_T:
                silk.append(bbox_mm(g.GetBoundingBox()))
    for g in b.GetDrawings():
        if g.GetLayer() == pcbnew.F_SilkS:
            silk.append(bbox_mm(g.GetBoundingBox()))
    placed = []
    fails = []
    X0, Y0, X1, Y1 = board_box

    def put(t, cy, angs=(0, 90), sides=('top', 'bottom', 'left', 'right', 'center', 'tl', 'tr', 'bl', 'br'), tpm=0.0):
        cx, cyc = (cy[0] + cy[2]) / 2, (cy[1] + cy[3]) / 2
        for ang in angs:
            for d in (0.0, 0.6, 1.2, 2.0, 3.0, 4.0):
                for side in sides:
                    if side == 'center' and d > 0: continue
                    t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
                    t.SetPosition(pcbnew.VECTOR2I(MM(cx), MM(cyc)))
                    tb = bbox_mm(t.GetBoundingBox()); w, h = tb[2] - tb[0], tb[3] - tb[1]
                    if side == 'top': px, py = cx, cy[1] - h / 2 - 0.15 - d
                    elif side == 'bottom': px, py = cx, cy[3] + h / 2 + 0.15 + d
                    elif side == 'left': px, py = cy[0] - w / 2 - 0.15 - d, cyc
                    elif side == 'right': px, py = cy[2] + w / 2 + 0.15 + d, cyc
                    elif side == 'tl': px, py = cy[0] - w / 2 - d, cy[1] - h / 2 - 0.15
                    elif side == 'tr': px, py = cy[2] + w / 2 + d, cy[1] - h / 2 - 0.15
                    elif side == 'bl': px, py = cy[0] - w / 2 - d, cy[3] + h / 2 + 0.15
                    elif side == 'br': px, py = cy[2] + w / 2 + d, cy[3] + h / 2 + 0.15
                    else: px, py = cx, cyc
                    t.SetPosition(pcbnew.VECTOR2I(MM(px), MM(py)))
                    tb = bbox_mm(t.GetBoundingBox())
                    if tb[0] < X0 + 0.6 or tb[1] < Y0 + 0.6 or tb[2] > X1 - 0.6 or tb[3] > Y1 - 0.6:
                        continue
                    if any(inter(tb, p, 0.15) for p in pads): continue
                    if tpm and any(inter(tb, p, tpm) for p in tppads): continue
                    if any(inter(tb, s, 0.05) for s in silk): continue
                    if any(inter(tb, s, 0.15) for s in placed): continue
                    placed.append(tb)
                    return tb
        return None

    # big parts first, then small ones; test points last so their labels sit in what is left
    fps = sorted(b.GetFootprints(), key=lambda f: (not f.GetReference().startswith('TP'), -f.GetBoundingBox(False, False).GetArea()))
    for fp in fps:
        ref = fp.GetReference(); t = fp.Reference()
        if ref in hide:
            t.SetVisible(False); continue
        t.SetVisible(True); t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(thick))
        try:
            cy = bbox_mm(fp.GetCourtyard(pcbnew.F_CrtYd).BBox())
        except Exception:
            cy = bbox_mm(fp.GetBoundingBox(False, False))
        if cy[2] - cy[0] <= 0:
            cy = bbox_mm(fp.GetBoundingBox(False, False))
        if ref.startswith('TP'):
            # one two-line label per test point: net name (what you look for with a probe in your hand) over the reference
            nn = [p.GetNetname() for p in fp.Pads() if p.GetNetname()]
            net_ = (nn[0] if nn else '?').replace('CS_P', 'CS+').replace('CS_N', 'CS−')
            lab = pcbnew.PCB_TEXT(b); lab.SetText(net_ + '\n' + ref)
            lab.SetLayer(pcbnew.F_SilkS); lab.SetTextSize(pcbnew.VECTOR2I(MM(tp_size), MM(tp_size)))
            lab.SetTextThickness(MM(0.18)); b.Add(lab)
            t.SetVisible(False)
            ok_ = put(lab, cy, angs=(0,), sides=('top', 'bottom', 'right', 'left', 'tr', 'tl', 'br', 'bl'))
            if ok_ is None:
                lab.SetText(net_ + ' ' + ref)
                ok_ = put(lab, cy, angs=(0,), sides=('top', 'bottom', 'right', 'left', 'tr', 'tl', 'br', 'bl'))
            if ok_ is None:
                lab.SetText(net_ + '\n' + ref)
                ok_ = put(lab, cy, angs=(90,), sides=('left', 'right', 'top', 'bottom'))
            if ok_ is None:
                lab.SetText(net_ + ' ' + ref)
                ok_ = put(lab, cy, angs=(90,), sides=('left', 'right', 'top', 'bottom'))
            if ok_ is None:
                fails.append(ref)
                lab.SetPosition(pcbnew.VECTOR2I(MM((cy[0] + cy[2]) / 2), MM((cy[1] + cy[3]) / 2)))
            continue
        if put(t, cy, sides=('bottom', 'top', 'right', 'left', 'br', 'bl', 'tr', 'tl') if ref.startswith('TP') else
               ('top', 'bottom', 'left', 'right', 'center', 'tl', 'tr', 'bl', 'br'), tpm=0 if ref.startswith('TP') else 1.0) is None:
            fails.append(ref)
            t.SetPosition(pcbnew.VECTOR2I(MM((cy[0] + cy[2]) / 2), MM((cy[1] + cy[3]) / 2)))
    return fails

def add_text(b, s, x, y, size=1.2, thick=0.2, layer=pcbnew.F_SilkS, ang=0, bold=False):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s); t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y))); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(thick))
    t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); t.SetBold(bold)
    b.Add(t)
    return t

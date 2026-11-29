import pcbnew, sys, math, uuid, json
from parts import PARTS, FP, FL

MM = lambda v: pcbnew.FromMM(float(v))
def V(x, y): return pcbnew.VECTOR2I(MM(float(x)), MM(float(y)))

BX0, BY0, BX1, BY1 = 100, 100, 182.5, 179.5   # board outline (mm)

# ref: (x, y, rot)
PLACE = {k: tuple(v) for k, v in json.load(open('/home/claude/pcbgen/place_b2.json')).items()}

def load_fp(ref):
    lib, name = FP[PARTS[ref]['fp']]
    path = '/home/claude/pcbgen/lib/NCFR.pretty' if lib == 'NCFR' else FL + lib + '.pretty'
    fp = pcbnew.FootprintLoad(path, name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp

def build(out, uuids=None, routes=None):
    loaded = {ref: load_fp(ref) for ref in PARTS}
    b = pcbnew.LoadBoard('base.kicad_pcb')
    nets = {}
    def net(name):
        if name not in nets:
            n = b.FindNet(name)
            if n is None:
                n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
            nets[name] = n
        return nets[name]
    fps = {}
    for ref, p in PARTS.items():
        fp = loaded[ref]
        fp.SetReference(ref); fp.SetValue(p['value'])
        for k in ('MPN', 'Manufacturer', 'Fit'):
            pass
        fp.SetProperty('MPN', p['mpn']); fp.SetProperty('Manufacturer', p['mfr']); fp.SetProperty('Fit', p['fit'])
        x, y, r = PLACE[ref]
        b.Add(fp)
        fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(r)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num and num.isdigit() and int(num) in p['nets']:
                pad.SetNet(net(p['nets'][int(num)]))
        if uuids and ref in uuids:
            fp.SetPath(pcbnew.KIID_PATH('/' + uuids[ref]))
        fps[ref] = fp
    # outline
    for (x0, y0, x1, y1) in [(BX0, BY0, BX1, BY0), (BX1, BY0, BX1, BY1), (BX1, BY1, BX0, BY1), (BX0, BY1, BX0, BY0)]:
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); b.Add(s)
    if routes: routes(b, net, fps)
    b.Save(out)
    return b

if __name__ == '__main__':
    build('placed.kicad_pcb')

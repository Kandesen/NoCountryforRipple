# Extra GND vias at the Q2 / Q3 source pads (review finding M3). Candidates that cause DRC errors are dropped.
import pcbnew, re, subprocess, sys
src, dst = sys.argv[1], sys.argv[2]
import itertools
CAND = {'Q2': [(x / 10, y / 10) for y in range(1150, 1196, 5) for x in range(1495, 1526, 5)],
        'Q3': [(x / 10, y / 10) for y in range(1250, 1320, 5) for x in range(1145, 1200, 5)]}
# only points outside the source pads themselves and clear of the other-net copper (DRC decides the rest)
def outside(c, pc):
    return abs(c[0]-pc[0]) > 1.1 + 0.45 or abs(c[1]-pc[1]) > 0.6 + 0.45
CAND['Q2'] = [c for c in CAND['Q2'] if outside(c, (150.54, 120.22))]
CAND['Q3'] = [c for c in CAND['Q3'] if outside(c, (115.04, 128.22)) and ((c[0]-115.04)**2 + (c[1]-128.22)**2) < 3.0**2]
def place(cands):
    b = pcbnew.LoadBoard(src)
    gnd = b.GetNetcodeFromNetname('GND')
    for (x, y) in cands:
        v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetNetCode(gnd); v.SetViaType(pcbnew.VIATYPE_THROUGH)
        b.Add(v)
    f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
    pcbnew.SaveBoard(dst, b)
    pcbnew.WriteDRCReport(b, '/tmp/drc_v.rpt', pcbnew.EDA_UNITS_MILLIMETRES, True)
    return open('/tmp/drc_v.rpt').read()
cands = [c for l in CAND.values() for c in l]
# greedy: keep >= 0.9 mm centre spacing to existing vias and to each other
b0 = pcbnew.LoadBoard(src)
ex = [(pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y)) for t in b0.GetTracks() if t.Type() == pcbnew.PCB_VIA_T]
kept = []
for c in cands:
    if all((c[0]-e[0])**2 + (c[1]-e[1])**2 >= 0.81 for e in ex + kept): kept.append(c)
cands = kept
for it in range(4):
    rpt = place(cands)
    bad = set()
    for blk in rpt.split('\n[')[1:]:
        if blk.startswith('lib_footprint') : continue
        for m in re.finditer(r'Via \[GND\].*?@\(([\d.]+) mm, ([\d.]+) mm\)', blk):
            p = (round(float(m.group(1)), 1), round(float(m.group(2)), 1))
            if p in [(round(a, 1), round(b_, 1)) for a, b_ in cands]: bad.add(p)
    types = re.findall(r'^\[(\w+)\]', rpt, re.M)
    print('iter', it, 'candidates', len(cands), 'bad', sorted(bad), {t: types.count(t) for t in set(types)})
    if not bad: break
    cands = [c for c in cands if (round(c[0], 1), round(c[1], 1)) not in bad]
print('kept', cands)

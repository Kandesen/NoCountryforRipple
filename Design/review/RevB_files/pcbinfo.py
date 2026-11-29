import sys
sys.dont_write_bytecode = True
import pcbnew
from collections import defaultdict
W = '/home/claude/revb_review/review/work/'
b = pcbnew.LoadBoard(W + 'NoCountryforRipple_Buck.kicad_pcb')
mm = pcbnew.ToMM
print('board bbox', [round(mm(x),2) for x in (b.GetBoardEdgesBoundingBox().GetWidth(), b.GetBoardEdgesBoundingBox().GetHeight())])
ds = b.GetDesignSettings()
print('copper layers', b.GetCopperLayerCount(), 'min clearance', mm(ds.m_MinClearance), 'min track', mm(ds.m_TrackMinWidth))
st = b.GetDesignSettings().GetStackupDescriptor() if hasattr(ds,'GetStackupDescriptor') else None
try:
    for it in ds.GetStackupDescriptor().GetList():
        print('  stack', it.GetLayerName(), it.GetTypeName(), round(mm(it.GetThickness()),4))
except Exception as e: print('stackup n/a', e)
# netclasses
try:
    ncs = ds.m_NetSettings.m_NetClasses if hasattr(ds.m_NetSettings,'m_NetClasses') else None
    print('default clearance', mm(ds.m_NetSettings.m_DefaultNetClass.GetClearance()), 'track', mm(ds.m_NetSettings.m_DefaultNetClass.GetTrackWidth()))
except Exception as e: print('netclass n/a', e)
tw = defaultdict(list); vias = defaultdict(list)
for t in b.GetTracks():
    n = t.GetNetname()
    if t.GetClass() == 'PCB_VIA':
        vias[n].append((round(mm(t.GetWidth()),2), round(mm(t.GetDrillValue()),2)))
    else:
        tw[(n, b.GetLayerName(t.GetLayer()))].append((round(mm(t.GetWidth()),2), round(mm(t.GetLength()),2)))
print('\nTRACKS (net, layer): n, widths, total length')
for k in sorted(tw):
    ws = sorted(set(w for w, l in tw[k]))
    print('  %-22s %-6s n=%3d widths=%s len=%.1f' % (k[0], k[1], len(tw[k]), ws, sum(l for w, l in tw[k])))
print('\nVIAS per net: count, (dia, drill)')
for k in sorted(vias):
    print('  %-22s %3d %s' % (k, len(vias[k]), sorted(set(vias[k]))))
print('\nZONES')
for z in b.Zones():
    lay = ','.join(b.GetLayerName(l) for l in z.GetLayerSet().Seq())
    a = 0
    for l in z.GetLayerSet().Seq():
        if z.HasFilledPolysForLayer(l):
            a += z.GetFilledPolysList(l).Area()
    print('  %-22s %-12s prio=%d clr=%.2f minw=%.2f padconn=%s thermgap=%.2f spoke=%.2f filled=%.1f mm2 outline=%.1f mm2' % (
        z.GetNetname(), lay, z.GetAssignedPriority(), mm(z.GetLocalClearance()), mm(z.GetMinThickness()),
        z.GetPadConnection(), mm(z.GetThermalReliefGap()), mm(z.GetThermalReliefSpokeWidth()),
        a/1e12, z.Outline().Area()/1e12))
print('\nFOOTPRINTS')
for fp in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    p = fp.GetPosition()
    print('  %-5s %-14s %-6s (%.2f, %.2f) rot=%.0f' % (fp.GetReference(), fp.GetValue()[:14], b.GetLayerName(fp.GetLayer()), mm(p.x), mm(p.y), fp.GetOrientationDegrees()))
    if fp.GetReference() in ('Q1','Q2','Q3','L1','R5','J1','J2','C1','C10','JP1'):
        for pd in fp.Pads():
            print('       pad %s %s size=(%.2f,%.2f) drill=(%.2f,%.2f) at (%.2f,%.2f) zc=%s' % (pd.GetNumber(), pd.GetNetname(), mm(pd.GetSize().x), mm(pd.GetSize().y), mm(pd.GetDrillSize().x), mm(pd.GetDrillSize().y), mm(pd.GetPosition().x), mm(pd.GetPosition().y), pd.GetZoneConnection()))

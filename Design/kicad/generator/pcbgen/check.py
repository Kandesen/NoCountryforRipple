import pcbnew, sys, re, collections
f=sys.argv[1]
b=pcbnew.LoadBoard(f)
filler=pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
b.BuildConnectivity()
pcbnew.SaveBoard(f.replace('.kicad_pcb','_filled.kicad_pcb'), b)
ok=pcbnew.WriteDRCReport(b, '/tmp/drc.rpt', pcbnew.EDA_UNITS_MILLIMETRES, True)
txt=open('/tmp/drc.rpt').read()
types=collections.Counter(re.findall(r'^\[(\w+)\]', txt, re.M))
print('DRC', dict(types))
m=re.search(r'\*\* Found (\d+) unconnected', txt); print(m.group(0) if m else '')
print(txt[:200])

# Compare schematic netlist (kicad-cli export) vs PCB pad nets vs parts.py design intent
import re, sys, importlib.util
sys.dont_write_bytecode = True
sys.path.insert(0, '/usr/lib/python3/dist-packages')
import pcbnew
W = '/home/claude/revb_review/review/work/'
txt = open(W + 'sch.net').read()
# parse components
comps = {}
for blk in txt.split('(libparts')[0].split('(comp (ref "')[1:]:
    ref, body = blk.split('"', 1)
    val = re.search(r'\(value "([^"]*)"\)', body); fp = re.search(r'\(footprint "([^"]*)"\)', body)
    props = dict(re.findall(r'\(property \(name "([^"]+)"\) \(value "([^"]*)"\)', body))
    comps[ref] = dict(value=val.group(1) if val else '', fp=fp.group(1) if fp else '', props=props)
schnets = {}
for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]*)"\)(.*?)\)\s*\)\s*(?=\(net |\)\s*\)\s*$)', txt, re.S):
    pass
# simpler: split on '(net (code'
for blk in txt.split('(net (code')[1:]:
    name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
    for n in re.finditer(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', blk):
        schnets[(n.group(1), n.group(2))] = name.lstrip('/')
b = pcbnew.LoadBoard(W + 'NoCountryforRipple_Buck.kicad_pcb')
pcbnets = {}; pcbfp = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    pcbfp[ref] = (fp.GetValue(), str(fp.GetFPID().GetLibItemName()), fp.GetAttributes())
    for p in fp.Pads():
        num = p.GetNumber()
        if num == '': continue
        key = (ref, num)
        nn = p.GetNetname().lstrip('/')
        if key in pcbnets and pcbnets[key] != nn:
            pcbnets[key] = pcbnets[key] + '|' + nn
        else:
            pcbnets.setdefault(key, nn)
spec = importlib.util.spec_from_file_location('parts', '/home/claude/revb_review/parts.py')
parts = importlib.util.module_from_spec(spec); spec.loader.exec_module(parts)
P = parts.PARTS
print('sch comps', len(comps), 'pcb fps', len(pcbfp), 'parts.py', len(P))
print('in sch not pcb', sorted(set(comps) - set(pcbfp)))
print('in pcb not sch', sorted(set(pcbfp) - set(comps)))
print('in parts not sch', sorted(set(P) - set(comps)), 'in sch not parts', sorted(set(comps) - set(P)))
mism = 0
for k in sorted(set(schnets) | set(pcbnets)):
    a = schnets.get(k); c = pcbnets.get(k)
    if a != c:
        mism += 1; print('NET MISMATCH sch/pcb', k, a, c)
print('sch-pcb pad net mismatches:', mism)
m2 = 0
for ref, d in P.items():
    for pad, net in d['nets'].items():
        a = schnets.get((ref, str(pad)))
        if a != net:
            m2 += 1; print('parts.py vs sch', ref, pad, 'intent', net, 'sch', a)
print('parts-vs-sch mismatches:', m2)
for ref in sorted(comps):
    c = comps[ref]; pf = pcbfp.get(ref)
    fpname = c['fp'].split(':')[-1]
    if pf and (pf[1] != fpname or pf[0] != c['value']):
        print('VALUE/FP diff', ref, c['value'], fpname, '| pcb', pf[0], pf[1])
    if ref in P:
        if P[ref]['value'] != c['value']: print('value parts.py vs sch', ref, P[ref]['value'], c['value'])
        lib, nm = parts.FP[P[ref]['fp']]
        if nm != fpname: print('fp parts.py vs sch', ref, nm, fpname)
for ref in sorted(comps):
    pr = comps[ref]['props']
    print(ref, comps[ref]['value'], '|', {k: v for k, v in pr.items() if k not in ('Sheetname', 'Sheetfile', 'ki_description', 'ki_keywords')})

# topological comparison: each intent net must map 1:1 onto a schematic net
mp = {}; bad = 0
for ref, d in P.items():
    for pad, net in d['nets'].items():
        a = schnets.get((ref, str(pad)))
        mp.setdefault(net, set()).add(a)
inv = {}
for net, s_ in mp.items():
    if len(s_) != 1: bad += 1; print('INTENT NET SPLIT', net, s_)
    for x in s_: inv.setdefault(x, set()).add(net)
for x, n in inv.items():
    if len(n) != 1: bad += 1; print('SCH NET MERGES INTENT NETS', x, n)
# pads present in sch but not in intent
for k, v in schnets.items():
    if k[0] in P and int(k[1]) not in P[k[0]]['nets'] if k[1].isdigit() else False:
        print('extra sch pad', k, v)
print('topology mismatches:', bad)
for net, s_ in sorted(mp.items()): print('  %-8s -> %s' % (net, s_))

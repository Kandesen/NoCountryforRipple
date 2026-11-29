# Rename PCB nets to the names eeschema gives them, so "Update PCB from Schematic" / DRC parity see no net changes.
import re, sys, pcbnew
src, dst, netfile = sys.argv[1:4]
t = open(netfile).read()
sch = {}
for blk in t.split('(net (code')[1:]:
    name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
    for r, p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', blk):
        if not r.startswith('#'): sch[(r, p)] = name
b = pcbnew.LoadBoard(src)
m = {}
for f in b.GetFootprints():
    for p in f.Pads():
        k = (f.GetReference(), p.GetNumber())
        if k in sch and p.GetNetname():
            old, new = p.GetNetname(), sch[k]
            assert m.get(old, new) == new, (old, new, m.get(old))
            m[old] = new
assert len(set(m.values())) == len(m), 'two PCB nets map to one schematic net'
txt = open(src, encoding='utf-8').read()
def esc(s): return s.replace('\\', '\\\\').replace('"', '\\"')
n = 0
for old, new in m.items():
    if old == new: continue
    for pat, rep in ((rf'\(net (\d+) "{re.escape(old)}"\)', lambda mo: f'(net {mo.group(1)} "{esc(new)}")'),
                     (rf'\(net_name "{re.escape(old)}"\)', lambda mo: f'(net_name "{esc(new)}")')):
        txt, k = re.subn(pat, rep, txt); n += k
open(dst, 'w', encoding='utf-8').write(txt)
print('renamed', sum(1 for o, nn in m.items() if o != nn), 'nets,', n, 'references')
for o, nn in sorted(m.items()):
    if o != nn: print(f'  {o:8s} -> {nn}')

import re, sys
sys.path.insert(0,'/home/claude/pcbgen')
from parts import PARTS
t=open('net.net').read()
got={}
for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "([^"]*)"\)(.*?)\)\s*\)\s*(?=\(net |\)\s*\)\s*$)', t, re.S):
    pass
# simpler parse: split on "(net (code"
blocks=t.split('(net (code')[1:]
for blk in blocks:
    name=re.search(r'\(name "([^"]*)"\)',blk).group(1)
    nodes=re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)',blk)
    for r,p in nodes:
        if r.startswith('#'): continue
        got[(r,p)]=name
want={}
for r,p in PARTS.items():
    for pad,n in p['nets'].items(): want[(r,str(pad))]=n
# map schematic net names to intended: group by connectivity
from collections import defaultdict
g2w=defaultdict(set)
for k,n in got.items():
    if k in want: g2w[n].add(want[k])
bad=0
for n,s in g2w.items():
    if len(s)>1: print('MERGED', n, s); bad+=1
w2g=defaultdict(set)
for k,n in want.items():
    if k in got: w2g[n].add(got[k])
    else: print('MISSING PIN', k, n); bad+=1
for n,s in w2g.items():
    if len(s)>1: print('SPLIT', n, s); bad+=1
extra=[k for k in got if k not in want and not k[0].startswith('H')]
print('extra pins', extra[:10])
print('bad', bad)

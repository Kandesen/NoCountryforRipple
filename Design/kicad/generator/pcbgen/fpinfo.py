import pcbnew, json, gen_pcb
from parts import PARTS
def crtyd(fp):
    xs=[];ys=[]
    for g in fp.GraphicalItems():
        if g.GetLayer()==pcbnew.F_CrtYd:
            bb=g.GetBoundingBox(); xs+= [bb.GetX(),bb.GetRight()]; ys+=[bb.GetY(),bb.GetBottom()]
    return [pcbnew.ToMM(min(xs)),pcbnew.ToMM(min(ys)),pcbnew.ToMM(max(xs)),pcbnew.ToMM(max(ys))]
info={}
for ref in PARTS:
    k=PARTS[ref]['fp']
    if k in info: continue
    fp=gen_pcb.load_fp(ref); fp.SetPosition(pcbnew.VECTOR2I(0,0)); fp.SetOrientationDegrees(0)
    pads=[]
    for p in fp.Pads():
        bb=p.GetBoundingBox()
        pads.append((p.GetNumber(), pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y), pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())))
    info[k]=dict(crtyd=crtyd(fp), pads=pads)
json.dump(info, open('fpinfo.json','w'), indent=0)
for k,v in info.items(): print(k, [round(c,2) for c in v['crtyd']])

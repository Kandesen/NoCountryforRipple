import pcbnew, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
b=pcbnew.LoadBoard('NoCountryforRipple_Buck.kicad_pcb')
names={'VIN':'VIN','Net-(J1-Pin_2)':'VIN_N (Q3 drain)','Net-(Q1-S)':'SW (switch node)','Net-(L1-Pad2)':'L1–R5 sense node','VOUT':'VOUT','GND':'GND fill'}
col={'VIN':'#d62728','Net-(J1-Pin_2)':'#ff9896','Net-(Q1-S)':'#9467bd','Net-(L1-Pad2)':'#2ca02c','VOUT':'#1f77b4','GND':'#dddddd'}
fig,ax=plt.subplots(figsize=(10,7.6),dpi=160)
def draw_poly(ps, c, z, a=1.0):
    for i in range(ps.OutlineCount()):
        o=ps.Outline(i); pts=[(pcbnew.ToMM(o.CPoint(k).x),pcbnew.ToMM(o.CPoint(k).y)) for k in range(o.PointCount())]
        ax.add_patch(Polygon(pts,closed=True,fc=c,ec='none',zorder=z,alpha=a))
for zn in b.Zones():
    if zn.GetLayer()!=pcbnew.F_Cu: continue
    n=zn.GetNetname(); draw_poly(zn.GetFilledPolysList(pcbnew.F_Cu), col.get(n,'#cccccc'), 1 if n=='GND' else 2)
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_TRACE_T and t.GetLayer()==pcbnew.F_Cu:
        s,e=t.GetStart(),t.GetEnd(); n=t.GetNetname()
        ax.plot([pcbnew.ToMM(s.x),pcbnew.ToMM(e.x)],[pcbnew.ToMM(s.y),pcbnew.ToMM(e.y)],color=col.get(n,'#e6a817') if n!='GND' else '#aaaaaa',lw=max(0.5,pcbnew.ToMM(t.GetWidth())*2.6),solid_capstyle='round',zorder=3)
for f in b.GetFootprints():
    for p in f.Pads():
        if not p.IsOnLayer(pcbnew.F_Cu): continue
        bb=p.GetBoundingBox(); x0,y0=pcbnew.ToMM(bb.GetX()),pcbnew.ToMM(bb.GetY()); w,h=pcbnew.ToMM(bb.GetWidth()),pcbnew.ToMM(bb.GetHeight())
        ax.add_patch(Rectangle((x0,y0),w,h,fc='#444444',ec='none',alpha=0.55,zorder=4))
    pos=f.GetPosition(); r=f.GetReference()
    if not r.startswith('H'):
        ax.text(pcbnew.ToMM(pos.x),pcbnew.ToMM(pos.y),r,fontsize=5,ha='center',va='center',color='k',zorder=6,fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.1',fc='white',ec='none',alpha=0.7))
for x,y in ((104,104),(178.5,104),(104,175.5),(178.5,175.5)): ax.add_patch(Circle((x,y),1.6,fc='white',ec='k',lw=0.5,zorder=5))
ax.plot([100,182.5,182.5,100,100],[100,100,179.5,179.5,100],color='k',lw=1)
for n,lab in names.items(): ax.plot([],[],'s',color=col[n],label=lab,ms=9)
ax.plot([],[],'-',color='#e6a817',lw=2,label='other nets (F.Cu tracks)')
ax.legend(loc='upper left',bbox_to_anchor=(1.0,1.0),fontsize=8,frameon=False)
ax.set_xlim(99,183.5); ax.set_ylim(180.5,99); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('No Country for Ripple Rev B – top copper by net (F.Cu, zones filled; In1 is solid GND)',fontsize=9)
plt.tight_layout(); plt.savefig('docs/pcb_top_nets.png'); print('ok')

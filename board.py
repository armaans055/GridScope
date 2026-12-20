"""Run with KiCad 10 bundled Python. Grid router for the analog prototype."""
import uuid
import pcbnew as p,os,sys,csv,heapq
from pathlib import Path
os.chdir(Path(__file__).parent)
lib=Path(sys.executable).parents[1]/'share/kicad/footprints'
b=p.BOARD()
mm=p.FromMM
def pos(x,y):return p.VECTOR2I(mm(x),mm(y))
def at(x,y):return pos(30+x*1.27,30+y*1.27)
nets={}
pads={}
bom=[]
def part(ref,val,kind,x,y,ns):
    folder,name={'R':('Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal'),'C':('Capacitor_THT','C_Disc_D5.0mm_W2.5mm_P2.50mm'),'D':('Diode_THT','D_DO-35_SOD27_P7.62mm_Horizontal'),'U':('Package_DIP','DIP-8_W7.62mm'),'J':('Connector_PinHeader_2.54mm',f'PinHeader_1x{len(ns):02}_P2.54mm_Vertical'),'H':('MountingHole','MountingHole_3.2mm_M3')}[kind]
    fp=p.FootprintLoad(str(lib/(folder+'.pretty')),name)
    fp.SetFPIDAsString(folder+":"+name)
    path=p.KIID_PATH()
    for key in ("root",ref):path.push_back(p.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,"gridscope/"+key))))
    fp.SetPath(path)
    fp.SetReference(ref)
    fp.SetValue(val)
    fp.SetPosition(at(2*x,2*y))
    fp.Reference().SetVisible(False)
    b.Add(fp)
    bom.append([ref,val,name,*ns])
    for i,n in enumerate(ns):
        if n not in nets:
            nets[n]=p.NETINFO_ITEM(b,"/"+n)
            b.Add(nets[n])
        pad=fp.FindPadByNumber(str(i+1))
        pad.SetNet(nets[n])
        pt=pad.GetPosition()
        key=tuple(round((p.ToMM(v)-30)/1.27) for v in (pt.x,pt.y))
        assert key not in pads
        pads[key]=n
def label(s,x,y):
    t=p.PCB_TEXT(b)
    t.SetText(s)
    t.SetLayer(p.F_SilkS)
    t.SetTextSize(pos(1,1))
    t.SetTextThickness(mm(.16))
    t.SetPosition(at(2*x,2*y))
    b.Add(t)
corners=[(0,0),(80,0),(80,96),(0,96)]
for i,(x,y) in enumerate(corners):
    e=p.PCB_SHAPE(b)
    e.SetShape(p.SHAPE_T_SEGMENT)
    e.SetStart(at(x,y))
    e.SetEnd(at(*corners[(i+1)%4]))
    e.SetWidth(mm(.05))
    e.SetLayer(p.Edge_Cuts)
    b.Add(e)
    part('H'+str(i+1),'M3','H',2 if not x else 38,2 if not y else 46,[])
label('GRIDSCOPE   /   A01     ISOLATED SIGNALS ONLY',19,2)
label('+9   G   -9   (TOP TO BOTTOM)',18,46)
part('J13','POWER','J',29,44,['V+','G','V-'])
for i,ch in enumerate(['VA','VB','VC','IA','IB','IC']):
    y=5+6.5*i
    a,m,o,s,t,u=[ch+k for k in ('_IN','_1','_A','_2','_B','_OUT')]
    g='G'
    idx=str(i+1)
    part('J'+idx,ch,'J',2,y+1,[a,g])
    label(ch,2,y-.3)
    part('J'+str(7+i),ch+' ADC','J',38,y+1,[u,g])
    label(ch,38,y-.3)
    def two(k,j,val,x,dy,n1,n2):part(k+idx+str(j),val,k,x,y+dy,[n1,n2])
    two('R',1,'2k 0.1%',5,0,a,m)
    two('R',2,'2k 0.1%',5,2,m,g)
    two('D',1,'1N4148',10,0,'V+',m)
    two('D',2,'1N4148',10,2,m,'V-')
    two('C',1,'100n',12,4,m,g)
    part('U'+idx,'OPA2134PA','U',17,y,[o,o,m,'V-',s,t,t,'V+'])
    two('C',4,'100n',16,4.5,'V-',g)
    two('C',5,'100n',22,0,'V+',g)
    two('R',3,'1k 0.1%',22,2,o,s)
    two('C',2,'100n',22,4,s,g)
    two('R',4,'1k 0.1%',29,2,t,u)
    two('C',3,'100n',33,4,u,g)
with open('connections.csv','w',newline='') as f:csv.writer(f).writerows([['Ref','Value','Footprint','Nets in pin order']]+bom)
# Minimum spanning trees, two-layer Manhattan search, through pads as transitions.
def dist(a,b):return abs(a[0]-b[0])+abs(a[1]-b[1])
edges=[]
for n in nets:
    pts=sorted(k for k,v in pads.items() if v==n)
    tree=[pts.pop()]
    while pts:
        cost,a,z=min((dist(a,z),a,z) for a in tree for z in pts)
        tree.append(z)
        pts.remove(z)
        edges.append((cost,n,a,z))
used={}
def route(a,z,n):
    Q=[(0,0,(*a,l),()) for l in (0,1)]
    seen=set()
    while Q:
        _,cost,k,path=heapq.heappop(Q)
        if k in seen:continue
        seen.add(k)
        x,y,l=k
        if (x,y)==z:return path+(k,)
        for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
            X,Y=x+dx,y+dy
            if not (1<=X<=79 and 1<=Y<=95):continue
            if min(X,80-X)<=6 and min(Y,96-Y)<=6:continue
            h=(X,Y,l)
            if h in seen or pads.get((X,Y),n)!=n or used.get(h,n)!=n:continue
            c=cost+1+(.35 if path and (x-path[-1][0],y-path[-1][1])!=(dx,dy) else 0)
            heapq.heappush(Q,(c+dist(h,z),c,h,path+(k,)))
for _,n,a,z in sorted(edges):
    path=route(a,z,n)
    if not path:
        print('unrouted',n,a,z)
        continue
    for k in path:used[k]=n
    first=path[0]
    for i,k in enumerate(path[1:],1):
        if i<len(path)-1 and (first[0]==k[0]==path[i+1][0] or first[1]==k[1]==path[i+1][1]):continue
        tr=p.PCB_TRACK(b)
        tr.SetStart(at(*first[:2]))
        tr.SetEnd(at(*k[:2]))
        tr.SetNet(nets[n])
        tr.SetLayer([p.F_Cu,p.B_Cu][k[2]])
        tr.SetWidth(mm(.22))
        b.Add(tr)
        first=k
p.SaveBoard('analog.kicad_pcb',b)


"""Verify PowerWorld AC exports and summarize real losses and source-end loading."""
import os,shlex,math,csv
from pathlib import Path
os.chdir(Path(__file__).parent)
def rows(d,name):
    return [shlex.split(x) for x in (d/name).read_text().splitlines()[2:] if x.strip() and '}' not in x]
results=[]
for case,p,q in [('base',3.6,1.2),('peak',5.4,1.2),('limited',4.5,1.2),('night',2.8,.64),('north_out',5.4,1.2),('south_out',5.4,1.2)]:
    d=Path(case)
    log=(d/'flow.log').read_text()
    assert 'Simulation: Successful Power Flow Solution' in log and '0 errors and  0 warnings' in log
    v={name:float(mag) for n,name,kv,mag,deg in rows(d,'buses.aux')}
    flows={(int(a),int(b)):(complex(float(m),float(n)),complex(float(r),float(t))) for a,b,i,status,m,n,r,t in rows(d,'branches.aux')}
    assert len(v)==len(flows)==7
    src=flows[1,2][0]+flows[1,3][0]
    loss=sum((f+t) for f,t in flows.values())
    mismatch=1000*abs(src-loss-complex(p,q))
    assert mismatch<5 and loss.real>0
    tr=abs(flows[4,5][0])
    line=max(abs(flows[1,j][0]) for j in [2,3])
    results.append([case,p,q,src.real,src.imag,loss.real*1000,tr,20*tr,line,v['DEPOT'],min(v.values()),mismatch])
with open('results.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('case load_MW load_Mvar grid_MW grid_Mvar loss_kW transformer_MVA transformer_pct max_path_MVA depot_pu min_pu residual_kVA'.split())
    for name,*vals in results:w.writerow([name]+[round(x,5) for x in vals])


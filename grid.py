"""Snapshot QSTS with settled controls. Positive Q means consumption."""
import opendssdirect as d
import numpy as np, pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
cmd=d.Text.Command
C=d.Circuit

def reset(bus='67',ph='1.2.3'):
    cmd(f'compile [{root}/feeder/IEEE123Master.dss]')
    n=ph.count('.')+1
    cmd(f'new load.depot bus1={bus}.{ph} phases={n} conn={"delta" if bus=="610" else "wye"} kv={(.48 if bus=="610" else 4.16) if n>1 else 4.16/np.sqrt(3)} kw=1 kvar=0 vminpu=.85 vmaxpu=1.15')
    cmd('set maxcontroliter=100 maxiterations=80 tolerance=.00001')
    d.Loads.Name('depot')
    return np.array([i for i,x in enumerate(C.AllNodeNames()) if 'open' not in x.lower()])

def solve(p,q,ix):
    d.Loads.kW(float(p))
    d.Loads.kvar(float(q))
    d.Solution.Solve()
    assert d.Solution.Converged()
    v=np.array(C.AllBusMagPu())[ix]
    return v.min(),v.max(),np.linalg.norm(C.TotalPower())

def series(name,annual=False):
    ix=reset()
    rows=[]
    for k in range(8760 if annual else 1440):
        h=k%24 if annual else k/60
        season=np.cos(2*np.pi*(k/8760-.55)) if annual else 1
        m=(.53+.23*np.exp(-((h-11)/3)**2)+.47*np.exp(-((h-19)/3)**2))*(.92+.08*season)
        d.Solution.LoadMult(float(m))
        pv=600*max(0,np.sin(np.pi*(h-6)/12))**2*(.85+.15*season)
        ev=600*(h>=22 or h<4) if name=='managed' else 1800*(18<=h<20)
        # Cancel global load scaling on the net depot load
        if name=="baseline":ev=0
        if name=='extended':ev=400*(h>=21 or h<6)
        if name=='late':ev=900*(h<4)
        q=0
        for _ in range(15):
            a,b,s=solve((ev-pv)/m,q/m,ix)
            if name!='droop' or not ev:break
            C.SetActiveBus('67')
            u=np.mean(d.Bus.puVmagAngle()[::2])
            target=np.clip(15000*(u-1),-750,750)
            if abs(q-target)<1:break
            q=(target+q)/2
        else:raise RuntimeError('droop')
        rows.append([k,h,m,pv,ev,q,a,b,s])
    f=pd.DataFrame(rows,columns='step hour multiplier pv_kW ev_kW kvar minpu maxpu kVA'.split())
    f['violation']=(f.minpu<.95)|(f.maxpu>1.05)|(f.kVA>5000)
    f.to_csv(root/f'{name}{len(f)}.csv',index=False)
    print(name,len(f),f.minpu.min(),f.maxpu.max(),f.kVA.max(),f.violation.sum(),flush=True)
    return f

if __name__=='__main__':
    fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
    for n in ['baseline','simultaneous','managed','droop','extended','late']:
        f=series(n)
        for ax,y in zip(axs,['kVA','minpu']):
            ax.plot(f.hour,f[y],label=n)
            ax.set_ylabel(y)
    axs[0].legend()
    axs[0].axhline(5000,ls=':',color='red')
    axs[1].axhline(.95,ls=':',color='red')
    axs[1].set_xlabel('Local hour')
    fig.tight_layout()
    fig.savefig(root/'dispatch.png',dpi=160)
    reset()
    sites={}
    for b in C.AllBusNames():
        C.SetActiveBus(b)
        phases=sorted(d.Bus.Nodes())
        if b.isdigit() and len(phases) in (1,2,3):
            sites[b]='.'.join(map(str,phases))
    rows=[]
    for b,ph in sites.items():
        ix=reset(b,ph)
        # Rising load, warm regulators. Stop at first failure.
        for kw in range(0,2050,50):
            try:lo,hi,s=solve(kw,0,ix)
            except AssertionError:
                print('nonconverged',b,kw,flush=True)
                lo=hi=s=np.nan
                break
            if (b=="610" and kw>150) or lo<.95 or hi>1.05 or s>5000:break
        else:kw=2050
        rows.append([b,ph,kw-50,lo,hi,s])
    df=pd.DataFrame(rows,columns='bus phases capacity fail_min fail_max fail_kVA'.split())
    df.to_csv(root/'hosting.csv',index=False)
    xy=pd.read_csv(root/'feeder/BusCoords.dat',sep=r'\s+',names=['bus','x','y'],dtype={'bus':str})
    z=df.merge(xy)
    print('mapped',len(z),len(df),set(df.bus)-set(z.bus))
    fig,ax=plt.subplots(figsize=(14,10))
    fig.colorbar(ax.scatter(z.x,z.y,c=z.capacity,s=320,cmap='viridis',edgecolors='k'),label='Additional kW')
    for r in z.itertuples():ax.text(r.x,r.y,r.bus,ha='center',va='center',fontsize=7,bbox=dict(fc='white',alpha=.75,pad=.4,ec='none'))
    ax.set_title('IEEE 123 | First violation screen at full base load, 50 kW increments')
    ax.axis('off')
    fig.savefig(root/'hosting.png',dpi=160)
    for n in ['baseline','simultaneous','managed','droop','extended','late']:series(n,True)








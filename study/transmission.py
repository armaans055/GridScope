"""Run prepare then launch study.aux with PowerWorld 24, then run verify."""
from pathlib import Path
import sys,os,math
os.chdir(Path(__file__).parent)
root=Path.cwd()
points=[]
lines=['SCRIPT','{']
for outage in [0,1,2]:
    src=(root/'source.raw').read_text()
    if outage:
        src='\n'.join(l.replace(',0,0,0,0,1,1,0,1,1',',0,0,0,0,0,1,0,1,1') if l.startswith(f"1,2,'{outage}'") else l for l in src.splitlines())
        (root/f'out{outage}.raw').write_text(src+'\n')
    case=root/(f'out{outage}.raw' if outage else 'source.raw')
    lines.extend([f'OpenCase("{case}",PTI33);','EnterMode(RUN);'])
    lines.extend(['SetData(Load,[BusNum,LoadID,LoadSMW,LoadSMVR],[2,"1",3.3,1.2]);','SolvePowerFlow(RECTNEWT);'])
    Z=[complex(.08,.6),complex(.10,.7)]
    z=1/sum(1/v for i,v in enumerate(Z,1) if i!=outage)
    for curve,p,q in [('PV',3.6+k*.3,1.2) for k in range(61)]+[('QV',p,1.2-k*.5) for p in (3.6,5.4) for k in range(-24,25)]:
        idx=len(points)
        path=root/'pw'/f'{idx}.aux'
        lines.extend([f'SetData(Load,[BusNum,LoadID,LoadSMW,LoadSMVR],[2,"1",{p:.6f},{q:.6f}]);','SolvePowerFlow(RECTNEWT);',f'SaveData("{path}",AUX,BUS,[BusNum,BusPUVolt,BusAngle],[]);'])
        s=complex(p,q)/100
        a=1.02**2-2*(s*z.conjugate()).real
        exact=math.sqrt((a+math.sqrt(a*a-4*abs(s*z)**2))/2)
        points.append((outage,curve,p,q,exact,path,z))
lines.extend([f'LogSave("{root/"powerworld.log"}",NO);','}'])
if sys.argv[1]=='prepare':
    Path('pw').mkdir(exist_ok=True)
    Path('study.aux').write_text('\n'.join(lines))
else:
    import pandas as pd,numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    data=[]
    for outage,curve,p,q,exact,path,z in points:
        _,v,ang=map(float,path.read_text().splitlines()[3].split())
        V=v*np.exp(1j*np.deg2rad(ang))
        peak=max(102*abs((1.02-V)/branch) for i,branch in enumerate(Z,1) if i!=outage)
        data.append([outage,curve,p,q,1.2-q,v,ang,exact,abs(v-exact),peak])
    df=pd.DataFrame(data,columns='outage curve MW Mvar support_Mvar Vpu deg analytical error max_branch_MVA'.split())
    df.to_csv('transmission.csv',index=False)
    print(df.query("curve=='PV' and abs(MW-5.4)<.001").to_string(),df.error.max())
    assert df.error.max()<.0002
    fig,axs=plt.subplots(1,2,figsize=(11,4.6))
    for n,g in df.groupby('outage'):
        name='Intact' if not n else f'Path {n} open'
        h=g.query("curve=='PV'")
        axs[0].plot(h.MW-3.6,h.Vpu,label=name)
        for p,k in g.query("curve=='QV'").groupby('MW'):
            axs[1].plot(k.Vpu,k.support_Mvar,ls='-' if p>4 else ':',color=f'C{n}')
    axs[0].legend()
    axs[0].set(xlabel='Additional depot MW',ylabel='Substation voltage (pu)',title='PV  |  1.2 Mvar fixed load')
    axs[1].set(xlabel='Substation voltage (pu)',ylabel='Injected Mvar',title='QV  |  3.6 MW dotted, 5.4 MW solid')
    for ax in axs:ax.grid(alpha=.2)
    fig.tight_layout()
    fig.savefig('transmission.png',dpi=170)


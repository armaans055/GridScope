"""Balanced, positive sequence design problem. Bus 0 is angle reference."""
from pathlib import Path
import os
import numpy as np,pandas as pd,pandapower as pp,opendssdirect as d
from itertools import combinations
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
os.chdir(Path(__file__).parent)
net=pp.create_empty_network(f_hz=60,sn_mva=1)
edges=[(0,1),(1,2),(2,3),(1,4),(4,5)]
Y=np.zeros((6,6),complex)
d.Text.Command('clear')
d.Text.Command('new circuit.match basekv=4.16 pu=1 r1=0 x1=.000001 r0=0 x0=.000001 bus1=b0')
for i,p in enumerate([0,.2,.3,1.1,.25,.35]):
    pp.create_bus(net,4.16)
    if i:
        pp.create_load(net,i,p,.2*p)
        d.Text.Command(f'new load.l{i} bus1=b{i} kv=4.16 kw={p*1000} kvar={p*200}')
pp.create_ext_grid(net,0)
for a,b in edges:
    pp.create_line_from_parameters(net,a,b,1,.09,.12,0,1)
    d.Text.Command(f'new line.e{b} bus1=b{a} bus2=b{b} r1=.09 x1=.12 c1=0 r0=.09 x0=.12 c0=0 length=1')
    v=np.eye(6)[a]-np.eye(6)[b]
    Y+=np.outer(v,v)*4.16**2/(.09+.12j)
d.Text.Command('set tolerance=1e-10')
d.Solution.Solve()
assert d.Solution.Converged()
pp.runpp(net,numba=False,tolerance_mva=1e-10)
ref=net.res_bus.vm_pu.values*np.exp(1j*np.deg2rad(net.res_bus.va_degree.values))
other=[]
for i in range(6):
    d.Circuit.SetActiveBus('b'+str(i))
    other.append(complex(*d.Bus.Voltages()[:2])*np.sqrt(3)/4160)
delta=abs(ref-other)
pd.DataFrame(dict(bus=range(6),pp=abs(ref),dss=np.abs(other),vector_delta=delta)).to_csv('agreement.csv',index=False)
print('max delta',max(delta),flush=True)
assert max(delta)<1e-5

# Design by minimum trace of linearized complex voltage error covariance.
def observe(x):
    z=x[:6]*np.exp(1j*np.r_[0,x[6:]])
    s=-z*np.conj(Y@z)
    return np.r_[s.real[1:],s.imag[1:],x[0],x[1:6],np.rad2deg(x[6:])]
x=np.r_[abs(ref),np.angle(ref[1:])]
J=np.array([(observe(x+e)-observe(x-e))/2e-6 for e in np.eye(11)*1e-6]).T
base=[('p',i) for i in range(1,6)]+[('q',i) for i in range(1,6)]+[('v',0)]
types=base+[(t,i) for t in ('v','va') for i in range(1,6)]
rows=[]
board=pd.read_csv('tve.csv').query('harmonic >= 0').TVE_pct.max()
for pct in [.1,board,.5,1.]:
    sig=pct/100/np.sqrt(2)
    sd=np.r_[[.08]*5,[.04]*5,.002,abs(ref[1:])*sig,[np.degrees(sig)]*5]
    for n in range(6):
        def indices(s):return list(range(11))+[i+j for j in (10,15) for i in s]
        def score(s):
            ix=indices(s)
            H=J[ix]/sd[ix,None]
            return np.sqrt(np.diag(np.linalg.inv(H.T@H))@np.r_[np.ones(6),abs(ref[1:])**2]/6)*100
        best=min(combinations(range(1,6),n),key=score)
        ix=indices(best)
        net.measurement.drop(net.measurement.index,inplace=True)
        for k in ix:
            t,i=types[k]
            pp.create_measurement(net,t,'bus',float(observe(x)[k]),float(sd[k]),i)
        errors=[]
        for noise in np.random.default_rng(422).normal(size=(20,len(types))):
            net.measurement['value']=(observe(x)+sd*noise)[ix]
            r=pp.estimation.estimate(net,zero_injection=None)
            assert r['success'] if isinstance(r,dict) else r
            est=net.res_bus_est
            errors.append(np.mean(abs(est.vm_pu.values*np.exp(1j*np.deg2rad(est.va_degree.values))-ref)**2))
        rows.append([pct,n,str(best),score(best),100*np.sqrt(np.mean(errors))])
        print(rows[-1],flush=True)
out=pd.DataFrame(rows,columns=['TVE','count','sites','predicted','RMSE'])
out.to_csv('visibility.csv',index=False)
fig,ax=plt.subplots(1,2,figsize=(11,4))
for key,a,col in [('TVE',ax[0],'count'),('count',ax[1],'TVE')]:
    for k,g in out.groupby(key):a.plot(g[col],g.RMSE,'o-',label=f'{k:.3g}')
    a.legend(title=key,fontsize=8)
    a.set(xlabel='Sensors' if col=='count' else 'RMS TVE (%)',ylabel='Complex voltage RMSE (% pu)')
fig.tight_layout()
fig.savefig('visibility.png',dpi=170)

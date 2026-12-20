"""Regression gates, saved runs and small-signal tolerance sensitivity."""
import numpy as np,pandas as pd
from pathlib import Path
import os,subprocess,sys
os.chdir(Path(__file__).parent)
def require(test,label):
    if not test:raise RuntimeError(label)
    print('PASS',label)
rows=[]
for n in [1440,8760]:
    base=pd.read_csv(f'baseline{n}.csv')
    for name in ['baseline','simultaneous','managed','droop','extended','late']:
        x=pd.read_csv(f'{name}{n}.csv')
        e=x.ev_kW.values.reshape(-1,1440 if n==1440 else 24).sum(axis=1)/(60 if n==1440 else 1)
        require(len(x)==n and x.notna().all().all() and np.allclose(e,0 if name=='baseline' else 3600),name+' energy '+str(n))
        rows.append([name,n,x.kVA.max(),(x.kVA>5000).sum(),x.minpu.min(),x.maxpu.max(),x.violation.sum(),(x.violation & ~base.violation).sum()])
        if name=='late':require(x.violation.equals(base.violation),'same flagged timestamps')
pd.DataFrame(rows,columns='scenario samples peak_kVA overloads minpu maxpu flagged new_flags'.split()).to_csv('summary.csv',index=False)
h=pd.read_csv('hosting.csv')
require(h.bus.nunique()==125 and h.notna().all().all() and h.query('bus==67').capacity.iloc[0]==1050,'hosting coverage')
require(pd.read_csv('agreement.csv').vector_delta.max()<1e-5,'balanced agreement')
require(pd.read_csv('tve.csv').query('harmonic>=0').TVE_pct.max()<1,'steady TVE screen')
require(len(pd.read_csv('visibility.csv'))==24 and len(pd.read_csv('placement123.csv'))==28,'placement sweeps')
require(Path('powerworld.log').read_text(errors='replace').count('Successful Power Flow Solution')==480,'PowerWorld solve count')
require(len(pd.read_csv('transmission.csv'))==477 and pd.read_csv('transmission.csv').error.max()<.0002,'two-bus agreement')
require('Errors 0  Warnings 0' in Path('../hardware/erc.txt').read_text() and all(s in Path('../hardware/drc.txt').read_text() for s in ['0 DRC violations','0 unconnected pads','0 Footprint errors']),'KiCad checks')
subprocess.run([sys.executable,'../firmware/receiver.py'],check=True)
# Vary four resistors ±0.1% and three capacitors ±1%, independent uniform.
# Compare to nominal correction. No op-amp, burden, ADC or temperature error.
rng=np.random.default_rng(67)
r1,r2,r3,r4=rng.uniform(.999,1.001,(4,20000))
tau=np.array([2*r1*r2/(r1+r2),r3,r4])*1e-4*rng.uniform(.99,1.01,(3,20000))
w=2j*np.pi*60
gain=2*r2/(r1+r2)*(1+w*1e-4)**3/np.prod(1+w*tau,axis=0)
rows=[]
for us in [0,2,5,10,25,30]:
    err=100*np.abs(gain*np.exp(w*us*1e-6)-1)
    rows.append([us,*np.percentile(err,[50,95,99,100])])
df=pd.DataFrame(rows,columns='timing_us median p95 p99 worst'.split())
df.to_csv('tolerance.csv',index=False)
print(df.to_string(index=False))

"""Centered six-cycle nonlinear sinusoid fit. Time in seconds from UTC second."""
import numpy as np
from scipy.optimize import minimize_scalar
import pandas as pd
from pathlib import Path
root=Path(__file__).parent
fs=15360
t=(np.arange(fs//10)-fs//20)/fs
def H(f):return (1+2j*np.pi*f*1e-4)**-3
def estimate(y):
    def fit(f):
        x=2*np.pi*f*t
        A=np.c_[np.cos(x),-np.sin(x),np.ones_like(t)]
        c=np.linalg.lstsq(A,y,rcond=None)[0]
        return np.linalg.norm(A@c-y),complex(*c[:2])/H(f)
    f=minimize_scalar(lambda f:fit(f)[0],bounds=(54,66),method='bounded').x
    return f,fit(f)[1]

rng=np.random.default_rng(23)
rows=[]
for f,h in [(58,0),(60,0),(62,0)]+[(60,k) for k in range(2,51)]+[(60,-1)]:
    for center in (np.arange(-5,7)/60 if h==-1 else [0]):
        step=np.pi/18 if h==-1 else 0
        # Analytic filtered steady states, splice at step (ignore RC transient)
        phase=.4+2*np.pi*f*center
        truth=np.exp(1j*(phase+step*(center>=0)))
        x=t+2e-6
        y=(H(f)*np.exp(1j*(phase+2*np.pi*f*x+step*(x+center>=0)))).real
        if h>0:y+=.1*(H(h*f)*np.exp(2j*np.pi*h*f*x)).real
        y=np.round((1.002*y+rng.normal(0,.0004,len(t)))*20000)/20000
        freq,z=estimate(y)
        rows.append([f,h,center,freq,100*abs(z-truth)])
df=pd.DataFrame(rows,columns=['Hz','harmonic','center_s','estimate_Hz','TVE_pct'])
df.to_csv(root/'tve.csv',index=False)
print(df[df.harmonic>=0].TVE_pct.max(),df.tail(12))
a=np.loadtxt(root/'response.txt',skiprows=1)
for f in [60,7680,15300]:
    db=np.interp(f,a[:,0],a[:,1])
    assert abs(db-20*np.log10(abs(H(f))))<.001
    print(f,db)

"""Empirical prior, unbalanced complex voltage conditioning, held-out trials."""
from grid import reset,root,C,d,np,pd,plt,solve
ix=reset()
names=np.array(C.AllNodeNames())[ix]
candidates=pd.read_csv(root/'hosting.csv',dtype={'bus':str}).query("phases=='1.2.3'").bus.tolist()
candidates.remove('610')
labels=np.array([x.split('.')[0] for x in names])
L=d.Loads
loads=[]
i=L.First()
while i:
    if L.Name()!='depot':loads.append((L.Name(),L.kW(),L.kvar()))
    i=L.Next()
rng=np.random.default_rng(119)
V=[]
for k in range(600):
    scale=rng.uniform(.5,1)
    for name,p,q in loads:
        L.Name(name)
        a=scale*rng.lognormal(-.01125,.15)
        L.kW(p*a)
        L.kvar(q*a)
    L.Name('depot')
    solve(rng.uniform(-450,1800),0,ix)
    w=np.array(C.AllBusVolts())
    V.append((w[::2]+1j*w[1::2])[ix])
V=np.array(V)
V/=np.abs(V[:400].mean(axis=0))
X=np.c_[V.real,V.imag]
mu=X[:400].mean(axis=0)
P=np.cov(X[:400].T)
test=X[400:]-mu
noise=rng.normal(size=test.shape)
board=pd.read_csv(root/'tve.csv').query('harmonic>=0').TVE_pct.max()
rows=[]
for pct in [.1,board,.5,1]:
    sd=pct*.01/np.sqrt(2)
    S=P.copy()
    obs=[]
    sites=[]
    for count in range(7):
        err=test.copy()
        if obs:
            K=np.linalg.solve(P[np.ix_(obs,obs)]+sd**2*np.eye(len(obs)),P[obs,:])
            err-=(test[:,obs]+sd*noise[:,obs])@K
        rows.append([pct,count,' '.join(sites),np.sqrt(np.trace(S)/len(names))*100,np.sqrt(2*np.mean(err**2))*100])
        def gain(b):
            j=np.flatnonzero(np.tile(labels==b,2))
            A=S[j,:]
            B=np.linalg.solve(A[:,j]+sd**2*np.eye(len(j)),A)
            return np.sum(A*B),b,j,B
        _,b,j,B=max((gain(b) for b in candidates if b not in sites),key=lambda t:t[0])
        S-=S[:,j]@B
        obs.extend(j)
        sites.append(b)
out=pd.DataFrame(rows,columns='TVE count sites predicted heldout'.split())
out.to_csv(root/'placement123.csv',index=False)
print(out.to_string(index=False))
fig,ax=plt.subplots(figsize=(8,4))
for p,g in out.groupby('TVE'):ax.plot(g['count'],g.heldout,'o-',label=f'{p:.3g}%')
ax.legend(title='TVE')
ax.set(title='IEEE 123   /   200 held-out operating points',xlabel='Three-phase sensor locations',ylabel='Complex RMSE (% of local mean voltage)')
fig.tight_layout()
fig.savefig(root/'placement123.png',dpi=170)


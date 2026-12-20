"""Rebuild README charts from recorded OpenDSS, PowerWorld and PMU outputs."""
import os
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
os.chdir(Path(__file__).parent)
navy,sea,red,grey='#102f45','#007c77','#bd4823','#587082'
plt.rcParams.update({'text.color':navy,'axes.labelcolor':navy,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#cad5da','ytick.color':grey,'xtick.color':grey,'font.size':11,'axes.titleweight':'bold'})
def save(fig,name):
    fig.savefig('figures/'+name+'.png',dpi=160,bbox_inches='tight',pad_inches=.22)
    plt.close(fig)
fig,ax=plt.subplots(figsize=(11,4.1))
for case,color,label in [('simultaneous',red,'18–20   /   1.8 MW'),('late',sea,'00–04   /   0.9 MW'),('baseline',grey,'No charging')]:
    x=pd.read_csv(case+'1440.csv')
    ax.plot(x.hour,x.kVA/1000,c=color,lw=1.5 if case=='baseline' else 3,ls='--' if case=='baseline' else '-',label=label)
ax.set(xlim=(0,24),xticks=np.arange(0,25,3),ylim=(1.65,6.15),ylabel='Source demand (MVA)',xlabel='Local hour')
ax.set_title('Same 3.6 MWh delivered   /   one-minute feeder simulation',loc='left',pad=16)
ax.axhline(5,color=navy,lw=1,ls=':')
ax.text(.2,5.08,'5 MVA planning limit')
ax.text(19,5.88,'5.78',ha='center',color=red,weight='bold')
ax.legend(loc='upper left',ncol=3,frameon=False)
ax.grid(axis='y',alpha=.16)
save(fig,'charging')
df=pd.read_csv('transmission.csv').query("curve=='PV' and abs(MW-5.4)<1e-6")
fig,axs=plt.subplots(3,1,figsize=(11,6))
fig.suptitle('115 kV supply   /   5.4 MW + 1.2 Mvar at the depot',x=.064,ha='left',weight='bold',fontsize=16)
for ax,r in zip(axs,df.itertuples()):
    ax.set(xlim=(0,12),ylim=(0,3))
    ax.axis('off')
    ax.text(.05,1.7,['Both closed','Path 1 open','Path 2 open'][r.outage],weight='bold',size=13)
    ax.text(.05,1.05,'Grid   1.020 pu',color=grey)
    for x in (2.35,9.3):ax.plot([x,x],[.38,2.62],color=navy,lw=4)
    ax.text(9.62,1.7,'Depot   '+f'{r.Vpu:.4f} pu',weight='bold')
    ax.text(9.62,1.05,'Overload' if r.outage else 'Within rating',color=red if r.outage else sea)
    V=r.Vpu*np.exp(1j*np.deg2rad(r.deg))
    flows=[]
    for i,(y,z) in enumerate([(2.05,.08+.6j),(.65,.1+.7j)],1):
        off=i==r.outage
        mva=0 if off else 102*abs((1.02-V)/z)
        flows.append(mva)
        color=grey if off else red if mva>5 else sea
        if off:
            ax.plot([2.4,5.48,5.96,np.nan,6.08,9.26],[y,y,y+.35,np.nan,y,y],color=color,lw=2)
            ax.text(3,y+.15,f'Path {i}    OPEN',color=color)
        else:
            ax.annotate('',(9.3,y),(2.35,y),arrowprops=dict(arrowstyle='-|>',color=color,lw=2.5))
            ax.text(3,y+.17,f'Path {i}     {mva:.3f} MVA     /     {100*mva/5:.1f}% of rating',color=color,weight='bold')
    assert abs(max(flows)-r.max_branch_MVA)<1e-6
fig.text(.064,.018,'PowerWorld 24   /   Sending-end flows computed from solved bus phasors   /   Each path rated 5 MVA',color=grey)
fig.subplots_adjust(left=.06,right=.985,top=.89,bottom=.07,hspace=.17)
save(fig,'outages')
fig,axes=plt.subplots(1,2,figsize=(11,3.8),layout='constrained')
a,b=axes
x=pd.read_csv('tve.csv').query('harmonic==-1')
a.plot(1000*x.center_s,x.TVE_pct,'o-',color=sea)
a.axhline(1,c=red,ls=':')
a.text(-87,1.3,'1% reference',color=red)
a.set(title='10° phase step',xlabel='Window center (ms)',ylabel='Total vector error (%)')
d=pd.read_csv('placement123.csv')
for p,g in d.groupby('TVE'):
    b.plot(g['count'],g.heldout,'o-',label=f'{p:.3g}%',lw=3 if .2<p<.3 else 1.4)
b.set(title='IEEE 123  /  200 held-out states',xlabel='Three-phase sensors',ylabel='Voltage RMSE (%)')
b.legend(title='Sensor TVE',frameon=False,ncol=2)
for ax in axes:ax.grid(axis='y',alpha=.15)
save(fig,'accuracy')

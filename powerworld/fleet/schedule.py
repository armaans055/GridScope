"""Verify solved PowerWorld loads, then plot a full night in one-hour blocks."""
from pathlib import Path
import csv,shlex,os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
os.chdir(Path(__file__).parent)
def records(case,name):
    return [shlex.split(line) for line in Path(case,name+'.aux').read_text().splitlines()[2:] if line.strip() not in ('','}')]
values={}
summary=[]
for case in ['base','peak','limited','night','group_a','group_b','north_out','south_out']:
    assert 'Simulation: Successful Power Flow Solution' in Path(case,'flow.log').read_text()
    loads=records(case,'chargers')
    fleet={int(i):float(p)*1000 for b,i,p,q in loads if b=='7'}
    assert len(loads)==13 and set(fleet)==set(range(1,13))
    kw=np.array([fleet[k] for k in range(1,13)])
    values[case]=kw
    assert set(kw)<=set([0,75,150])
    flow={(a,b):(complex(float(p),float(q)),complex(float(r),float(s))) for a,b,_,_,p,q,r,s in records(case,'branches')}
    assert len(flow)==7
    loss=sum(x+y for x,y in flow.values())
    residual=1000*abs(flow['1','2'][0]+flow['1','3'][0]-loss-sum(complex(float(p),float(q)) for _,_,p,q in loads))
    assert residual<5 and abs(-1000*flow['5','7'][1].real-kw.sum())<5
    summary.append([case,*kw,kw.sum(),round(abs(flow['4','5'][0])*20,3),round(residual,4)])
with open('fleet.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['case']+[f'bus_{i:02}_kW' for i in range(1,13)]+['total_kW','transformer_pct','balance_error_kVA'])
    w.writerows(summary)
assert np.array_equal(values['group_a'][:6],[150]*6)
assert np.array_equal(values['group_b'][6:],[150]*6)
assert np.all(values['night']==75) and np.all(values['peak']==150)
fig,axes=plt.subplots(1,3,figsize=(13,5.6),sharey=True)
cmap=ListedColormap(['#e9eef1','#137988','#be5222'])
for ax,title,peak,blocks in zip(axes,['All at once','Share power','Rotate six at a time'],[1800,900,900],
    [['peak']*2+['base']*8,['base']*6+['night']*4,['base']*6+['group_a']*2+['group_b']*2]):
    m=np.column_stack([values[c] for c in blocks])
    assert np.all(m.sum(axis=1)==300) and m.sum(axis=0).max()==peak
    ax.pcolormesh(np.arange(11),np.arange(13),m/75,cmap=cmap,vmin=0,vmax=2,edgecolors='white',linewidth=1)
    ax.set(ylim=(12,0),xlim=(0,10))
    ax.set_yticks(np.arange(12)+.5,[f'Bus {i:02}' for i in range(1,13)])
    ax.set_xticks(range(0,11,2),['18','20','22','00','02','04'])
    ax.tick_params(length=0,pad=6,labelsize=10)
    ax.set_title(f'{title}\n{peak:,} kW peak',size=13,loc='left',weight='bold',color='#14364c',pad=10)
    ax.axvline(6,color='#14364c',lw=1)
    for sp in ax.spines.values():sp.set_visible(False)
fig.subplots_adjust(left=.07,right=.98,bottom=.18,top=.85,wspace=.15)
for x,c,t in zip([.07,.25,.44],cmap.colors,['Waiting / done','75 kW per bus','150 kW per bus']):
    fig.text(x,.045,'■',color=c,size=18)
    fig.text(x+.022,.048,t,size=10)
fig.text(.98,.048,'Each bus receives 300 kWh',ha='right',weight='bold',color='#14364c')
fig.savefig('schedule.png',dpi=160)


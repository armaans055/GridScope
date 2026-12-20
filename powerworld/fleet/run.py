"""Generate PSS/E v33 inputs and PowerWorld Simulator 24 automation."""
import os
from layout import layout
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
tail=Path('source.raw').read_text().split('0 / END OF TRANSFORMER DATA')[1]
cases={'peak':(3.6,1.2,1.8,0),'group_a':(1.9,.64,.9,0),'group_b':(1.9,.64,.9,0),'limited':(3.6,1.2,.9,0),'base':(3.6,1.2,0,0),'night':(1.9,.64,.9,0),'north_out':(3.6,1.2,1.8,1),'south_out':(3.6,1.2,1.8,2)}
names=['GRID','NORTH','SOUTH','SUB115','BUS416','CAMPUS','DEPOT']
lines=[(1,2,.04,.30,5),(2,4,.04,.30,5),(1,3,.05,.35,5),(3,4,.05,.35,5),(5,6,.14,.21,5),(5,7,.22,.31,2)]
steps=['SCRIPT','{']
for key,(p,q,ev,outage) in cases.items():
    d=root/key
    d.mkdir(exist_ok=True)
    s=['0,100.0,33,0,0,60.0','GridScope | '+key,'Synthetic 115 / 4.16 kV depot']
    for i,name in enumerate(names,1):
        s.append(f"{i},'{name}',{115 if i<5 else 4.16},{3 if i==1 else 1},1,1,1,1.02,0,1.1,.9,1.1,.9")
    kw=[round(1000*ev/12)]*12
    if key=='group_a':kw=[150]*6+[0]*6
    if key=='group_b':kw=[0]*6+[150]*6
    (d/'fleet.axd').write_text(layout(kw),encoding='cp1252')
    loads=[f"7,'{i:02}',1,1,1,{w/1000},0,0,0,0,0,1,1,0" for i,w in enumerate(kw,1)]
    s+=['0 / END OF BUS DATA, BEGIN LOAD DATA',f"6,'1',1,1,1,{p},{q},0,0,0,0,1,1,0",*loads,'0 / END OF LOAD DATA, BEGIN FIXED SHUNT DATA','0 / END OF FIXED SHUNT DATA, BEGIN GENERATOR DATA',"1,'1',4,1,100,-100,1.02,0,100,0,.1,0,0,1,1,100,100,0,1,1",'0 / END OF GENERATOR DATA, BEGIN BRANCH DATA']
    for a,b,r,x,rate in lines:
        on=int(not(a==1 and b==outage+1))
        s.append(f"{a},{b},'1',{r},{x},0,{rate},{rate},{rate},0,0,0,0,{on},1,0,1,1")
    s+=['0 / END OF BRANCH DATA, BEGIN TRANSFORMER DATA',"4,5,0,'1',1,1,1,0,0,2,'MAIN',1,1,1",'.16,1.1,100','1,115,0,5,5,5,0,0,1.1,.9,1.1,.9,33,0,0,0,0','1,4.16','0 / END OF TRANSFORMER DATA'+tail]
    (d/'grid.raw').write_text('\n'.join(s))
    steps+=f'''OpenCase("{d}/grid.raw",PTI33);
EnterMode(EDIT);
LoadAXD("{d}/fleet.axd","{key}",YES);
SaveOneline("{d}/grid.pwd","{key}",PWB);
EnterMode(RUN);
SetData(Load,[BusNum,LoadID,LoadSMW],[6,"1",{p+.2}]);
SolvePowerFlow(RECTNEWT);
SetData(Load,[BusNum,LoadID,LoadSMW],[6,"1",{p}]);
SolvePowerFlow(RECTNEWT);
SaveData("{d}/buses.aux",AUX,BUS,[BusNum,BusName,BusNomVolt,BusPUVolt,BusAngle],[]);
ExportOneline("{d}/one-line.jpg","{key}",JPG,"",NO,YES,[98,1.25]);
SaveCase("{d}/grid.pwb",PWB);
LogSave("{d}/flow.log",NO);
SaveData("{d}/chargers.aux",AUX,LOAD,[BusNum,LoadID,LoadMW,LoadMVR],[]);
SaveData("{d}/branches.aux",AUX,BRANCH,[BusNum,BusNum:1,LineCircuit,LineStatus,LineMW,LineMVR,LineMW:1,LineMVR:1],[]);'''.replace('/','\\').splitlines()
Path('run.aux').write_text('\n'.join(steps+['}']))



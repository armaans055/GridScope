"""Tune the AXD exported from Simulator's auto-inserted seven-bus display."""
import re
from pathlib import Path
s=Path('original.axd').read_text(encoding='cp1252')
out=[]
for line in s.splitlines():
    if '"Name" ' in line and '"Tahoma"' in line:
        a=line.split()
        x,y=float(a[3]),float(a[4])
        line=line.replace(a[4],str(y+2)).replace('      14 ""','      22 ""')
        out.append(line)
        line=line.replace('"1" "Name"','"2" "Vpu"').replace(str(y+2),str(y-3.6)).replace('22 ""       0       0','19 ""       6       4')
    elif '"Tahoma"' in line and ('"MW"' in line or '"Mvar"' in line) and 'Amp/MVA' not in line:
        line=line.replace('4       0    0.00','5       2    0.00')
    elif 'Amp/MVA' in line and '"Tahoma"' in line and '"MW"' in line:
        a=line.split()
        line=line.replace(a[4],str(float(a[4])-7)).replace(a[5],str(float(a[5])+6))
    out.append(line)
Path('network.axd').write_text('\n'.join(out),encoding='cp1252')
s='\n'.join(out)
s=re.sub(r'(?ms)^(DisplayLineFlowArrow|GeographyDisplayOptions) \(.*?^\}', '',s)
s=s.replace('187.00000000 97.82214581','169 101').replace('187.00000000 92.22214581','169 98').replace('187.00000000 47.82214581','169 42').replace('187.00000000 42.22214581','169 39')
Path('network.axd').write_text(s,encoding='cp1252')

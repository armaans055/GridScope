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
    out.append(line)
s='\n'.join(out)
s=re.sub(r'(?ms)^(DisplayBranchPie|GeographyDisplayOptions) \(.*?^\}', '',s)
s=s.replace('187.00000000 97.82214581','169 101').replace('187.00000000 92.22214581','169 98').replace('187.00000000 47.82214581','169 42').replace('187.00000000 42.22214581','169 39')

s=s.replace('    2.00 "YES" "Top"', '    3.70 "YES" "Top"').replace(' "MW" "NO " ""',' "MW" "YES" ""').replace('$0000FF00    3.70','$007A6200    3.70')

s=s.replace('182.37500000 108.', '176.37500000 108.').replace('182.37500000 107.', '176.37500000 107.').replace('183.37500000 58.', '176.37500000 58.').replace('183.37500000 57.', '176.37500000 57.')
Path('network.axd').write_text(s,encoding='cp1252')

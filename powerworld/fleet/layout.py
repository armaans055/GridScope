"""Build the depot busbar, individual Load objects and live load fields."""
from pathlib import Path

def layout(kw):
    out=[]
    for line in Path('network.axd').read_text(encoding='cp1252').splitlines():
        if line.startswith('      7 "1 "'):
            if 'NetMvar' in line: continue
            for i,p in enumerate(kw,1):
                x=33+12*(i-1)
                color='$007A6200' if p else '$00757575'
                item=line.replace('"1 "',f'"{i:02}"').replace('$00000000',color)
                if 'NetMW' not in item:
                    out.append(item.replace('185.25000000 45.00000000',f'{x} 26').replace('"Up"','"Down"'))
                else:
                    item=item.replace('      14 ""       5       2','      23 ""       6       3')
                    out.append(item.replace('176.37500000 58.61072902',f'{x-5} 34'))
                    out.append(item.replace('176.37500000 58.61072902',f'{x-1.4} 29').replace('"1" "NetMW"','"2" "ID"').replace('0.00 "" "MW" "YES"', '0.00 "Bus " "" "NO "'))
            continue
        line=line.replace('184.00000000 45.00000000','28 26').replace('3.00    0.20 "Right" "Middle" 56','159.00    0.55 "Right" "Middle" 56')
        line=line.replace('184.25000000 45.', '184.25000000 26.').replace('169 42 ','108 44 ').replace('169 39 ','108 41 ')
        line=line.replace('164.57311277 58.58997670','165 48')
        out.append(line)
    return '\n'.join(out)





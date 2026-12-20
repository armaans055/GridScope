"""Generate KiCad schematic with explicit pin-level net labels from board manifest."""
import csv,uuid,os
from pathlib import Path
os.chdir(Path(__file__).parent)
def uid(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'gridscope/'+key))
root=uid('root')
rows=list(csv.reader(open('connections.csv')))[1:]
lib={}
items=[]
def txt(s,x,y,size=2):
    items.append(f'(text "{s}" (exclude_from_sim no) (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid "{uid(s)}"))')
txt('GRIDSCOPE    /    A01      •      Six-channel analog front end',20,16,4)
txt('BENCH ONLY     |     Isolated low-voltage sources     |     ±9 V supply     |     G = common     |     All signal headers use pin 1 for signal and pin 2 for G',20,26,1.7)
folders=dict(R='Resistor_THT',C='Capacitor_THT',D='Diode_THT',J='Connector_PinHeader_2.54mm',U='Package_DIP',H='MountingHole')
for index,(ref,val,fp,*nets) in enumerate(rows):
    t=ref[0]
    kind=t+str(len(nets))
    if index<5:x,y=30+index*45,365
    else:
        row,col=divmod(index-5,14)
        x,y=31+col*38,62+row*49
    x,y=[round(v/1.27)*1.27 for v in (x,y)]
    names={'U':['OUTA','−A','+A','V−','+B','−B','OUTB','V+'],'D':['K','A']}.get(t,['~']*len(nets))
    h=max(3,len(nets)*1.27)
    pins=''
    refs=''
    for j,n in enumerate(nets):
        dy=round((j-(len(nets)-1)/2)*2.54,3)
        pins+=f'(pin passive line (at -7.62 {-dy} 0) (length 2.54) (name "{names[j]}" (effects (font (size 1 1)))) (number "{j+1}" (effects (font (size .9 .9)))))'
        refs+=f'(pin "{j+1}" (uuid "{uid(ref+":"+str(j))}"))'
        items.append(f'(label "{n}" (at {x-7.62} {y+dy} 180) (effects (font (size 1.1 1.1)) (justify left bottom)) (uuid "{uid(ref+"net"+str(j))}"))')
    def prop(k,v,a,b,hide=''):
        return f'(property "{k}" "{v}" (at {a} {b} 0) (effects (font (size 1.2 1.2)) {hide}))'
    lib[kind]=f'''(symbol "GridScope:{kind}" (pin_names (offset 1)) (in_bom yes) (on_board yes)
    {prop('Reference',t,0,14)}{prop('Value',kind,0,-14)}
    (symbol "{kind}_0_1" (rectangle (start -5.08 {h}) (end 5.08 {-h}) (stroke (width .254) (type default)) (fill (type background))))
    (symbol "{kind}_1_1" {pins}))'''
    items.append(f'''(symbol (lib_id "GridScope:{kind}") (at {x} {y} 0) (unit 1) (in_bom {"no" if t=="H" else "yes"}) (on_board yes) (dnp no)
        (uuid "{uid(ref)}") {prop('Reference',ref,x,y-h-2)}{prop('Value',val,x,y+h+2)}
        {prop('Footprint',folders[t]+':'+fp,x,y,'(hide yes)')}
        {refs} (instances (project "analog" (path "/{root}" (reference "{ref}") (unit 1)))))''')
txt('J1–J6  →  divider and clamps  →  buffered RC ladder  →  J7–J12.     Each row is one channel.     Clamp pin 1 is cathode.',250,362,1.7)
txt('J13     1 = +9 V     2 = G     3 = −9 V     |     Off-board ADC and controller wiring in README',250,369,1.7)
Path('analog.kicad_sch').write_text(f'''(kicad_sch (version 20250114) (generator "eeschema") (uuid "{root}") (paper "A2")
(title_block (title "GridScope | Analog pin schematic") (rev "A01"))
(lib_symbols {" ".join(lib.values())})
{chr(10).join(items)}
(sheet_instances (path "/" (page "1"))))''',encoding='utf8')

Path('GridScope.kicad_sym').write_text('(kicad_symbol_lib (version 20250114) (generator "kicad_symbol_editor")\n'+'\n'.join(lib.values()).replace('"GridScope:', '"')+')',encoding='utf8')
Path('sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "GridScope")(type "KiCad")(uri "${KIPRJMOD}/GridScope.kicad_sym")(options "")(descr "")))')
Path('fp-lib-table').write_text('(fp_lib_table (version 7)\n'+''.join('(lib (name "'+v+'")(type "KiCad")(uri "${KICAD10_FOOTPRINT_DIR}/'+v+'.pretty")(options "")(descr ""))\n' for v in sorted(set(folders.values())))+')')


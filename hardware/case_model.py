"""FreeCAD 26.3 bundled Python, millimetres."""
import FreeCAD as App,Part,os
from pathlib import Path
os.chdir(Path(__file__).parent)
v=App.Vector
doc=App.newDocument('GridScope')
def box(x,y,z,w,d,h):return Part.makeBox(w,d,h,v(x,y,z))
def hole(x,y,z,r,h):return Part.makeCylinder(r,h,v(x,y,z))
def save(name,s):
    assert s.isValid() and len(s.Solids)==1
    obj=doc.addObject('Part::Feature',name)
    obj.Shape=s
    print(name,s.Volume)
    return obj
base=box(0,0,0,112,132.32,35).cut(box(2,2,3,108,128.32,34))
board=box(5.2,5.2,10,101.6,121.92,1.6)
lid=box(0,0,35,112,132.32,2.5)
for x in (10.28,101.72):
    for y in (10.28,122.04):
        base=base.fuse(hole(x,y,3,3.5,7)).cut(hole(x,y,3,1.35,8))
        board=board.cut(hole(x,y,9,1.6,5))
for x in (3,109):
    for y in (3,129.32):
        base=base.fuse(hole(x,y,3,3,32)).cut(hole(x,y,25,1.25,12))
        lid=lid.cut(hole(x,y,34,1.7,6))
for x in (-1,109):base=base.cut(box(x,14,14,5,100,14))
base=base.cut(box(65,129,14,24,5,14))
for i in range(11):lid=lid.cut(box(26+i*6,36,34,2.4,60,5))
# Two fixed retaining lips, slide onto a free rail end.
for y,lip in [(45.66,45.66),(84.66,81.66)]:
    base=base.fuse(box(26,y,-6,60,2,6)).fuse(box(26,lip,-6,60,5,2))
objects=[save('Tray',base),save('Cover',lid),save('BoardEnvelope',board)]
for i in range(3):
    for j in range(i):assert objects[i].Shape.common(objects[j].Shape).Volume<1e-5
doc.recompute()
doc.saveAs(str(Path.cwd()/'GridScope.FCStd'))
Part.export(objects,str(Path.cwd()/'GridScope.step'))


"""Moulded end caps. Depth is measured along the bumper, even at a lamp return."""

from math import sin,cos,pi
from mathutils import Matrix,Vector
from kit import sheet,rail,block,lathe,local
from surface import steps,curve,mix

profiles={
  -1:curve([(.134,2.151),(.156,2.175),(.19,2.171),(.214,2.153),(.285,2.135),(.433,2.137),(.481,2.159),(.511,2.154),(.528,2.138),(.541,2.116),(.681,2.081),(.72,2.039)]),
  1:curve([(.18,2.032),(.237,2.116),(.381,2.165),(.51,2.175),(.551,2.164),(.573,2.139),(.581,2.126),(.62,2.131),(.811,2.107),(.868,2.078),(.905,2.018)])}
shoulder={-1:.720,1:.905}
floor={-1:.134,1:.18}
join=1.71
width=.814

def nose(s,x,y,gap=0):
  a=x/width
  return s*(profiles[s](y)[0]-.045*a*a-.146*a**8+gap)

def cap(p,m,s):
  name='Valance' if s<0 else 'Skirt'
  u=steps(124,-width,width)
  levels=steps(96,floor[s],shoulder[s])
  sheet(name,[[(x,y,nose(s,x,y)) for x in u] for y in levels],m['coat'],p,flip=s<0)
  for hand in (-1,1):
    def side(y,t):
      return hand*(width+.018*(2*t-t*t)),y,mix(nose(s,width,y),join*s,t)
    sheet(name+'Return'+str(hand),[[side(y,t) for y in levels] for t in steps(15)],m['coat'],p,flip=s*hand>0)
  def top(v,t):
    h=shoulder[s]
    x=v*(width+.018*(2*t-t*t))
    return x,h+.027*(1-v*v)*t+.044*t,mix(nose(s,width*v,h),join*s,t)
  sheet(name+'Hinge',[[top(x,t) for x in steps(90,-1,1)] for t in steps(16)],m['coat'],p,flip=s<0)
  sheet(name+'Under',[[(x,y,s*join),(x,y,nose(s,x,y))] for x in u for y in [floor[s]]],m['liner'],p,flip=s>0)
  h=.528 if s<0 else .576
  rail(name+'Seam',[(x,h,nose(s,x,h,.003)) for x in u],.003,m['gasket'],p)

def badge(p,m,s):
  # Slice across a rounded rect so the lens follows the corner instead of
  # cutting a flat chord. Lens fronts and recessed gaskets use separate paths.
  def lens(name,x,y,w,h,depth,material,r=.01,slope=0,warp=0):
    r=min(r,h*.468,w*.46)
    def row(q):
      z=q*w*.5
      v=max(0,abs(z)-w*.5+r)
      span=h*.5-r+max(0,r*r-v*v)**.5
      j=x+z
      cy=y+slope*z
      return [(j+warp*t*span,cy+span*t,nose(s,j+warp*t*span,cy+span*t,depth)) for t in steps(max(3,int(h*118)),-1,1)]
    part=sheet(name,[row(q) for q in steps(max(8,int(177*w)),-1,1)],m[material],p,flip=s>0)
    center=Vector(local((x,y,nose(s,x,y,depth))))
    part.data.transform(Matrix.Translation(-center))
    part.location=center
  return lens

def front(p,m):
  trim=badge(p,m,-1)
  trim('Cooling',0,.339,.781,.262,.007,'gasket',.048)
  trim('Radiator',0,.324,.722,.191,.009,'liner',.029)
  for i in range(12):
    trim('Tube'+str(i),0,.241+.015*i,.694,.003,.011,'trim',.001)
  trim('RailFront',0,.37,.766,.018,.014,'black')
  trim('Cradle',0,.451,.343,.079,.018,'seal')
  trim('UpperMesh',0,.613,.719,.151,.008,'gasket',.062)
  for i in range(-12,13):
    trim('Rib'+str(i),i*.026,.615,.003,.113,.011,'trim',.001)
  trim('InletLip',0,.548,.587,.008,.012,'dark')
  for h,t in ((-1,'L'),(1,'R')):
    def add(tag,x,y,w,height,depth,mat,r=.01,slope=0,warp=0):
      trim(tag+t,x*h,y,w,height,depth,mat,r,h*slope,h*warp)
    add('FogSurround',.557,.347,.246,.243,.011,'dark',.057,0,-.096)
    add('FogWell',.557,.347,.225,.228,.006,'seal',.052,0,-.096)
    add('FogCover',.557,.347,.205,.206,.015,'coat',.047,0,-.096)
    add('CornerSlit',.733,.295,.116,.105,.011,'gasket',.022,.20,.136)
    for i in range(3):
      add('Louvre'+str(i),.734,.268+i*.027,.095,.006,.014,'trim',.002,.2)
    add('SignalFelt',.745,.418,.129,.106,.011,'seal',.019,.026)
    add('Signal_F',.745,.418,.114,.088,.016,'signal',.015,.026)
    add('BrowLine',.683,.361,.253,.018,.024,'coat',.006,.054)
    add('Splitter',.649,.201,.198,.037,.012,'gasket',.009,.012)
    add('LampGasket',.582,.611,.455,.149,.01,'gasket',.026,.036,.19)
    add('Reflector',.579,.611,.433,.134,.015,'reflector',.023,.036,.19)
    add('Head_',.505,.607,.268,.106,.021,'head',.024,.036,.19)
    add('CornerGlass',.728,.616,.115,.121,.022,'reverse',.019,.036,.19)
    add('Prism',.656,.613,.011,.134,.023,'dark',.003,.036,.19)
    for n in range(8):
      add('Flute'+str(n),.452+n*.022,.606,.002,.096,.024,'reflector',.001,.036,.19)

def rear(p,m):
  trim=badge(p,m,1)
  trim('PlateFrame',0,.38,.529,.234,.006,'dark',.023)
  trim('PlateWell',0,.38,.502,.216,.01,'liner',.015)
  block('Registration',(0,.38,2.173),(.33,.165,.004),m['disc'],p,.0018)
  trim('DeckLock',0,.731,.028,.024,.004,'dark',.01)
  trim('LockCore',0,.731,.016,.015,.006,'foil',.007)
  trim('Lip',0,.837,.899,.009,.004,'dark',.004)
  for h,t in ((-1,'L'),(1,'R')):
    def add(name,x,y,w,height,depth,mat,r=.012):
      trim(name+t,h*x,y,w,height,depth,mat,r,-.026*h,.074*h)
    add('Socket',.543,.703,.506,.216,.009,'gasket',.045)
    add('Lens',.543,.705,.49,.201,.012,'lacquer',.041)
    add('Tail',.544,.748,.462,.095,.016,'run',.031)
    add('Brake_',.516,.748,.369,.069,.02,'stop',.024)
    add('Lattice',.538,.655,.457,.069,.017,'reflector',.019)
    add('Signal_R',.67,.653,.176,.053,.021,'signal')
    add('Reverse_',.431,.658,.194,.056,.021,'reverse')
    add('Divider',.559,.654,.01,.067,.023,'trim')
    add('LampLine',.537,.689,.446,.006,.025,'lacquer')
    for i in range(3):
      add('PrismRear'+str(i),.542,.64+.014*i,.431,.0025,.023,'rim',.001)
    add('ApronCut',.621,.237,.325,.031,.005,'dark')
  # One tail pipe on the left with a dark return.
  block('Silencer',(-.445,.182,1.851),(.262,.122,.344),m['trim'],p,.054)
  lathe('Exhaust',[(-.162,.051),(.083,.054),(.095,.051),(.095,.046),(-.158,.045)],m['foil'],p,axis=2,center=(-.445,.157,2.075))
  lathe('Soot',[(-.095,.001),(-.095,.046),(.09,.046),(.09,.043),(-.081,.042),(-.081,.001)],m['liner'],p,axis=2,center=(-.445,.157,2.075))

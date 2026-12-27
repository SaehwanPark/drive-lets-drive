"""Separate panels sharing the edges of a side elevation control cage."""

from kit import rail,sheet
from surface import curve,blend,steps,mix,cubic,well,arc
from .ends import join

# z, crown, edge, door press
crease=curve([(-1.71,.791,.764,.832),(-1.286,.842,.813,.834),(-.871,.877,.836,.811),(.156,.919,.873,.802),(1.143,.963,.919,.811),(1.542,.987,.946,.831),(1.71,.976,.949,.832)])
hip=curve([(-1.71,.832),(-1.294,.845),(-.945,.841),(-.322,.821),(.577,.821),(1.226,.845),(1.48,.845),(1.71,.832)])
axles=(-1.26,1.26)

def width(y,z):
  top,b,w=crease(z)
  a=min(1,max(0,(b-y)/.254))
  return mix(w,hip(z)[0],1-(1-a)**2)-.027*max(0,(.551-y)/.416)**2*min(1,7*(join-abs(z)))

def deck(v,z):
  a,h,w=crease(z)
  return w*v,mix(a,h,v*v),z

def build(p,m):
  for s,k in ((-1,'L'),(1,'R')):
    def wall(t,z):
      y=mix(well(z,axles,.361,.155,.3057),crease(z)[1],t)
      return s*width(y,z),y,z
    for i,c in enumerate(axles):arc(c,s,.361,.3057,width,m['liner'],p,k+str(i),.363)
    for i,(a,b) in enumerate([(-join,-.786),(-.786,.176),(.176,1.024),(1.024,join)]):
      sheet('Door'+k+str(i),[[wall(t,z) for t in steps(19)] for z in steps(80,a,b)],m['coat'],p,flip=s<0)
      if i:rail('DoorGap'+k+str(i),[wall(t,a) for t in steps(24,.017,1)],.0037,m['gasket'],p)
    for i,y in enumerate((.524,.557)):
      rail('Buffer'+k+str(i),[(s*width(y,z),y,z) for z in steps(48,-.949,.949)],.007,m['coat'],p)
    rail('Fold'+k,[(s*width(y,z),y,z) for z in steps(108,-join,join) for y in [crease(z)[1]-.048]],.006,m['coat'],p)
  # A and C frame feet are pulled behind the middle of each screen.
  def canopy(x,u):
    ex,h,z=cubic([(.617,1.298,-.245),(.628,1.416,-.08),(.616,1.409,.648),(.611,1.314,.902)],u)
    return x*ex,h+.038*(1-x*x),z+.032*x*x*(1-2*u)
  sheet('Roof',[[canopy(x,u) for x in steps(46,-1,1)] for u in steps(55)],m['coat'],p,flip=True)
  for s,k in ((-1,'L'),(1,'R')):
    def flank(t,u):
      x,y,z=blend(deck(s,mix(-.861,1.561,u)),canopy(s,u),t)
      return x+s*.016*t*(1-t),y,z
    for i,(a,b,mat) in enumerate([(0,.046,'coat'),(.046,.408,'glass'),(.408,.461,'seal'),(.461,.747,'glass'),(.747,1,'coat')]):
      sheet('Window'+k+str(i),[[flank(t,u) for t in steps(20)] for u in steps(34,a,b)],m[mat],p,flip=s<0)
      if mat=='glass':
        for j,u in enumerate((a,b)):
          rail('Bead'+k+str(i)+str(j),[flank(t,u) for t in steps(16)],.012,m['gasket'],p)
    rail('Sill'+k,[flank(0,u) for u in steps(60,.022,.772)],.017,m['seal'],p)
    rail('Drip'+k,[flank(.968,u) for u in steps(60,.02,.792)],.013,m['seal'],p)
    rail('Cant'+k,[flank(1,u) for u in steps(65)],.015,m['coat'],p)
  for s,name,z,u in ((-1,'Front',-.861,0),(1,'Back',1.561,1)):
    sheet('Panel'+name,[[deck(x,r) for x in steps(60,-1,1)] for r in steps(42,s*join,z)],m['coat'],p,flip=s<0)
    def screen(x,t):
      a,b,r=blend(deck(x,z),canopy(x,u),t)
      return a,b+.063*t*(1-t)*(1-x*x),r+s*.156*t*(1-t)*(1-x*x)
    sheet('Pane'+name,[[screen(x,t) for x in steps(52,-1,1)] for t in steps(22)],m['glass'],p,flip=s<0)
    for i in (0,1):
      rail('Rubber'+name+str(i),[screen(x,i) for x in steps(42,-1,1)],.013,m['seal'],p)
    for k in (-1,1):
      rail('Pillar'+name+str(k),[screen(k,t) for t in steps(26)],.026,m['coat'],p)

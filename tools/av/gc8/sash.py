"""Side elevation study. Specify height from the door opening outwards."""

from kit import sheet,rail,block
from surface import steps,curve,well,arc,mix
from .model import fog

def build(p,m):
  crown=curve([(-2.105,.681),(-1.273,.802),(-.934,.867),(-.26,1.342),(-.081,1.388),(.37,1.405),(.864,1.37),(1.522,.948),(2.101,.906)])
  def sill(z):return min(.906,.853+.04*z,crown(z)[0]-.008)
  def width(y,z):
    return .837-.044*(y-.526)**2-.089*max(0,abs(z)-1.57)-.342*max(0,y-sill(z))
  stations=steps(250,-2.102,2.102)
  centers=(-1.26,1.26)
  for s,t in [(-1,'L'),(1,'R')]:
    fog(p,m,s)
    def xy(y,z):return s*width(y,z),y,z
    sheet('Door'+t,[[xy(y,z) for y in steps(6,well(z,centers,.363,.154,.3057),sill(z))] for z in stations],m['coat'],p,flip=s<0)
    for i,c in enumerate(centers):
      arc(c,s,.363,.3057,width,m['liner'],p,t+str(i))
    for i,(a,b,mat) in enumerate([(-2.102,-.801,'coat'),(-.801,.223,'glass'),(.223,.322,'seal'),(.322,1.228,'glass'),(1.228,2.102,'coat')]):
      sheet('Side'+str(i)+t,[[xy(y,z) for y in steps(4,sill(z),crown(z)[0]-.007)] for z in steps(42,a,b)],m[mat],p,flip=s<0)
    rail('Rubber'+t,[xy(sill(z),z) for z in steps(55,-.861,1.33)],.014,m['seal'],p)
    rail('Top'+t,[xy(crown(z)[0]-.007,z) for z in steps(70,-.881,1.269)],.017,m['coat'],p)
    for i,z in enumerate((-.805,.256,1.14)):
      rail('Gap'+t+str(i),[xy(y,z) for y in steps(12,well(z,centers,.364,.226,.3057),sill(z))],.004,m['seal'],p)
    for z in (.13,.998):
      block('Handle'+t+str(z),(s*.834,.803+.034*z,z),(.026,.037,.164),m['dark'],p,.011)
  for i,(a,b,mat) in enumerate([(-2.102,-.924,'coat'),(-.924,-.286,'glass'),(-.286,.904,'coat'),(.904,1.461,'glass'),(1.461,2.102,'coat')]):
    def top(x,z):
      h=crown(z)[0]
      return (x*width(h-.007,z),h-.007*x*x,z)
    sheet('Top'+str(i),[[top(x,z) for x in steps(22,-1,1)] for z in steps(50,a,b)],m[mat],p,flip=True)
  block('Snout',(0,.845,-1.34),(.51,.111,.47),m['coat'],p,.038,(-.093,0,0))
  block('Duct',(0,.838,-1.577),(.443,.056,.015),m['seal'],p,.005)

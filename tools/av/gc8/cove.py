"""Tapered curved lens reflected into the quarter. Wraparound rear valance."""

from kit import rail,sheet,block
from surface import steps,mix
from .ends import nose
from .saloon import joints

def high(p,m):
  block('StopHousing',(0,1.022,1.985),(.512,.089,.233),m['coat'],p,.041,(-.052,0,0))
  block('StopBead',(0,1.042,2.096),(.39,.041,.025),m['lacquer'],p,.011)
  block('CenterStop',(0,1.042,2.106),(.362,.027,.014),m['stop'],p,.006)

def cluster(add):
  add('Gasket',.548,.669,.517,.208,.008,'gasket',.035)
  add('BodyLens',.552,.669,.51,.194,.012,'lacquer',.032)
  add('Marker',.551,.706,.491,.12,.016,'run',.033)
  add('Brake_',.59,.705,.388,.105,.019,'stop',.027)
  add('BaseGlass',.523,.608,.443,.069,.018,'reflector')
  add('Signal_R',.63,.605,.191,.048,.022,'signal')
  add('Reverse_',.413,.61,.202,.047,.022,'reverse')
  for i in range(3):
    add('LowerEdge'+str(i),.52,.591+i*.014,.401,.0021,.024,'rim',.001)

def returns(p,m):
  joints(p,m)
  for s in (-1,1):
    for i,(dy,dz,dx,mat) in enumerate([(.101,.018,.019,'gasket'),(.093,.031,.022,'lacquer'),(.075,.045,.026,'run')]):
      def bulge(t,v):
        x=.789+(.034+dx)*(1-(1-t)**3)
        y=.665+.024*t+v*dy*(1-.168*t*t)
        z=mix(nose(1,.789,y,.018),1.714+dz+.078*abs(v)**3,t)
        return (s*x,y,z)
      sheet('Sweep'+str(i)+str(s),[[bulge(t,v) for v in steps(20,-1,1)] for t in steps(30)],m[mat],p,flip=s>0)
    def foot(u,t):
      x=mix(.519,.829-.061*u**4,t)
      y=.178+.049*u**2+.051*t**4
      z=1.678+.448*u
      return (s*x,y,z)
    sheet('Apron'+str(s),[[foot(u,t) for t in steps(15)] for u in steps(16)],m['coat'],p,flip=s<0)
    rail('Shoe'+str(s),[foot(u,1) for u in steps(18)],.016,m['coat'],p)

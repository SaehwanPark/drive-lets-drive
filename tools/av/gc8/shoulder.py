"""Fender led study. Twin shoulders rolled into a shallow bonnet."""

from kit import sheet,rail,block
from surface import steps,curve,well,arc,blend,mix
from math import exp

def build(p,m):
  centers=(-1.26,1.26)
  def flare(z):return exp(-((abs(z)-1.26)/.376)**2)
  def x(y,z):
    return .822+.023*flare(z)-.127*(y-.568)**2-.084*max(0,abs(z)-1.684)
  deck=curve([(-2.114,.697),(-1.26,.815),(-.922,.868),(.993,.934),(1.59,.961),(2.126,.881)])
  def shoulder(z):return deck(z)[0]+.031*flare(z)
  def row(u,z):
    return u*x(shoulder(z),z),deck(z)[0]+.02*(1-u*u)+.031*flare(z)*u**8,z
  zs=steps(244,-2.114,2.126)
  sheet('Clamp',[[row(u,z) for u in steps(32,-1,1)] for z in zs],m['coat'],p,flip=True)
  for s,t in [(-1,'L'),(1,'R')]:
    sheet('Hip'+t,[[(s*x(y,z),y,z) for y in steps(14,well(z,centers,.363,.154,.3057),shoulder(z))] for z in zs],m['coat'],p,flip=s<0)
    rail('Fold'+t,[row(s,z) for z in zs],.007,m['coat'],p)
    for i,c in enumerate(centers):
      arc(c,s,.363,.3057,x,m['liner'],p,t+str(i))
    for z in (-.706,.301,1.12):
      rail('Seal'+t+str(z),[(s*x(y,z),y,z) for y in steps(10,well(z,centers,.369,.207,.3057),shoulder(z))],.004,m['seal'],p)
    block('Pocket'+t,(s*.612,.343,-2.164),(.303,.185,.045),m['gasket'],p,.021)
    block('Heat'+t,(s*.49,.851,-1.275),(.202,.035,.278),m['black'],p,.015,(-.174,0,0))
  def cab(s,t,u):
    a=(s*.785,.808+u*.084,mix(-.899,1.616,u))
    b=(s*(.643-.034*(u-.5)**2),1.366-.138*(u-.5)**2,mix(-.196,.922,u))
    return blend(a,b,t)
  for s in (-1,1):
    for i,(a,b,mat) in enumerate([(0,.042,'coat'),(.042,.473,'glass'),(.473,.512,'black'),(.512,.842,'glass'),(.842,1,'coat')]):
      sheet('Flank'+str(i)+str(s),[[cab(s,t,u) for t in steps(6)] for u in steps(19,a,b)],m[mat],p,flip=s<0)
    u=1 if s>0 else 0
    sheet('Screen'+str(s),[[cab(x,t,u) for x in steps(15,-1,1)] for t in steps(6)],m['glass'],p,flip=s<0)
  sheet('Cap',[[(x,y+.039*(1-v*v),z) for v in steps(16,-1,1) for x,y,z in [cab(v,1,u)]] for u in steps(27)],m['coat'],p,flip=True)
  def duct(v,u):
    return (v*(.287-.068*u),.904-.081*v**6+.022*u,mix(-1.644,-1.06,u))
  sheet('Inlet',[[duct(v,u) for v in steps(24,-1,1)] for u in steps(9)],m['coat'],p,flip=True)
  block('Slot',(0,.84,-1.634),(.502,.104,.021),m['black'],p,.009)

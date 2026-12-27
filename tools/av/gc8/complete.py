"""Boot, scoop, cockpit and datum points shared by the panel studies."""

from importlib import import_module
from math import sin,pi,cos
from kit import block,rail,sheet,mount,mesh
from surface import curve,mix,steps,arc
from interior import vent
from .ends import cap,front,rear,join,shoulder

def blade(p,m):
  # The upper foil has a slight crown, a broad front radius and a thin trailing edge.
  rows=[]
  for t in steps(60,-1,1):
    dz=.035*t*t
    y=1.186-.011*t*t
    rows.append([(.679*t,y+h,z+dz) for z,h in [(1.851,-.006),(1.853,.009),(1.87,.018),(1.91,.022),(2.041,.025),(2.123,.018),(2.132,.014),(2.128,-.008),(2.084,-.018),(1.898,-.019),(1.862,-.015)]])
  sheet('Blade',rows,m['coat'],p,wrap=True)
  for s,t in ((-1,'L'),(1,'R')):
    path=[(1.752,.912,.571,.134),(1.808,.958,.59,.109),(1.871,1.124,.623,.081),(1.871,1.207,.638,.09),(1.941,1.225,.641,.089),(2.137,1.215,.641,.091),(2.161,1.157,.638,.086),(2.116,1.131,.633,.081),(2.007,1.077,.613,.066),(2.063,.909,.586,.132)]
    vertices=[(s*(x+i*w/2),y,z) for i in (-1,1) for z,y,x,w in path]
    n=len(path)
    faces=[list(range(n)),list(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    mesh('Stanchion'+t,vertices,faces,m['coat'],p,closed=True,bevel=.009)
    block('Foot'+t,(s*.58,.93,1.901),(.159,.059,.357),m['coat'],p,.026,(.067,0,0))
  block('BarGasket',(0,1.192,2.13),(.424,.036,.014),m['lacquer'],p,.006)
  block('HighStop',(0,1.192,2.136),(.397,.021,.009),m['stop'],p,.0038)

def details(p,m):
  for s,name in ((-1,'L'),(1,'R')):
    # Short mirror arm and painted cap abutting a separate reflecting face.
    rail('Stem'+name,[(s*.742,.912,-.65),(s*.787,.894,-.61),(s*.863,.924,-.609)],.031,m['seal'],p,steps=18)
    block('Mirror'+name,(s*.888,.955,-.594),(.203,.119,.132),m['coat'],p,.049,(0,-s*.259,0))
    block('MirrorRim'+name,(s*.879,.951,-.55),(.199,.114,.059),m['seal'],p,.028,(0,-s*.259,0))
    block('MirrorGlass'+name,(s*.874,.955,-.524),(.167,.088,.016),m['lens'],p,.007,(0,-s*.259,0))
    block('Repeat'+name,(s*.838,.718,-.942),(.017,.039,.094),m['signal'],p,.008)
    block('Rocker'+name,(s*.806,.182,-.003),(.095,.104,1.729),m['coat'],p,.028)
    block('Heel'+name,(s*.815,.142,-.003),(.089,.034,1.758),m['dark'],p,.015)
    for i,z in enumerate((.099,.987)):
      x=.816 if i==0 else .835
      y=.768+.042*z
      block('Finger'+name+str(i),(s*x,y,z),(.021,.059,.174),m['dark'],p,.01,(-.044,0,0))
      block('Grip'+name+str(i),(s*(x+.011),y+.014,z),(.023,.027,.15),m['coat'],p,.01,(-.044,0,0))
  block('FloorPan',(0,.244,0),(1.568,.123,1.741),m['liner'],p,.049)
  block('Spine',(0,.298,0),(.845,.189,3.933),m['liner'],p,.05)

def scoop(p,m):
  def shell(v,t):
    return v*(.286-.069*t),.929+.024*t-.102*t**3-.119*v**8,mix(-1.537,-1.046,t)
  sheet('Scoop',[[shell(v,t) for v in steps(46,-1,1)] for t in steps(25)],m['coat'],p,flip=True)
  rail('ScoopBead',[shell(v,0) for v in steps(46,-1,1)],.009,m['coat'],p)
  sheet('Plenum',[[shell(v,0),(v*.284,.795,-1.524)] for v in steps(46,-1,1)],m['gasket'],p,flip=True)
  for i in range(-7,8):
    block('ScoopFin'+str(i),(i*.028,.875,-1.537),(.003,.066,.008),m['trim'],p,.001)
  block('ScoopStay',(0,.861,-1.542),(.014,.135,.031),m['coat'],p,.006)
  for s in (-1,1):
    for n in (0,1):
      x=s*(.423+.114*n)
      k=str(s)+str(n)
      angle=-.096
      y=.857-n*.006
      block('Breather'+k,(x,y,-1.349),(.099,.029,.257),m['gasket'],p,.014,(angle,0,0))
      for j in range(-3,4):
        block('Grating'+k+str(j),(x,y+.014+.003*j,-1.349+j*.031),(.079,.007,.011),m['trim'],p,.003,(angle,0,0))

def dash(spec,p,m,c,half):
  pad=[]
  for v in steps(80,-1,1):
    x=c+half*v
    z=.066*v*v
    pad.append([(x,h,z+d) for h,d in [(-.573,-.596),(-.393,-.573),(-.332,-.606),(-.306,-.647),(-.296,-.781),(-.339,-1.084)]])
  sheet('DashTop',pad,m['seat'],p,flip=True)
  rail('DashPiping',[r[2] for r in pad],.004,m['trim'],p)
  lid=[]
  for a in steps(64,0,pi):
    h=.152*sin(a)**.56
    lid.append([(.219*cos(a),-.371+h-.041*u*u,-.481-.277*u) for u in steps(18)])
  sheet('Dome',lid,m['trim'],p)
  rail('DomeLip',[r[0] for r in lid],.009,m['seal'],p,steps=16)
  block('GaugeBoard',(0,-.316,-.595),(.433,.181,.055),m['liner'],p,.024,(-.141,0,0))
  block('KneePad',(0,-.446,-.598),(.449,.091,.096),m['seat'],p,.028)
  block('DashTray',(c,-.282,-.74),(.261,.071,.27),m['trim'],p,.034)
  block('Lid',(c,-.246,-.752),(.234,.013,.206),m['seat'],p,.006)
  block('Stack',(c,-.482,-.577),(.247,.354,.161),m['trim'],p,.03,(-.159,0,0))
  for s in (-1,1):
    vent('Middle'+str(s),p,m,c+.056*s,-.343,-.512,.092,.049)
    vent('Outer'+str(s),p,m,c+s*(half-.123),-.351,-.511,.099,.055)
  block('Hazard',(c,-.345,-.485),(.015,.038,.026),m['lacquer'],p,.004)
  block('Heater',(c,-.436,-.491),(.206,.085,.031),m['gasket'],p,.009)
  block('Temperature',(c-.033,-.432,-.472),(.09,.028,.007),m['display'],p,.003)
  block('HeadUnit',(c,-.535,-.48),(.209,.086,.032),m['seat'],p,.013)
  for i in range(6):
    block('Switch'+str(i),(c-.082+i*.033,-.551,-.459),(.027,.017,.012),m['trim'],p,.004)

def finish(p,m,variant):
  for s in (-1,1):
    cap(p,m,s)
  front(p,m)
  rear(p,m)
  details(p,m)
  blade(p,m)
  scoop(p,m)
  import_module('gc8.'+variant).build(p,m)
  return dash

"""A continuous pressed base, swept cheek pieces and a single thin foil."""

from kit import sheet,block,mesh
from surface import steps

def opening(u,t):
  rear=max(0,1-abs(u-.747)/.253)
  front=max(0,1-abs(u-.046)/.046)
  return u+rear*(.163-.068*t**6-.038*max(0,1-t*6)**2)-.027*front

def wing(p,m,optics=None):
  rows=[]
  for u in steps(74,-1,1):
    offset=-.035*u*u
    rows.append([(.686*u,y+offset,z-.046*u*u) for y,z in [(.956,1.754),(1.004,1.793),(1.037,1.956),(1.049,2.042),(1.035,2.085),(.956,2.093),(.925,2.037),(.925,1.821)]])
  sheet('Plinth',rows,m['coat'],p,wrap=True)
  for s in [-1,1]:
    profile=[(.91,1.738,.624),(.995,1.743,.641),(1.244,1.873,.711),(1.271,1.913,.718),(1.26,2.103,.716),(1.187,2.093,.699),(.991,2.05,.663),(.911,2.056,.637)]
    points=[(s*(x-i*(.183 if y<1.154 else .128)),y,z) for i in range(2) for y,z,x in profile]
    n=len(profile)
    mesh('Cheek'+str(s),points,[list(range(n)),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m['coat'],p,closed=True,bevel=.013)
  sheet('Spoiler',[[ (u*.652,y-.012*u*u,z+.021*u*u) for y,z in [(1.235,1.876),(1.255,1.897),(1.268,1.966),(1.268,2.064),(1.257,2.087),(1.231,2.059),(1.226,1.936)]] for u in steps(52,-1,1)],m['coat'],p,wrap=True)
  if optics:
    optics.high(p,m)
    return
  block('StopRim',(0,1.005,2.09),(.35,.044,.025),m['lacquer'],p,.009)
  block('CenterStop',(0,1.005,2.1),(.325,.025,.012),m['stop'],p,.005)

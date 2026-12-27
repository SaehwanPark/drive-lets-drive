"""GF four-door, 1:1 guide. Positive Z points towards the boot."""

from importlib import import_module
from math import tau
from kit import block, lathe
from running import running, blade
from interior import cabin

def face(key, s, hub, radius, w, m):
  # Six narrow cast branches, the bead seat is 16 inches.
  for i in range(6):
    a=tau*(i+.5)/6
    blade('Branch'+key+str(i),a,s,[
      (.044,.081,.051,.022,0),(.065,.088,.046,.024,0),
      (.119,.094,.032,.019,0),(.173,.094,.033,.022,0),(.206,.088,.062,.022,0)
    ],m['rim'],hub,.003)

def fixture(parent,m):
  for s,name,y in [(-1,'Chin',.451),(1,'Apron',.515)]:
    block(name,(0,y,1.922*s),(1.624,2*(y-.152),.506),m['coat'],parent,.076)
  for s,label in [(-1,'L'),(1,'R')]:
    block('Head_'+label,(s*.515,.607,-2.145),(.37,.146,.068),m['head'],parent,.027)
    block('Signal_F'+label,(s*.71,.594,-2.115),(.092,.115,.098),m['signal'],parent,.022)
    block('Signal_R'+label,(s*.67,.624,2.166),(.171,.046,.027),m['signal'],parent,.008)
    block('Brake_'+label,(s*.532,.718,2.151),(.462,.121,.063),m['stop'],parent,.026)
    block('Pylon'+label,(s*.608,.994,1.972),(.093,.313,.274),m['coat'],parent,.04,(-.23,0,0))
  block('Grille',(0,.622,-2.169),(.639,.111,.022),m['gasket'],parent,.009)
  block('Mouth',(0,.313,-2.16),(.846,.21,.047),m['seal'],parent,.02)
  block('Foil',(0,1.135,2.036),(1.393,.069,.24),m['coat'],parent,.03)
  block('StopBar',(0,1.133,2.152),(.482,.027,.013),m['stop'],parent,.004)
  block('Registration',(0,.353,2.172),(.33,.165,.008),m['disc'],parent,.003)

def fog(p,m,s):
  lathe('Well'+str(s),[(-.067,.125),(-.067,.109),(-.015,.078),(.015,.094),(-.021,.129)],m['dark'],p,axis=2,center=(s*.601,.329,-2.124))
  block('Spot'+str(s),(s*.601,.329,-2.165),(.129,.131,.027),m['lens'],p,.013)

def assemble(spec,root,body,coach,m,variant):
  running(spec,root,m,face,(16,16),brakes=(.147,.133))
  if variant in ('sash','shoulder'):
    fixture(coach,m)
    import_module('gc8.'+variant).build(coach,m)
  else:
    from .complete import finish
    dash=finish(coach,m,variant)
    cabin(spec,body,m,dash,'lower',spokes=(.23,2.9124,4.7124))

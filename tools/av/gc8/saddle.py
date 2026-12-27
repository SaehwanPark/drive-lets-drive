"""Bolt-on box sections around an open boot with a raised lower stop pod."""

from kit import block,rail,sheet
from surface import steps,mix

def opening(u,t):
  r=max(0,min((u-.461)/.286,(1-u)/.253))
  v=max(0,min(u/.046,(.408-u)/.362))
  return u+r*(.096+.08*t-.143*t**7)-v*(.026*t+.012)

def wing(p,m):
  block('Spreader',(0,.98,1.948),(1.303,.109,.246),m['coat'],p,.038,(.071,0,0))
  block('CenterPod',(0,1.029,2.018),(.54,.081,.166),m['coat'],p,.038)
  block('CenterTrim',(0,1.033,2.097),(.378,.042,.019),m['gasket'],p,.009)
  block('CenterStop',(0,1.033,2.106),(.354,.027,.011),m['stop'],p,.005)
  for s in (-1,1):
    name=str(s)
    block('Sock'+name,(s*.596,.947,1.899),(.199,.088,.359),m['coat'],p,.039)
    block('Support'+name,(s*.63,1.092,1.954),(.104,.354,.269),m['coat'],p,.048,(.12,0,-s*.245))
    block('Cap'+name,(s*.657,1.225,2.016),(.146,.091,.277),m['coat'],p,.044)
  block('Upper',(0,1.226,1.989),(1.31,.053,.211),m['coat'],p,.026,(-.053,0,0))
  rail('Lip',[(u*.67,1.246-.009*u*u,2.09+.011*u*u) for u in steps(50,-1,1)],.012,m['coat'],p)

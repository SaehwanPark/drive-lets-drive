"""Separate heel caps with an outboard reflector and a sheathed stop slot."""

from kit import rail,block,sheet
from surface import steps
from .saloon import joints

def high(p,m):
  rows=[]
  for u in steps(60,-1,1):
    h=.064*(1-u**4)
    rows.append([(.273*u,y+h,z) for y,z in [(.934,1.909),(.996,1.941),(1.019,2.089),(.997,2.108),(.94,2.119),(.911,2.082)]])
  sheet('LightSaddle',rows,m['coat'],p,wrap=True)
  block('StopReveal',(0,1.05,2.112),(.369,.04,.024),m['seal'],p,.011)
  block('StopGlass',(0,1.05,2.124),(.338,.022,.008),m['stop'],p,.003)

def cluster(add):
  add('Gasket',.544,.68,.512,.213,.009,'gasket',.04)
  add('Glass',.544,.681,.5,.205,.012,'lacquer',.032)
  add('Running',.541,.712,.472,.124,.017,'run',.025)
  add('Brake_',.574,.712,.383,.116,.02,'stop',.024)
  add('Silver',.519,.619,.424,.064,.021,'foil',.016)
  add('Signal_R',.629,.615,.191,.053,.023,'signal')
  add('Reverse_',.418,.619,.201,.054,.023,'reverse')
  for i in range(6):
    add('Fluting'+str(i),.471+i*.029,.619,.004,.053,.027,'reflector',.001)

def returns(p,m):
  joints(p,m)
  for s,k in ((-1,'L'),(1,'R')):
    block('OuterGlass'+k,(s*.799,.681,1.874),(.084,.174,.256),m['lacquer'],p,.041,(.026,-s*.12,0))
    block('PrismCap'+k,(s*.816,.698,1.888),(.06,.124,.223),m['run'],p,.029,(.026,-s*.102,0))
    block('ApronCorner'+k,(s*.688,.22,1.895),(.279,.107,.404),m['coat'],p,.049)
    block('Shoe'+k,(s*.644,.21,2.036),(.243,.085,.171),m['coat'],p,.041)

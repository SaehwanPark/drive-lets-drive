"""Four-door tail returns, rear wiper and the horizontal dashboard cubby."""

from kit import block,rail,sheet
from surface import steps,mix
from .ends import nose

def cluster(add):
  add('Socket',.546,.69,.522,.209,.01,'gasket',.037)
  add('Lens',.549,.693,.513,.198,.013,'lacquer',.028)
  add('Tail',.55,.73,.497,.113,.016,'run',.031)
  add('Brake_',.567,.731,.415,.094,.02,'stop',.027)
  add('GlassLower',.523,.632,.447,.066,.018,'reflector')
  add('Signal_R',.626,.631,.203,.054,.02,'signal')
  add('Reverse_',.407,.636,.191,.057,.022,'reverse')
  for n in range(4):
    add('PrismRear'+str(n),.517,.616+.011*n,.411,.002,.025,'rim',.0007)
  add('Moulding',.536,.58,.487,.004,.009,'dark')

def returns(p,m):
  for s in (-1,1):
    for j,(mat,dy,dx) in enumerate((('gasket',.094,.008),('lacquer',.086,.011),('run',.072,.015))):
      def patch(t,v):
        y=.694+v*dy*(1-.61*t**4)+.007*t
        x=.796+(.031+dx)*t**.68
        z=mix(nose(1,.796,y,.015),1.797+.073*v*v,t)
        return x*s,y,z
      sheet('TailCap'+str(s)+str(j),[[patch(t,v) for v in steps(17,-1,1)] for t in steps(25)],m[mat],p,flip=s>0)
    # A painted return at the exhaust cut-out.
    block('ApronEdge'+str(s),(s*.696,.206,1.919),(.252,.074,.377),m['coat'],p,.034,(.018,s*.252,0))
    rail('BootSeam'+str(s),[(s*x,y,nose(1,x,y,.004)) for x,y in [(.285,.585),(.29,.759),(.32,.808),(.372,.888),(.397,.903)]],.003,m['gasket'],p)
  rail('RearArm',[(0,1.001,1.495),(-.021,1.063,1.425),(-.213,1.071,1.402)],.009,m['gasket'],p)
  rail('RearWiper',[(-.497,1.079,1.381),(-.22,1.071,1.419),(.087,1.064,1.448)],.008,m['seal'],p)

def instrument(spec,p,m,c,half):
  from .complete import dash
  dash(spec,p,m,c,half)
  block('Shelf',(c,-.278,-.595),(.218,.048,.041),m['seal'],p,.018)
  block('Cubby',(c,-.278,-.573),(.199,.041,.017),m['gasket'],p,.008)
  block('TrayLip',(c,-.298,-.567),(.186,.005,.014),m['trim'],p,.002)
  block('Airbag',(c-.33,-.424,-.562),(.372,.164,.082),m['seat'],p,.033)
  block('DashLatch',(c-.335,-.538,-.541),(.085,.029,.042),m['trim'],p,.012)

def joints(p,m):
  for s in (-1,1):
    path=[(.281,.583),(.286,.733),(.294,.759),(.312,.784),(.348,.809),(.408,.867),(.449,.905)]
    rail('BootSeam'+str(s),[(s*x,y,nose(1,x,y,.007)) for (a,b),(c,d) in zip(path,path[1:]) for t in steps(6)[:-1] for x,y in [(mix(a,c,t),mix(b,d,t))]],.0033,m['gasket'],p)
  rail('BootTop',[(x,.907,nose(1,x,.905,.006)) for x in steps(44,-.447,.447)],.0032,m['seal'],p)
  rail('RearArm',[(0,1.022,1.522),(-.012,1.063,1.46),(-.224,1.09,1.435)],.011,m['seal'],p)
  rail('RearWiper',[(-.514,1.088,1.433),(-.219,1.086,1.449),(.071,1.083,1.441)],.008,m['gasket'],p)

"""2018 record prototype. Use the road plane as y=0 and millimetres in the lofts."""

from kit import material, mount

from .arches import housings
from .axles import suspension
from .bonnet import bonnet
from .canopy import canopy
from .crew import arms
from .dash import tub
from .dorsal import fin
from .floor import floor
from .nose import nose
from .pilot import pilot
from .pod import side
from .power import mechanics
from .seat import cell
from .splitter import splitter
from .transom import transom
from .wheel import wheel
from .wing import wings
from .yoke import steering


def assemble(spec, root, body, waist, m, variant):
  if (spec['id'], variant) != ('evo', 'schwedenkreuz'):
    raise ValueError('Schwedenkreuz needs the June 2018 prototype')
  root['build'] = 'schwedenkreuz-2018'
  m['coat'].name = 'ReferenceOnly'
  m.update(
    coat=material('Paint', 0x4EC69C, 0.205, 0.425),
    mint=material('LowerMint', 0x198478, 0.255, 0.38),
    ice=material('PearlInlay', 0xE9F1E9, 0.284, 0.369),
    flame=material('Ember', 0xFF692E, 0.331, 0.22),
    ink=material('SpaceBlue', 0x112935, 0.347, 0.34),
    carbon=material('EvoTwill', 0x41444A, 0.443, 0.377),
    tray=material('Laminate', 0x222830, 0.369, 0.219),
    well=material('ArchFelt', 0x12151A, 0.914),
    void=material('DeepPort', 0x060609, 0.88),
    mg=material('BlackMagnesium', 0x2D313B, 0.255, 0.575),
    lip=material('RimRoll', 0x838993, 0.276, 0.686),
    nut=material('Titanium', 0xB9B2AC, 0.254, 0.78),
    lock=material('LockRing', 0xAA2714, 0.321, 0.466),
    rubber=material('EnduranceSlick', 0x21222A, 0.783),
    relief=material('HotTransfer', 0x36383D, 0.688),
    chalk=material('Chalk', 0xC8C4B4, 0.764),
    crayon=material('Chinagraph', 0xB43925, 0.795),
    dot=material('Index', 0xEAC929, 0.722),
    rotor=material('CarbonCarbon', 0x5A5759, 0.478, 0.316),
    clamp=material('Monoblock', 0xA0917F, 0.382, 0.522),
    exhaust=material('NickelAlloy', 0x989392, 0.319, 0.718),
    straw=material('HeatTint', 0x916442, 0.379, 0.61),
    gold=material('ReflectiveFoil', 0xD39645, 0.494, 0.717),
    hv=material('HVInsulator', 0xDE6026, 0.584),
    blue=material('Coupling', 0x295F9A, 0.317, 0.525),
    web=material('SafetyWebbing', 0xBB1421, 0.814),
  )
  for w in spec['wheels']:
    wheel(w, root, m)
  eye = spec['cameras']['Eye']
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  offset = (-eye[0], -eye[1] - spec['ride'], -eye[2])
  trim = mount('InnerTrim', offset, cabin)
  front = mount('DriverSurround', offset, cabin)
  housings(front, waist, m)
  nose(front, m)
  splitter(front, m)
  canopy(front, m)
  side(waist, m)
  bonnet(waist, m)
  fin(waist, m)
  wings(waist, m)
  floor(waist, m)
  transom(waist, front, m)
  suspension(mount('RollingChassis', parent=waist), m)
  mechanics(waist, m)
  steering(cabin, m)
  tub(trim, m)
  cell(trim, m)
  arms(spec, pilot(spec, cabin, m), m)
  m['coat'].use_backface_culling = True

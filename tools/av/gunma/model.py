"""US 2019 VA with the optional short lever. One body in ground coordinates."""

from kit import material, mount
from profiles import glaze

from .bay import bay
from .bonnet import skin
from .corner import wheels
from .eyes import pair
from .face import nose
from .glass import panes, pillars, sideglass
from .notch import lid
from .side import doors
from .tails import high, lamp
from .under import mechanical
from .valance import valance
from .wing import aero


def assemble(spec, root, body, coach, m, variant):
  root['build'] = 'gunma-2019'
  m.update(
    plenum=material('RedOxide', 0x9F2521, 0.413, 0.174),
    patina=material('Patina', 0x676058, 0.335, 0.637),
    iron=material('Parkerised', 0x53534F, 0.474, 0.641),
    barrel=material('Charcoal', 0x252733, 0.36, 0.631),
    machine=material('Graphite', 0x66676D, 0.236, 0.714),
    edge=material('Turned', 0x818080, 0.24, 0.684),
    acid=material('Caliper', 0xD5EE22, 0.236, 0.25),
    salt=material('Nickel', 0xB5AE9B, 0.39, 0.63),
    treadcut=material('Sipes', 0x10121A, 0.926),
    rubber=material('Natural', 0x32343B, 0.764),
    oxide=material('HeatCycle', 0x8F765E, 0.515, 0.59),
    pearl=material('Mica', 0x1A5D96, 0.391, 0.471),
    frosted=glaze('SmokeGlass', 0x202733, 0.694, 0.142, 0.42),
    gold=material('Ochre', 0x98501B, 0.3, 0.49),
    darkMesh=material('Mesh', 0x1B2028, 0.509, 0.134),
    orange=glaze('AmberCover', 0xFE9221, 0.663, 0.177, 0.124),
    clear=glaze('FrontLens', 0xC6E1E4, 0.174, 0.088, 0.412),
    red=glaze('RearLens', 0xE22229, 0.403, 0.132, 0.358),
    windshield=glaze('Solar', 0x8DA7B9, 0.155, 0.094, 0.373),
    smoked=glaze('SolarBack', 0x455565, 0.311, 0.114, 0.318),
  )
  c = tuple((v / 255) ** 2.2 for v in [14, 165, 233]) + (1,)
  m['coat'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = c
  disc = m['disc'].node_tree.nodes.get('Principled BSDF').inputs
  disc['Base Color'].default_value = (0.234, 0.197, 0.143, 1)
  disc['Roughness'].default_value = 0.435
  disc['Metallic'].default_value = 0.667
  eye = spec['cameras']['Eye']
  x, y, z = eye
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  sight = mount('DriverSurround', (-x, -spec['ride'] - y, -z), cabin)
  trim = mount('InnerTrim', (-x, -spec['ride'] - y, -z), cabin)
  skin(sight, m)
  bay(mount('EngineRoom', parent=coach), m)
  mechanical(coach, m)
  nose(coach, m)
  lid(coach, m)
  high(trim, m)
  aero(coach, m)
  valance(coach, m)
  pair(coach, m)
  wheels(spec, root, m)
  panes(sight, trim, m)
  origin = (x, y + spec['ride'], z)
  for s, key in ((-1, 'L'), (1, 'R')):
    lamp(coach, m, s, key)
    frame = doors(coach, cabin, origin, m, s, key)
    pillars(sight, trim, m, s, key)
    sideglass(frame, sight, m, s, key)

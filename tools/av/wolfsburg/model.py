"""One Mk7 in ground coordinates. The cabin follows the existing driver's eye."""

from kit import material, mount
from profiles import glaze

from .binnacle import gauges
from .cadiz import corners
from .canopy import glazing, skylights
from .chin import nose
from .crew import crew
from .facia import media, pad
from .liftback import hatch
from .multifunction import helm
from .pedalbox import console, pedals
from .pressing import press
from .reflection import mirror_door, overhead
from .running import chassis
from .seating import back_seat, surround, trim_colors


def assemble(spec, root, body, coach, m, variant):
  root['build'] = 'wolfsburg-2016'
  m.update(
    blue=material('Cobalt', 0x2A61B1, 0.331, 0.28),
    cut=material('FlyCut', 0xDDE0E2, 0.266, 0.74),
    ebony=material('WheelPocket', 0x12161A, 0.157, 0.59),
    copper=material('WashedIron', 0x685746, 0.45, 0.71),
    pipe=material('DullTube', 0x615E57, 0.56, 0.67),
    reflectorRed=material('Reflex', 0x990F14, 0.217, 0.28, 0x370407),
    can=material('Galvanised', 0x8A8784, 0.4, 0.76),
    wind=glaze('HeatShield', 0x83A7AE, 0.145, 0.077, 0.39),
    quarter=glaze('Privacy', 0x354954, 0.363, 0.097, 0.34),
    prism=glaze('Cover', 0xB1CBD4, 0.22, 0.075, 0.58),
    redcap=glaze('Ruby', 0x8D0810, 0.37, 0.097, 0.42),
    argent=material('Silvering', 0x95ADC5, 0.047, 0.9),
  )
  eye = spec['cameras']['Eye']
  x, y, z = eye
  # Cockpit.useModel places Cabin at the camera. Keep its local transform
  # at identity so the eye offset is applied exactly once in either view.
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  sight = mount('DriverSurround', (-x, -y - spec['ride'], -z), cabin)
  trim = mount('InnerTrim', (-x, -y - spec['ride'], -z), cabin)
  green = tuple((k / 255) ** 2.2 for k in (16, 185, 129)) + (1,)
  m['coat'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = green
  trim_colors(m)
  corners(spec, root, m)
  nose(coach, sight, m)
  hatch(coach, m)
  chassis(coach, m)
  origin = (x, y + spec['ride'], z)
  skylights(sight, trim, m)
  overhead(cabin, trim, origin, m)
  back_seat(trim, m)
  gauges(cabin, origin, m)
  pad(trim, m)
  media(trim, m)
  pedals(trim, m)
  console(trim, m)
  helm(cabin, m, spec)
  crew(cabin, origin, m, spec)
  for s, key in ((-1, 'L'), (1, 'R')):
    frame, hinge = press(s, key, cabin, coach, origin, m)
    glazing(s, key, frame, sight, trim, m)
    mirror_door(frame, hinge, s, key, origin, coach, m)
    surround(trim, s, key, frame, m)

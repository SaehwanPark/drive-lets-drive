"""Rittenhouse S, in the game's envelope, with the front roof stowed."""

from kit import material, mount
from profiles import glaze

from .apron import chin
from .boot import front
from .boxer import exhaust, pan
from .cap import bumper
from .console import pcm, trunk
from .dash import dash
from .deck import intakes, wing
from .driver import person
from .five import chronograph, cluster
from .flank import exterior
from .hoop import glass, hoop
from .manual import pedals, stick
from .mirrors import centre, outside
from .panels import liner
from .pdls import clear_strip, lamp
from .ribbon import bands
from .screen import receiver
from .seating import cushion, footwell, rear, upright
from .sport import handwheel
from .ten import corners


def assemble(spec, root, body, coach, m, variant):
  root['build'] = 'targa-2015'
  m.update(
    blade=material('CarreraSilver', 0xA8ADB0, 0.269, 0.72),
    mill=material('RimCut', 0xCFD0CF, 0.219, 0.795),
    brake=material('Monobloc', 0xAC1919, 0.287, 0.212),
    jacket=material('DarkAluminium', 0x414043, 0.412, 0.549),
    rot=m['disc'],
    hat=material('Oxide', 0x625A53, 0.442, 0.455),
    glove=material('DrivingSuede', 0x53463C, 0.687, 0.024),
    sleeve=material('BrushedEnd', 0x83807A, 0.334, 0.757),
    wall=material('Sidewall', 0x2D3037, 0.702, 0.019),
    groove=material('Groove', 0x131519, 0.936),
    alloy=material('BarSatin', 0xB3B6BC, 0.329, 0.644),
    neutral=material('Charcoal', 0x30343C, 0.39, 0.173),
    silver=material('Silvering', 0x91A3BA, 0.103, 0.883),
    tan=material('Saddle', 0xA56540, 0.543, 0.032),
    roll=material('Tanned', 0x865038, 0.606, 0.033),
    puncture=material('VentLeather', 0x875335, 0.741, 0.018),
    welt=material('Stitch', 0xD6A277, 0.543, 0.04),
    hide=material('GripHide', 0x21222A, 0.524, 0.059),
    navy=material('Info', 0x212F47, 0.341, 0.09, 0x0E182C),
    white=material('Mark', 0xD6DFEF, 0.464, 0.036, 0xCCDDEB),
    orange=material('Pointer', 0xFA6F30, 0.263, 0.094, 0xFC6533),
    redTick=material('RedIndex', 0xC43622, 0.444, 0.043, 0xDF4322),
    filter=glaze('NeutralLens', 0x36485D, 0.539, 0.088, 0.439),
    projector=glaze('CoolCoat', 0x233E58, 0.589, 0.128, 0.518),
    smoke=glaze('BentGlass', 0x304753, 0.312, 0.102, 0.423),
    frost=glaze('Solar', 0xA3BDCB, 0.117, 0.088, 0.286),
    clear=glaze('Ellipse', 0xC5DBE6, 0.17, 0.073, 0.396),
    red=glaze('Ribbon', 0xB70A13, 0.446, 0.11, 0.352),
  )
  c = tuple((v / 255) ** 2.2 for v in (20, 184, 166)) + (1,)
  m['coat'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = c
  brushed = m['disc'].node_tree.nodes.get('Principled BSDF').inputs
  brushed['Base Color'].default_value = (0.120, 0.109, 0.101, 1)
  brushed['Metallic'].default_value = 0.663
  brushed['Roughness'].default_value = 0.432
  hoop(coach, m)
  glass(coach, m)
  chin(coach, m)
  bumper(coach, m)
  bands(coach, m)
  exhaust(coach, m)
  pan(coach, m)
  intakes(coach, m)
  wing(coach, m)
  corners(spec, root, m)
  eye = spec['cameras']['Eye']
  origin = (eye[0], eye[1] + spec['ride'], eye[2])
  cabin = mount('Cabin', parent=mount('DriverEye', eye, body))
  trim = mount('InnerTrim', [-v for v in origin], cabin)
  sight = mount('DriverSurround', [-v for v in origin], cabin)
  front(sight, m)
  receiver(sight, trim, m)
  centre(cabin, trim, m, origin)
  footwell(trim, m)
  rear(trim, m)
  cluster(cabin, m)
  handwheel(cabin, spec, m)
  dash(trim, m)
  trunk(trim, m)
  pcm(trim, m)
  stick(trim, m)
  pedals(trim, m)
  chronograph(trim, m)
  person(cabin, origin, spec, m)
  for s, k in [(-1, 'L'), (1, 'R')]:
    lamp(sight, m, s, k)
    clear_strip(coach, m, s, k)
    door = exterior(cabin, origin, coach, m, s, k)
    outside(door, m, s, k)
    liner(door, m, s, k)
    cushion(trim, m, s, k)
    upright(trim, m, s, k)

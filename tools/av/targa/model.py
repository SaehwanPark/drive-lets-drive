"""Rittenhouse S, in the game's envelope, with the front roof stowed."""

from kit import material
from profiles import glaze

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
    white=material('Mark', 0xD6DFEF, 0.464, 0.036, 0xCCDDEB),
    orange=material('Pointer', 0xFA6F30, 0.263, 0.094, 0xFC6533),
    redTick=material('RedIndex', 0xC43622, 0.444, 0.043, 0xDF4322),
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
  corners(spec, root, m)

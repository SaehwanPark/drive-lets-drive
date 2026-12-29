"""Original September 1991 three-door study, on the existing game mounts."""

from kit import block, material, mount

from .cabin import upholstery
from .dashboard import dashboard
from .driver import occupant
from .ends import apron, bumper, front_lamps
from .gate import gate
from .rolling import axles
from .roof import foredeck, greenhouse
from .sides import SIDES, pressings
from .views import fit


def glazing(name, tint, roughness, opacity):
  mat = material(name, tint, roughness, 0.108)
  shader = mat.node_tree.nodes['Principled BSDF']
  shader.inputs['Alpha'].default_value = opacity
  mat.diffuse_color = (*mat.diffuse_color[:3], opacity)
  mat.surface_render_method = 'DITHERED'
  return mat


def finishes(m):
  m.update(
    screen=glazing('Laminated', 0x607D86, 0.096, 0.128),
    sideglass=glazing('Tempered', 0x486470, 0.105, 0.192),
    rear=glazing('Privacy', 0x253747, 0.095, 0.290),
    optic=glazing('Borosilicate', 0xA5BCDA, 0.097, 0.197),
    ruby=glazing('Carmine', 0x690407, 0.124, 0.408),
    smoke=glazing('Smoked acrylic', 0x6C4340, 0.131, 0.315),
    heater=material('Heater', 0x6D4735, 0.48, 0.21),
    garnet=material('Garnet', 0x550717, 0.205, 0.22),
    prism=material('Prism', 0xA31118, 0.226, 0.27, 0x3A0A08),
    flute=material('Crystal', 0x767B79, 0.197, 0.29),
    shade=material('Pocket', 0x152638, 0.471, 0.135),
    zinc=material('Zinc', 0x72716B, 0.422, 0.56),
    plateLight=material('NumberLight', 0xF4DBAB, 0.28, 0.08, 0xA48B65),
  )


def assemble(spec, root, body, waist, m, variant):
  if variant != 'eg' or spec['id'] != 'ff_compact':
    raise ValueError('Expected the Civic Hatch guide')
  root['build'] = 'civic-1991'
  finishes(m)
  fixed = mount('Shell', parent=waist)
  hatch = mount('Hatch', parent=waist)
  doors = {tag: pressings(h, tag, m, fixed) for h, tag in SIDES}
  greenhouse(m, fixed, doors, hatch)
  apron(m, fixed)
  bumper(m, fixed)
  front_lamps(m, fixed)
  gate(m, hatch)
  block('Pan', (0, 0.196, -0.047), (1.525, 0.065, 1.781), m['liner'], fixed, 0.028)
  block('Sump', (0, 0.359, -1.316), (0.974, 0.369, 1.170), m['liner'], fixed, 0.047)
  block('Boot', (0, 0.345, 1.406), (0.962, 0.293, 1.083), m['liner'], fixed, 0.034)
  axles(spec, root, m)
  cabin, trim, floor = fit(spec, body, doors, m)
  foredeck(m, floor)
  dashboard(cabin, trim, m)
  upholstery(floor, doors, m)
  occupant(cabin, m)

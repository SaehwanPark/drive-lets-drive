"""911 Heritage on the existing RR contact and driver fixtures."""

from kit import material

from .cup import corners


def assemble(spec, root, body, coach, m, variant):
  root['build'] = 'weissach-1992'
  m.update(
    cast=material('CupSilver', 0xB9BABD, 0.315, 0.64),
    lip=material('MachinedLip', 0xB3B6BE, 0.219, 0.708),
    oxide=material('MagnesiumBack', 0x696561, 0.487, 0.493),
    lug=material('OxideBlack', 0x242327, 0.337, 0.555),
    wall=material('Sidewall', 0x25252A, 0.718, 0.011),
    rubber=material('Embossing', 0x353638, 0.655),
    port=material('TreadDepth', 0x131315, 0.921),
    rotor=material('RotorCore', 0x564F48, 0.598, 0.489),
    gold=material('Zinc', 0xA48755, 0.427, 0.661),
  )
  shader = m['coat'].node_tree.nodes.get('Principled BSDF').inputs
  shader['Base Color'].default_value = (1.0, 0.327, 0.0026, 1.0)
  shader['Metallic'].default_value = 0.163
  shader['Roughness'].default_value = 0.222
  brushed = m['disc'].node_tree.nodes.get('Principled BSDF').inputs
  brushed['Base Color'].default_value = (0.175, 0.166, 0.164, 1.0)
  brushed['Metallic'].default_value = 0.648
  brushed['Roughness'].default_value = 0.362
  corners(spec, root, m)

"""Fit the Civic's vents and coaming to its original padded rail before export."""

from math import cos, pi, sin

import bpy
from kit import block, material, rail, sheet
from surface import steps


def bezel(parent, tag, x, y, width, height, face, lip):
  """A return around all four edges, with the blades behind the front lip."""
  z = -0.574
  rubber = bpy.data.materials['Gasket']

  def loop(size, depth):
    radius = 0.004 + size
    u = width / 2 - 0.004
    v = height / 2 - 0.004
    points = []
    for i, (a, b) in enumerate(((u, v), (-u, v), (-u, -v), (u, -v))):
      for angle in steps(7, i * pi / 2, (i + 1) * pi / 2):
        points.append((x + a + radius * cos(angle), y + b + radius * sin(angle), z + depth))
    return points

  def rim(name, rows, finish):
    sheet(tag + name, [loop(*row) for row in rows], finish, parent, wrap=True)

  rim(
    'Surround',
    [(0.01, -0.038), (0.009, -0.011), (0.008, -0.005), (0.006, -0.002), (0.004, 0)],
    bpy.data.materials['Leather'],
  )
  rim('Lip', [(0.004, 0), (0.0025, 0.0005), (0.0015, 0)], lip)
  rim('Return', [(0.0015, 0), (0, -0.002), (0, -0.013)], rubber)
  block(
    tag + 'Duct', (x, y, z - 0.015), (width + 0.008, height + 0.008, 0.01), rubber, parent, 0.004
  )
  for i, t in enumerate(steps(4, -0.363, 0.363)):
    block(
      tag + 'Fin' + str(i),
      (x, y + t * height, z - 0.0055),
      (width - 0.001, 0.0035, 0.009),
      face,
      parent,
      0.0015,
      (-0.17, 0, 0),
    )
  block(tag + 'Tab', (x, y, z - 0.001), (0.022, 0.009, 0.012), rubber, parent, 0.003)
  block(tag + 'Mark', (x, y + 0.001, z + 0.005), (0.014, 0.0016, 0.001), lip, parent, 0.0004)


def coaming(parent, face):
  # Carry the crown back to the instrument pod. The cheeks turn down
  # into the dash pad, past the end of the driver's visible opening.
  rubber = bpy.data.materials['Felt']

  def section(width, y, z):
    return [
      (width * sin(t), y - (y + 0.356) * (1 - cos(t)) ** 2, z - 0.037 * sin(t) ** 4)
      for t in steps(80, -pi / 2, pi / 2)
    ]

  edge = section(0.207, -0.208, -0.558)
  # The recessed lining closes both shoulders around the live dial face.
  sheet(
    'BrowLining',
    [
      section(0.163, -0.236, -0.576),
      section(0.194, -0.218, -0.571),
      edge,
    ],
    rubber,
    parent,
  )
  block('GaugeSeat', (0, -0.305, -0.615), (0.405, 0.176, 0.079), rubber, parent, 0.039)
  sheet(
    'Coaming',
    [
      edge,
      section(0.212, -0.2, -0.554),
      section(0.218, -0.191, -0.558),
      section(0.221, -0.187, -0.568),
      section(0.222, -0.187, -0.595),
      section(0.222, -0.208, -0.707),
      section(0.216, -0.249, -0.772),
      section(0.207, -0.315, -0.816),
    ],
    face,
    parent,
  )
  rail(
    'ArcSeam', section(0.209, -0.206, -0.556), 0.0012, bpy.data.materials['Satin'], parent, steps=8
  )


def finish_dashboard():
  objects = bpy.data.objects
  parent = objects['InnerTrim']
  mats = bpy.data.materials
  face = material('DashGraphite', 0x333B44, 0.69)
  lip = material('BrushedLip', 0x7A838B, 0.46, 0.25)
  # The fixed corner cap formerly ran through the lower outboard vanes.
  # Set its front edge behind the duct and keep its original pillar end.
  cap = objects['Corner0']
  for point in cap.data.vertices:
    if point.co.y < 0:
      point.co.y += 0.112
  cap.data.update()
  objects['Pod'].location.z -= 0.034
  # Lower only the top of the radio moulding clear of the central lip.
  for point in objects['Radios'].data.vertices:
    if point.co.z > 0:
      point.co.z -= 0.019
  objects['Radios'].data.update()
  for name in ['Arc', 'Seam']:
    bpy.data.objects.remove(objects[name], do_unlink=True)
  coaming(parent, face)
  for tag, x, y, width, height in (
    ('Left', -0.306, -0.345, 0.108, 0.055),
    ('Centre', 0.359, -0.341, 0.193, 0.059),
  ):
    for name in ['Surround', 'Duct', 'Tab', *('Fin' + str(i) for i in range(5))]:
      bpy.data.objects.remove(objects[tag + name], do_unlink=True)
    bezel(parent, tag, x, y, width, height, mats['Satin'], lip)

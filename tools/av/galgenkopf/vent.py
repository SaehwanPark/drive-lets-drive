"""Four visible louvres per arch with a fifth, inboard operating lever."""

from math import pi

from flugplatz.form import billet, pair
from kit import mount
from meuspath.form import curve, molded, run, seam, skin, xyz

from .section import CUT, shoulders, steps


def land(x, z):
  return curve(shoulders(1, z)[3:10], x)[0]


def vent(front, m):
  a, b = CUT
  for s, k in pair():
    # Cut-down tub and a rolled edge visible through the intervals.
    zs = [z for z in steps() if a <= z <= b]
    walls = []
    for z in zs:
      top = shoulders(s, z)
      walls.append(
        [
          top[3],
          (s * 628, top[3][1] - 21, z),
          (s * 732, top[6][1] - 37, z),
          (s * 823, top[7][1] - 41, z),
          (s * 909, top[9][1] - 27, z),
          top[9],
        ]
      )
    skin('Breather' + k, walls, m['under'], front, both=True)
    for j, z in enumerate(CUT):
      skin(
        'Jamb' + k + str(j),
        [[(s * x, land(x, z) - dy, z) for x in run(630, 907, 24)] for dy in (0, 38)],
        m['under'],
        front,
        both=True,
      )
    for i in range(4):
      tag = k + str(i)
      z0 = a + 5 + i * (b - a) * 0.25
      y0 = land(769, z0)
      pivot = mount('Vent' + tag, xyz((s * 769, y0, z0)), front)
      pivot.rotation_euler.x = -0.49
      pivot['openRadians'] = 0.49
      # Cambered skin follows the wheelhouse even with the DRS shut.
      # The narrow trailing return gives each plate a dark lower lip.
      loops = []
      for x, rad in [
        (633, 6),
        (635, 2),
        (641, 0),
        (667, 0),
        (713, 0),
        (759, 0),
        (802, 0),
        (855, 0),
        (893, 0),
        (901, 2),
        (904, 6),
      ]:
        section = []
        for v, h in [
          (rad, -1),
          (rad + 2, 1.6),
          (rad + 8, 2.6),
          (43, 3.3),
          (71 - rad, 2.3),
          (80 - rad, 1),
          (81 - rad, -0.8),
          (80 - rad, -5.2),
          (76 - rad, -8),
          (74 - rad, -4.6),
          (49, -3),
          (rad + 3, -5),
        ]:
          section.append((s * (x - 769), land(x, z0 + v) - y0 + h, v))
        loops.append(section)
      molded('Vane' + tag, loops, m['coat'], pivot)
      for j, x in enumerate([667, 864]):
        y = land(x, z0)
        billet(
          'Rocker' + tag + str(j),
          (s * (x - 769), y - y0 - 6, 13),
          (6, 11, 28),
          m['mg'],
          pivot,
          1.65,
        )
        seam(
          'Hinge' + tag + str(j),
          [(s * (x - 769 + p), y - y0 - 6, 2) for p in (-8, 8)],
          3.12,
          m['rim'],
          pivot,
          12,
        )
    # Fifth actuator from the existing rig goes to a short radial lever,
    # inboard of the first two plates and just below the upper sill.
    zc = a + 100
    y = land(630, zc) - 83
    crank = mount('Vent' + k + '4', xyz((s * 612, y, zc)), front)
    crank.rotation_euler.x = -0.49
    crank['openRadians'] = 0.49
    billet('Vane' + k + '4', (0, -6, 5), (10, 8, 29), m['mg'], crank, 2, (pi * 0.19, 0, 0))
    seam('VentAxle' + k, [(-s * 10, 0, 0), (s * 13, 0, 0)], 3.7, m['mach'], crank)
    seam('VentSill' + k, [(s * 603, land(630, z) - 105, z) for z in zs], 4.9, m['mg'], front)

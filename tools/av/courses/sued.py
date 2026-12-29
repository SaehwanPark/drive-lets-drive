"""Eifelrennen era garages, covered tribune, verges and upland telephone station."""

from math import cos, sin, tau
from random import Random

from forms import Part
from muellenbach import visitor
from zeitnahme import (
  bay,
  cement,
  deck,
  ivory,
  livery,
  number,
  ochre,
  oxide,
  pine,
  room,
  soot,
  stairs,
  stand,
  steel,
  supplies,
  tower,
  zinc,
)


def perched():
  # Feet hang just clear of the painted parapet. Local -X faces the track.
  p = Part('Perched')
  for s in (-1, 1):
    z = 0.104 * s
    p.rod((0.079, 0.085, z), (-0.301, 0.043, z * 1.34), 0.1, 0.083, 0x584530, 8, caps=True)
    p.rod(
      (-0.301, 0.043, z * 1.34), (-0.35, -0.361, z * 1.44), 0.087, 0.069, 0x604D3C, 7, caps=True
    )
    p.cuboid((-0.407, -0.406, z * 1.44), (0.23, 0.091, 0.126), soot)
    elbow = (-0.147, 0.334, z * 2.39)
    p.rod((-0.038, 0.564, z * 1.82), elbow, 0.081, 0.074, ivory, 7, caps=True)
    p.rod(elbow, (-0.274, 0.167, z * 1.57), 0.071, 0.054, 0xB27F5F, 6, caps=True)
  p.rod((0.073, 0.08, 0), (-0.017, 0.535, 0), 0.177, 0.224, ivory, 8, caps=True)
  p.rod((-0.017, 0.535, 0), (-0.061, 0.652, 0), 0.216, 0.101, ivory, 8, caps=True)
  p.rod((-0.067, 0.615, 0), (-0.084, 0.723, 0), 0.089, 0.079, 0xCA936E, 7)
  p.rod((-0.117, 0.691, 0), (-0.093, 0.872, 0), 0.089, 0.117, 0xB87F60, 9, caps=True)
  p.rod((-0.095, 0.841, 0), (-0.085, 0.931, 0), 0.122, 0.09, soot, 10, caps=True)
  p.cuboid((-0.208, 0.811, 0), (0.041, 0.033, 0.19), steel)
  return (p,)


def wooden():
  p = Part('Hurdle')
  for z in (0.04, 1.64):
    p.rod((0.091, -0.43, z), (0.139, 1.143, z), 0.072, 0.067, deck, 7, caps=True)
    p.rod((0.046, 1.047, z - 0.001), (0.046, 1.047, z + 1.61), 0.064, 0.057, 0x9A7451, 7)
  for h in (0.16, 0.44, 0.72):
    p.cuboid((0.047, h, 1.61), (0.019, 0.017, 3.227), steel)
  for i in range(16):
    z = 0.082 + 0.2 * i
    p.cuboid((0.064, 0.566, z), (0.011, 0.862, 0.017), zinc)
  return (p,)


def hedge():
  # Dense clipped upper growth above bare stems and a recessed, dark core.
  p = Part('Hornbeam')
  p.cuboid((0.401, 0.488, 1.605), (0.618, 0.577, 3.214), 0x43532B)
  rng = Random(1968)
  for i in range(8):
    z = (i + 0.5) * 0.4
    x = 0.24 + rng.uniform(-0.051, 0.073)
    h = rng.uniform(0.807, 0.934)
    p.rod((x, -0.177, z), (x + 0.077, h - 0.096, z - 0.06), 0.035, 0.028, deck, 5)
    for j in range(4):
      d = x + (0.326 if j > 1 else -0.095)
      sy = h - (j % 2) * 0.324
      colour = rng.choice([0x687432, 0x858447, 0x818435, 0x877344, 0x607336])
      pts = []
      for k in range(7):
        a = k * tau / 7
        pts.append((d + 0.209 * cos(a), sy - 0.14 + rng.uniform(-0.046, 0.043), z + 0.31 * sin(a)))
      for k in range(7):
        p.face([pts[k - 1], pts[k], (d, sy + 0.016, z)], colour, shade=[0.73, 0.83, 1.08])
        p.face(
          [pts[k], pts[k - 1], (d - 0.096, sy - 0.322, z - 0.07)], colour, shade=[0.83, 0.76, 0.33]
        )
  return (p,)


def cabin():
  p, g = Part('Telephone'), Part('Pane')
  p.cuboid((0, -1.769, 0), (2.211, 3.79, 2.039), cement)
  p.cuboid((0, 0.656, 0), (1.811, 1.22, 1.731), pine)
  for k in range(6):
    p.cuboid((0, 0.186 + k * 0.187, 0), (1.844, 0.164, 1.768), 0x325D4A)
  for s in (-1, 1):
    for j in (-1, 1):
      p.cuboid((s * 0.859, 1.837, 0.824 * j), (0.109, 1.338, 0.104), ivory)
    p.cuboid((s * 0.879, 1.857, 0), (0.07, 1.222, 0.068), ivory)
    p.cuboid((0, 1.857, s * 0.818), (0.072, 1.227, 0.072), ivory)
    g.cuboid((s * 0.838, 1.867, 0), (0.044, 1.235, 1.578), 0x364449)
    g.cuboid((0, 1.867, s * 0.789), (1.658, 1.234, 0.043), 0x435458)
    p.plate(
      (-1.2, 2.478, s * 1.15), (1.2, 2.478, s * 1.15), (1.2, 3.013, 0), (-1.2, 3.013, 0), soot
    )
    p.face([(s * 1.057, 2.436, -1.15), (s * 1.057, 2.436, 1.15), (s * 1.057, 3.03, 0)], pine)
    p.rod((s * 1.126, 2.489, 0), (s * 1.126, 2.937, 0), 0.197, 0.143, ivory, 6, caps=True)
  p.cuboid((0, 2.463, 0), (2.362, 0.114, 2.32), ivory)
  p.rod((0.743, 0.02, 0.73), (0.743, 5.4, 0.73), 0.118, 0.071, deck, 8, caps=True)
  for h in (4.64, 5.12):
    p.cuboid((0.743, h, 0.73), (1.11, 0.107, 0.114), deck)
    for x in (0.32, 1.133):
      p.rod((x, h + 0.058, 0.73), (x, h + 0.248, 0.73), 0.061, 0.073, ivory, 7, caps=True)
  p.cuboid((-0.956, 1.231, 0.413), (0.18, 0.531, 0.394), oxide)
  p.cuboid((-1.065, 1.323, 0.413), (0.066, 0.104, 0.293), soot)
  return p, g


def barrier():
  p = Part('Pivot')
  for z in (-2.193, 2.193):
    p.cuboid((0, -0.177, z), (0.258, 2.504, 0.303), cement)
    p.cuboid((0, 1.072, z), (0.282, 0.136, 0.362), soot)
  for j in range(11):
    p.cuboid((-0.16, 0.984, -2.52 + j * 0.452), (0.126, 0.145, 0.452), oxide if j % 2 else ivory)
  p.rod((-0.252, 0.963, -2.196), (0.085, 0.963, -2.196), 0.116, 0.116, pine, 8, caps=True)
  p.cuboid((0.118, 0.271, -2.83), (0.127, 4.814, 0.127), zinc)
  p.rod((-0.12, 2.297, -2.83), (0.089, 2.297, -2.83), 0.362, 0.362, ivory, 18, caps=True)
  p.rod((-0.177, 2.297, -2.83), (-0.1, 2.297, -2.83), 0.317, 0.317, oxide, 18, caps=True)
  p.cuboid((-0.195, 2.297, -2.83), (0.063, 0.102, 0.516), ivory)
  return (p,)


def sign():
  p = Part('Enamel')
  for z in (-1.89, 1.89):
    p.cuboid((0, -0.213, z), (0.173, 6.764, 0.174), deck)
    p.rod((0, 2.852, z), (1.582, -0.467, z), 0.078, 0.084, deck, 5)
  p.cuboid((-0.127, 2.481, 0), (0.09, 1.889, 5.398), ivory)
  p.cuboid((-0.181, 2.48, 0), (0.049, 1.702, 5.168), pine)
  for k in range(4):
    z = 0.64 * k - 2.231
    p.plate(
      (-0.241, 1.82, z),
      (-0.241, 1.82, z + 0.277),
      (-0.241, 3.14, z + 0.918),
      (-0.241, 3.14, z + 0.64),
      ochre,
    )
  for h, t in ((2.026, ivory), (2.491, oxide), (2.893, ivory)):
    p.cuboid((-0.238, h, 1.592), (0.079, 0.154, 1.404), t)
  return (p,)


def components():
  for i, m in enumerate([bay, number, supplies, stairs, tower]):
    yield m(), (1, 0, -29 + 8 * i)
  for i, (name, tone) in enumerate([('Carmine', oxide), ('Gold', ochre), ('Green', pine)]):
    yield livery(name, tone), (-4, 0, -29 + i * 8)
  yield room(), (1, 0, 19)
  yield stand(), (-42, 0, 26)
  yield perched(), (-9, 0, 13)
  for j in range(3):
    yield visitor(j), (-9, 0, 15 + 1.62 * j)
  yield wooden(), (-13, 0, 21)
  yield hedge(), (-11, 0, 21)
  yield cabin(), (-13, 0, -9)
  yield barrier(), (-13, 0, 2)
  yield sign(), (-13, 0, -20)


def exhibit(place):
  for j in (-2, -1, 0, 1):
    place(
      'Garage Bulb Bracket Workbench ' + ['Carmine', 'Gold', 'Green'][j % 3], 7, 0, -18.51 + j * 6.4
    )
    for i in range(j + 2):
      place('Perched', 7.015, 4.25, -19.53 + j * 6.4 + i * 0.85)
  place('Direction Clerestory', 7, 0, 10.32)
  place('Stair Bracket', 7, 0, -5.71)
  place('Scoreboard Dial', 6, 0, 28.6)
  place('Telephone Pane', -10, 0, -7)
  place('Pivot', -12, 0, -15)
  place('Enamel', -9, 0, -23)
  for i in range(4):
    place('Hornbeam', -20, 0, -3 + 3.21 * i)
    place('Hurdle', -23, 0, -3 + 3.21 * i)
  for j, name in enumerate(['Reader', 'Watcher', 'Photographer']):
    place(name, -22 + j * 0.57, 0, 1.35 + j * 1.22)
  for j in range(3):
    place('Cantilever Truss', -39, 0, 12.4 + j * 6.4)
  place('Truss', -39, 0, 31.6)
  return (-74, -54, 45), (0, 0, 4.3)

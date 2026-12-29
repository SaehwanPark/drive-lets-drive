"""T13, the two high crossings, Breidscheid, forest gates and meadow spectators."""

from adenau import baffle, gazebo, lodgings, trailer
from forms import Part
from grandprix import corner
from muellenbach import visitor
from t13 import bank, cast, charger, control, crossing, dark, frame, pale, red, zinc


def watch():
  p, g, l = corner()
  for x in (-1.39, 1.39):
    p.cuboid((x, -0.37, -2.23), (0.23, 1.67, 0.17), dark)
  p.cuboid((-0.064, -0.1, -2.31), (1.71, 0.81, 0.16), 0x43585D)
  for i in range(4):
    p.cuboid((0.066, i * 0.213 - 0.377, -3.31 + 0.26 * i), (1.71, 0.126, 0.32), cast)
  p.rod((1.21, 2.3, 1.74), (1.21, 5.36, 1.74), 0.056, 0.043, zinc, 6)
  p.cuboid((1.08, 5.3, 1.74), (0.54, 0.26, 0.25), pale)
  p.cuboid((0.786, 5.32, 1.74), (0.11, 0.21, 0.19), dark)
  for s in (-1, 1):
    p.rod((0.94 * s, -0.28, -3.43), (0.94 * s, 0.78, -3.43), 0.028, 0.028, zinc, 6)
    p.rod((0.94 * s, 0.78, -3.43), (0.94 * s, 1.61, -2.17), 0.028, 0.028, zinc, 6)
  return p, g, l


def turnoff():
  p = Part('Gate')
  p.cuboid((0, 0.13, 0), (0.44, 0.29, 10.75), cast)
  for s in (-1, 1):
    z = 4.83 * s
    p.cuboid((0, 1.64, z), (0.26, 3.73, 0.3), zinc)
    for d in (0.066, 2.26, 4.62):
      p.cuboid((0, 1.44, s * d), (0.11, 2.42, 0.12), zinc)
    for y in (0.28, 0.98, 2.56):
      p.cuboid((0, y, 2.31 * s), (0.106, 0.109, 4.55), zinc)
    p.rod((0, 0.27, 4.54 * s), (0, 2.51, 0.12 * s), 0.044, 0.044, dark, 6)
  for i in range(-18, 19):
    p.cuboid((0, 1.43, i * 0.25), (0.03, 2.22, 0.024), zinc)
  p.cuboid((-0.16, 1.49, 0), (0.142, 0.23, 9.66), pale)
  for j in range(6):
    p.cuboid((-0.168, 1.49, -3.84 + 1.56 * j), (0.161, 0.24, 0.75), red)
  p.cuboid((1.37, 1.56, -5.3), (0.73, 3.42, 0.81), 0x306C76)
  p.cuboid((1.37, 3.33, -5.3), (0.88, 0.13, 0.91), pale)
  return (p,)


def marker():
  p = Part('Stone')
  p.cuboid((0, -0.19, 0), (0.7, 0.91, 0.74), cast)
  p.cuboid((0, 1.37, 0), (0.34, 2.28, 0.33), 0x615C54)
  p.cuboid((0, 2.68, 0), (0.353, 0.364, 1.21), 0x645D52)
  p.cuboid((0, 3.06, 0), (0.327, 0.41, 0.344), 0x736B60)
  return (p,)


def components():
  yield frame(), (0, 0, -35)
  for i, name in enumerate(['Solar', 'Portal', 'Access']):
    yield bank(name), (0, 0, -24 + i * 10)
  yield control(), (0, 0, 0)
  yield charger(), (0, 0, 6)
  yield crossing(False), (-20, 0, -22)
  yield crossing(True), (-20, 0, -1)
  yield watch(), (-20, 0, 13)
  yield marker(), (-7, 0, 13)
  yield turnoff(), (-12, 0, 19)
  yield baffle(), (-4, 0, 19)
  yield lodgings(True), (21, 0, 23)
  yield lodgings(False), (5, 0, 23)
  yield trailer(), (-19, 0, 24)
  yield gazebo(), (-26, 0, 24)
  for i in range(3):
    yield visitor(i), (-7 + i * 1.5, 0, 19)


def exhibit(place):
  for i, name in enumerate(['Solar', 'Portal', 'Access']):
    place('Pier ' + name, 3, 0, -23 + 9.6 * i)
  place('Timepost TimingGlass LineLight', 18.34, 7.33, -21.33)
  place('Charger', 9.2, 0.08, -5)
  place('Postweg', -12.34, 0, -16.5)
  place('Inn Balcony', 16, 0, 13)
  place('Haus Attic', -0.34, 0, 13)
  place('Gazebo', -12.7, 0, 20.3)
  place('Caravan', -19, 0, 19.4)
  place('Post Screen TaskLight', -11, 0, 3.3)
  place('Gate', -3, 0, -3.9)
  place('Stone', -12, 0, 9)
  for i in range(5):
    place('Absorber', -6, 0, 8 + i * 3)
  for j, name in enumerate(['Reader', 'Watcher', 'Photographer']):
    place(name, -16 + j * 1.37, 0, 20.3)
  return (-78, -58, 37), (1, 0, 3.12)

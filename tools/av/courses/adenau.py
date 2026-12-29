"""Roadside inns and houses below the bridge, a ribbed sound barrier and spectators' camp."""

from eifel_farm import facade, roof, sash
from forms import Part
from t13 import cast, dark, night, pale, red, silver, soot, zinc

slate = 0x494956
ochre = 0xD5AB71


def lodgings(hotel):
  w, l, h, rise = (5.44, 10.46, 6.07, 4.1) if hotel else (4.15, 5.77, 5.16, 3.19)
  tone = ochre if hotel else 0xD9D7CD
  p = Part('Inn' if hotel else 'Haus')
  glow = Part('Balcony' if hotel else 'Attic')
  facade(p, w, l, h, rise, tone)
  roof(p, w, l, h, rise, slate if hotel else 0x68656A, 0.58)
  p.cuboid((0, -2.3, 0), (2 * w + 0.08, 4.77, 2 * l + 0.08), 0x726B60)
  p.cuboid((0.98, h + rise - 0.51, -l * 0.53), (0.81, 3.04, 0.76), 0x884C33)
  p.cuboid((0.98, h + rise + 1.01, -l * 0.53), (1.03, 0.18, 0.95), soot)
  for s in (-1, 1):
    for level, y in enumerate((1.53, h - 1.32)):
      for i, x in enumerate((-w * 0.61, 0, w * 0.61)):
        if not i and not level:
          continue
        sash(p, glow, (x, y, s * l), s, True, s > 0 and level == 1 and i == 1)
      n = 7 if hotel else 4
      for j in range(n):
        z = l * ((2 * j + 1) / n - 1)
        if level or j != n // 2:
          sash(
            p,
            glow,
            (w * s, y, z),
            s,
            False,
            (j * 7 + level * 3 + s) % 5 < 2,
            hotel and j in (0, n - 1),
          )
        else:
          p.cuboid((s * (w + 0.064), 1.61, z), (0.15, 2.47, 1.56), 0x544032)
          p.cuboid((s * (w + 0.145), 1.91, z), (0.033, 1.56, 1.19), 0x485160)
          p.cuboid((s * (w + 0.6), 2.93, z), (1.47, 0.16, 2.61), slate)
      if level == 1:
        sash(p, glow, (0, h + 0.97, s * l), s, True, False)
    p.rod(
      (s * (w + 0.47), h - 0.46, -l - 0.5),
      (s * (w + 0.47), h - 0.46, l + 0.5),
      0.098,
      0.1,
      slate,
      7,
    )
    for d in (-1, 1):
      p.rod(
        (s * (w + 0.17), 0.32, d * (l - 0.28)),
        (s * (w + 0.17), h - 0.2, d * (l - 0.28)),
        0.067,
        0.068,
        zinc,
        6,
      )
      x = s * (w - 1.29)
      z = l * d * 0.48
      length = 5.36 if hotel else 2.79
      p.cuboid((x * 0.52, h + 0.68, z), (abs(x) * 0.96, 1.95, length), dark)
      p.cuboid((x * 0.52, h + 1.74, z), (abs(x) + 0.26, 0.17, length + 0.26), slate)
      for i in range(3 if hotel else 2):
        pos = z + (i - (1 if hotel else 0.5)) * (1.56 if hotel else 1.27)
        part = glow if i == 1 and d > 0 else p
        p.cuboid((x + s * 0.034, h + 0.96, pos), (0.13, 1.19, 1.19), pale)
        part.cuboid(
          (x + s * 0.112, h + 0.97, pos), (0.027, 0.942, 0.91), night if part == glow else 0x45535B
        )
        p.cuboid((x + s * 0.142, h + 0.97, pos), (0.042, 0.95, 0.043), pale)
    if hotel:
      p.cuboid((s * (w + 0.91), 3.42, 0), (1.93, 0.23, 17.76), cast)
      for j in range(9):
        p.cuboid((s * (w + 1.79), 4.08, j * 2.17 - 8.68), (0.12, 1.16, 0.14), soot)
        if j % 2 == 0:
          p.cuboid((s * (w + 1.65), 1.7, j * 2.17 - 8.68), (0.28, 3.42, 0.32), dark)
      for y in (3.66, 3.84, 4.02, 4.2, 4.38, 4.57):
        p.cuboid((s * (w + 1.84), y, 0), (0.13, 0.139, 17.68), 0x603622 if y < 4.54 else 0x9A6A4A)
      for j in (-5.1, -1.9, 3.6):
        p.cuboid((s * (w + 1.08), 3.271, j), (0.19, 0.081, 1.48), 0xB0AA95)
  return p, glow


def baffle():
  p = Part('Absorber')
  p.cuboid((0.11, -0.65, 1.5), (0.24, 1.72, 3), cast)
  for j in range(5):
    y = 0.49 + j * 0.61
    p.cuboid((0.094, y, 1.5), (0.145, 0.616, 3), 0xA2A9AB, 1 - 0.08 * (j % 2))
    p.cuboid((-0.017, y - 0.277, 1.51), (0.095, 0.062, 2.96), zinc)
  p.cuboid((0.09, 3.26, 1.5), (0.286, 0.165, 3), silver)
  p.cuboid((-0.018, 1.57, 0.061), (0.182, 3.61, 0.121), dark)
  for j in (0.46, 2.81):
    p.rod((-0.13, j, 0.061), (-0.08, j, 0.061), 0.035, 0.033, silver, 6, caps=True)
  return (p,)


def trailer():
  p = Part('Caravan')
  p.cuboid((0, 0.54, 0), (2.07, 0.24, 4.7), soot)
  p.cuboid((0, 1.53, 0), (2.28, 1.89, 5.12), pale)
  p.cuboid((0, 2.53, 0), (2.29, 0.22, 4.98), silver)
  p.cuboid((0, 2.68, 0.41), (0.81, 0.23, 0.81), zinc)
  for s in (-1, 1):
    p.rod((1.23 * s, 0.316, 0.4), (0.99 * s, 0.316, 0.4), 0.318, 0.318, soot, 12, caps=True)
    p.rod((1.242 * s, 0.316, 0.4), (1.23 * s, 0.316, 0.4), 0.189, 0.192, silver, 10, caps=True)
    for z in (-1.6, -0.4, 0.8, 1.91):
      p.cuboid((s * 1.166, 1.78, z), (0.071, 0.78, 0.86), zinc)
      p.cuboid((s * 1.204, 1.78, z), (0.022, 0.684, 0.76), 0x48575C)
    p.cuboid((s * 1.146, 1.14, 0), (0.042, 0.15, 5.07), 0x42737A)
    p.cuboid((0, 1.79, 2.57 * s), (1.797, 0.83, 0.05), dark)
    p.cuboid((s * 0.84, 0.83, 2.589), (0.314, 0.18, 0.11), red)
    p.rod((s, 0.52, -2.12), (0, 0.47, -3.9), 0.075, 0.075, zinc)
    p.rod((s * 0.89, 0.54, 2.18), (s * 0.93, -0.64, 2.34), 0.037, 0.04, soot)
  return (p,)


def gazebo():
  p = Part('Gazebo')
  for s in (-1, 1):
    a = 2.41 * s
    p.plate(
      (a, 2.39, -2.41),
      (a, 2.39, 2.41),
      (0, 3.72, 0.11),
      (0, 3.72, -0.11),
      0xD4DEE1,
      [0.94, 0.87, 1.21, 1.2],
    )
    p.face([(-2.41, 2.39, a), (2.41, 2.39, a), (0, 3.72, 0.11 * s)], 0xB0C4D2)
    p.cuboid((a, 2.25, 0), (0.067, 0.32, 4.86), pale)
    p.cuboid((0, 2.25, a), (4.86, 0.32, 0.067), pale)
    for q in (-1, 1):
      p.rod((s * 2.35, -0.71, q * 2.35), (s * 2.35, 2.38, q * 2.35), 0.048, 0.045, zinc, 6)
  return (p,)

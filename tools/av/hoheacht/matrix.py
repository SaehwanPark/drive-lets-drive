"""Lamps sunk into the leading shoulders, immediately outboard of the bonnet."""

from math import cos, sin, tau

from kit import material, mount
from meuspath.form import boxpath, centre, molded, outer, run, seam, skin, tint

from .surface import panel, sides


def headlights(apertures, p, m):
  cover = tint(material('ClearPMMA', 0x9EBAD4, 0.088, 0.28), 0.164)
  shade = material('ProjectorCan', 0x202433, 0.219, 0.534)
  iris = material('LensDepth', 0x324566, 0.122, 0.326)

  def assembly(s, j):
    socket = mount('Matrix' + j, parent=p)
    edge = apertures[j]
    center = panel(s, 0.551, -1767)

    def face(k, d, preserve=1):
      ring = []
      for a in edge:
        x, y, z = outer(center, a, k)
        ring.append(
          (x + s * d * 0.21, center[1] + (y - center[1]) * preserve + d * 0.88, z - d * 0.45)
        )
      return ring

    # The lid curves in both axes. The trim follows it until the black,
    # deeper reflector tub takes over underneath the clear shell.
    seam('LensSeal' + j, edge + [edge[0]], 4.5, m['seal'], socket)
    skin(
      'LightBead' + j,
      [edge, face(0.996, 5), face(0.979, 9), face(0.934, 12), face(0.914, 10)],
      m['gloss'],
      socket,
      wrap=True,
      flip=s < 0,
    )
    skin(
      'OpticSeat' + j,
      [face(0.93, 7), face(0.912, 11), face(0.906, 10), face(0.897, 7)],
      m['dark'],
      socket,
      wrap=True,
      flip=s < 0,
    )
    cup = face(0.787, -96, 0.64)
    skin(
      'Shroud' + j,
      [face(0.908, 9), face(0.892, -8), face(0.812, -58, 0.8), cup],
      shade,
      socket,
      wrap=True,
      flip=s < 0,
    )
    molded('LightBase' + j, [cup, face(0.774, -99, 0.64)], m['deep'], socket)
    skin(
      'LightBubble' + j,
      [face(t, 11 + 30 * (1 - t * t)) for t in run(0.934, 0.038, 12)],
      cover,
      socket,
      wrap=True,
      flip=s < 0,
    )
    molded('Crystal' + j, [face(0.039, 40.9), face(0.039, 40.1)], cover, socket)

    # Offset optical axes into the deep end of the rising headlamp.
    def point(x, h, travel):
      return (
        center[0] + s * (x + 0.06 * h + 0.11 * travel),
        center[1] - 36 + h + 0.213 * travel,
        center[2] + 23 + h * 0.18 - travel,
      )

    def reflector(name, profile, mat, spd=40):
      rings = [
        [point(r * cos(t), r * sin(t), d) for t in run(0, tau, spd)[:-1]] for r, d in profile
      ]
      return molded(name, rings, mat, socket)

    reflector(
      'MatrixFrame' + j, [(40, -78), (56, -70), (58, -43), (54, 10), (49, 17), (44, 20)], m['gloss']
    )
    reflector('Polymer' + j, [(44, 12), (51, 16), (49, 22), (45, 24), (34, 23)], m['gun'])
    reflector('Iris' + j, [(41, 18), (45, 22), (45, 26), (37, 28), (29, 27)], iris)
    centre(
      reflector(
        'Head_' + j, [(34, 24), (34, 29), (30, 33), (21, 37), (9, 39), (3, 39.4)], m['head']
      )
    )
    for i, h in enumerate((58, -58)):
      rings = [[point(a, b, d) for a, b in boxpath(0, h, 40, 12, 6, steps=3)] for d in (-39, -13)]
      molded('Cutoff' + j + str(i), rings, m['black'], socket)
      for v in (-1, 1):
        name = f'{j}{i}_{v}'

        def diodes(w, h0, z, v=v, h=h):
          return [point(x, y, z) for x, y in boxpath(v * 57, h * 0.77, w, h0, 3, steps=3)]

        molded(
          'Collimator' + name,
          [diodes(15, 11, -52), diodes(14, 12, 1), diodes(10, 8, 9)],
          m['rim'],
          socket,
        )
        molded('Daylight' + name, [diodes(9, 6, 8), diodes(9, 5, 11)], m['head'], socket)
    for i in range(15):
      w = i / 14 - 0.5
      pts = [point(122 * w, -75 - 0.045 * r, 61 + r) for r in (0, 38 - 67 * w * w)]
      seam('Fresnel' + j + str(i), pts, 0.93, m['dark'], socket)

  for s, k in sides():
    assembly(s, k)

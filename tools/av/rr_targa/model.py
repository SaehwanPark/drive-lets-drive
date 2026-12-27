"""Open cabin with a continuous silver hoop and curved quarter glass."""

from math import tau, pi, sin, cos
from importlib import import_module
from running import running, blade
from kit import material, block, sheet, rail
from arches import HANDS, focus, projector
from street import lens, registration
from surface import steps, mix


def cast(key, h, hub, r, w, m):
  for j in range(10):
    blade(
      'Ray' + key + str(j),
      tau * (j + 0.07) / 10,
      h,
      [
        (0.047, 0.073, 0.026, 0.027, 0),
        (0.089, 0.082, 0.03, 0.031, 0.003),
        (0.167, 0.094, 0.024, 0.027, 0.004),
        (r, 0.077, 0.018, 0.016, 0),
      ],
      m['disc'],
      hub,
      0.004,
    )


def opening(p, m, z, width, crown, rise, spread):
  # A brushed hoop is swept along the same arc as the leading edge of
  # the rear pane. The glass reaches the belt line without a C pillar.
  def arch(h, t, v, dy=0):
    a = t * pi * 0.5
    return (
      h * (0.753 + dy) * sin(a) ** 1.09,
      0.794 + (crown - 0.794 + dy) * cos(a) ** 0.59,
      z + width * v + 0.068 * cos(a) ** 2,
    )

  for h, k in HANDS:

    def screen(u, v):
      return (
        h * (0.747 - 0.182 * v) * u,
        0.762 + rise * (v * (1.32 - 0.32 * v)) - 0.047 * u**3,
        -0.867 + 0.624 * v + 0.127 * u**2 * (1 - v),
      )

    glass = [[screen(u, v) for u in steps(32)] for v in steps(24)]
    sheet('Windshield' + k, glass, m['glass'], p, flip=h > 0)
    rail('Header' + k, glass[-1], 0.033, m['seal'], p, steps=18)
    rail('Pillar' + k, [row[-1] for row in glass], 0.041, m['coat'], p, steps=18)
    rail('Rubber' + k, glass[0], 0.011, m['seal'], p)
    for j, (v0, v1, kind) in enumerate([(-0.195, 0, 'gasket'), (0, 1, 'bar'), (1, 1.08, 'seal')]):
      rolls = [[arch(h, t, v) for t in steps(52)] for v in steps(8, v0, v1)]
      sheet('Hoop' + k + str(j), rolls, m[kind], p, flip=h > 0)
      sheet(
        'HoopBack' + k + str(j),
        [[arch(h, t, v, -0.025) for t in steps(52)] for v in steps(8, v0, v1)],
        m['seal'],
        p,
        flip=h < 0,
      )
      rail('Piping' + k + str(j), rolls[0], 0.014 if not j else 0.005, m['seal'], p)
    for j in range(3):
      rail(
        'Slot' + k + str(j),
        [arch(h, t, 0.209 + 0.117 * j, 0.003) for t in steps(20, 0.632, 0.831)],
        0.005,
        m['gasket'],
        p,
      )

    def quarter(u, v):
      x, y, a = arch(h, u, 1.074)
      edge = 1.581 - spread * u**2.6
      return (
        x * (1 - 0.049 * v),
        mix(y, 0.844 - 0.051 * u**2, v) + 0.043 * sin(v * pi) * (1 - u),
        mix(a, edge, v),
      )

    shield = [[quarter(u, v) for u in steps(52)] for v in steps(44)]
    sheet('Panorama' + k, shield, m['glass'], p, flip=h > 0)
    rail('WindowBase' + k, shield[-1], 0.014, m['seal'], p)
    rail('WindowFoot' + k, [row[-1] for row in shield], 0.013, m['seal'], p)
    block('Cap' + k, (h * 0.71, 0.803, z + 0.11), (0.131, 0.084, 0.323), m['bar'], p, 0.031)
  block('RearPanel', (0, 0.504, 0.774), (1.526, 0.575, 0.104), m['liner'], p, 0.028)
  block('Footwell', (0, 0.492, -0.682), (1.53, 0.554, 0.126), m['seat'], p, 0.028)
  block('FloorLiner', (0, 0.239, 0.04), (1.513, 0.057, 1.488), m['liner'], p, 0.021)


def assemble(spec, root, body, p, m, variant):
  m.update(
    mould=True,
    closure=True,
    opening=(-0.726, 0.771, 0.725),
    bar=material('Brushed', 0xB5B7B9, 0.277, 0.53),
    sand=material('Linen', 0xD3AF84, 0.67),
  )
  running(spec, root, m, cast, (20, 20), studs=5, brakes=(0.17, 0.165))
  if variant in ('arch', 'bay'):
    panel, deck, f = import_module('rr_targa.' + variant).shape(spec, p, m)
    for h, k in HANDS:
      projector(p, m, h, k, (0.599, 0.639, -2.051), 0.113, 0.147, 0.81, 0.39)
      lens('Signal_F' + k, p, f, -1, 0.588 * h, 0.45, 0.156, 0.021, m['signal'])
      lens('Basket' + k, p, f, -1, 0.593 * h, 0.315, 0.176, 0.106, m['gasket'])
      lens('Brake_' + k, p, f, 1, 0.602 * h, 0.667, 0.219, 0.039, m['stop'], skew=0.026 * h)
      lens('Signal_R' + k, p, f, 1, 0.612 * h, 0.638, 0.128, 0.013, m['signal'], skew=0.017 * h, lift=0.011)
      block('Seat' + k, (h * 0.343, 0.701, 0.306), (0.494, 0.687, 0.134), m['sand'], p, 0.06, (-0.18, 0, 0))
      block('Headrest' + k, (h * 0.343, 1.051, 0.381), (0.276, 0.224, 0.127), m['sand'], p, 0.055)
    lens('Band', p, f, 1, 0, 0.696, 0.488, 0.012, m['lacquer'])
    registration(p, m, 2.149, 0.433)
  else:
    from .finish import complete

    if variant in ('ramp', 'fold'):
      from street import overhang

      complete(spec, body, p, m, 'lift')
      overhang(spec, p, variant == 'ramp')
    else:
      complete(spec, body, p, m, variant)
  focus(p)

"""Welded ledge, lower body strake and inside of the passenger aperture."""

from kit import rail, sheet
from profiles import closed, mix, samples

from .press import front, leading, radius, rear, trailing, width


def ledge(parent, m, s, k):
  rows, lip = [], []
  for t in samples(0, 1, 58):

    def shape(y, dx, t=t):
      run = radius + (0.33 - y) / 6.8
      z = mix(front + run, rear - run, t)
      return s * (width(y, z) + dx), y, z

    row = [
      shape(0.283, -0.058),
      shape(0.289, -0.015),
      shape(0.283, 0.001),
      shape(0.269, 0.003),
      shape(0.199, 0.007),
      shape(0.18, 0.003),
      shape(0.17, -0.011),
      shape(0.165, -0.068),
    ]
    rows.append(row)
    lip.append(shape(0.283, 0.002))
  closed('Strake' + k, rows, m['coat'], parent)
  rail('BlackBreak' + k, lip, 0.00246, m['gasket'], parent, steps=7)
  sheet(
    'Step' + k,
    [[(x, y, z), (x - s * 0.171, 0.278, z)] for x, y, z in lip],
    m['coat'],
    parent,
    flip=s < 0,
  )
  rail(
    'Scuff' + k,
    [(s * 0.744, 0.29, z) for z in samples(leading(0.284) + 0.04, trailing(0.284) - 0.04, 30)],
    0.009,
    m['seal'],
    parent,
  )
  rail(
    'Rail' + k,
    [(s * 0.739, 0.291, z) for z in samples(leading(0.284) + 0.04, trailing(0.284) - 0.04, 30)],
    0.002,
    m['rubber'],
    parent,
  )

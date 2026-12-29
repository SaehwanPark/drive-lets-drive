"""Eifel verge. Twisted smooth-bark leaders, spruce skirts and stool regrowth."""

from math import cos, sin, tau
from random import Random

from forms import Part


def point(base, angle, r, h):
  x, y, z = base
  return x + r * cos(angle), y + h, z + r * sin(angle)


def root(p, random, at, color):
  # A low flare and six buttresses, embedded below the sloping ground.
  for j in range(6):
    a = j * tau / 6
    k = point(at, a, 0.62, random.uniform(0.012, 0.29))
    p.rod(point(at, a, 0.1, 0.71), k, 0.19, 0.14, color, 6)
    p.rod(k, point(at, a + 0.32, random.uniform(1.34, 2.08), -0.74), 0.14, 0.058, color, 6)
  p.rod(point(at, 0, 0, -1.45), point(at, 0, 0, 0.71), 0.64, 0.315, color, 9)


def broad():
  p, c = Part('Leader'), Part('Beech')
  rng = Random(423)
  bark = 0x73695D
  root(p, rng, (0, 0, 0), bark)
  start = (0, 0.45, 0)
  # Fork above eye height. Keep the trunk visible from the road.
  fork = (-0.31, 4.31, 0.12)
  p.rod(start, fork, 0.344, 0.27, bark, 10, caps=True)
  for j in range(4):
    angle = tau * j / 4 + 0.28
    base = fork
    w = 0.219 if j == 0 else 0.155
    for i in range(5):
      u = angle + rng.uniform(-0.48, 0.48)
      tip = point(
        base,
        u,
        rng.uniform(0.09, 0.32) if j == 0 else rng.uniform(0.46, 0.74),
        rng.uniform(2.12, 2.86) if j == 0 else rng.uniform(1.62, 2.23),
      )
      p.rod(base, tip, w, w * 0.74, bark, 7, caps=True)
      w *= 0.74
      for k in range(2):
        phi = u + (-1 if k == 0 else 1) * rng.uniform(0.63, 1.41)
        step = rng.uniform(0.48, 1.49)
        elbow = point(base, phi, step, rng.uniform(0.72, 1.95))
        p.rod(base, elbow, 0.081 - 0.007 * i, 0.034, 0x594B3B, 5)
        for n in range(3):
          turn = phi + (n - 1) * 0.76
          end = point(elbow, turn, rng.uniform(0.84, 1.97), rng.uniform(-0.42, 1.13))
          p.rod(elbow, end, 0.036, 0.012, 0x514635, 4)
          for a in (0, 1):
            bud = point(
              end,
              turn + rng.uniform(-0.62, 0.62),
              rng.uniform(0.74, 1.41),
              rng.uniform(-1.22, 1.07),
            )
            hue = [0x9DB960, 0x99A64B, 0x769450, 0x87A350][(j + k + i + n) % 4]
            shade = (0.52 + 0.172 * i) * rng.uniform(0.73, 1.21)
            c.spray(
              elbow, bud, rng.uniform(2.02, 3.31), hue, a * 1.49 + rng.uniform(-0.42, 0.49), shade
            )
      base = tip
  return p, c


def conifer():
  p, c = Part('Spire'), Part('Bough')
  rng = Random(3230)
  wood = 0x5F4939
  root(p, rng, (0, 0, 0), wood)
  p.rod((0, 0.34, 0), (0.25, 20.88, -0.13), 0.336, 0.036, wood, 9, caps=True)
  for i in range(71):
    t = i / 71
    angle = 2.39996 * i
    base = (0.25 * t, 3.41 + 17.42 * t, -0.13 * t)
    extent = rng.uniform(2.72, 4.11) * (1 - t) ** 0.64 + 0.14
    sag = 0.21 - (1 - t) * rng.uniform(0.57, 1.53)
    elbow = point(base, angle, extent * 0.57, sag * 0.86)
    end = point(base, angle, extent, sag + 0.41)
    p.rod(base, elbow, 0.075 - 0.049 * t, 0.047 - 0.034 * t, wood, 5)
    p.rod(elbow, end, 0.054 - 0.034 * t, 0.007, wood, 4)
    hue = [0x617958, 0x4C7163, 0x4A6655, 0x6A8058][i % 4]
    for j in range(3):
      psi = angle + (j - 1) * 0.41
      tip = point(base, psi, extent + rng.uniform(0.2, 0.81), sag + rng.uniform(-0.36, 0.46))
      c.spray(base, tip, extent * 0.52 + 0.63, hue, rng.uniform(-0.61, 0.53), 0.63 + t * 0.63)
      c.spray(
        elbow,
        point(tip, psi, 0.083, -1.23 + t),
        extent * 0.51 + 0.26,
        hue,
        rng.uniform(0.76, 1.94),
        0.52 + t * 0.47,
      )
  return p, c


def coppice():
  p, c = Part('Stool'), Part('Hedge')
  rng = Random(781)
  for i in range(18):
    a = i * 2.4
    foot = point((0, -0.47, 0), a, 0.36, 0)
    branch = point(foot, a, rng.uniform(0.23, 1.24), rng.uniform(1.19, 2.18))
    p.rod(foot, branch, 0.063, 0.018, 0x66503B, 5)
    for _ in range(4):
      tip = point(
        branch, a + rng.uniform(-1.7, 1.7), rng.uniform(0.78, 1.53), rng.uniform(0.12, 1.82)
      )
      c.spray(branch, tip, 1.82, 0x93A659, rng.uniform(-1.39, 1.45), rng.uniform(0.51, 1.15))
  return p, c

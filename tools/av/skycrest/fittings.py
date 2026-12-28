"""Small turned metalwork and simple swept sections in vehicle coordinates."""

from math import cos, sin, tau

from mathutils import Vector
from metal import patch
from stations import span


def turn(name, center, axis, profile, group, finish, divisions=28):
  z = Vector(axis).normalized()
  u = z.orthogonal().normalized()
  v = z.cross(u)
  rays = [u * cos(a) + v * sin(a) for a in span(0, tau, divisions)[:-1]]
  rows = [[Vector(center) + ray * r + z * d for ray in rays] for r, d in profile]
  j = len(profile) // 2
  r, d = profile[j - 1]
  r1, d1 = profile[min(len(profile) - 1, j + 1)]
  normal = rays[len(rays) // 2] * (d1 - d) - z * (r1 - r)
  return patch(name, rows, normal, group, finish, wrap=True)


def fastener(name, center, axis, group, radius=6):
  turn(
    name,
    center,
    axis,
    [(radius, -1), (radius, 1), (radius - 0.9, 2), (0.15, 2.2)],
    group,
    "Brushed",
    16,
  )
  turn(
    name + " recess",
    center,
    axis,
    [(radius * 0.37, 1.98), (radius * 0.37, 2.44), (0.08, 2.4)],
    group,
    "Backing",
    6,
  )


def strip(name, points, normals, profile, group, finish, *, loop=False):
  """Sweep an asymmetric seal. Coordinates are across, then away from the host."""
  import numpy as np
  from metal import normalized

  p = np.asarray(points)
  tangent = np.roll(p, -1, axis=0) - np.roll(p, 1, axis=0) if loop else np.gradient(p, axis=0)
  across = normalized(np.cross(normals, tangent))
  out = normalized(np.cross(tangent, across))
  rows = [p + u * across + v * out for u, v in profile]
  mid = len(profile) // 2
  normal = (profile[mid + 1][0] - profile[mid - 1][0]) * out[len(points) // 2]
  normal -= (profile[mid + 1][1] - profile[mid - 1][1]) * across[len(points) // 2]
  return patch(name, rows, normal, group, finish, wrap=loop)

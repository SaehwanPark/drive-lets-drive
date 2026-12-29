"""Reproject the piston rods when sweeping the saved linkage in Blender."""

from math import atan2

from fit import bvh, poly
from mathutils import Matrix


def linkage(objects, pivot):
  links = []
  omit = set()
  for k in ('L', 'R'):
    rod, joint = objects['RamRod' + k], objects['PushJoint' + k]
    assert rod.parent.parent == pivot.parent and joint.parent == pivot
    origin = rod.matrix_world.translation
    lever = joint.matrix_world.translation - pivot.matrix_world.translation
    points, faces, names = poly(rod.children_recursive)
    gap, reach = rod['endClearance'], rod['reach']
    assert abs((origin - joint.matrix_world.translation).length - reach) < 1e-6
    assert abs(max(origin.y - v.y for v in points) - (reach - gap)) < 1e-6
    omit.update(rod.children_recursive)
    links.append((origin, lever, [v - origin for v in points], faces, names, gap, reach))

  def check(delta, origin, fixed, stationary, foil, names):
    problems = []
    for base, lever, points, faces, rods, gap, reach in links:
      step = delta @ lever + origin - base
      assert abs(step.x) < 1e-6 and step.y < 0
      rotation = Matrix.Rotation(-atan2(step.z, -step.y), 3, 'X')
      scale = Matrix.Diagonal((1, (step.length - gap) / (reach - gap), 1))
      # Blender -Y is longitudinal +Z in the renderer.
      transform = rotation @ scale
      bright = bvh([base + transform @ v for v in points], faces)
      for shell, parts in ((fixed, stationary), (foil, names)):
        problems.extend(parts[a] + ' / ' + rods[b] for a, b in shell.overlap(bright))
    return problems

  return omit, check

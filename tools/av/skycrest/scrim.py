"""A neutral wraparound diffusion scrim for the N210 lighting comparison.

Keep the strip-lit booth for detecting kinks. Here also check how coated
metal and two interfaces of glass look under broad illumination. All
surfaces, framing, exposure and color management stay fixed.
"""

from math import cos, sin, tau

import bpy
from metal import finish, mesh
from stations import MID, span


def backdrop():
  world = bpy.data.worlds.new("White diffusion")
  bpy.context.scene.world = world
  world.use_nodes = True
  tree = world.node_tree
  tree.nodes.clear()

  def node(kind, x):
    p = tree.nodes.new(kind)
    p.location = (x, 10)
    return p

  direction = node("ShaderNodeTexCoord", -930)
  xyz = node("ShaderNodeSeparateXYZ", -685)
  level = node("ShaderNodeMapRange", -405)
  level.inputs["From Min"].default_value = -1
  level.inputs["From Max"].default_value = 1
  horizon = node("ShaderNodeValToRGB", -114)
  ramp = horizon.color_ramp
  ramp.interpolation = "EASE"
  ramp.elements.remove(ramp.elements[1])
  # Standing black cloth, grey lower and upper cycloramas and the roof.
  levels = [
    (0, 0.054),
    (0.474, 0.072),
    (0.51, 0.147),
    (0.561, 0.653),
    (0.619, 1.07),
    (0.68, 0.795),
    (0.764, 0.864),
    (0.858, 0.815),
    (1, 0.695),
  ]
  for index, (position, value) in enumerate(levels):
    e = ramp.elements.new(position) if index else ramp.elements[0]
    e.color = (value, value, value, 1)
  sky = node("ShaderNodeBackground", 275)
  output = node("ShaderNodeOutputWorld", 559)
  for a, b in [
    (direction.outputs["Generated"], xyz.inputs[0]),
    (xyz.outputs["Z"], level.inputs[0]),
    (level.outputs[0], horizon.inputs[0]),
    (horizon.outputs[0], sky.inputs[0]),
    (sky.outputs[0], output.inputs[0]),
  ]:
    tree.links.new(a, b)


def ground():
  # Matte dais and a wide seamless sweep. The same material is seen by
  # the camera, indirect rays, reflections and through every sheet of glass.
  mat = finish("Cyclorama", (0.81, 0.81, 0.81), 0, 0.8)
  tree = mat.node_tree
  uv = tree.nodes.new("ShaderNodeTexCoord")
  radius = tree.nodes.new("ShaderNodeVectorMath")
  radius.operation = "LENGTH"
  falloff = tree.nodes.new("ShaderNodeMapRange")
  falloff.interpolation_type = "SMOOTHSTEP"
  for i, value in enumerate((1.49, 3.3, 0.244, 0.107), 1):
    falloff.inputs[i].default_value = value
  tree.links.new(uv.outputs["Object"], radius.inputs[0])
  tree.links.new(radius.outputs["Value"], falloff.inputs[0])
  tree.links.new(falloff.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
  mesh(
    "Sweep",
    [(52000 * cos(a), 0, MID + 52000 * sin(a)) for a in span(0, tau, 104)[:-1]],
    [tuple(range(103, -1, -1))],
    "Studio",
    "Cyclorama",
    smooth=False,
  )


def setup(softbox):
  backdrop()
  ground()
  softbox("Overhead sail", (0, 1.4, 4.7), (0, 0, -0.89), 158, (8.4, 5.8))
  softbox("Cove", (-4.27, 1.1, 2.28), (0, 0, 0.27), 235, (7.9, 2.11))
  softbox("Behind screen", (3.3, -2.1, 3.12), (0, 0, -0.15), 142, (5.9, 3.6))
  softbox("Bounce card", (0.91, 5.14, 0.34), (0, 0, -0.82), 78, (3.85, 1.89))

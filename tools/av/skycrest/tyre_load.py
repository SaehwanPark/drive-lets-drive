"""Flatten the resting contact patch in the bearing frame, never in spinning coordinates."""

import bpy
from wheel_frame import RADIUS


def deform():
  g = bpy.data.node_groups.new("Static load on 225 section", "GeometryNodeTree")
  g.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
  origin = g.interface.new_socket(name="Bearing", in_out="INPUT", socket_type="NodeSocketObject")
  g.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

  def node(kind, x, y, inputs=()):
    n = g.nodes.new(kind)
    n.location = (x * 198, y * 182)
    for key, value in inputs:
      if isinstance(value, bpy.types.NodeSocket):
        g.links.new(value, n.inputs[key])
      else:
        n.inputs[key].default_value = value
    return n

  def calc(op, u, v, layer, row):
    n = node("ShaderNodeMath", layer, row, [(0, u), (1, v)])
    n.operation = op
    return n.outputs[0]

  def fade(value, lo, hi, row):
    n = node("ShaderNodeMapRange", 5, row, [(0, value), (1, lo), (2, hi), (3, 1), (4, 0)])
    n.interpolation_type = "SMOOTHSTEP"
    return n.outputs[0]

  source = node("NodeGroupInput", -3, 2)
  rel = node("GeometryNodeObjectInfo", -2, 1, [(0, source.outputs["Bearing"])])
  rel.transform_space = "RELATIVE"
  mat = rel.outputs["Transform"]
  inv = node("FunctionNodeInvertMatrix", -1, 1, [(0, mat)]).outputs[0]
  pos = node("GeometryNodeInputPosition", -1, 2).outputs[0]
  bearing = node("FunctionNodeTransformPoint", 0, 2, [(0, pos), (1, inv)]).outputs[0]
  x, y, z = node("ShaderNodeSeparateXYZ", 1, 2, [(0, bearing)]).outputs
  # Straighten a 70 mm centre strip. Keep the recessed tread voids open and
  # blend back to full curvature over the shoulder and contact patch ends.
  width = calc("MULTIPLY", x, x, 2, 3)
  length = calc("MULTIPLY", y, y, 2, 1.5)
  transverse = calc("MULTIPLY", width, 0.22, 3, 3)
  longitudinal = calc("MULTIPLY", length, 1.61, 3, 1.5)
  gap = calc("ADD", z, RADIUS / 1000, 3, 0)
  press = calc("ADD", transverse, longitudinal, 4, 2.5)
  limit = calc("MINIMUM", press, gap, 5, 2.5)
  along = calc("ABSOLUTE", y, 0, 4, 0.6)
  weight = calc("MULTIPLY", fade(along, 0.035, 0.151, 0.6), fade(z, -0.302, -0.219, -1.5), 6, 0)
  moved = calc("SUBTRACT", z, calc("MULTIPLY", weight, limit, 7, 1.5), 8, 2)
  result = node("ShaderNodeCombineXYZ", 9, 2, [(0, x), (1, y), (2, moved)]).outputs[0]
  local = node("FunctionNodeTransformPoint", 10, 2, [(0, result), (1, mat)]).outputs[0]
  surface = node(
    "GeometryNodeSetPosition", 11, 3, [(0, source.outputs["Geometry"]), ("Position", local)]
  )
  node("NodeGroupOutput", 12, 3, [(0, surface.outputs[0])])
  return g, origin.identifier


def attach(bearing, part, rig):
  modifier = part.modifiers.new("Grounded", "NODES")
  modifier.node_group = rig[0]
  modifier.properties.inputs[rig[1]]["value"] = bearing

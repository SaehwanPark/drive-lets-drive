"""First-party finishes. Keep the metre-scale texture bases local to each part."""

from metal import finish


def grain(material, frequency, amplitude, roughness_delta, detail=2.1):
  """Micro-normal relief; amplitude is in micrometres, frequency in cycles per m."""
  tree = material.node_tree
  nodes = tree.nodes
  inputs = nodes["Principled BSDF"].inputs
  r = inputs["Roughness"].default_value
  uv = nodes.new("ShaderNodeTexCoord")
  uv.location = (-1090, -350)
  noise = nodes.new("ShaderNodeTexNoise")
  noise.location = (-860, -350)
  noise.inputs["Scale"].default_value = frequency
  noise.inputs["Detail"].default_value = detail
  noise.inputs["Roughness"].default_value = 0.62
  tree.links.new(uv.outputs["Object"], noise.inputs["Vector"])
  rough = nodes.new("ShaderNodeMapRange")
  rough.location = (-557, -150)
  for name, value in (
    ("From Min", 0.24),
    ("From Max", 0.76),
    ("To Min", r - roughness_delta),
    ("To Max", r + roughness_delta),
  ):
    rough.inputs[name].default_value = value
  tree.links.new(noise.outputs["Fac"], rough.inputs[0])
  tree.links.new(rough.outputs[0], inputs["Roughness"])
  normal = nodes.new("ShaderNodeBump")
  normal.location = (-551, -539)
  normal.inputs["Distance"].default_value = amplitude * 1e-6
  normal.inputs["Strength"].default_value = 0.76
  tree.links.new(noise.outputs["Fac"], normal.inputs["Height"])
  tree.links.new(normal.outputs[0], inputs["Normal"])
  material["roughness"] = r
  return material


def rubber(name, rgb, roughness, specular, frequency, amplitude):
  mat = finish(name, rgb, 0, roughness)
  mat.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = specular
  grain(mat, frequency, amplitude, 0.115, 3.5)
  return mat


def running_gear():
  grain(finish("Pewter", (0.191, 0.178, 0.152), 0.762, 0.318, 0.29), 1560, 9.5, 0.042)
  finish("Bright nickel", (0.496, 0.489, 0.464), 0.946, 0.167, 0.21)
  finish("Zinc", (0.548, 0.521, 0.467), 0.79, 0.294)
  grain(finish("Hub iron", (0.048, 0.044, 0.041), 0.53, 0.521), 460, 76, 0.077)
  finish("Badge enamel", (0.011, 0.011, 0.012), 0.21, 0.265, 0.58)
  rubber("Seal rubber", (0.009, 0.009, 0.0088), 0.52, 0.255, 918, 39)
  grain(finish("Rotating steel", (0.193, 0.186, 0.162), 0.79, 0.369), 760, 14, 0.051)
  grain(finish("Coated alloy", (0.054, 0.049, 0.048), 0.52, 0.391, 0.12), 872, 107, 0.072)
  grain(finish("Grained steel", (0.029, 0.028, 0.028), 0.48, 0.434), 482, 51, 0.06)
  finish("Carbon", (0.025, 0.021, 0.019), 0.1, 0.74)
  finish("Passivated", (0.194, 0.152, 0.088), 0.71, 0.446)
  rubber("Sidewall", (0.0096, 0.0096, 0.0095), 0.483, 0.274, 680, 56)
  rubber("Road rubber", (0.0156, 0.0153, 0.0151), 0.723, 0.228, 357, 236)
  rubber("Emboss", (0.0091, 0.0091, 0.0091), 0.423, 0.244, 960, 44)

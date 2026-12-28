"""Replace the inspection swatches according to the material of each real part."""

import bpy
from finishes import grain, rubber
from metal import finish


def lacquer():
  # Gun metallic base under a smoother clear film. The small metallic grains
  # change the base lobe, not the silhouette of the second reflection.
  mat = finish("Paint", (0.056, 0.061, 0.069), 0.733, 0.247, 0.88)
  grain(mat, 2800, 2.2, 0.039)
  tree = mat.node_tree
  shader = tree.nodes["Principled BSDF"]
  shader.inputs["Coat Roughness"].default_value = 0.119
  shader.inputs["Coat IOR"].default_value = 1.478
  # Very low amplitude orange peel in the clear layer.
  noise = tree.nodes.new("ShaderNodeTexNoise")
  noise.location = (-861, -912)
  noise.inputs["Scale"].default_value = 262
  noise.inputs["Detail"].default_value = 2.9
  uv = next(n for n in tree.nodes if n.type == "TEX_COORD")
  tree.links.new(uv.outputs["Object"], noise.inputs["Vector"])
  coat = tree.nodes.new("ShaderNodeBump")
  coat.location = (-335, -965)
  coat.inputs["Distance"].default_value = 0.0000047
  tree.links.new(noise.outputs["Fac"], coat.inputs["Height"])
  tree.links.new(coat.outputs[0], shader.inputs["Coat Normal"])


def swatches():
  lacquer()
  rubber("Weather seal", (0.007, 0.0074, 0.0081), 0.421, 0.253, 940, 18)
  rubber("Wheel arch", (0.0068, 0.0065, 0.0063), 0.68, 0.152, 530, 103)
  rubber("Ground", (0.012, 0.0118, 0.0116), 0.72, 0.135, 680, 142)
  grain(finish("Graphite", (0.024, 0.025, 0.03), 0.294, 0.315, 0.142), 1730, 13, 0.063)
  grain(finish("Urethane", (0.029, 0.032, 0.036), 0.153, 0.441, 0.136), 853, 39, 0.072)
  grain(finish("Intake", (0.005, 0.005, 0.0051), 0.071, 0.536), 638, 41, 0.073)
  grain(finish("Plenum", (0.009, 0.0094, 0.0107), 0.07, 0.382), 979, 22, 0.079)
  grain(finish("Zinc spray", (0.081, 0.079, 0.075), 0.724, 0.489), 449, 49, 0.054)
  finish("Grille", (0.012, 0.012, 0.014), 0.116, 0.297, 0.14)
  finish("Shadow", (0.005, 0.0048, 0.0051), 0.07, 0.631)
  finish("Reflective plate", (0.437, 0.445, 0.446), 0.376, 0.372, 0.174)
  finish("Tail insert", (0.025, 0.027, 0.033), 0.432, 0.253, 0.64)


# Preserve rubber, coated plastic and satin inserts even where the adjacent
# paint is very dark. The name matcher runs only on the 78B neutral swatches.
PARTS = {
  "Bonnet heel": "Plenum",
  "Scuttle": "Plenum",
  "Grille blade": "Grille",
  "Diamond guard": "Grained steel",
  "Heat exchanger": "Zinc spray",
  "Side duct": "Intake",
  "Side vane": "Paint",
  "Intercooler": "Intake",
  "Corner": "Paint",
  "Headlight": "Paint",
  "Lower spoiler": "Urethane",
  "Spoiler return": "Urethane",
  "Spoiler foot": "Paint",
  "Front registration": "Reflective plate",
  "Rear registration": "Reflective plate",
  "Front plate": "Grained steel",
  "Rain channel": "Graphite",
  "Door surround": "Graphite",
  "Glass divider": "Graphite",
  "Centre post": "Graphite",
  "Tail light bridge": "Tail insert",
  "Rear lamp apron": "Paint",
  "Tow eye": "Grained steel",
  "Plate cove": "Tail insert",
  "Arch return": "Wheel arch",
  "Liner": "Wheel arch",
  "Inner wheelhouse": "Wheel arch",
  "Pressed rear well": "Ground",
  "Undertray": "Ground",
  "Tank strap": "Grained steel",
  "Rear bumper return": "Ground",
  "Silencer": "Zinc spray",
  "Tailpipe bore": "Shadow",
  "Tailpipe": "Bright nickel",
  "Grip bezel": "Graphite",
}
NEUTRAL = {
  "Enamel": "Paint",
  "Backing": "Shadow",
  "Moulding": "Weather seal",
  "Fold": "Plenum",
  "Brushed": "Bright nickel",
}


def coating(name, material):
  if name.startswith(("Corner", "Headlight")):
    if name.endswith("seal"):
      return "Weather seal"
    if name.endswith("bucket"):
      return "Shadow"
  for key, value in PARTS.items():
    if name.startswith(key):
      return value
  return NEUTRAL[material]


def apply():
  swatches()
  for ob in bpy.context.scene.objects:
    if ob.type == "MESH" and ob.active_material.name in NEUTRAL:
      name = coating(ob.name, ob.active_material.name)
      ob.data.materials[0] = bpy.data.materials[name]
  bpy.data.objects["Rear registration plate"].name = "Registration"

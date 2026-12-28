"""Interior cloth nap and piping. No image maps are required by these materials."""

from math import cos, sin, tau

import numpy as np
from finishes import grain
from metal import connect, finish, mesh, normalized


def pile(name, rgb, sheen, grain_size=0.61, shade=0.19, *, fleck=28):
  mat = finish(name, rgb, 0, 0.84)
  mat["nap"] = sheen
  grain(mat, 1000 / grain_size, 91, 0.086, 2.6)
  tree = mat.node_tree
  shader = tree.nodes["Principled BSDF"]
  shader.inputs["Specular IOR Level"].default_value = 0.107
  shader.inputs["Sheen Weight"].default_value = sheen
  shader.inputs["Sheen Roughness"].default_value = 0.624
  shader.inputs["Sheen Tint"].default_value = (*(np.sqrt(rgb) * 1.72), 1)
  uv = next(n for n in tree.nodes if n.type == "TEX_COORD")
  noise = tree.nodes.new("ShaderNodeTexNoise")
  noise.location = (-865, 333)
  noise.inputs["Scale"].default_value = fleck
  noise.inputs["Detail"].default_value = 4.53
  noise.inputs["Roughness"].default_value = 0.697
  tree.links.new(uv.outputs["Object"], noise.inputs["Vector"])
  tones = tree.nodes.new("ShaderNodeValToRGB")
  tones.location = (-520, 415)
  for i, t in enumerate((0.297, 0.701)):
    e = tones.color_ramp.elements[i]
    e.position = t
    e.color = (*(np.array(rgb) * (1 + shade * (i * 2 - 1))), 1)
  tree.links.new(noise.outputs["Fac"], tones.inputs[0])
  tree.links.new(tones.outputs[0], shader.inputs["Base Color"])
  return mat


def running_stitch(name, path, normal, collection, surface="Thread", *, pitch=4.9, radius=0.39):
  """Short raised stitches following arc length, parallel to each seam."""
  coords = np.asarray(path)
  distance = np.r_[0, np.linalg.norm(np.diff(coords, axis=0), axis=1).cumsum()]
  count = int(distance[-1] / pitch)
  if count < 1:
    return
  rise = np.broadcast_to(normal, coords.shape)
  centers = np.arange(count) * pitch + pitch / 2
  z = (centers[:, None] + pitch * np.array([-0.365, -0.284, 0.284, 0.365])).ravel()

  def sample(arr):
    return np.array([np.interp(z, distance, col) for col in arr.T]).T

  p = sample(coords)
  n = normalized(sample(rise))
  along = normalized(np.gradient(p, axis=0))
  across = normalized(np.cross(n, along))
  p += n * (np.tile([-0.46, 0.32, 0.32, -0.46], count)[:, None] * radius)
  sections = np.stack(
    [p + radius * (cos(t) * n + sin(t) * across) for t in np.arange(5) * tau / 5], axis=1
  )
  faces = []
  for i in range(count):
    for j in range(3):
      k = 20 * i + 5 * j
      faces.extend(connect(range(k, k + 5), range(k + 5, k + 10)))
  return mesh(name, sections.reshape(-1, 3), faces, collection, surface)


def assemble():
  pile("Marine moquette", (0.016, 0.024, 0.036), 0.335, shade=0.214)
  pile("Slate cloth", (0.119, 0.127, 0.149), 0.296, shade=0.237)
  pile("Collar", (0.008, 0.011, 0.016), 0.109)
  pile("Seat sides", (0.014, 0.018, 0.025), 0.233)
  finish("Thread", (0.038, 0.045, 0.054), 0, 0.778)
  finish("Fell", (0.006, 0.009, 0.013), 0, 0.822)
  grain(finish("Padded dash", (0.021, 0.023, 0.026), 0, 0.529), 864, 59, 0.071, 3.2)
  grain(finish("Black ABS", (0.019, 0.021, 0.024), 0, 0.421), 971, 32, 0.049)
  grain(finish("Trim edge", (0.042, 0.046, 0.052), 0.08, 0.409), 1170, 23, 0.072)
  finish("Release", (0.584, 0.043, 0.007), 0.009, 0.356)


def woven(ob, across, up, contrast=0.39):
  """An original angular two-tone weave, in cloth millimetres along the nap."""
  vertices = np.array([p.co for p in ob.data.vertices])
  x = vertices @ across * 1000
  h = vertices @ up * 1000
  field = np.zeros(len(x))
  for offset, phase, length, n in [
    (4, 0, 326, 1.0),
    (39, 247, 229, 0.66),
    (58, 79, 198, 0.72),
    (85, 32, 367, 0.86),
    (129, 288, 318, 0.54),
  ]:
    row = np.floor((x - offset + 83) / 164)
    v = ((h + phase + 37 * row) / 473) % 1 * 473
    u = x - offset - row * 164
    top = np.clip(v / length, 0, 1)
    half = np.maximum(0, 1 - abs(top - 0.62) * 1.72) * 13 + 0.78
    centre = 27 * top - 7 - 10 * (top > 0.55)
    cut = np.clip(np.minimum(v, length - v) / 5, 0, 1)
    value = np.clip((half - abs(centre - u)) * 0.49 + 0.38, 0, 1)
    field = np.maximum(field, n * cut * value)
  light = 1 - contrast * field
  shade = ob.data.color_attributes.new(name="Weft", type="BYTE_COLOR", domain="POINT")
  pixels = np.stack([light, light, light, np.ones_like(light)], axis=1).astype(np.float32)
  shade.data.foreach_set("color", pixels.ravel())
  ob.data.color_attributes.active_color = shade
  mat = ob.active_material
  if mat.get("weave"):
    return
  mat["weave"] = True
  tree = mat.node_tree
  base = tree.nodes["Principled BSDF"].inputs["Base Color"]
  tone = base.links[0].from_socket
  ink = tree.nodes.new("ShaderNodeVertexColor")
  ink.layer_name = "Weft"
  ink.location = (-519, 620)
  blend = tree.nodes.new("ShaderNodeMixRGB")
  blend.blend_type = "MULTIPLY"
  blend.location = (-207, 422)
  blend.inputs[0].default_value = 1.0
  tree.links.new(tone, blend.inputs[1])
  tree.links.new(ink.outputs[0], blend.inputs[2])
  tree.links.new(blend.outputs[0], base)

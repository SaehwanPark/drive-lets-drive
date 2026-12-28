"""Binary glTF from the saved production meshes, in metres.

Reads the original loop normals and colour layers. Meshes which share a finish
and a rigid transform can travel together. The four loaded tyre modifiers stay
in Blender. Their unpressed control points feed the bearing-space shader.
"""

import argparse
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mounts
import occupant
from occlusion import Visibility

# Blender (X,Y,Z) -> vehicle (X,Z,-Y).
AXIS = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
ALPHA = {
  "Laminated": 0.115,
  "Rear glass": 0.207,
  "Side glass": 0.188,
  "Pressed glass": 0.178,
  "Projector lens": 0.347,
  "Ruby": 0.36,
  "Smoked": 0.391,
  "Amber": 0.462,
}


def read(values, field, width, dtype=np.float32):
  data = np.empty(len(values) * width, dtype)
  values.foreach_get(field, data)
  return data.reshape(-1, width)


def surface(mat):
  sockets = mat.node_tree.nodes["Principled BSDF"].inputs
  alpha = ALPHA.get(mat.name, 1.0)
  item = {
    "name": mat.name,
    "pbrMetallicRoughness": {
      "baseColorFactor": [*mat.diffuse_color[:3], alpha],
      "metallicFactor": sockets["Metallic"].default_value,
      "roughnessFactor": mat.get("roughness", sockets["Roughness"].default_value),
    },
  }
  if mat.name in ("Intake", "Shadow", "Urethane", "Wheel arch", "Ground"):
    # The folded intake liners and undertray are thin sheet components.
    item["doubleSided"] = True
  if alpha < 1:
    item["alphaMode"] = "BLEND"
    item["doubleSided"] = mat.name not in ("Laminated", "Side glass", "Rear glass")
  # Inputs modulated by procedural textures have no glTF equivalent. Keep
  # their physical constants for the game's material instance.
  item["extras"] = {
    "clearcoat": sockets["Coat Weight"].default_value,
    "coatRoughness": sockets["Coat Roughness"].default_value,
    "ior": sockets["IOR"].default_value,
    "sheen": mat.get("nap", 0.0),
    "specular": sockets["Specular IOR Level"].default_value,
    "transmission": mat.get("transmission", 0.0),
  }
  return item


def extract(ob, matrix):
  data = ob.data
  data.calc_loop_triangles()
  xyz = read(data.vertices, "co", 3)
  ids = read(data.loops, "vertex_index", 1, np.int32).ravel()
  normals = read(data.corner_normals, "vector", 3)
  corners = read(data.loop_triangles, "loops", 3, np.int32)
  # Split only shading discontinuities, retaining the shaped panel normals
  # at a return and the different normals of a glass volume's edge.
  keys = np.column_stack((ids, np.rint(normals * 1000000).astype(np.int32)))
  _, first, index = np.unique(keys.view("V16").ravel(), return_index=True, return_inverse=True)
  original = ids[first]
  local = np.asarray(matrix)
  linear = AXIS @ local[:3, :3]
  if not np.allclose(linear @ linear.T, np.eye(3), atol=1e-5):
    raise ValueError("Non-rigid component " + ob.name)
  vertices = xyz[original] @ linear.T + AXIS @ local[:3, 3]
  attrs = {"POSITION": vertices, "NORMAL": normals[first] @ linear.T}
  field = data.color_attributes.active_color
  if field:
    if field.domain != "POINT" or field.name not in ("Flux", "Weft"):
      raise ValueError(field.name)
    attrs["COLOR_0"] = read(field.data, "color", 4)[original, :3]
  if ob.active_material.name == "Ground":
    attrs["TEXCOORD_0"] = vertices[:, [0, 2]] * [0.48, 0.201] + 0.5
  tri = index.ravel()[corners]
  if np.linalg.det(linear) < 0:
    tri = tri[:, ::-1]
  return attrs, tri


def classify(ob):
  if ob.name == "Registration":
    return ob.name
  material = ob.active_material.name
  if material in ALPHA or material == "Silvering":
    return ob.name
  if material == "Stop":
    return "Brake_" + ob.name.replace("Brake diffuser ", "")
  if ob.modifiers:
    if not all(m.name == "Grounded" for m in ob.modifiers):
      raise ValueError("Unexpected modifier")
    return "Tread"
  if ob.users_collection[0].name.startswith("87 "):
    return "Instruments"
  return "Surface"


def transform(matrix):
  m = np.asarray(matrix)
  q = Matrix(AXIS @ m[:3, :3] @ AXIS.T).to_quaternion()
  return {"translation": (AXIS @ m[:3, 3]).tolist(), "rotation": [q.x, q.y, q.z, q.w]}


class Document:
  def __init__(self):
    self.visibility = Visibility(ALPHA)
    self.binary = bytearray()
    self.material_ids = {}
    self.masters = {}
    self.json = {
      "asset": {"version": "2.0", "generator": "Drive, Let's Drive! / Skycrest"},
      "scene": 0,
      "scenes": [{"nodes": [0]}],
      "nodes": [],
      "materials": [],
      "meshes": [],
      "accessors": [],
      "bufferViews": [],
    }

  def push(self, key, entry):
    rows = self.json[key]
    rows.append(entry)
    return len(rows) - 1

  def store(self, name, block):
    ix = name == "index"
    data = block.astype("<u4" if ix else "<f4", copy=False)
    if not np.isfinite(data).all():
      raise ValueError(name)
    entry = {
      "bufferView": self.push(
        "bufferViews",
        {
          "buffer": 0,
          "target": 34963 if ix else 34962,
          "byteOffset": len(self.binary),
          "byteLength": data.nbytes,
        },
      ),
      "componentType": 5125 if ix else 5126,
      "count": len(data),
      "type": "SCALAR" if ix else "VEC" + str(data.shape[1]),
    }
    if name == "POSITION":
      entry.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())
    self.binary.extend(data.tobytes())
    return self.push("accessors", entry)

  def geometry(self, label, parts, spinning):
    key = tuple(ob.data.name for ob in parts) if spinning else None
    if spinning and key in self.masters:
      return self.masters[key]
    mat = parts[0].active_material
    if mat not in self.material_ids:
      self.material_ids[mat] = self.push("materials", surface(mat))
    print("Shading", label, flush=True)
    offset = 0
    attributes = defaultdict(list)
    triangles = []
    for ob in parts:
      data, index = extract(ob, Matrix.Identity(4) if spinning else ob.matrix_local)
      frame = np.asarray(ob.matrix_world if spinning else ob.parent.matrix_world).copy()
      frame[:3, :3] = frame[:3, :3] @ AXIS.T
      self.visibility.apply(ob, data, index, frame)
      for channel, array in data.items():
        attributes[channel].append(array)
      triangles.append(index + offset)
      offset += len(data["POSITION"])
    if any(len(rows) != len(parts) for rows in attributes.values()):
      raise ValueError("Mixed attributes " + label)
    primitive = {
      "attributes": {
        name: self.store(name, np.concatenate(rows)) for name, rows in attributes.items()
      },
      "material": self.material_ids[mat],
      "indices": self.store("index", np.concatenate(triangles).ravel()),
    }
    mesh = self.push("meshes", {"name": label, "primitives": [primitive]})
    if spinning:
      self.masters[key] = mesh
    return mesh

  def node(self, parent):
    value = {"name": parent.name, **transform(parent.matrix_local)}
    if parent.keys():
      value["extras"] = dict(parent.items())
    index = self.push("nodes", value)
    children = []
    groups = defaultdict(list)
    spin = parent.name.startswith("Spin_")
    for ob in sorted(parent.children, key=lambda p: p.name):
      if ob.type == "EMPTY":
        children.append(self.node(ob))
      elif ob.type == "MESH":
        groups[classify(ob), ob.active_material.name].append(ob)
      else:
        raise ValueError("Inspection object in handoff " + ob.name)
    for (kind, mat), parts in groups.items():
      label = kind if kind == "Registration" else kind + " " + parent.name + " " + mat
      child = {"name": label, "mesh": self.geometry(label, parts, spin)}
      if spin:
        initial = parts[0].matrix_local
        if not all(np.allclose(np.asarray(p.matrix_local), np.asarray(initial)) for p in parts):
          raise ValueError("Wheel phase disagreement")
        child.update(transform(initial))
      children.append(self.push("nodes", child))
    if children:
      value["children"] = children
    return index

  def write(self, target):
    self.node(bpy.data.objects["Coupe"])
    self.json["buffers"] = [{"byteLength": len(self.binary)}]
    doc = json.dumps(
      self.json, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode()
    doc += b" " * (-len(doc) % 4)
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=target.parent, delete=False) as out:
      out.write(
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(doc) + len(self.binary), len(doc), b"JSON")
      )
      out.write(doc)
      out.write(struct.pack("<I4s", len(self.binary), b"BIN\x00"))
      out.write(self.binary)
    Path(out.name).replace(target)
    print("Exported assembled coupe", target)


def main():
  parser = argparse.ArgumentParser()
  parser.add_argument("--out", type=Path, default=mounts.TARGET)
  args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
  bpy.ops.wm.open_mainfile(filepath=str(mounts.SOURCE), load_ui=False, use_scripts=False)
  bpy.context.view_layer.update()
  mounts.validate()
  # Compute visibility with the seat empty so the driver never leaves a
  # shadow in the showroom. The suit itself receives light from this cabin.
  document = Document()
  occupant.mount()
  document.write(args.out.resolve())


if __name__ == "__main__":
  main()

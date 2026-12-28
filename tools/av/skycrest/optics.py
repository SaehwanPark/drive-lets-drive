"""Analytic glass volumes, reflector surfaces and switchable filament sources."""

from itertools import pairwise
from math import cos, sin, tau

import bpy
import numpy as np
from metal import connect, finish, mesh
from stations import span


def dielectric(name, tint, roughness, ior, transmission=1):
  mat = finish(name, tint, 0, roughness)
  tree = mat.node_tree
  shader = tree.nodes["Principled BSDF"]
  shader.inputs["IOR"].default_value = ior
  shader.inputs["Transmission Weight"].default_value = transmission
  # Cycles next-event estimation cannot see the softboxes from a filament
  # or reflector behind a refractor. Approximate only its shadow attenuation.
  # Camera/specular rays still cross both interfaces and bend at each flute.
  light = tree.nodes.new("ShaderNodeLightPath")
  light.location = (290, 660)
  transparent = tree.nodes.new("ShaderNodeBsdfTransparent")
  transparent.inputs[0].default_value = (*[min(0.967, 0.935 * v) for v in tint], 1)
  transparent.location = (330, -10)
  switch = tree.nodes.new("ShaderNodeMixShader")
  switch.location = (596, 245)
  material = tree.nodes["Material Output"]
  material.location = (810, 245)
  for socket, source in zip(
    switch.inputs, (light.outputs["Is Shadow Ray"], shader.outputs[0], transparent.outputs[0])
  ):
    tree.links.new(source, socket)
  tree.links.new(switch.outputs[0], material.inputs["Surface"])
  mat["ior"] = ior
  mat["transmission"] = transmission
  return mat


def source(name, off, spectrum):
  mat = finish(name, off, 0.24, 0.26)
  inputs = mat.node_tree.nodes["Principled BSDF"].inputs
  inputs["Emission Color"].default_value = (*spectrum, 1)
  inputs["Emission Strength"].default_value = 0
  return mat


def switch_on(lights):
  for name, power in lights.items():
    bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs[
      "Emission Strength"
    ].default_value = power


def finishes():
  finish("Red shield", (0.068, 0.001, 0.003), 0.015, 0.168)
  finish("Dark reflector", (0.063, 0.055, 0.053), 0.51, 0.288)
  finish("Beam silver", (0.568, 0.598, 0.607), 0.975, 0.128)
  finish("Aluminised", (0.829, 0.852, 0.863), 0.983, 0.111, 0.08)
  finish("Lamp surround", (0.583, 0.597, 0.61), 0.942, 0.206, 0.092)
  finish("Lamp holder", (0.166, 0.164, 0.155), 0.821, 0.329)
  finish("Baffle", (0.012, 0.013, 0.015), 0.147, 0.348)
  dielectric("Pressed glass", (0.982, 0.996, 0.997), 0.046, 1.514)
  dielectric("Projector lens", (0.872, 0.948, 0.986), 0.037, 1.528)
  dielectric("Amber", (0.995, 0.396, 0.031), 0.064, 1.49, 0.96)
  dielectric("Ruby", (0.933, 0.103, 0.024), 0.029, 1.49, 0.996)
  dielectric("Smoked", (0.485, 0.451, 0.416), 0.071, 1.49, 0.972)
  source("Head", (0.172, 0.153, 0.13), (1, 0.819, 0.573))
  source("Indicator", (0.512, 0.261, 0.032), (1, 0.368, 0.054))
  lamp = source("Stop", (0.143, 0.001, 0.004), (1, 0.56, 0.13))
  tree = lamp.node_tree
  emission = tree.nodes["Principled BSDF"].inputs["Emission Color"]
  flux = tree.nodes.new("ShaderNodeVertexColor")
  flux.layer_name = "Flux"
  flux.location = (-404, -260)
  tree.links.new(flux.outputs[0], emission)
  source("Reverse", (0.643, 0.634, 0.592), (1, 0.901, 0.757))


def plate(name, front, back, toward, collection, material):
  """Closed dielectric slab. Keep the border sharp to avoid bending the whole pane."""
  a, b = np.asarray(front), np.asarray(back)
  nr, nc, _ = a.shape
  i, j = nr // 2, nc // 2
  normal = np.cross(a[i, j + 1] - a[i, j - 1], a[i + 1, j] - a[i - 1, j])
  if normal @ toward < 0:
    a, b = a[:, ::-1], b[:, ::-1]
  n = nr * nc
  grid = np.arange(n).reshape(nr, nc)
  faces = []
  for u, v in pairwise(grid):
    faces.extend(connect(u, v, False))
    faces.extend(connect(v + n, u + n, False))
  edge = np.concatenate((grid[0], grid[1:-1, -1], grid[-1, ::-1], grid[-2:0:-1, 0]))
  cap = len(faces)
  faces.extend(connect(edge + n, edge))
  ob = mesh(name, np.concatenate((a, b)).reshape(-1, 3), faces, collection, material)
  for face in ob.data.polygons[cap:]:
    face.use_smooth = False
  return ob


def polish(name, profile, point, collection, material, *, flip=False, steps=80):
  """Turn a section (radius, setback) through a possibly cambered face.
  Start at the outer face's axis, positive setback into the bore. A zero
  radius at either end closes the surface with a single pole.
  """
  rays = [(cos(a), sin(a)) for a in span(0, tau, steps)[:-1]]
  coords = []
  faces = []
  last = []
  for r, d in profile:
    if r == 0:
      row = [len(coords)]
      coords.append(point(0, 0, d))
    else:
      row = list(range(len(coords), len(coords) + steps))
      coords.extend(point(r * u, r * v, d) for u, v in rays)
    if len(last) == 1:
      faces.extend((last[0], row[i - 1], row[i]) for i in range(steps))
    elif last and len(row) == 1:
      faces.extend((last[i], last[i - 1], row[0]) for i in range(steps))
    elif last:
      faces.extend(connect(row, last))
    last = row
  if flip:
    faces = [f[::-1] for f in faces]
  return mesh(name, coords, faces, collection, material)

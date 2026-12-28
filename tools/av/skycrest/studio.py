"""Neutral inspection booth. Never included in the handoff geometry."""

from math import cos, radians, sin

import bpy
from mathutils import Matrix, Vector
from metal import finish, group, mesh
from stations import MID, direction, world

# aim in sheet millimetres, azimuth, elevation, view width in m, distance in m, roll
TARGET = (0, 670, MID)
VIEWS = {
  "side": (TARGET, -90, 0, 5.06, 0, 0),
  "front": (TARGET, 0, 0, 5.06, 0, 0),
  "rear": (TARGET, 180, 0, 5.06, 0, 0),
  "n210": (TARGET, 42.849, 2.568, 5.06, 14.566, -0.354),
  "mm08": (TARGET, 212.625, 0.147, 5.06, 23.227, 0.664),
  "wing": ((-665, 654, 1031), 57, 5.5, 1.96, 5.7, 0),
  "fascia": ((-164, 485, 415), 36, 5.7, 2.45, 5.4, 0),
  "head": ((0, 493, 215), 0, 1.2, 2.08, 11.2, 0),
  "canopy": ((-369, 1081, 2462), 68, 18, 3.46, 6.5, 0),
  "tailprofile": ((605, 668, 4088), -94, 3, 1.83, 5.92, 0),
  "noseprofile": ((624, 552, 530), -73, 2, 1.66, 6.2, 0),
  "foil": ((275, 1024, 4111), -127, 17, 1.827, 3.61, 0),
  "deck": ((283, 884, 4147), -142, 21, 2.38, 5.24, 0),
  "bumper": ((394, 549, 4105), -145, 4, 2.31, 5.32, 0),
  "boot": ((0, 753, 4231), 180, 0.6, 2.18, 10.6, 0),
  "posts": ((516, 1091, 2836), -143, 9, 3.27, 5.7, 0),
  "door": ((761, 552, 2268), -104, 3, 2.27, 6.9, 0),
  "sill": ((-723, 451, 2412), 76, 4.4, 2.917, 7.2, 0),
  "left_quarter": ((-712, 648, 3405), 49, 4, 1.924, 7.2, 0),
  "quarter": ((780, 631, 3710), -127, 6, 2.07, 6.6, 0),
  "bonnet": ((0, 832, 773), 29, 26, 2.36, 4.6, 0),
}


# The very same geometry can be checked before neighbouring panels, wheels
# or paint disguise a gap. The handed pressings keep their own world positions.
STUDIES = {
  "handle_cut": (((820, 799, 2685), -90, 0, 0.405, 0, 0), ("Door.R",)),
  "fuel_cut": (((840, 733, 3959), -90, 0, 0.461, 0, 0), ("Quarter.R",)),
  "hood": (VIEWS["bonnet"], ("Bonnet",)),
  "fender": (((-770, 605, 944), 52, 11, 1.58, 4.46, 0), ("Front wing.L",)),
  "door_skin": (((789, 625, 2198), -118, 13, 1.69, 4.76, 0), ("Door.R",)),
  "rear_wing": (((760, 639, 3582), -128, 9, 1.97, 5.42, 0), ("Quarter.R",)),
  "roof": (((0, 1131, 2622), 42, 24, 3.41, 6.1, 0), ("30 ", "31 ")),
  "nose": (((0, 434, 283), 33, 11, 2.42, 5.4, 0), ("20 ", "21 ", "22 ")),
  "lid": (((0, 881, 4186), -144, 29, 1.989, 4.45, 0), ("Boot lid",)),
  "valance": (((0, 508, 4408), -151, 13, 2.24, 4.8, 0), ("43 ", "44 ")),
  "airfoil": (((0, 1015, 4237), -145, 16, 1.921, 3.45, 0), ("46 ",)),
}
VIEWS.update({name: values[0] for name, values in STUDIES.items()})


def isolate(name):
  subjects = STUDIES[name][1] if name in STUDIES else ()
  for ob in bpy.context.scene.objects:
    if ob.type != "MESH":
      continue
    group_name = ob.users_collection[0].name
    if group_name == "Studio":
      continue
    ob.hide_render = bool(subjects) and not (group_name.startswith(subjects) or ob.name in subjects)


def camera(name):
  point, az, el, width, distance, roll = VIEWS[name]
  a, e, r = map(radians, (az, el, roll))
  f = direction((sin(a) * cos(e), -sin(e), cos(a) * cos(e)))
  right = direction((-cos(a), 0, sin(a)))
  down = f.cross(right)
  x, y = right * cos(r) - down * sin(r), -down * cos(r) - right * sin(r)
  view = bpy.data.cameras.new(name)
  cam = bpy.data.objects.new("Inspection." + name, view)
  group("Studio").objects.link(cam)
  cam.matrix_world = Matrix((x, y, -f)).transposed().to_4x4()
  cam.location = world(point) - f * (distance or 8)
  view.clip_start = 0.025
  view.sensor_fit = "HORIZONTAL"
  if distance:
    view.lens = distance * view.sensor_width / width
  else:
    view.type = "ORTHO"
    view.ortho_scale = width
  return cam


def softbox(name, center, aim, power, size, angle=0):
  data = bpy.data.lights.new(name, "AREA")
  data.energy = power
  data.shape = "RECTANGLE"
  data.size, data.size_y = size
  lamp = bpy.data.objects.new(name, data)
  group("Studio").objects.link(lamp)
  lamp.location = center
  lamp.rotation_mode = "QUATERNION"
  lamp.rotation_quaternion = (Vector(aim) - lamp.location).to_track_quat("-Z", "Y")
  if angle:
    lamp.rotation_quaternion @= Matrix.Rotation(radians(angle), 3, "Z").to_quaternion()


def setup(broad=False):
  scene = bpy.context.scene
  scene.render.engine = "CYCLES"
  prefs = bpy.context.preferences.addons["cycles"].preferences
  devices = prefs.get_devices_for_type("METAL")
  if any(d.type == "METAL" for d in devices):
    prefs.compute_device_type = "METAL"
    for d in devices:
      d.use = d.type == "METAL"
    scene.cycles.device = "GPU"
  scene.cycles.samples = 24
  scene.cycles.use_denoising = True
  scene.cycles.max_bounces = 6
  scene.cycles.transparent_max_bounces = 12
  scene.render.resolution_x = 1440
  scene.render.resolution_y = 900
  scene.render.resolution_percentage = 100
  scene.render.image_settings.file_format = "PNG"
  scene.render.image_settings.color_mode = "RGB"
  scene.view_settings.view_transform = "AgX"
  scene.view_settings.look = "AgX - Medium High Contrast"
  if broad:
    from scrim import setup as broad_light

    broad_light(softbox)
    return
  scene.world = bpy.data.worlds.new("Neutral")
  scene.world.color = (0.125, 0.125, 0.125)
  if not bpy.data.materials.get("Backing"):
    finish("Backing", (0.016, 0.018, 0.021), 0, 0.68)
  finish("Plaster", (0.52, 0.52, 0.52), 0, 0.70)
  mesh(
    "Paper",
    [(-60000, 0, -60000), (-60000, 0, 60000), (60000, 0, 60000), (60000, 0, -60000)],
    [(0, 1, 2, 3)],
    "Studio",
    "Plaster",
  )
  # Narrow high-contrast reflections reveal discontinuities in surface normals.
  for i, x in enumerate((-2950, 2950)):
    flag = mesh(
      "Side flag " + str(i),
      [(x, 255, -3000), (x, 950, -3000), (x, 950, 7100), (x, 255, 7100)],
      [(0, 1, 2, 3)],
      "Studio",
      "Backing",
    )
    flag.visible_camera = flag.visible_shadow = False
  softbox("Ceiling strip", (0.5, -3, 3.45), (0, 0.8, 0), 245, (5.2, 0.44))
  softbox("Upper ribbon", (-1.95, 0.4, 3.5), (0, 0, -0.2), 370, (6.4, 1.15))
  softbox("Window", (2.9, 1.3, 2.35), (0, 0.55, -0.31), 520, (5.1, 2.4))
  softbox("Left strip", (-3.1, -0.06, 0.6), (-0.72, 0, 0.02), 118, (6.4, 0.32))
  softbox("Nose softbox", (0.18, 4.3, 0.3), (0, 1, -0.56), 140, (3.1, 1.15))
  softbox("Rear rim", (1, -4, 1.32), (0, -1, -0.2), 280, (4.3, 0.58))


def render(directory, names, prepare=None, *, broad=False):
  setup(broad)
  directory.mkdir(parents=True, exist_ok=True)
  scene = bpy.context.scene
  for name in names:
    isolate(name)
    if prepare:
      prepare(name)
    scene.camera = camera(name)
    scene.render.filepath = str(directory / (name + ".png"))
    bpy.ops.render.render(write_still=True)

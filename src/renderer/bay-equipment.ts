import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import type { MeshBatch, Point } from './mesh-batch';

// Each station has a local work face (+Z). The car and the orbiting
// camera stay inside the clear circle between these wall benches.
function station(x: number, z: number, yaw: number, surfaces: FitOut) {
  const { enamel, steel, rubber, shade } = surfaces;
  const base = new T.Matrix4().makeRotationY(yaw).setPosition(x, 0, z);
  function add(to: MeshBatch, tint: number, geometry: T.BufferGeometry, centre: Point) {
    to.add(geometry.translate(...centre).applyMatrix4(base), tint);
  }
  function box(to: MeshBatch, tint: number, size: Point, centre: Point, radius = 0) {
    const g = radius > 0 ? new RoundedBoxGeometry(...size, 1, radius) : new T.BoxGeometry(...size);
    add(to, tint, g, centre);
  }
  function stem(to: MeshBatch, tint: number, start: Point, end: Point, r: number) {
    const a = new T.Vector3(...start);
    const v = new T.Vector3(...end).sub(a);
    const middle = a.addScaledVector(v, 0.5);
    const g = new T.CylinderGeometry(r, r, v.length(), 16);
    g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), v.normalize()));
    add(to, tint, g, [middle.x, middle.y, middle.z]);
  }
  function coil(to: MeshBatch, tint: number, centre: Point, r: number, tube: number, tall = 1) {
    add(to, tint, new T.TorusGeometry(r, tube, 8, 42).scale(1, tall, 1), centre);
  }
  // The overhead key covers the car. The outer shop equipment also
  // occludes diffuse light at the floor and behind the uprights.
  function shadow(width: number, depth: number, gap: number, strength: number, wall = false) {
    const g = new T.PlaneGeometry(width, depth, 18, 14);
    if (!wall) g.rotateX(-Math.PI / 2);
    const p = g.getAttribute('position');
    const c = new T.BufferAttribute(new Float32Array(3 * p.count), 3);
    for (let i = 0; i < p.count; i++) {
      const s = Math.abs((2 * p.getX(i)) / width);
      const t = Math.abs((2 * (wall ? p.getY(i) : p.getZ(i))) / depth);
      const v = 1 - strength * (1 - s ** 4) ** 2 * (1 - t ** 2) ** 2;
      c.setXYZ(i, v, v, v);
    }
    g.setAttribute('color', c);
    if (wall) g.translate(0, depth * 0.5, gap);
    else g.translate(0, 0.002, gap);
    shade.push(g.applyMatrix4(base));
  }
  return { box, stem, coil, shadow, add, enamel, steel, rubber };
}

type Station = ReturnType<typeof station>;
type FitOut = { enamel: MeshBatch; steel: MeshBatch; rubber: MeshBatch; shade: T.BufferGeometry[] };
const charcoal = 0x272729,
  mill = 0xc0beb5,
  rim = 0x45454a;

function cabinet(place: Station, red: number) {
  const { box, stem, enamel, steel, rubber, shadow } = place;
  shadow(1.31, 0.99, 0, 0.69);
  box(enamel, red, [0.786, 0.739, 0.494], [0, 0.499, 0], 0.017);
  box(steel, charcoal, [0.736, 0.684, 0.028], [0, 0.509, 0.244]);
  for (const side of [-1, 1]) {
    for (const end of [-1, 1]) {
      const x = side * 0.317,
        z = end * 0.177;
      stem(steel, mill, [x, 0.098, z], [x, 0.153, z], 0.026);
      stem(rubber, charcoal, [x - 0.027, 0.058, z], [x + 0.027, 0.058, z], 0.058);
      stem(steel, mill, [x - 0.031, 0.058, z], [x + 0.031, 0.058, z], 0.031);
    }
    stem(steel, mill, [0.384, 0.782, side * 0.176], [0.501, 0.782, side * 0.176], 0.013);
  }
  stem(steel, mill, [0.501, 0.782, -0.176], [0.501, 0.782, 0.176], 0.014);
  let y = 0.842;
  for (const h of [0.068, 0.068, 0.068, 0.085, 0.09, 0.128, 0.159]) {
    box(enamel, red, [0.71, h - 0.008, 0.039], [0, y - h * 0.5, 0.26], 0.005);
    box(steel, mill, [0.693, 0.016, 0.024], [0, y - 0.012, 0.289], 0.005);
    y -= h;
  }
  box(steel, rim, [0.79, 0.031, 0.497], [0, 0.879, 0], 0.008);
  box(rubber, charcoal, [0.769, 0.009, 0.478], [0, 0.899, 0]);
  box(enamel, 0x424949, [0.334, 0.094, 0.19], [-0.12, 0.95, -0.048], 0.016);
  box(steel, mill, [0.346, 0.014, 0.196], [-0.12, 0.967, -0.048]);
  stem(steel, mill, [0.128, 0.91, 0.156], [0.31, 0.91, -0.1], 0.012);
}

function rack(place: Station) {
  const { box, add, enamel, rubber, shadow } = place;
  const ochre = 0xa96635;
  shadow(2.87, 1.19, 0, 0.75);
  shadow(3.24, 2.92, -0.413, 0.52, true);
  for (const side of [-1, 1]) {
    for (const end of [-1, 1]) {
      const x = side * 1.105,
        z = end * 0.238;
      box(enamel, 0x454e54, [0.066, 1.975, 0.064], [x, 0.988, z]);
      box(enamel, rim, [0.106, 0.021, 0.104], [x, 0.011, z]);
    }
    for (const h of [0.113, 0.845, 1.573])
      box(enamel, ochre, [0.058, 0.061, 0.456], [side * 1.104, h, 0]);
  }
  for (let j = 0; j < 2; j++) {
    const h = 0.129 + j * 0.734;
    for (const side of [-1, 1])
      box(enamel, ochre, [2.176, 0.074, 0.06], [0, h, side * 0.235], 0.006);
    const profile = [
      [0.196, -0.081],
      [0.218, -0.103],
      [0.273, -0.106],
      [0.3, -0.101],
      [0.309, -0.091],
      [0.313, -0.068],
      [0.314, -0.047],
      [0.304, -0.046],
      [0.304, -0.041],
      [0.316, -0.04],
      [0.317, -0.004],
      [0.31, -0.003],
      [0.31, 0.003],
      [0.317, 0.004],
      [0.316, 0.04],
      [0.304, 0.041],
      [0.304, 0.046],
      [0.314, 0.047],
      [0.313, 0.068],
      [0.309, 0.091],
      [0.3, 0.101],
      [0.273, 0.106],
      [0.218, 0.103],
      [0.196, 0.081],
      [0.197, 0.056],
      [0.245, 0.077],
      [0.292, 0.064],
      [0.292, -0.066],
      [0.245, -0.077],
      [0.197, -0.056],
      [0.196, -0.081],
    ];
    const contour = profile.map(([r, y]) => new T.Vector2(r, y));
    for (let i = 0; i < (j ? 6 : 9); i++) {
      const offset = j && i > 3 ? 0.512 : 0;
      const g = new T.LatheGeometry(contour, 45).rotateZ(-Math.PI / 2);
      add(rubber, [0x242423, 0x191b1d, 0x202022][(i + 2 * j) % 3]!, g, [
        -0.951 + i * 0.231 + offset,
        h + 0.283,
        0,
      ]);
    }
  }
  box(enamel, 0x957c60, [0.47, 0.28, 0.431], [0.21, 1.018, 0.04], 0.006);
  box(enamel, 0xa59070, [0.071, 0.29, 0.436], [0.215, 1.018, 0.041]);
}

function bench(place: Station) {
  const { box, stem, steel, enamel, rubber, shadow } = place;
  const zinc = 0x919698;
  shadow(3.74, 1.46, 0, 0.58);
  shadow(4.06, 2.66, -0.412, 0.46, true);
  for (const side of [-1, 1]) {
    for (const end of [-1, 1]) {
      box(steel, rim, [0.061, 0.856, 0.061], [side * 1.336, 0.428, end * 0.307]);
      box(steel, rim, [0.09, 0.018, 0.086], [side * 1.336, 0.01, end * 0.307]);
    }
    box(steel, rim, [2.69, 0.084, 0.034], [0, 0.796, side * 0.312]);
    box(steel, rim, [2.69, 0.048, 0.034], [0, 0.228, side * 0.312]);
    box(steel, 0x63615c, [0.047, 1.095, 0.044], [1.321 * side, 1.407, -0.326]);
  }
  box(enamel, 0x916a48, [2.821, 0.066, 0.777], [0, 0.877, 0], 0.01);
  box(enamel, 0x776049, [2.622, 0.028, 0.647], [0, 0.26, 0]);
  box(steel, 0x484847, [2.6, 0.902, 0.033], [0, 1.403, -0.333]);
  box(steel, zinc, [2.74, 0.072, 0.367], [0, 1.951, -0.184], 0.014);
  box(enamel, 0xdddcc7, [2.43, 0.026, 0.103], [0, 1.905, -0.048], 0.009);
  // Socket rail, staggered spanners and a vice mounted over the lip.
  for (let j = 0; j < 9; j++) {
    const x = -1.193 + 0.095 * j,
      h = 0.36 - 0.022 * j;
    stem(steel, mill, [x, 1.66, -0.262], [x, 1.66 - h, -0.262], 0.017 - 0.0009 * j);
    for (const y of [1.66, 1.66 - h])
      place.coil(steel, mill, [x, y, -0.262], 0.032 - 0.0016 * j, 0.009);
    stem(steel, rim, [x, 1.685, -0.333], [x, 1.685, -0.233], 0.011);
  }
  for (let j = 0; j < 11; j++) {
    const x = 0.039 * j - 0.309;
    stem(steel, zinc, [x, 1.45, -0.254], [x, 1.528, -0.254], 0.016);
  }
  box(steel, mill, [0.498, 0.03, 0.095], [-0.11, 1.453, -0.269]);
  box(steel, 0x314c57, [0.218, 0.179, 0.269], [-0.955, 1.003, 0.225], 0.031);
  for (const z of [0.203, 0.374]) box(steel, rim, [0.19, 0.079, 0.05], [-0.955, 1.117, z], 0.008);
  stem(steel, zinc, [-0.955, 1.021, 0.227], [-0.955, 1.021, 0.46], 0.033);
  stem(steel, mill, [-0.869, 1.18, 0.451], [-1.045, 0.848, 0.451], 0.009);
  for (let j = 0; j < 4; j++) {
    const x = 0.307 + 0.224 * j;
    const tin = [0x5b675f, 0xa55a42, 0x656979, 0x84817b][j]!;
    box(enamel, tin, [0.201, 0.83, 0.123], [x, 1.415, -0.239], 0.009);
    for (let i = 0; i < 5; i++) {
      const y = 1.104 + i * 0.157;
      box(enamel, 0x3f4241, [0.186, 0.136, 0.101], [x, y, -0.126], 0.006);
      box(enamel, tin, [0.176, 0.085, 0.121], [x, y - 0.018, -0.091], 0.01);
      box(enamel, 0xd8cab1, [0.074, 0.029, 0.006], [x, y - 0.018, -0.027]);
    }
  }
  for (let i = 0; i < 3; i++) {
    const x = -0.958 + 0.827 * i;
    box(enamel, [0x343d45, 0x854333, 0x393b3c][i]!, [0.548, 0.319, 0.423], [x, 0.437, 0.03], 0.024);
    box(steel, zinc, [0.231, 0.018, 0.032], [x, 0.469, 0.252], 0.004);
  }
  box(rubber, charcoal, [0.857, 0.016, 0.476], [0.459, 0.92, 0.09]);
}

function air(place: Station) {
  const { stem, coil, box, steel, rubber, enamel } = place;
  const blue = 0x234658;
  stem(steel, rim, [0, 0.47, -0.049], [0, 3.51, -0.049], 0.018);
  box(enamel, 0x565957, [0.183, 0.293, 0.109], [0, 0.72, 0], 0.01);
  for (const y of [0.67, 0.775]) stem(steel, charcoal, [0, y, 0.047], [0, y, 0.065], 0.034);
  stem(steel, mill, [0, 1.665, -0.037], [0, 1.665, 0.254], 0.014);
  for (let i = 0; i < 8; i++) {
    const delta = 0.01 * Math.sin(i * 4.6);
    coil(
      rubber,
      i % 3 === 1 ? 0x303132 : blue,
      [delta, 1.33 + delta, i * 0.021 + 0.052],
      0.208 + delta,
      0.011,
      1.59,
    );
  }
  stem(rubber, blue, [0.203, 1.31, 0.165], [0.201, 0.723, 0.126], 0.011);
  stem(steel, 0xa59373, [0.201, 0.723, 0.126], [0.201, 0.638, 0.126], 0.015);
}

export function fitOut(enamel: MeshBatch, steel: MeshBatch, rubber: MeshBatch) {
  const shade: T.BufferGeometry[] = [];
  const at = (x: number, z: number, angle: number) =>
    station(x, z, (angle * Math.PI) / 180, { enamel, steel, rubber, shade });
  bench(at(9.34, 8.744, -90));
  cabinet(at(8.17, 5.37, -67), 0xae3022);
  air(at(9.67, 5.94, -90));
  rack(at(5.72, 11.327, 180));
  rack(at(-9.337, 0.19, 90));
  air(at(-9.67, -1.65, 90));
  cabinet(at(-9.14, -3.39, 99), 0x3c5359);
  bench(at(-6.648, -11.332, 0));
  cabinet(at(-4.895, -10.472, -18), 0x9a3022);
  air(at(-7.67, 11.65, 180));
  air(at(3.12, -11.65, 0));
  const joined = mergeGeometries(shade);
  for (const g of shade) g.dispose();
  return joined;
}

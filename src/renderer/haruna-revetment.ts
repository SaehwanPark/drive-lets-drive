import * as T from 'three';
import { SeededRng, lerp, smoothstep } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import type { Disposable, Point } from './mesh-batch';
import { transform } from './haruna-bank';
import { ivy } from './haruna-ivy';
import { attach } from './haruna-mesh';
import { retaining } from './haruna-contours';
import { StripMesh, type Knot } from './haruna-sweep';
import type { Hillside } from './haruna-earth';

// Horizontal position follows the exact survey chord. Inclination of the
// stonework is independent of longitudinal grade. The backs of the caps
// return into the tessellated soil even where the upper shoulder falls away.
function surface(track: Track, side: number, low: boolean) {
  const height = (i: number) =>
    low ? 0.418 + 0.021 * Math.sin(i * 0.7) : Math.max(0.12, retaining(i, side));
  function at(i: number, y: number, relief = 0): Point {
    const j = Math.floor(i);
    const x = (low ? 0.052 : 0.225) + y * (low ? 0.12 : 0.433) + relief;
    return transform(track, j, side)(x, y, (i - j) * 3);
  }
  function knot(i: number, y: number, relief = 0, shade = 1): Knot {
    return [at(i, y, relief), i * 0.83, (y - 0.032 * i) * 0.3, shade];
  }
  return { height, at, knot };
}
type Face = ReturnType<typeof surface>;

function stonework(
  mesh: StripMesh,
  face: Face,
  a: number,
  b: number,
  low: boolean,
  rng: SeededRng,
) {
  const { height, knot } = face;
  const n = Math.ceil(Math.max(height(a), height((a + b) / 2), height(b)) / 0.389);
  const step = Math.min(0.419, Math.max(height(a), height((a + b) / 2), height(b)) / n);
  for (let row = 0; row < 20; row++) {
    const bottom = row * step - 0.064;
    const upper = bottom + step;
    let i = a;
    while (i < b - 0.001) {
      const end = Math.min(b, i + (i === a && row % 2 ? 0.086 : rng.range(0.154, 0.231)));
      const u = i;
      i = end;
      const h = Math.min(height(u), upper),
        h2 = Math.min(height(end), upper);
      if (h < bottom + 0.081 || h2 < bottom + 0.081) continue;
      const pitch = rng.range(-0.013, 0.013);
      const m = low ? rng.range(0.014, 0.034) : rng.range(0.018, 0.069);
      const seam = 0.006,
        lift = 0.017;
      const tint = low ? 0x898276 : rng.next() > 0.77 ? 0x615e58 : 0x777367;
      const w = 0.45 + 0.16 * Math.cos((u + end) * 0.7) + 0.22 * Math.sin(u * 3.17 + row * 0.74);
      const brightness =
        (low ? 0.93 : 0.71) * rng.range(0.82, 1.17) * (0.76 + smoothstep(0, 0.57, bottom) * 0.25);
      const c = w > 0.69 && !low ? 0x676a4c : tint;
      const l = u + seam,
        r = end - seam;
      if (r - l < 0.008) continue;
      const front = [
        knot(l, bottom + lift, -m, brightness * 0.51),
        knot(r, bottom + lift, -m, brightness * 0.55),
        knot(r + pitch, h2 - lift, -m, brightness),
        knot(l + pitch, h - lift, -m, brightness * 0.89),
      ];
      const back = [
        knot(u, bottom, 0.007, 0.32),
        knot(end, bottom, 0.007, 0.32),
        knot(end + pitch, h2, 0.007, 0.57),
        knot(u + pitch, h, 0.007, 0.55),
      ];
      mesh.face(c, ...front);
      for (let j = 0; j < 4; j++) {
        const k = (j + 1) % 4;
        mesh.face(c, front[k]!, front[j]!, back[j]!, back[k]!);
      }
    }
  }
}

function cap(mesh: StripMesh, hill: Hillside, face: Face, a: number, b: number, low: boolean) {
  const row = (i: number) => {
    const h = face.height(i);
    const lip = h + 0.048;
    const back = low ? 0.81 : 1.03;
    const [x, y, z] = face.at(i, lip, back);
    const soil = hill.ground(x, z);
    const tail: Knot = [[x, Math.min(y - 0.04, soil - 0.095), z], i, 0.91, 0.58];
    return [
      face.knot(i, -0.17, 0.011, 0.32),
      face.knot(i, h, 0.011, 0.66),
      face.knot(i, h, -0.077, 0.56),
      face.knot(i, lip, -0.077, 0.85),
      face.knot(i, lip + 0.008, -0.055, 1),
      face.knot(i, lip + 0.008, 0.214, 0.9),
      face.knot(i, lip - 0.024, 0.25, 0.75),
      face.knot(i, lip - 0.054, back, 0.6),
      tail,
    ];
  };
  let previous = row(a);
  for (let n = a * 6 + 1; n <= b * 6; n++) {
    const next = row(n / 6);
    for (let j = 1; j < next.length; j++) {
      const color = j === 1 ? 0x3f3b37 : j < 7 ? 0x89897c : 0x676838;
      mesh.face(color, previous[j - 1]!, next[j - 1]!, next[j]!, previous[j]!);
    }
    previous = next;
  }
  // Bury both open ends at the stepped joint.
  for (const i of [a, b]) {
    const rim = row(i);
    mesh.face(0x65665a, rim[0]!, rim[2]!, rim[5]!, rim[7]!, rim[8]!);
  }
}

function weep(mesh: StripMesh, face: Face, i: number, y: number) {
  function circle(j: number, r: number, d: number, s: number): Knot {
    const a = (j * Math.PI) / 8;
    return face.knot(i + (Math.cos(a) * r) / 3, y + r * Math.sin(a), d, s);
  }
  for (let j = 0; j < 16; j++) {
    const a = circle(j, 0.061, -0.084, 0.83),
      b = circle(j + 1, 0.061, -0.084, 0.83);
    mesh.face(0x918d7e, circle(j, 0.083, -0.081, 0.87), circle(j + 1, 0.083, -0.081, 0.87), b, a);
    mesh.face(0x222322, a, b, face.knot(i, y, -0.077, 0.32));
  }
}

function netting(sheet: StripMesh, links: StripMesh, face: Face, a: number, b: number) {
  const at = (i: number, k: number) => {
    const sag = 0.035 * Math.sin(2 * Math.PI * i) ** 2;
    const h = lerp(0.09, face.height(i) + 0.023, k);
    const d = -0.107 - sag * Math.sin(Math.PI * k);
    return face.at(i, h, d);
  };
  function node(i: number, k: number): Knot {
    const p = at(i, k);
    return [p, i * 2.4, (p[1] - 200) * 0.8, 0.91];
  }
  for (let j = a * 8; j < b * 8; j++) {
    const u = j / 8,
      v = (j + 1) / 8;
    for (let row = 0; row < 6; row++) {
      const l = row / 6,
        h = (row + 1) / 6;
      sheet.face(0x6b6e65, node(u, l), node(v, l), node(v, h), node(u, h));
    }
    for (const k of [0, 1]) links.strand([at(u, k), at(v, k)], 0.012, 0x4e544f);
  }
  for (let i = a; i <= b; i++) {
    links.strand([at(i, 0), at(i, 0.5), at(i, 1)], 0.013, 0x555955);
    for (const k of [0.12, 0.81]) {
      const y = lerp(0.09, face.height(i) + 0.023, k);
      const panel = (s: number, t: number, d: number) =>
        face.knot(i + 0.027 * s, y + 0.081 * t, d, 0.65);
      const c = (s: number, t: number) => panel(s, t, -0.13);
      links.face(0x83857e, c(-1, -1), c(1, -1), c(1, 1), c(-1, 1));
      links.strand([face.at(i, y, 0.01), face.at(i, y, -0.162)], 0.029, 0x6e6a5d, 7);
    }
  }
}

function wireGrid() {
  const c = document.createElement('canvas');
  c.width = c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = 'black';
  g.fillRect(0, 0, 512, 512);
  for (let i = -8; i <= 8; i++) {
    for (const s of [-1, 1]) {
      g.beginPath();
      g.moveTo(i * 64, 0);
      g.lineTo(i * 64 + s * 512, 512);
      g.lineWidth = 1.67;
      g.strokeStyle = 'white';
      g.stroke();
    }
  }
  const map = new T.CanvasTexture(c);
  map.wrapS = map.wrapT = T.RepeatWrapping;
  map.anisotropy = 8;
  return map;
}

export function buildWalls(
  track: Track,
  hill: Hillside,
  scene: T.Scene,
  resources: Disposable[],
  map: T.Texture,
) {
  const growth = new StripMesh();
  const mesh = new StripMesh(),
    sheet = new StripMesh(),
    links = new StripMesh();
  const rng = new SeededRng(29688);
  for (const [a, b, side, low] of [
    [1890, 1933, 1, false],
    [1952, 1972, 1, false],
    [1968, 1997, -1, true],
    [2010, 2068, -1, false],
  ] as const) {
    const face = surface(track, side, low);
    cap(mesh, hill, face, a, b, low);
    stonework(mesh, face, a, b, low, rng);
    if (low) continue;
    ivy(growth, face, a, b, side);
    for (let i = a + 1.5; i < b; i += 2.3) {
      if (face.height(i) > 0.78) weep(mesh, face, i, 0.34);
    }
    if (a === 1890) netting(sheet, links, face, 1895, 1925);
    if (a === 1952) netting(sheet, links, face, 1956, 1967);
  }
  const base = { vertexColors: true, side: T.DoubleSide };
  attach(scene, resources, 'creepers', growth.geometry(), new T.MeshLambertMaterial(base));
  const rock = new T.MeshStandardMaterial({
    ...base,
    roughness: 0.91,
    map,
    bumpMap: map,
    bumpScale: 0.009,
  });
  const grid = wireGrid();
  resources.push(grid);
  const fence = new T.MeshStandardMaterial({
    ...base,
    metalness: 0.29,
    roughness: 0.54,
    alphaMap: grid,
    alphaTest: 0.34,
  });
  attach(scene, resources, 'retaining course', mesh.geometry(), rock);
  attach(scene, resources, 'slope net', sheet.geometry(), fence, false);
  attach(
    scene,
    resources,
    'ties',
    links.geometry(),
    new T.MeshStandardMaterial({ ...base, roughness: 0.51, metalness: 0.33 }),
  );
}

import * as T from 'three';
import type { Canopy } from './haruna-canopy';
import { SeededRng, lerp, smoothstep } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import type { Disposable, Point } from './mesh-batch';
import { transform } from './haruna-bank';
import { ivy } from './haruna-ivy';
import { attach } from './haruna-mesh';
import { retaining } from './haruna-contours';
import { StripMesh, type Knot } from './haruna-sweep';
import { soilCoordinates, type Hillside } from './haruna-earth';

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
      // Rain leaves dark fans at the foot of the wall. Align the fans
      // across courses, widening out where they meet the gutter seat.
      const flow = Math.sin(u * 2.81 + 0.34 * bottom) + 0.56 * Math.cos(u * 7.13);
      const stain = smoothstep(0.19, 1.39, flow - 0.42 * bottom);
      const c = stain > 0.69 ? 0x5d604a : w > 0.69 && !low ? 0x676a4c : tint;
      const dry = brightness * (1 - 0.41 * stain);
      const l = u + seam,
        r = end - seam;
      if (r - l < 0.008) continue;
      const front = [
        knot(l, bottom + lift, -m, dry * 0.41),
        knot(r, bottom + lift, -m, dry * 0.53),
        knot(r + pitch, h2 - lift, -m, dry),
        knot(l + pitch, h - lift, -m, dry * 0.89),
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

function cap(
  mesh: StripMesh,
  backfill: StripMesh,
  verge: Point[],
  hill: Hillside,
  face: Face,
  a: number,
  b: number,
  low: boolean,
) {
  const roots = new SeededRng(3918 + a);
  const row = (i: number, seam = false) => {
    const h = face.height(i),
      lip = h + (seam ? 0.039 : 0.048);
    const slab = (y: number, d: number, c: number): Knot => {
      const p = face.at(i, y, d);
      return [p, i * 1.43, (y - h + d) * 0.618, c * (seam ? 0.66 : 1)];
    };
    const earth = (t: number): Knot => {
      const back = low ? 0.91 : 1.21;
      const depth = lerp(0.25, back, t);
      const [x, y, z] = face.at(i, lip - 0.024, depth);
      const bed = hill.ground(x, z);
      const crest = Math.sin(i * 14.67 + t) + 0.59 * Math.sin(i * 37.7 - 0.53 * t);
      const rise = 0.064 * Math.sin(Math.PI * t) * crest;
      const top = lerp(y, bed - 0.064, smoothstep(0.05, 1, t)) + rise;
      return [
        [x, top, z],
        ...soilCoordinates(x, top, z),
        0.52 + smoothstep(0, 0.76, t) * 0.24 + 0.115 * crest,
      ];
    };
    return [
      slab(-0.17, 0.011, 0.32),
      slab(h, 0.011, 0.66),
      slab(h, -0.077, 0.56),
      slab(lip, -0.077, 0.85),
      slab(lip + 0.008, -0.055, 1),
      slab(lip + 0.008, 0.214, 0.9),
      slab(lip - 0.024, 0.25, 0.75),
      earth(0),
      earth(0.27),
      earth(0.58),
      earth(0.82),
      earth(1),
    ];
  };
  let previous = row(a, true);
  const insert = (next: Knot[]) => {
    for (let j = 1; j < next.length; j++) {
      // Duplicate the lip with the ground UVs on the earthen side.
      if (j === 7) continue;
      const color = j === 1 ? 0x3f3b37 : j < 7 ? 0x89897c : 0x696038;
      (j < 7 ? mesh : backfill).face(color, previous[j - 1]!, next[j - 1]!, next[j]!, previous[j]!);
    }
    // Seed small tufts on the actual return, before its outer edge
    // disappears into the slope. Keep the mortar and drain free.
    const p = next[8]![0];
    const density = 0.5 + 0.24 * Math.cos(p[0] * 1.41 - p[2] * 1.13) + 0.13 * Math.sin(p[0] * 0.7);
    if (roots.next() < density) verge.push(next[roots.next() < 0.58 ? 8 : 9]![0]);
    previous = next;
  };
  for (let n = a * 12; n < b * 12; n++) {
    if (n % 6 === 0) insert(row(n / 12 + 0.004));
    if ((n + 1) % 6 === 0) insert(row((n + 1) / 12 - 0.004));
    insert(row((n + 1) / 12, (n + 1) % 6 === 0));
  }
  for (const i of [a, b]) {
    const r = row(i, true);
    mesh.face(0x65665a, r[0]!, r[2]!, r[5]!, r[6]!);
    const foot = r[0]![0];
    backfill.face(0x625739, [foot, ...soilCoordinates(...foot), 0.41], ...r.slice(7));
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
  grit: T.Texture,
  soil: T.Texture,
  canopy?: Canopy,
) {
  const growth = new StripMesh(),
    coping = new StripMesh(),
    fill = new StripMesh();
  const mesh = new StripMesh(),
    sheet = new StripMesh(),
    links = new StripMesh();
  const rng = new SeededRng(29688);
  const verge: Point[] = [];
  for (const [a, b, side, low] of [
    [1890, 1933, 1, false],
    [1952, 1972, 1, false],
    [1968, 1997, -1, true],
    [2010, 2068, -1, false],
    [2075, 2100, -1, false],
    [2127, 2147, -1, false],
    [2157, 2176, -1, false],
    [2192, 2220, -1, false],
  ] as const) {
    const face = surface(track, side, low);
    cap(coping, fill, verge, hill, face, a, b, low);
    stonework(mesh, face, a, b, low, rng);
    if (low) continue;
    ivy(growth, face, a, b, side);
    for (let i = a + 1.5; i < b; i += 2.3) {
      if (face.height(i) > 0.78) weep(mesh, face, i, 0.34);
    }
    if (a === 1890) netting(sheet, links, face, 1895, 1925);
    if (a === 2127) netting(sheet, links, face, 2131, 2140);
    if (a === 1952) netting(sheet, links, face, 1956, 1967);
  }
  const standard = (opts: T.MeshStandardMaterialParameters) =>
    canopy?.surface(opts) ?? new T.MeshStandardMaterial(opts);
  const base = { vertexColors: true, side: T.DoubleSide };
  attach(
    scene,
    resources,
    'creepers',
    growth.geometry(),
    canopy?.diffuse(base) ?? new T.MeshLambertMaterial(base),
  );
  attach(
    scene,
    resources,
    'earthen bank',
    hill.bedIn(fill.geometry()),
    standard({
      ...base,
      map: soil,
      bumpMap: soil,
      bumpScale: 0.012,
      roughness: 0.94,
    }),
  );
  attach(
    scene,
    resources,
    'coping',
    coping.geometry(),
    standard({
      ...base,
      map: grit,
      bumpMap: grit,
      bumpScale: 0.003,
      roughness: 0.83,
    }),
  );
  const rock = standard({
    ...base,
    roughness: 0.91,
    map,
    bumpMap: map,
    bumpScale: 0.009,
  });
  const grid = wireGrid();
  resources.push(grid);
  const fence = standard({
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
    standard({ ...base, roughness: 0.51, metalness: 0.33 }),
  );
  return verge;
}

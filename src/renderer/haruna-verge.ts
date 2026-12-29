import * as T from 'three';
import type { Canopy } from './haruna-canopy';
import type { Node } from 'three/webgpu';
import { blades } from './haruna-undergrowth';
import type { Track } from '../shared/circuit/track';
import { cutFirst } from '../shared/haruna-section';
import { openingEnd } from './haruna-opening';
import { SeededRng, smoothstep } from '../shared/math';
import type { Disposable, Point } from './mesh-batch';
import { StripMesh, type Knot } from './haruna-sweep';
import type { Hillside } from './haruna-earth';
import { transform } from './haruna-bank';
import { apronHeight, hasDrain } from './haruna-drain';
import { attach } from './haruna-mesh';

type Anchor = ReturnType<typeof transform>;

// A small plant or a fallen leaf follows the road grade, with independent
// highlights on the two sides of its curled central crease.
function leaflet(
  mesh: StripMesh,
  at: Anchor,
  r: number,
  s: number,
  angle: number,
  l: number,
  w: number,
  y: number,
  tip: number,
  arch: number,
  color: number,
  f: number,
) {
  const point = (t: number, u: number, v: number, k: number): Knot => [
    at(
      r + l * t * Math.cos(angle) - w * u * Math.sin(angle),
      y + v,
      s + l * t * Math.sin(angle) + w * u * Math.cos(angle),
    ),
    0,
    0,
    k * f,
  ];
  const slice = (t: number) => {
    const v = Math.sin(Math.PI * t ** 0.808),
      h = tip * t + v * arch;
    const value = 0.49 + 0.617 * Math.sin(t * 1.86);
    const curl = 0.19 * Math.sin(angle * 1.47);
    return [
      point(t, -v * 0.89, h - w * v * (0.28 + curl), value * 0.79),
      point(t, 0, h, value * 1.1),
      point(t, v, h - w * v * (0.37 - curl), value * 0.64),
    ] as const;
  };
  let a = slice(0);
  for (const t of [0.19, 0.41, 0.64, 0.88, 1]) {
    const b = slice(t);
    mesh.face(color, a[0], b[0], b[1], a[1]);
    mesh.face(color, a[1], b[1], b[2], a[2]);
    a = b;
  }
}

function pebble(mesh: StripMesh, at: Anchor, r: number, s: number, rng: SeededRng, base: number) {
  const w = rng.range(0.007, 0.026),
    h = w * rng.range(0.31, 0.89);
  const tint = [0x918473, 0x504844, 0x524f4f, 0x756455][Math.floor(4 * rng.next())]!;
  const yaw = rng.next() * Math.PI * 2;
  const top: Knot = [at(r + 0.38 * w, h + base, s + 0.12 * w), 0, 0, 1.19];
  let prev: Knot | undefined;
  for (let j = 0; j <= 5; j++) {
    const a = yaw + j * Math.PI * 0.4;
    const p: Knot = [at(r + w * Math.cos(a), base - 0.002, s + 1.41 * w * Math.sin(a)), 0, 0, 0.41];
    if (prev) mesh.face(tint, prev, p, top);
    prev = p;
  }
}

const old = [0x895631, 0x726339, 0xa88b43, 0x957051, 0x695a38, 0x60513d, 0x653d29, 0xb49256];
const green = [0x778238, 0x728333, 0x61743c, 0x4d612a, 0x777535];

function scatter(
  mesh: StripMesh,
  at: Anchor,
  rng: SeededRng,
  drain: boolean,
  growth: number,
  i: number,
  side: number,
) {
  const n = drain ? 9 : 16;
  for (let j = 0; j < n; j++) {
    const t = rng.next();
    const r = drain ? -0.411 - (0.974 - 0.411) * t ** 2 : -0.064 - 0.947 * t ** 1.66;
    const s = rng.range(0.114, 2.88);
    const patch = Math.sin(2.62 * s + 3 * growth) + growth * 0.6;
    if (patch < -0.21 && rng.next() < 0.72) continue;
    const k = 1 + Math.floor((1 + 0.49 * patch) * rng.range(1, 6));
    for (let leaf = 0; leaf < k; leaf++) {
      const u = Math.min(-0.024, r + rng.range(-0.093, 0.094));
      const v = s + rng.range(-0.118, 0.118);
      // Sump slides and grates sit 24 mm above the road. Debris gathers
      // against the outer seam and occasionally catches the lip.
      const base = drain ? apronHeight(u, i + v / 3, side) : 0;
      if (rng.next() < 0.372) {
        pebble(mesh, at, u, v, rng, base);
        continue;
      }
      const l = rng.range(0.026, 0.133);
      const color = old[Math.floor(rng.next() * old.length)]!;
      leaflet(
        mesh,
        at,
        u,
        v,
        rng.range(0, 6.28),
        l,
        l * rng.range(0.128, 0.351),
        0.002 + base,
        l * rng.range(0.016, 0.17),
        l * rng.range(0.016, 0.163),
        color,
        rng.range(0.38, 1.18),
      );
    }
  }
  if (drain) return;
  const nTufts = Math.ceil(38 + growth * 13);
  for (let j = 0; j < nTufts; j++) {
    const s = 3 * rng.next();
    const r = -rng.range(0.02, 0.63);
    const mix = Math.sin(4.14 * s + r * 6.7) + growth * 0.47 + 1.44 * smoothstep(-0.56, -0.17, r);
    if (mix < -0.61) continue;
    const size = rng.range(0.032, 0.099) * (0.84 + 0.163 * mix);
    const active = green[Math.floor(rng.next() * green.length)]!;
    const color = rng.next() > 0.23 ? active : old[Math.floor(rng.next() * old.length)]!;
    const shade = rng.range(0.43, 0.96);
    for (let k = 0; k < 6; k++) {
      const a = k * 2.443 + rng.range(-0.74, 0.73);
      const len = size * rng.range(0.37, 1.18);
      leaflet(
        mesh,
        at,
        r,
        s,
        a,
        len,
        len * rng.range(0.076, 0.268),
        -0.007,
        rng.range(0.12, 0.79) * size,
        size * rng.range(0.08, 0.314),
        color,
        shade,
      );
    }
  }
}

function twig(mesh: StripMesh, at: Anchor, rng: SeededRng, drain: boolean) {
  const r = rng.range(-0.88, drain ? -0.587 : -0.27),
    s = rng.range(0.12, 2.57);
  const sign = rng.next() > 0.5 ? 1 : -1;
  const l = rng.range(0.047, 0.233);
  const p: Point = at(r, 0.007, s);
  const q: Point = at(r + sign * l * 0.24, 0.008, s + l * 0.41);
  const tip: Point = at(r + sign * l * 0.28, 0.004, s + l);
  mesh.strand([p, q, tip], 0.0047, 0x554737, 4);
  mesh.strand([q, at(r + sign * l * 0.51, 0.009, s + l * 0.62)], 0.0028, 0x7f6045, 4);
}

// Bury the outside of the shoulder in loose aggregate. The contact
// strips are on the far side of the final physical edge, never above it.
function skirt(mesh: StripMesh, hill: Hillside, at: Anchor, i: number) {
  function sample(u: number) {
    const s = i + u;
    const outer = 0.463 + 0.082 * Math.sin(s * 7.71);
    const [x, , z] = at(outer, 0, u * 3);
    const y = hill.ground(x, z);
    const toe: Point = [x, y - 0.057, z];
    const p: Knot = [at(-0.014, -0.004, u * 3), s * 0.71, 0, 0.8];
    const a: Knot = [at(0.007, 0, u * 3), s * 0.71, 0.012, 1];
    const b: Knot = [at(0.148, -0.039 - 0.021 * Math.cos(s * 13.73), u * 3), s * 0.71, 0.041, 0.64];
    const c: Knot = [toe, s * 0.71, 0.143, 0.52];
    return [p, a, b, c];
  }
  let last = sample(0);
  for (let k = 1; k <= 8; k++) {
    const next = sample(k / 8);
    for (let j = 0; j < 3; j++) mesh.face(0x746039, last[j]!, next[j]!, next[j + 1]!, last[j + 1]!);
    last = next;
  }
}
export function layVerge(
  track: Track,
  hill: Hillside,
  soil: T.Texture,
  scene: T.Scene,
  resources: Disposable[],
  power: Node<'float'>,
  canopy?: Canopy,
) {
  const rng = new SeededRng(23489);
  const mat = blades(power, 3.07, canopy);
  const mesh = new StripMesh(),
    toe = new StripMesh();
  for (let i = cutFirst; i < openingEnd; i++)
    for (const side of [-1, 1]) {
      const at = transform(track, i, side);
      const drain = hasDrain(i, side);
      const growth = Math.sin(i * 0.31 + side * 2.1) + Math.cos(i * 0.87 - 0.91 * side);
      skirt(toe, hill, at, i);
      scatter(mesh, at, rng, drain, growth, i, side);
      if (rng.next() < 0.39) twig(mesh, at, rng, drain);
    }
  const edge = { side: T.DoubleSide, vertexColors: true, map: soil };
  attach(
    scene,
    resources,
    'shoulder return',
    toe.geometry(),
    canopy?.diffuse(edge) ?? new T.MeshLambertMaterial(edge),
  );
  const geo = mesh.geometry();
  const normals = geo.getAttribute('normal');
  for (let i = 0; i < normals.count; i++) {
    const q = normals.getY(i) < 0 ? -1 : 1;
    const x = q * normals.getX(i),
      y = q * normals.getY(i) + 0.68,
      z = q * normals.getZ(i);
    const f = 1 / Math.hypot(x, y, z);
    normals.setXYZ(i, x * f, y * f, z * f);
  }
  attach(scene, resources, 'verge', geo, mat);
}

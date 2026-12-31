import * as THREE from 'three';
import { lerp, SeededRng, smoothstep } from '../shared/math';
import { arenaAxis, arcCount } from '../shared/circuit/gp-arena';
import type { Track } from '../shared/circuit/track';
import { offset } from './circuit-location';
import { MeshBatch, type Point } from './mesh-batch';

// Coordinates in the existing fan. One unit is a six-degree seating bay.
// The short maintenance flight meets the last public aisle across the upper walk.
const divisions = 10,
  aisle = 18.5,
  halfFlight = 2 / divisions,
  crest = 42.54,
  upper = 1.56,
  lower = -0.48,
  steps = 12;

// Keep the original radius at each bay boundary. Evaluating the clamp
// inside bay 4 instead would cut the corner towards the crash barrier.
const edgeRadius = (bay: number) => Math.max(34.5, 41.8 - bay * 1.62);

function section(track: Track, k: number) {
  const axis = arenaAxis(track, k - 0.5);
  const at = (r: number, y: number, along = 0) => offset(axis, r, y, along);
  const bay = Math.floor(k);
  const edge = lerp(edgeRadius(bay), edgeRadius(bay + 1), k - bay);
  const gap = Math.abs(k - aisle);
  // The apron pinches out against the upstream cheek. It broadens at
  // the downstream return, leaving a steeper, retained end to the bank.
  const apron = 2.95 + 0.54 * smoothstep(5, 13, k) + 1.73 * smoothstep(19, arcCount, k);
  const toe =
    edge + Math.min((crest - edge) * 0.6, lerp(3.59, apron, smoothstep(halfFlight, 1.3, gap)));
  const radius = (t: number) => lerp(toe, crest, t);
  const rise = (t: number) => lerp(lower, upper, t);
  const soil = (t: number) => {
    const shoulder = Math.sin(Math.PI * t);
    const round = shoulder * (0.21 - 0.36 * t + 0.048 * Math.sin(2.2 * k + 4 * t));
    return at(radius(t), rise(t) + 0.15 * (1 - t) + round * smoothstep(halfFlight, 0.55, gap));
  };
  return { at, edge, toe, radius, rise, soil, gap };
}

type Section = ReturnType<typeof section>;
type Panel = (color: number, a: Point, b: Point, c: Point, d: Point) => void;

// Poured treads meet the two levels without a slope showing through.
// Raised cheeks support both handrails and close the turf cut on each side.
function flight(a: Section, b: Section, quad: Panel) {
  for (let i = 0; i < steps; i++) {
    const t = i / steps,
      u = (i + 1) / steps;
    const y = a.rise(t),
      h = a.rise(u),
      r = a.radius(t),
      s = a.radius(u);
    quad(0x888a84, a.at(r, y), b.at(r, y), b.at(r, h - 0.036), a.at(r, h - 0.036));
    quad(0xbcbbae, a.at(r, h), b.at(r, h), b.at(s, h), a.at(s, h));
    quad(0xdad6c7, a.at(r, h - 0.036), b.at(r, h - 0.036), b.at(r, h), a.at(r, h));
  }
  for (const { at, radius, rise } of [a, b]) {
    const start = radius(0);
    quad(
      0x777973,
      at(start, lower),
      at(crest, upper - 0.06),
      at(crest, upper + 0.23),
      at(start, lower + 0.28),
    );
    quad(
      0x596064,
      at(start, lower + 1.15, -0.036),
      at(crest, upper + 1.15, -0.036),
      at(crest, upper + 1.15, 0.036),
      at(start, lower + 1.15, 0.036),
    );
    quad(
      0x515b5b,
      at(start, lower + 1.08),
      at(crest, upper + 1.08),
      at(crest, upper + 1.15),
      at(start, lower + 1.15),
    );
    for (const t of [0, 1 / 3, 2 / 3, 1]) {
      const r = radius(t),
        h = rise(t);
      quad(
        0x525b5f,
        at(r, h + 0.18, -0.034),
        at(r, h + 0.18, 0.034),
        at(r, h + 1.12, 0.034),
        at(r, h + 1.12, -0.034),
      );
    }
  }
}

// The lower seam collects fine material. Foot traffic wears out the
// shoulders of the stair. Only the pinched upstream end needs a hard face.
function cover(k: number, t: number) {
  const exposure =
    Math.sin(k * 1.65 + 3 * t) +
    0.62 * Math.sin(4.1 * k - 8 * t) +
    0.31 * Math.sin(11 * k + 13 * t);
  const foot = smoothstep(0.18, 0.47 + 0.07 * exposure, Math.abs(k - aisle));
  const turf = new THREE.Color(0x536139).lerp(
    new THREE.Color(0x9b984e),
    smoothstep(-1.1, 1.7, exposure + 0.76 * t),
  );
  const worn = new THREE.Color(0xa58b63);
  const seam = smoothstep(0.01, 0.13 + 0.055 * exposure, t);
  const slope = worn
    .lerp(turf, foot * seam)
    .multiplyScalar(0.72 + 0.28 * seam - 0.3 * smoothstep(0.88, 1, t));
  return new THREE.Color(0x807f74).lerp(slope, smoothstep(1.5, 3.4, k));
}

export function shoulder(track: Track) {
  const bank = new MeshBatch();
  const quad: Panel = (color, a, b, c, d) => bank.quad(color, a, b, c, d);
  const paints = new Map<number, THREE.Color[]>();
  const startFlight = (aisle - halfFlight) * divisions,
    endFlight = (aisle + halfFlight) * divisions;
  const slices = Array.from({ length: arcCount * divisions + 1 }, (_, i) =>
    section(track, i / divisions),
  );
  for (let i = 0; i < slices.length - 1; i++) {
    const a = slices[i]!,
      b = slices[i + 1]!;
    const k = i / divisions;
    const stairs = i >= startFlight && i < endFlight;
    const strip = (color: number, r: number, y: number, s: number, h: number) => {
      quad(color, a.at(r, y), b.at(r, y), b.at(s, h), a.at(s, h));
    };
    quad(0x514f48, a.at(a.edge, -5), b.at(b.edge, -5), b.at(b.edge, lower), a.at(a.edge, lower));
    quad(
      0x666764,
      a.at(a.edge, lower),
      b.at(b.edge, lower),
      b.at(b.toe - 0.12, lower - 0.035),
      a.at(a.toe - 0.12, lower - 0.035),
    );
    quad(
      0x373d3c,
      a.at(a.toe - 0.12, lower - 0.035),
      b.at(b.toe - 0.12, lower - 0.035),
      b.at(b.toe, lower),
      a.at(a.toe, lower),
    );
    strip(0x535456, crest, upper, 44.53, 1.62);
    strip(0xc4c3b8, 42.67, 1.58, 42.78, 1.58);
    if (stairs) continue;
    quad(0xaaa79b, a.at(a.toe, lower), b.at(b.toe, lower), b.soil(0), a.soil(0));
    const start = bank.vertexCount;
    const colors: THREE.Color[] = [];
    for (let n = 0; n < steps; n++) {
      const t = n / steps,
        u = (n + 1) / steps;
      quad(0xffffff, a.soil(t), b.soil(t), b.soil(u), a.soil(u));
      const l = cover(k, t),
        r = cover(k + 1 / divisions, t),
        h = cover(k + 1 / divisions, u);
      colors.push(l, r, h, l, h, cover(k, u));
    }
    paints.set(start, colors);
    for (const h of [1.94, 2.53]) strip(0x474a46, crest, h, crest, h + 0.068);
  }
  flight(slices[startFlight]!, slices[endFlight]!, quad);
  for (let i = 0; i < slices.length; i += divisions / 2) {
    const p = slices[i]!;
    if (p.gap < halfFlight) continue;
    const post = (y: number, d: number) => p.at(crest, y, d);
    quad(0x4c5156, post(upper, -0.043), post(upper, 0.043), post(2.63, 0.043), post(2.63, -0.043));
  }
  for (const p of [slices[0]!, slices[slices.length - 1]!]) {
    const base = (r: number) => p.at(r, -5);
    quad(0x64635b, base(p.edge), p.at(p.edge, lower), p.at(p.toe, lower), base(p.toe));
    for (let i = 0; i < steps; i++) {
      const t = i / steps,
        u = (i + 1) / steps;
      quad(0x73736a, base(p.radius(t)), p.soil(t), p.soil(u), base(p.radius(u)));
    }
  }
  const geo = bank.build();
  const color = geo.getAttribute('color'),
    pos = geo.getAttribute('position');
  for (const [start, colors] of paints)
    colors.forEach(({ r, g, b }, i) => color.setXYZ(start + i, r, g, b));
  const uv = new THREE.BufferAttribute(new Float32Array(2 * pos.count), 2);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i),
      y = pos.getY(i),
      z = pos.getZ(i);
    uv.setXY(i, (x * 0.87 + z * 0.49) / 3, (z * 0.87 - x * 0.49 + y * 0.43) / 3);
  }
  geo.setAttribute('uv', uv);
  return geo;
}

export function raked() {
  const side = 256,
    data = new Uint8Array(side * side * 4),
    rng = new SeededRng(61);
  for (let i = 0; i < data.length; i += 4) {
    const x = (i / 4) % side,
      y = Math.floor(i / (4 * side));
    const rake = Math.sin(0.54 * y + Math.sin(0.038 * x) * 1.64);
    const wet = Math.sin(0.12 * y + 0.63 * rake) + Math.cos(0.159 * x - 0.05 * y);
    const gravel = 175 + 13 * rake + 18 * wet + rng.range(-79, 79);
    data.fill(Math.min(255, gravel), i, i + 3);
    data[i + 3] = 255;
  }
  const map = new THREE.DataTexture(data, side, side);
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.generateMipmaps = true;
  map.magFilter = THREE.LinearFilter;
  map.minFilter = THREE.LinearMipmapLinearFilter;
  map.needsUpdate = true;
  return map;
}

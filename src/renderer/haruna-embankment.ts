import * as T from 'three';
import type { Track } from '../shared/circuit/track';
import { meadowEnd, faces, villageStart, openingEnd } from '../shared/haruna-districts';
import { cutFirst } from '../shared/haruna-section';
import { SeededRng, lerp, smoothstep } from '../shared/math';
import type { Tree } from './haruna-coppice';
import type { Furrow } from './haruna-undergrowth';
import type { Disposable } from './mesh-batch';
import { transform } from './haruna-bank';
import type { Hillside } from './haruna-earth';
import type { relief } from './circuit-relief';
import { routeEdge } from './haruna-line';
import { repeat, type WaysideKit } from './haruna-wayside';
import { attach, RoadLayer } from './haruna-mesh';
import { StripMesh, type Knot } from './haruna-sweep';

// A pair of grades joins each 3 m chord. Retain both heights at joints
// where the cut enters the soil. Each crossfall is measured independently.
type Field = ReturnType<typeof relief>;
type Grade = { top: number; foot: number; knots: Knot[] };

function profile(track: Track, field: Field, hill: Hillside, i: number, side: number): Grade {
  const end = i === track.points.length - 1;
  const along = transform(track, i - Number(end), side);
  const at = (r: number, y = 0) => along(r, y, end ? 3 : 0);
  const meadow = i < meadowEnd;
  const wall = faces.find(([a, b, s]) => s === side && i >= a && i <= b && routeEdge(a));
  const transition = smoothstep(0, 4, Math.max(cutFirst - i, i - openingEnd));
  const foot = 0.49 + 0.047 * Math.cos(i * 0.13 + side * 1.72);
  const [a, base, b] = at(8);
  const rise = Math.max(0, hill.ground(a, b) - base);
  const top = wall
    ? smoothstep(0, 3.6, Math.min(i - wall[0], wall[1] - i)) *
      Math.min(3.05, 0.86 + rise * 0.275 + 0.135 * Math.cos(i * 0.41))
    : 0;
  const heel = foot + top * 0.22;
  const [x, , z] = at(6.6);
  const gap = field.closest(x, z).d;
  const run = Math.max(heel + 1.08, Math.min(6.6, 3.19 + gap * 0.57));
  const lane = track.points[i]!.s;
  const wet = 0.822 + 0.084 * Math.cos(i * 0.62 + side * 1.72) + 0.072 * Math.sin(i * 1.07);
  const knots: Knot[] = [];
  function add(r: number, h: number, light: number, sink = 0, pigment?: number) {
    const p: [number, number, number] = [...at(r, h)];
    const y = hill.ground(p[0], p[2]) - sink;
    p[1] = lerp(y, p[1], transition);
    if (!knots.length) p[1] = at(0, -0.007)[1];
    knots.push([p, lane / 3.55, (r * 0.69 + p[1] * 0.6) / 3.55, wet * light, pigment]);
  }
  // Gravel shelf, damp foot and a battered back with the same lean as
  // the ashlar facing. The last strip disappears into the actual triangle.
  add(0, -0.007, 0.51);
  add(foot - 0.061, -0.034, 0.73);
  add(heel, top - 0.057, 0.64);
  add(heel + 0.213, top - 0.048, 0.86);
  const g = at(run);
  const target = hill.ground(g[0], g[2]) - g[1];
  for (const t of [0.21, 0.52, 0.79, 1]) {
    const r = lerp(heel + 0.213, run, t);
    const f = (meadow ? 0.084 : 0.167) * Math.sin(i * 0.93 + side * 0.71 + t * 4.34);
    const amount = top > 0 ? t : smoothstep(0, 1, t);
    const height = lerp(top - 0.055, target - 0.37, amount) + f * Math.sin(t * Math.PI);
    const stream =
      Math.cos(i * 0.119 + side * 2.4 + t * 3.31) + Math.sin(i * 0.399 + side * 0.43 - t * 2.51);
    const moss = smoothstep(0.14, 0.9, t + stream * 0.25);
    const pigment = meadow
      ? 0xa08a50
      : i >= villageStart
        ? 0x746a57
        : moss > 0.74
          ? 0x666d3c
          : moss > 0.31
            ? 0x75663a
            : 0x705639;
    add(r, height, 0.82 + 0.13 * stream + 0.19 * moss, 0.2 * t, pigment);
  }
  return { top, foot, knots };
}

function course(
  c: RoadLayer<keyof WaysideKit>,
  a: Grade,
  b: Grade,
  i: number,
  side: number,
  at: ReturnType<typeof transform>,
) {
  const sections = Math.max(a.top, b.top);
  const n = Math.ceil(sections / 1.19);
  for (let k = 0; k < n; k++) {
    const block = (i * 13 + k * 7) % 3 === 0 ? 'Batter1' : 'Batter0';
    c.add(
      block,
      (x, y, z) => {
        const t = z / 3,
          along = (y + k) / n;
        const h = lerp(a.top, b.top, t) * along;
        return at(lerp(a.foot, b.foot, t) + x - y * 0.22 + h * 0.22, h - 0.036, z);
      },
      0xaaa99e,
      0.82 + 0.12 * Math.cos(i * 0.37 + side) + k * 0.12,
      i,
    );
  }
  if (n || (side < 0 && i < meadowEnd) || i >= villageStart)
    c.add('Ditch', at, 0xe2dfda, 0.85 + 0.085 * Math.sin(i * 1.37), i);
}

export function embankments(
  track: Track,
  field: Field,
  hill: Hillside,
  kit: WaysideKit,
  scene: T.Scene,
  resources: Disposable[],
  soil: T.Texture,
  grit: T.Texture,
) {
  const growth: Furrow[] = [];
  const shrubs: Tree[] = [];
  const seed = new SeededRng(519321);
  const shared = { vertexColors: true, side: T.DoubleSide, roughness: 0.93 };
  const masonry = new T.MeshStandardMaterial({
    ...shared,
    map: grit,
    bumpMap: grit,
    bumpScale: 0.021,
  });
  const bed = new T.MeshStandardMaterial({ ...shared, map: soil, bumpMap: soil, bumpScale: 0.015 });
  const stems = new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide });
  resources.push(stems);
  const tufts = repeat(scene, resources);
  const rng = new SeededRng(33150);
  for (const side of [-1, 1]) {
    const grades = track.points.map((_, i) =>
      routeEdge(i) || i === cutFirst ? profile(track, field, hill, i, side) : undefined,
    );
    for (let start = 0; start < grades.length - 1; start += 64) {
      const earth = new StripMesh();
      const modules = new RoadLayer<keyof WaysideKit>();
      let used = false,
        faces = false;
      for (let i = start; i < Math.min(start + 64, grades.length - 1); i++) {
        if (!routeEdge(i)) continue;
        used = true;
        const a = grades[i]!,
          b = grades[i + 1]!;
        const at = transform(track, i, side);
        course(modules, a, b, i, side, at);
        faces ||= a.top + b.top > 0 || (side < 0 && i < meadowEnd) || i >= villageStart;
        const meadow = i < meadowEnd;
        const tint = meadow ? 0x958550 : i >= villageStart ? 0x71665b : 0x685939;
        for (let k = 1; k < a.knots.length; k++) {
          const l = a.knots[k - 1]!,
            r = a.knots[k]!,
            u = b.knots[k - 1]!,
            v = b.knots[k]!;
          if (k === 2 && Math.max(a.top, b.top) > 0) {
            earth.face(0x353633, l, u, v, r);
            continue;
          }
          const color = k === 1 ? 0x766552 : tint;
          if (side < 0) earth.face(color, l, u, v, r);
          else earth.face(color, l, r, v, u);
          if (k < 4 || (i >= villageStart && !(side > 0 && i >= 3140 && i < 3162))) continue;
          const wave =
            Math.cos(i * 0.084 + side * 3.4 + k * 0.51) + Math.sin(i * 0.24 + side * 0.71);
          // Keep roots on the dressed face. The safety lattice can be more than a metre below it.
          if (!meadow && k === 4 && a.top + b.top === 0) {
            const n = Math.max(1, Math.floor(5 + wave * 2.6));
            for (let j = 0; j < n; j++) {
              const p = at(seed.range(-0.39, 0.22), -0.037, ((j + seed.next()) * 3) / n);
              growth.push([
                seed.next() > 0.81 ? 'straw' : 'sedge',
                p,
                seed.range(0.29, 0.78),
                seed.range(0.71, 1.04),
              ]);
            }
          }
          const count = meadow
            ? Math.max(1, Math.floor(4.1 + wave * 1.9))
            : Math.max(1, Math.floor((k < 6 ? 2.7 : 3.1) + wave * 1.47));
          for (let m = 0; m < count; m++) {
            const t = rng.next(),
              f = rng.next(),
              p: [number, number, number] = [0, 0, 0];
            for (const j of [0, 1, 2] as const) {
              p[j] =
                t > f
                  ? l[0][j] * (1 - t) + u[0][j] * (t - f) + v[0][j] * f
                  : l[0][j] * (1 - f) + r[0][j] * (f - t) + v[0][j] * t;
            }
            const root = hill.ground(p[0], p[2]);
            if (!meadow) {
              p[1] = Math.max(root, p[1]);
              const gap = field.closest(p[0], p[2]).d;
              if (gap < 0.73) continue;
              const [x, y, z] = p;
              const band =
                wave * 0.41 + Math.cos(x * 1.61 + z * 0.71) + Math.sin(x * 1.27 - z * 1.32);
              const value = 0.92 + 0.114 * band;
              if (gap > 2.64 && k >= 5 && seed.next() < 0.163 + wave * 0.105) {
                const wide = seed.range(0.64, 1.35);
                shrubs.push({
                  x,
                  y: y - 0.042,
                  z,
                  wide,
                  tall: seed.range(0.46, 1.04),
                  deep: wide * seed.range(0.68, 1.03),
                  yaw: seed.range(0, 6.28),
                  form: 14 + Math.floor(seed.next() * 3),
                  warm: band * 0.38,
                  light: value,
                  gold: smoothstep(0.87, 2.17, band) * 0.27,
                });
              } else if (band > -0.81) {
                const kind = band > 0.5 ? 'bamboo' : seed.next() > 0.33 ? 'fern' : 'straw';
                growth.push([kind, p, Math.min(gap * 0.57, seed.range(0.64, 1.46)), value]);
              }
              continue;
            }
            if (root > p[1] + 0.11) continue;
            const h = rng.range(0.36, 0.87) * 1.21;
            const w = rng.range(0.76, 1.33),
              angle = rng.range(0, 6.28);
            const dx = w * Math.cos(angle),
              dz = w * Math.sin(angle);
            const type = rng.next() > 0.46 ? 'Sedge0' : 'Sedge1';
            tufts.place(
              type,
              kit[type],
              stems,
              (x, y, z) => [p[0] + dx * x - dz * z, p[1] + h * y - 0.035, p[2] + dz * x + dx * z],
              0xfff4d4,
              rng.range(0.73, 1.14),
            );
          }
        }
      }
      if (used) attach(scene, resources, 'shoulder ' + start, earth.geometry(), bed);
      if (faces) attach(scene, resources, 'battered face ' + start, modules.build(kit), masonry);
    }
  }
  tufts.finish();
  return { growth, shrubs };
}

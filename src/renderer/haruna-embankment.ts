import * as T from 'three';
import type { Track } from '../shared/circuit/track';
import { meadowEnd, faces, villageStart, openingEnd } from '../shared/haruna-districts';
import { cutFirst } from '../shared/haruna-section';
import { SeededRng, lerp, smoothstep } from '../shared/math';
import { habitat, patch, regrowth } from './haruna-ecotopes';
import { lowerWall, footwall } from './haruna-footwall';
import { bankCover } from './haruna-bank-cover';
import { plantEastMeadow, plantMeadow } from './haruna-grassland';
import { faceSteps, scarpEnd, scarpStart, scarpSurface } from './haruna-scarp';
import { dressScarp } from './haruna-talus';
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
type Grade = { wet: number; cover: number; top: number; foot: number; knots: Knot[] };

export function bankProfile(
  track: Track,
  field: Field,
  hill: Hillside,
  i: number,
  side: number,
): Grade {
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
  const site = habitat(x, z);
  const wet = site.wet;
  const illumination = 0.87 + 0.19 * site.light - 0.235 * wet + 0.072 * patch(x, z, 4.37);
  const wear = meadow ? 0.67 + 0.25 * patch(x, z, 5.8) : 0.08 + 0.13 * site.light;
  const knots: Knot[] = [];
  function add(r: number, h: number, light: number, sink = 0, pigment?: number) {
    const p: [number, number, number] = [...at(r, h)];
    const y = hill.ground(p[0], p[2]) - sink;
    p[1] = lerp(y, p[1], transition);
    if (!knots.length) p[1] = at(0, -0.007)[1];
    knots.push([p, lane / 3.55, (r * 0.69 + p[1] * 0.6) / 3.55, illumination * light, pigment]);
  }
  // Gravel shelf, damp foot and a battered back with the same lean as
  // the ashlar facing. The last strip disappears into the actual triangle.
  // The only accessible strip on this open cut is the shallow gravel shelf.
  const scuff =
    side < 0
      ? smoothstep(0, 3, Math.min(i - scarpStart, scarpEnd - i)) * (0.67 + 0.31 * patch(x, z, 4.64))
      : 0;
  add(0, -0.007, 0.51);
  add(
    foot - 0.061,
    -0.034,
    0.72 - 0.22 * site.runoff + 0.18 * scuff,
    0,
    wet > 0.48 ? 0x756a55 : 0x907c62,
  );
  add(heel, top - 0.057, 0.64 - 0.23 * site.runoff, 0, wet > 0.47 ? 0x605a3f : 0x85704d);
  add(heel + 0.213, top - 0.048, 0.73, 0, meadow ? 0x8e7d56 : 0x6a593f);
  const g = at(run);
  const target = hill.ground(g[0], g[2]) - g[1];
  for (const t of faceSteps) {
    const r = lerp(heel + 0.213, run, t);
    const f = (meadow ? 0.084 : 0.167) * Math.sin(i * 0.93 + side * 0.71 + t * 4.34);
    const amount = top > 0 ? t : smoothstep(0, 1, t);
    const height = lerp(top - 0.055, target - 0.37, amount) + f * Math.sin(t * Math.PI);
    const [u, , v] = at(r);
    const variation = patch(u, v, 2.73);
    const moss = smoothstep(0.24, 0.75, wet + 0.2 * variation + 0.12 * (1 - t));
    const density = regrowth(r, Infinity, wear).height;
    const pigment = meadow
      ? density < 0.34
        ? 0x968154
        : side < 0
          ? 0x978041
          : 0x7b7f3c
      : i >= villageStart
        ? 0x746a57
        : moss > 0.67
          ? 0x565f35
          : site.cliff > 0.56
            ? 0x6c6053
            : 0x705637;
    add(r, height, 0.84 + 0.16 * variation - 0.16 * moss - 0.14 * density, 0.2 * t, pigment);
  }
  return { wet, cover: site.cover, top, foot, knots };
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
  stoneMap: T.Texture,
  stems: T.Material,
) {
  const shared = { vertexColors: true, side: T.DoubleSide, roughness: 0.93 };
  const masonry = new T.MeshStandardMaterial({
    ...shared,
    map: grit,
    bumpMap: grit,
    bumpScale: 0.021,
  });
  const bed = new T.MeshStandardMaterial({ ...shared, map: soil, bumpMap: soil, bumpScale: 0.015 });

  resources.push(stems);
  const tufts = repeat(scene, resources);
  const { sow, growth, shrubs } = bankCover(hill, tufts, kit, stems, masonry);
  const cutPlants: Furrow[] = [];
  const stone = new StripMesh(),
    seat = new StripMesh();
  const rng = new SeededRng(33150);
  for (const side of [-1, 1]) {
    const grades = track.points.map((_, i) =>
      routeEdge(i) || i === cutFirst ? bankProfile(track, field, hill, i, side) : undefined,
    );
    if (side < 0) {
      const cut = scarpSurface((i) => grades[i]!.knots, hill);
      const cover = dressScarp(cut, kit);
      attach(scene, resources, 'valley cut', cut.geometry, bed);
      attach(scene, resources, 'valley scree', cover.stone, masonry);
      attach(scene, resources, 'valley litter', cover.litter, bed);
      cutPlants.push(...cover.growth);
    }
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
        if (a.top + b.top > 0 || (side < 0 && i < meadowEnd) || i >= villageStart) {
          if (lowerWall(i, side)) footwall(stone, seat, at, i, a, b);
          else course(modules, a, b, i, side, at);
          modules.add('Ditch', at, 0xe2dfda, 0.92 - 0.14 * (a.wet + b.wet), i);
          faces = true;
        }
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
          const detailed = side < 0 && i >= scarpStart && i < scarpEnd && k >= 4;
          if (side > 0) earth.face(color, l, r, v, u);
          else if (!detailed) earth.face(color, l, u, v, r);
          if (k < 4 || (i >= villageStart && !(side > 0 && i >= 3140 && i < 3162))) continue;
          // The gravel shelf and inlet slots are kept bare. On the face
          // vary the number of viable roots with local exposure and seepage.
          const point = r[0];
          const band = patch(point[0], point[2], 4.16);
          const count = Math.max(
            1,
            Math.floor(
              meadow ? 5.35 + band * 2.63 : 2.1 + (a.cover + b.cover) * 1.53 + band * 1.92,
            ),
          );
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
            sow(
              p,
              field.closest(p[0], p[2]).d,
              meadow,
              side,
              k,
              l[0],
              t > f ? u[0] : r[0],
              v[0],
              !detailed,
            );
          }
        }
      }
      if (used) attach(scene, resources, 'shoulder ' + start, earth.geometry(), bed);
      if (faces) attach(scene, resources, 'battered face ' + start, modules.build(kit), masonry);
    }
  }
  attach(scene, resources, 'lower wall seat', seat.geometry(), masonry);
  attach(
    scene,
    resources,
    'lower wall stones',
    stone.geometry(),
    new T.MeshStandardMaterial({ ...shared, map: stoneMap, bumpMap: stoneMap, bumpScale: 0.009 }),
  );
  plantMeadow(track, field, (kind, at, tint, value) =>
    tufts.place(kind, kit[kind], stems, at, tint, value),
  );
  plantEastMeadow(track, field, (kind, at, tint, value) =>
    tufts.place(kind, kit[kind], stems, at, tint, value),
  );
  tufts.finish();
  return { growth: growth.concat(cutPlants), shrubs };
}

import * as THREE from 'three';
import { clamp01, SeededRng } from '../shared/math';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { bankSide, meadowEnd, outlook, villageStart } from '../shared/haruna-districts';
import { beyondBend, openingEnd } from './haruna-opening';
import { cutFirst, cutLast } from '../shared/haruna-section';
import { offset } from './circuit-location';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import type { Point } from './mesh-batch';
import type { RidgePart } from './haruna-ridge';

type Place = (
  name: RidgePart,
  center: Point,
  yaw: number,
  scale: Point,
  tint?: number,
  value?: number,
) => void;

// Deliberately offset peaks on either side of the long, straight crest.
// Bases sink into the surrounding relief far beyond the playable corridor.
export function peaks({ points }: Track, place: Place) {
  const sites = [
    [46, 287, 1.22, 1.14],
    [127, -262, 0.97, 1.28],
    [202, -310, 1.13, 1.1],
    [254, 283, 1.08, 1.32],
    [310, -250, 0.91, 1.65],
    [365, 248, 0.91, 1.11],
    [419, -244, 0.92, 1.74],
    [474, 295, 0.96, 0.83],
  ] as const;
  for (const [k, r, w, h] of sites) {
    const p = points[k]!;
    place(
      'Summit',
      [p.x + p.rx * r, p.y + 10, p.z + p.rz * r],
      0.41 * k,
      [w, h, w],
      0xa7c5c5,
      0.83,
    );
  }
}

export function footpath({ points }: Track, field: ReturnType<typeof relief>, place: Place) {
  const rng = new SeededRng(415);
  const sites: Point[] = [];
  if (field.spacing === 4) {
    // Keep the first roofs at the exit of the wooded return. Leave the
    // rising side of 3170 clear for the stair and its recessed gallery.
    const row = [
      [3128, 1, 3.76, 0.91, 0.94, 0.67, 0],
      [3136, 1, 4.79, 0.85, 0.78, 3.99, 1],
      [3144, -1, 4.81, 0.96, 1.08, 0.26, 1],
      [3151, -1, 3.35, 0.84, 0.94, -0.29, 0],
      [3159, -1, 6.21, 0.95, 0.88, 0.13, 1],
      [3166, -1, 4.17, 1.08, 1.15, 0.68, 0],
      [3174, -1, 4.06, 0.91, 0.96, 1.34, 1],
      [3182, -1, 5.4, 1.14, 0.86, 1.16, 0],
      [3183, 1, 3.91, 0.92, 1.27, 2.85, 1],
      [3191, 1, 5.64, 1.07, 1.06, 4.36, 0],
      [3198, 1, 5.47, 0.83, 0.87, 4.76, 1],
      [3208, -1, 3.64, 0.89, 0.86, -0.55, 0],
      [3216, -1, 4.15, 0.87, 1.07, 0.86, 1],
      [3224, 1, 4.72, 1.14, 0.96, 2.76, 0],
    ] as const;
    for (const [i, side, r, width, height, elevation, power] of row) {
      const p = points[i]!;
      const yaw = Math.atan2(-side * p.rz, side * p.rx);
      const pos = offset(p, side * (4 + r), elevation);
      const size: Point = [width, height, width];
      place(
        power ? 'Inn1' : 'Inn0',
        pos,
        yaw,
        size,
        i % 3 === 2 ? 0xdfb997 : 0xfffae9,
        0.73 + 0.174 * Math.sin(i * 1.4),
      );
      place(
        power ? 'Room1' : 'Room0',
        pos,
        yaw,
        size,
        i % 3 === 1 ? 0xffd9bf : 0xfddb93,
        0.39 + 0.28 * Math.sin(i * 0.348),
      );
      sites.push(pos);
    }
    return sites;
  }
  for (let i = villageStart + 2; i < points.length - 2; i += rng.next() > 0.75 ? 6 : 4) {
    const p = points[i]!;
    const side = i % 7 < 3 ? 1 : -1;
    const yaw = Math.atan2(-side * p.rz, side * p.rx);
    const distance = rng.range(3.2, 5.95);
    const mark = edge(p, side * 4);
    const power = rng.next() > 0.51;
    const width = rng.range(0.78, 1.09);
    const [x, , z] = offset(p, mark + side * (distance + 4 * width), 0);
    if (sites.some(([u, , v]) => Math.hypot(x - u, z - v) < 19.8)) continue;
    // Check the eaves, the lanterns and both ends of the stone stair
    // against the nearest arm, even on the inside of a tight corner.
    let valid = true;
    for (let dx = -2; dx <= 10; dx += 2)
      for (let dz = -7; dz <= (power ? 11 : 7); dz += 1.5) {
        const [u, , v] = offset(p, mark + side * (distance + dx * width), 0, -side * dz * width);
        if (field.closest(u, v).d < 1.1) valid = false;
      }
    if (!valid) continue;
    sites.push([x, p.y, z]);
    const h = rng.range(0.84, 1.22);
    const pos = offset(p, mark + side * distance, rng.range(-0.29, 0.39));
    const size: Point = [width, h, width];
    const shade = rng.range(0.7, 1.25);
    place(power ? 'Inn1' : 'Inn0', pos, yaw, size, i % 3 === 2 ? 0xedc8a5 : 0xffffff, shade);
    place(
      power ? 'Room1' : 'Room0',
      pos,
      yaw,
      size,
      i % 3 === 1 ? 0xffd5aa : 0xfff5dc,
      rng.range(0.51, 1.35),
    );
  }
  return sites;
}

export function roadside(
  track: Track,
  field: ReturnType<typeof relief>,
  stands: ReturnType<typeof grove>,
  place: Place,
  sites: Point[],
  surveyed = false,
) {
  const rng = new SeededRng(1042);
  const { points } = track;
  const start = points[0]!;
  for (const row of Object.values(stands)) {
    const kept = row.filter(({ center: [x, , z] }) => {
      const dx = x - start.x,
        dz = z - start.z;
      const s = dx * start.rz - dz * start.rx;
      const r = dx * start.rx + dz * start.rz;
      if (s < 1320 && Math.abs(r) < 104 + 45 * Math.sin(0.008 * s)) return false;
      return x < 900 || z > -730 || !sites.some(([a, , b]) => Math.hypot(a - x, b - z) < 12);
    });
    row.length = 0;
    for (const p of kept) row.push(p);
  }
  for (let i = 0; i < points.length - 1; i++) {
    if (i >= cutFirst && i < cutLast) continue;
    const p = points[i]!;
    // Consume the same draws on the replaced strip. Changing one bend
    // must not rearrange trees at the village or the following hairpin.
    const replaced = surveyed && beyondBend(track, i);
    const clearing = outlook(i);
    for (const side of [-1, 1]) {
      if (bankSide(i) === side) continue;
      const at = (d: number, y: number, t = 0) => offset(p, edge(p, side * 4) + d * side, y, t);
      const wave = Math.sin(i * 0.14 + side * 1.7) + 0.66 * Math.cos(i * 0.27 - side * 0.4);
      const summit = i < meadowEnd;
      const town = i >= villageStart;
      const count = summit ? 3 : town ? 1 : 2;
      for (let j = 0; j < count; j++) {
        const d = 1.54 + j * 2.24 + rng.range(-0.26, 0.52);
        const c = at(d, -0.19, rng.range(-0.82, 0.82));
        const w = rng.range(1.4, 2.51),
          h = rng.range(0.64, 1.31) * (clearing ? 0.78 : 1.14);
        const yaw = rng.range(0, 6.28);
        if (!replaced)
          stands.bracken.push({
            center: c,
            size: [w, h, w],
            yaw,
            color: wave > 0.91 ? 0xae8b34 : 0x607a3b,
          });
        if (summit || (clearing && wave > -0.49)) {
          if (wave + 0.27 * j < -0.82) continue;
          const lift = rng.range(0.93, 1.68) * (0.93 + wave * 0.18);
          const grass = rng.next() > 0.5 ? 'Grass0' : 'Grass1';
          const tint = rng.range(0.73, 1.12);
          if (!replaced)
            place(grass, at(d, 0.03), Math.atan2(-p.rz, p.rx), [1.25, lift, 1.01], 0xfff9e6, tint);
        }
      }
      if (clearing && (i < meadowEnd - 42 || wave < 1.26)) continue;
      const chance = town ? 0.115 : 0.18 + 0.22 * wave;
      if (rng.next() > chance) continue;
      const base = at(rng.range(2.63, 4.26), -0.15, rng.range(-1, 1));
      if (field.closest(base[0], base[2]).d < 2.22) continue;
      if (town && sites.some(([x, , z]) => Math.hypot(x - base[0], z - base[2]) < 10.9)) continue;
      const angle = rng.range(0, 2 * Math.PI);
      const w = rng.range(0.76, 1.18);
      const size: Point = [w, rng.range(1.02, 1.79) * (0.95 + 0.14 * clamp01(wave)), w];
      const variant = rng.next() > 0.56;
      const patch = Math.cos(i * 0.061 + side * 0.86) + 0.43 * Math.cos(i * 0.52);
      const hue =
        patch > 0.83 ? 0xf15323 : patch > 0.25 ? 0xf49e21 : patch > -0.28 ? 0xb6b32e : 0x81a948;
      const wood = rng.range(0.91, 1.58),
        leaf = rng.range(1.63, 2.85);
      if (replaced) continue;
      // The return leg is just 31 m away across the saddle. Keep the low
      // brush beneath the sightline rather than projecting upright cards
      // above the crowns rooted on the higher bank.
      if (surveyed && i >= openingEnd && i < 2280) {
        stands.hazel.push({
          center: base,
          yaw: angle,
          size: [2.6 * w, size[1] * 1.65, 2.36 * w],
          color: patch > 0.83 ? 0x969348 : 0x57723a,
        });
        continue;
      }
      place(variant ? 'Bole1' : 'Bole0', base, angle, size, 0xffffff, wood);
      place(variant ? 'Spray1' : 'Spray0', base, angle, size, hue, leaf);
    }
  }
}

interface Grouping {
  matrix: THREE.Matrix4;
  tint: THREE.Color;
}
export function clusters() {
  const groups = new Map<RidgePart, Map<string, Grouping[]>>();
  const place: Place = (name, p, yaw, size, tint = 0xffffff, value = 1) => {
    let cells = groups.get(name);
    if (!cells) {
      cells = new Map();
      groups.set(name, cells);
    }
    const key = Math.floor(p[0] / 256) + ',' + Math.floor(p[2] / 256);
    const row = cells.get(key) ?? [];
    const matrix = new THREE.Matrix4()
      .makeRotationY(yaw)
      .scale(new THREE.Vector3(...size))
      .setPosition(...p);
    row.push({ matrix, tint: new THREE.Color(tint).multiplyScalar(value) });
    cells.set(key, row);
  };
  return { groups, place };
}

import * as THREE from 'three';
import { apronLift, gpBays, setback, wallFoot } from '../shared/circuit/gp-terrace';
import type { Track } from '../shared/circuit/track';
import { MeshBatch, type Point } from './mesh-batch';
import { woodland } from './circuit-grove';
import type { Venue } from './venue-kit';

// All depths begin on the rear face of the collision wall. These are service
// loops, not painted shortcuts across a grass contact surface.
const paths = [
  // start, end, side, outer depth, apron colour
  [255, 283, -1, 10, 0x888881],
  [292, 334, 1, 14, 0x958f82],
  [389, 456, -1, 7, 0x778354],
  [469, 505, -1, 7, 0x6c8041],
  [510, 550, 1, 10, 0xcdb990],
  [562, 613, -1, 13, 0xd5bf9d],
  [621, 729, -1, 6.9, 0x7b8749],
  [736, 803, 1, 7.5, 0x7c8540],
  [810, 889, -1, 7.5, 0x80854d],
  [917, 998, -1, 7, 0x728347],
  [1023, 1087, 1, 8, 0xcfb695],
  [1152, 1287, 1, 7.5, 0x697742],
  [1287, 1369, 1, 8, 0x687745],
  [1426, 1450, -1, 10, 0xcdb78d],
  [1450, 1480, -1, 8, 0x727b48],
] as const;

export const posts = [
  [269, -1, 6],
  [320, 1, 9],
  [399, -1, 5],
  [495, -1, 7],
  [537, 1, 9],
  [581, -1, 7],
  [621, 1, 8],
  [697, -1, 7],
  [752, 1, 5.17],
  [814, -1, 8],
  [858, -1, 8],
  [907, 1, 7],
  [1023, -1, 6],
  [1075, 1, 8],
  [1153, -1, 9],
  [1210, 1, 8],
  [1298, -1, 9],
  [1419, -1, 9],
  [1454, 1, 6],
  [1499, 1, 10],
] as const;

type Walk = (
  i: number,
  side: number,
  depthA: number,
  depthB: number,
  surface: number,
  stand: boolean,
) => void;
function pathWidth([start, end, , d]: (typeof paths)[number], i: number) {
  if (start === 1287) return d - 0.5 * Math.max(0, 1 - (i - start) / 6);
  if (start === 1450) return d + 2 * Math.max(0, 1 - (i - start) / 6);
  return start === 736 ? d - 1.61 * Math.sin((Math.PI * (i - start)) / (end - start)) : d;
}
function visit(track: Track, fn: Walk) {
  for (const path of paths) {
    const [start, end, side, , c] = path;
    for (let i = start; i < end; i++)
      fn(i, side, pathWidth(path, i), pathWidth(path, i + 1), c, false);
  }
  for (const bay of gpBays(track)) {
    for (let i = bay.index; i < bay.index + 2; i++) {
      fn(
        i,
        bay.side,
        setback(i, bay.span),
        setback(i + 1, bay.span),
        bay.side < 0 ? 0xd8c098 : 0x8d8e85,
        true,
      );
    }
  }
}

export function postRise(i: number, sign: number, d: number) {
  const path = paths.find(([start, end, side]) => i >= start && i <= end && sign === side);
  if (!path) return 0;
  const span = pathWidth(path, i);
  return apronLift(span) * Math.min(1, d / (span - 3.65));
}

export const clearWalks: NonNullable<Venue['landscape']> = (track, _, stands) => {
  const patches = new Map<number, { x: number; z: number; r: number }[]>();
  const cell = (x: number, z: number) => Math.floor(x / 64) * 65536 + Math.floor(z / 64);
  const space = (i: number, side: number, depth: number, r: number) => {
    const { x, z } = wallFoot(track.points[i]!, side, depth);
    for (const u of [-64, 0, 64])
      for (const v of [-64, 0, 64]) {
        const key = cell(x + u, z + v);
        const group = patches.get(key) ?? [];
        group.push({ x, z, r });
        patches.set(key, group);
      }
  };
  visit(track, (i, side, a, _b, _c, stand) => {
    if (i % 2) return;
    const radius = a * 0.5 + (stand ? 7.6 : 0);
    space(i, side, radius, radius + 1.15);
  });
  for (const [i, side, d] of posts) space(i, side, d, 4.4);
  for (const kind of woodland)
    stands[kind] = stands[kind].filter(({ center: [x, , z], size }) => {
      const zones = patches.get(cell(x, z));
      return !zones?.some((q) => (q.x - x) ** 2 + (q.z - z) ** 2 < (q.r + 0.48 * size[0]) ** 2);
    });
};

export function aprons(track: Track) {
  const batch = new MeshBatch(),
    uv: number[] = [];
  visit(track, (i, side, start, end, stone, stand) => {
    const a = track.points[i]!,
      b = track.points[i + 1]!;
    const point = (next: boolean, f: number, h: number): Point => {
      const foot = wallFoot(next ? b : a, side, (next ? end : start) - f);
      const width = next ? end : start;
      const rise = apronLift(width) * Math.min(1, (width - f) / (width - 3.65));
      return [foot.x, foot.y + h + rise, foot.z];
    };
    const strip = (c: number, d: number, h: number, e: number, k: number) => {
      const u = d < 0 ? start - 0.055 : d,
        v = d < 0 ? end - 0.055 : d;
      const s = a.s / 5,
        t = b.s / 5;
      batch.quad(c, point(false, u, h), point(true, v, h), point(true, e, k), point(false, e, k));
      uv.push(s, u / 5, t, v / 5, t, e / 5, s, u / 5, t, e / 5, s, e / 5);
    };
    strip(stone, -1, -0.065, 3.65, 0.4);
    strip(0xa49e8b, 3.65, 0.4, 3.51, 0.48);
    strip(0x666768, 3.51, 0.48, 0, 0.45);
    strip(0xd8d6be, 3.31, 0.497, 3.21, 0.497);
    if (stand) {
      strip(0x5e666a, 3.62, 0.63, 3.62, 0.81);
      strip(0x797d7c, 3.63, 1.12, 3.63, 1.19);
      strip(0x6d7376, 3.61, 1.5, 3.61, 1.56);
      const post = point(false, 3.61, 0.42);
      const top: Point = [post[0], post[1] + 1.18, post[2]];
      const u = 0.036 * a.rz,
        v = -0.036 * a.rx;
      batch.quad(
        0x494c4a,
        post,
        [post[0] + u * 2, post[1], post[2] + v * 2],
        [top[0] + u * 2, top[1], top[2] + v * 2],
        top,
      );
      uv.push(0, 0, 0.014, 0, 0.014, 0.2, 0, 0, 0.014, 0.2, 0, 0.2);
    } else strip(0x727645, 0, 0.45, 0, -4);
  });
  // Close the raised ends down to the existing hillside, including the
  // narrow shoulder between the inside of the hairpin and its service loop.
  function cheek(i: number, side: number, width: number) {
    const p = track.points[i]!;
    const vertex = (r: number, h: number): Point => {
      const foot = wallFoot(p, side, r);
      return [foot.x, foot.y + h, foot.z];
    };
    const top = apronLift(width) + 0.433;
    const face = (a: number, h: number, b: number, k: number) => {
      batch.quad(0x8e8c79, vertex(a, -4), vertex(a, h), vertex(b, k), vertex(b, -4));
      uv.push(0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0);
    };
    face(0.055, -0.064, width - 3.65, top);
    face(width - 3.65, top, width, top);
  }
  for (const path of paths) {
    if (path[0] !== 1287 && path[0] !== 1450) cheek(path[0], path[2], path[3]);
    if (path[1] !== 1287 && path[1] !== 1450) cheek(path[1], path[2], path[3]);
  }
  for (const bay of gpBays(track)) {
    if (bay.first) cheek(bay.index, bay.side, setback(bay.index, bay.span));
    if (bay.last) cheek(bay.index + 2, bay.side, setback(bay.index + 2, bay.span));
  }
  const solid = batch.build();
  solid.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  return solid;
}

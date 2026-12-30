import * as T from 'three';
import type { relief } from './circuit-relief';
import { trail, patch } from './haruna-ecotopes';
import { basin } from './haruna-shoulders';
import { StripMesh, type Knot } from './haruna-sweep';
import { attach } from './haruna-mesh';
import type { Disposable, Point } from './mesh-batch';
import { lerp, smoothstep } from '../shared/math';

type Vertex = { p: Point; s: number; r: number };

// Clip the band to the actual terrain triangles. Interpolating the
// endpoints of a separate ribbon would bridge gullies on this 4 m grid.
function clip(input: Vertex[], distance: (v: Vertex) => number) {
  const result: Vertex[] = [];
  let a = input[input.length - 1];
  if (!a) return result;
  let d = distance(a);
  for (const b of input) {
    const e = distance(b);
    if (d < 0 !== e < 0) {
      const t = d / (d - e);
      result.push({
        s: lerp(a.s, b.s, t),
        r: lerp(a.r, b.r, t),
        p: [lerp(a.p[0], b.p[0], t), lerp(a.p[1], b.p[1], t), lerp(a.p[2], b.p[2], t)],
      });
    }
    if (e >= 0) result.push(b);
    a = b;
    d = e;
  }
  return result;
}

// Only a short, interpreted section of the path on the SE side of
// the melody line. No colliders, watercourses or new playable branches.
export function trailBed(field: ReturnType<typeof relief>) {
  const bed = new StripMesh();
  const pos = field.geometry.getAttribute('position'),
    index = field.geometry.index!;
  const vertices = new Map<number, Vertex>();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i),
      z = pos.getZ(i);
    const { along: s, cross } = basin(x, z);
    if (s < -114 || s > 1016 || cross < 11 || cross > 100) continue;
    const r = cross - trail(s);
    if (Math.abs(r) < 9) vertices.set(i, { p: [x, pos.getY(i), z], s, r });
  }
  const offsets = [-1.07, -0.68, -0.28, 0.24, 0.58, 1.08];
  const colors = [0x777337, 0x96855c, 0xb09872, 0xad916c, 0x8c754d, 0x777638];
  for (let k = 0; k < index.count; k += 3) {
    const a = vertices.get(index.getX(k)),
      b = vertices.get(index.getX(k + 1)),
      c = vertices.get(index.getX(k + 2));
    if (!a || !b || !c) continue;
    const sector = clip(
      clip([a, b, c], (v) => v.s + 108),
      (v) => 1010 - v.s,
    );
    for (let j = 1; j < offsets.length; j++) {
      const l = offsets[j - 1]!,
        r = offsets[j]!;
      const tile = clip(
        clip(sector, (v) => v.r - l),
        (v) => r - v.r,
      );
      if (tile.length < 3) continue;
      const row: Knot[] = tile.map(({ p, s, r: across }) => {
        const tint = colors[across > 0.5 * (l + r) ? j : j - 1]!;
        const light = 0.75 + 0.14 * patch(s, across, 1.72) + 0.07 * patch(s, across, 9.4);
        const end = smoothstep(0, 13, Math.min(1010 - s, 108 + s));
        return [p, s / 2.54, across / 2.54, light * (0.56 + end * 0.44), tint];
      });
      bed.face(0xa28b5a, ...row);
    }
  }
  return bed.geometry();
}

export function layTrail(
  field: ReturnType<typeof relief>,
  scene: T.Scene,
  resources: Disposable[],
  soil: T.Texture,
) {
  const dirt = new T.MeshStandardMaterial({
    vertexColors: true,
    side: T.DoubleSide,
    map: soil,
    bumpMap: soil,
    bumpScale: 0.009,
    roughness: 0.98,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  });
  attach(scene, resources, 'Numanohara footpath', trailBed(field), dirt, false);
}

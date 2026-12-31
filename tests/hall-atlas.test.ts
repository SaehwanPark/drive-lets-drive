import { Mesh, MeshBasicMaterial, Raycaster, Vector3 } from 'three';
import { it, expect } from 'vitest';
import { PHILLY_WORLD_LAYOUT } from '../src/data/philly-city';
import { MeshBatch } from '../src/renderer/mesh-batch';
import { coatHall, type HallFinish } from '../src/renderer/hall-atlas';
import { hallProfile } from '../src/renderer/hall-profile';
import { civicHall } from '../src/renderer/civic-hall';
import { sidewalkLight } from '../src/renderer/sidewalk-light';

const halls = PHILLY_WORLD_LAYOUT.landmarks!.filter(
  (l) => l.kind === 'independence_hall' || l.kind === 'city_hall',
);

it('keeps the metric projection across the split at car height on all eight elevations', () => {
  expect(halls).toHaveLength(2);
  for (const lm of halls) {
    const wall = new MeshBatch(),
      glow = new MeshBatch(),
      marks: HallFinish = [];
    civicHall(lm, wall, glow, marks);
    const geo = wall.build();
    const pos = geo.getAttribute('position'),
      n = geo.getAttribute('normal');
    const before = pos.array.slice();
    coatHall(lm, geo, marks);
    expect(pos.array).toEqual(before);
    const uv = geo.getAttribute('uv');
    const edges = Array.from({ length: 4 }, () => ({ scale: 0, origin: 0, upper: 0, lower: 0 }));
    for (const [a, b] of marks) {
      for (let i = a; i < b; i++) {
        const nx = n.getX(i),
          nz = n.getZ(i);
        if (Math.abs(n.getY(i)) > 0.5) continue;
        const f = edges[nx > 0.5 ? 1 : nx < -0.5 ? 3 : nz < 0 ? 2 : 0]!;
        const x = pos.getX(i) * nz - pos.getZ(i) * nx;
        const y = pos.getY(i);
        const u = uv.getX(i),
          v = uv.getY(i);
        expect(u > 0 && u < 1 && v > 0 && v < 1).toBe(true);
        if (Math.abs(x) < 0.2) continue;
        const scale = ((u - 0.5) * 2048) / x;
        const origin = v * 1536 - y * scale;
        if (!f.scale) {
          f.scale = scale;
          f.origin = origin;
        }
        expect(scale).toBeCloseTo(f.scale, 2);
        expect(origin).toBeCloseTo(f.origin, 1);
        if (y < 0.01) f.lower++;
        if (y > 3.2) f.upper++;
      }
    }
    expect(edges.every((f) => f.scale > 25 && f.lower > 3 && f.upper > 20)).toBe(true);
    geo.dispose();
  }
});

it('keeps all sixteen ground light pools outside the wall and independent of fallen lamp ranges', () => {
  const ranges: number[] = [];
  const geo = sidewalkLight([], [], [], ranges, halls);
  const pos = geo.getAttribute('position');
  expect(ranges).toEqual([0]);
  expect(geo.index!.count).toBe(16 * 6);
  let k = 0;
  for (const lm of halls)
    for (let face = 0; face < 4; face++) {
      const { d, w } = hallProfile(lm, face % 2 === 1);
      const yaw = lm.yawRad + (face * Math.PI) / 2;
      for (let i = 0; i < 8; i++, k++) {
        const x = pos.getX(k) - lm.x,
          z = pos.getZ(k) - lm.z;
        expect(x * Math.sin(yaw) + z * Math.cos(yaw)).toBeCloseTo(d + (i % 4 < 2 ? 0 : 5.18), 3);
        expect(Math.abs(x * Math.cos(yaw) - z * Math.sin(yaw))).toBeLessThan(w);
        expect(pos.getY(k)).toBeCloseTo(0.007, 4);
      }
    }
  expect(k).toBe(pos.count);
  geo.dispose();
});

it('keeps the south gate closed beneath the recessed balcony window and set-back wings', () => {
  const hall = halls.find((lm) => lm.kind === 'city_hall')!;
  const wall = new MeshBatch();
  civicHall(hall, wall, new MeshBatch());
  const mesh = new Mesh(wall.build(), new MeshBasicMaterial());
  const front = hall.halfLengthZ;
  const depth = (x: number, y: number) => {
    const ray = new Raycaster(new Vector3(x, y, front + 3), new Vector3(0, 0, -1), 0, 5);
    return ray.intersectObject(mesh)[0]!.point.z - front;
  };
  for (const y of [0.25, 1.36, 2.65])
    for (const x of [-3, 0, 3]) expect(depth(x, y)).toBeCloseTo(0, 4);
  expect(depth(0.56, 10.45)).toBeLessThan(-0.3);
  expect(depth(0.56, 8.77)).toBeGreaterThan(0.8);
  expect(depth(2.24, 15.1)).toBeLessThan(-0.3);
  expect(depth(10.13, 16.8)).toBeLessThan(-0.9);
  mesh.geometry.dispose();
  mesh.material.dispose();
});

it('seats the Independence Hall rail on the roof and leaves daylight between the posts', () => {
  const hall = halls.find((lm) => lm.kind === 'independence_hall')!;
  const wall = new MeshBatch();
  civicHall(hall, wall, new MeshBatch());
  const roof = new Mesh(wall.build(), new MeshBasicMaterial());
  const top = hallProfile(hall, false).top;
  const hits = (x: number, h: number) =>
    new Raycaster(new Vector3(x, top + h, -24), new Vector3(0, 0, 1), 0, 6).intersectObject(roof);
  expect(hits(0, 2.54)).not.toHaveLength(0);
  expect(hits(0, 3.02)).not.toHaveLength(0);
  expect(hits(0.18, 3.02)).toHaveLength(0);
  expect(hits(0.18, 3.46)).not.toHaveLength(0);
  roof.geometry.dispose();
  roof.material.dispose();
});

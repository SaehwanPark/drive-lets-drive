import { loganPaths, paths } from '../src/renderer/park-walks';
import { boulevardTree } from '../src/renderer/park-grove';
import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import { parkFittings, sortFlags, loganRing } from '../src/renderer/park-fittings';
import { museumStairs } from '../src/renderer/museum-plan';
import { jets, sprayLandings } from '../src/renderer/logan-water';
import { landmarkParts } from '../src/shared/landmark-parts';

const street = layout.street!;
const { parts, square } = parkFittings(layout);
it('keeps the pole and transform for each panel, including banners outside the parkway', () => {
  const { cloth, ordinary } = sortFlags(graph, street);
  const panels = [...cloth.values()].flat();
  expect(panels).toHaveLength(51);
  const mounts = new Map(street.flags.map((f) => [f.poleId, f]));
  const all = [...ordinary, ...panels];
  expect(new Set(all.map((f) => f.poleId)).size).toBe(street.flags.length);
  for (const f of all) {
    const original = mounts.get(f.poleId)!;
    expect(f.center).toBe(original.center);
    expect(f.yaw).toBe(original.yaw);
    expect(f.size).toBe(original.size);
  }
});

it('seats both rows of globes on their landing caps, and paired strings on the boat door arches', () => {
  const museum = layout.landmarks!.find((l) => l.kind === 'art_museum')!;
  const landings = museumStairs.filter((t) => t.end - t.begin > 1);
  const plinths = landings.flatMap((t) =>
    [-1, 1].map((sign) => [
      museum.x + sign * (t.width / 2 + 0.4),
      t.top + 1.085 + 0.095,
      museum.z + museum.halfLengthZ - (t.begin + t.end) / 2,
    ]),
  );
  expect(parts.jobs.get('Palmette')).toHaveLength(9);
  for (const key of ['Flames', 'Flambeau'] as const) {
    const lamps = parts.jobs.get(key)!;
    expect(lamps).toHaveLength(8);
    lamps.forEach(({ center }, i) =>
      center.forEach((c, j) => expect(c).toBeCloseTo(plinths[i]![j]!, 5)),
    );
  }
  const row = layout.landmarks!.find((l) => l.kind === 'boathouse_row')!;
  const doors = parts.jobs.get('Archivolt')!;
  expect(doors).toHaveLength(14);
  const houses = landmarkParts(row);
  doors.forEach(({ center: [x, y, z], size }, i) => {
    const bulb = parts.jobs.get('Beads')![i]!;
    expect(bulb.center).toEqual([x, y, z]);
    const h = houses.find((h) => Math.abs(row.z + h.z - z) < h.length / 2)!;
    expect(x - row.x - h.width / 2).toBeCloseTo(0.009, 5);
    expect((y * 416) / h.height).toBeCloseTo(464 - 324, 5);
    expect(Math.abs(row.z + h.z - z) + 2.116 * size[0]).toBeLessThan(h.length / 2);
  });
});

it('sends every spout towards the centre and returns each parcel to the flush pad before looping', () => {
  const { x, z } = square!;
  const closest = Math.min(
    ...street.trees.map((t) => Math.hypot(t.center[0] - x, t.center[2] - z)),
  );
  expect(closest).toBeGreaterThan(5.76);
  const jetsAt = parts.jobs.get('Spout')!;
  expect(jetsAt).toHaveLength(8);
  for (const { center, yaw } of jetsAt) {
    expect(center[0] + loganRing * Math.sin(yaw)).toBeCloseTo(x);
    expect(center[2] + loganRing * Math.cos(yaw)).toBeCloseTo(z);
  }
  const g = jets();
  const out = g.getAttribute('outlet'),
    travel = g.getAttribute('flight');
  const hits = sprayLandings(g);
  expect(hits.length).toBe(out.count / 4);
  let error = 0,
    height = 0,
    radius = 0;
  for (let i = 0; i < out.count; i += 4) {
    const sec = travel.getW(i),
      vy = travel.getY(i);
    const { u, v } = hits[i / 4]!;
    error = Math.max(
      error,
      Math.abs(out.getY(i) + sec * (vy - 4.905 * sec)),
      Math.abs((u - 0.5) * 11.52 - out.getX(i) - travel.getX(i)),
      Math.abs((v - 0.5) * 11.52 - out.getZ(i) - travel.getZ(i)),
    );
    height = Math.max(height, out.getY(i) + (vy * vy) / 19.62);
    radius = Math.max(
      radius,
      Math.hypot(out.getX(i) + travel.getX(i), out.getZ(i) + travel.getZ(i)),
    );
  }
  expect(error).toBeLessThan(0.00001);
  expect(height).toBeGreaterThan(8);
  expect(height).toBeLessThan(9.1);
  expect(radius).toBeLessThan(4.7);
  g.dispose();
});

it('passes the flush walks through existing gaps in the upright grove', () => {
  const trees = street.trees.filter((t) => t.district === 'parkway');
  const profiles = trees.map((t) => boulevardTree(t.center[0], t.center[2], t.seed));
  expect(profiles.filter((t) => t === 'plane')).toHaveLength(22);
  expect(profiles.filter((t) => t === 'oak').length).toBeGreaterThan(32);
  expect(profiles.filter((t) => t === 'upright')).toHaveLength(38);
  let clearance = Infinity;
  for (const { sx, sz, length } of loganPaths) {
    for (const t of street.obstacles) {
      const x = t.centerX - square!.x,
        z = t.centerZ - square!.z;
      const along = x * sx + z * sz;
      const side = Math.abs(x * sz - z * sx);
      clearance = Math.min(
        clearance,
        Math.hypot(Math.max(0, along - length, 5.548 - along), Math.max(0, side - 1.456)),
      );
    }
  }
  expect(clearance).toBeGreaterThan(0.9);
  const paving = paths();
  const normals = paving.getAttribute('normal');
  let up = 1;
  for (let i = 0; i < normals.count; i++) up = Math.min(up, normals.getY(i));
  expect(up).toBeGreaterThan(0.999);
  paving.dispose();
});

import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import { parkFittings, sortFlags, loganRing } from '../src/renderer/park-fittings';
import { museumStairs } from '../src/renderer/museum-plan';
import { jets } from '../src/renderer/logan-water';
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
  let error = 0,
    height = 0,
    radius = 0;
  for (let i = 0; i < out.count; i += 4) {
    const sec = travel.getW(i),
      vy = travel.getY(i);
    error = Math.max(error, Math.abs(out.getY(i) + sec * (vy - 4.905 * sec)));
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

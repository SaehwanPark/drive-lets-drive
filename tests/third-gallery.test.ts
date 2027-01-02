import { expect, it } from 'vitest';
import { Box3 } from 'three';
import { makeInput } from '../dev/headless/scenarios';
import { CitySimulation } from '../src/core';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import { galleryGeometry } from '../src/renderer/third-gallery';
import { eastWalk, terraceAxis, thirdLawnBeds, thirdLawnWalks } from '../src/renderer/third-garden';

const plots = layout.buildings!;
const hall = plots.find((b) => b.id === 'third_gallery')!;
const west = hall.centerX - hall.halfWidthX;
const north = hall.centerZ - hall.halfLengthZ;
const south = hall.centerZ + hall.halfLengthZ;

it('adds one solid plot, bounded by its masonry, clear of walks, roads and stops', () => {
  expect(plots.slice(0, -1)).toEqual(graph.buildings);
  expect(plots.at(-1)).toBe(hall);
  const cells = layout.chunks!.filter((c) => c.buildingIndices.includes(plots.indexOf(hall)));
  expect(cells.map((c) => [c.cx, c.cz])).toEqual([[9, 6]]);
  const box = new Box3();
  for (const geo of Object.values(galleryGeometry(hall))) {
    geo.computeBoundingBox();
    box.union(geo.boundingBox!);
    geo.dispose();
  }
  expect(box.min.x).toBe(west);
  expect(box.min.y).toBeCloseTo(0, 6);
  expect(box.min.z).toBe(north);
  expect(box.max.x).toBe(hall.centerX + hall.halfWidthX);
  expect(box.max.z).toBe(south);
  expect(box.max.y).toBeCloseTo(hall.heightM);
  for (let z = north; z <= south; z += 0.5) expect(west - eastWalk(z) - 2.66).toBeGreaterThan(2.4);
  expect(north).toBeGreaterThan(210 + 3.6 + 3.1);
  expect(south).toBeLessThan(315 - 3.6 - 3.1);
  for (const edge of graph.edges) {
    const right = Math.max(edge.startX, edge.endX) + edge.roadHalfWidthM;
    expect(right).toBeLessThan(west);
  }
  for (const a of graph.anchorById.values()) expect(a.pos.x + a.lengthM).toBeLessThan(west);
});

it('stops a Compact at the terrace glass and resets it back onto the ordinary street grid', async () => {
  const city = await CitySimulation.create({
    layout,
    roadGraph: graph,
    presetId: 'ff_compact',
    seed: 71,
  });
  const sim = city.sim;
  try {
    const drive = makeInput(1);
    sim.teleportToPose(west - 10, terraceAxis, -Math.PI / 2);
    const v = sim.getSnapshot();
    for (let i = 0; i < 420 && !v.totalCollisions; i++) sim.step(drive);
    expect(v.totalCollisions).toBeGreaterThan(0);
    expect(v.penalty).toBe('wall');
    expect(west - v.position.x).toBeCloseTo(sim.getPreset().halfLengthM, 0);
    city.reset(71);
    sim.step(makeInput());
    expect(v.position.x).toBeCloseTo(layout.spawnPos.x, 1);
    expect(v.position.z).toBeCloseTo(layout.spawnPos.z, 1);
    expect(v.penalty).toBeUndefined();
  } finally {
    city.dispose();
  }
});

it('keeps the linked lawn rooms off the existing street and gallery, with the soft planting clear of walks', () => {
  const rectangles = [...thirdLawnWalks, ...thirdLawnBeds];
  const intersects = (a: readonly number[], b: readonly number[]) =>
    a[0]! < b[2]! && a[2]! > b[0]! && a[1]! < b[3]! && a[3]! > b[1]!;
  const building = [west, north, hall.centerX + hall.halfWidthX, south];
  for (const rect of rectangles) {
    expect(rect[0]).toBeGreaterThan(850);
    expect(rect[2]).toBeLessThan(998);
    expect(rect[1]).toBeGreaterThan(south + 10);
    expect(rect[3]).toBeLessThan(405);
    expect(intersects(rect, building)).toBe(false);
    for (const edge of graph.edges)
      expect(rect[0]).toBeGreaterThan(Math.max(edge.startX, edge.endX) + edge.roadHalfWidthM);
  }
  for (const bed of thirdLawnBeds)
    for (const walk of thirdLawnWalks) expect(intersects(bed, walk)).toBe(false);
});

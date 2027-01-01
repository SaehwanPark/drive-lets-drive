import { Mesh, MeshBasicMaterial, Raycaster, Vector3 } from 'three';
import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as world } from '../src/data/philly-city';
import { sidewalk, streets } from '../src/shared/street-border';
import { throughNodes } from '../src/shared/street-paint';
import { driveways } from '../src/renderer/driveways';
import { mallPlanting, mallWalk } from '../src/renderer/independence-walk';
import { StreetParts } from '../src/renderer/street-kit';
import { clearance } from '../src/renderer/urban-gardens';

const street = world.street!;
const west = world.parkZones!.find((p) => p.id === 'park_independence')!;
const slab = street.borders.props.find(
  (p) =>
    p.size[0] === sidewalk.width &&
    Math.abs(p.center[0] - 613.435) < 0.01 &&
    Math.abs(p.center[2] - 85) < p.size[2] / 2,
)!;
const back = slab.center[0] - slab.size[0] / 2;

it('joins the Fifth St slab to the grove and returns around open turf to the level pad', () => {
  const { brick, trim } = mallWalk();
  const walk = new Mesh(brick, new MeshBasicMaterial());
  const surface = (x: number, z: number) =>
    new Raycaster(new Vector3(x, 1, z), new Vector3(0, -1, 0)).intersectObject(walk)[0]?.point.y;
  expect(surface(back - 0.001, 85)).toBeCloseTo(slab.size[1], 4);
  expect(surface(back - 2, 85)).toBeCloseTo(0.075, 4);
  expect(surface(west.x + west.halfWidthX, 85)).toBeCloseTo(0.018);
  for (let x = 568.1; x < back; x += 0.5) {
    for (const z of [83, 86.8]) expect(surface(x, z)).toBeDefined();
  }
  expect(surface(597, 96)).toBeUndefined();
  for (const [x, z] of [
    [589, 96],
    [597, 88],
    [604, 96],
    [597, 104],
    [back - 0.01, 104],
  ] as const)
    expect(surface(x, z)).toBeDefined();
  const pads = driveways(graph, world, throughNodes(graph, streets(graph)));
  expect(
    pads.some(
      (p) =>
        Math.abs(p.center[0] - slab.center[0]) < 0.01 &&
        Math.abs(p.center[2] - 104) < p.size[2] / 2,
    ),
  ).toBe(true);
  for (const geometry of [brick, trim]) {
    geometry.computeBoundingBox();
    expect(geometry.boundingBox!.max.x).toBeCloseTo(back, 4);
    expect(geometry.boundingBox!.max.y).toBeLessThanOrEqual(sidewalk.height + 1e-6);
    geometry.dispose();
  }
  walk.material.dispose();
});

it('keeps trunks, lamps, bench and the full spread of the plants out of both openings', () => {
  for (const o of street.obstacles) {
    if (o.centerX < 568 || o.centerX > 615.4) continue;
    expect(o.centerZ + o.halfLengthZ < 82.8 || o.centerZ - o.halfLengthZ > 87).toBe(true);
    if (o.centerX >= 588)
      expect(o.centerZ + o.halfLengthZ < 102 || o.centerZ - o.halfLengthZ > 105).toBe(true);
  }
  const garden = new StreetParts<keyof typeof clearance>();
  mallPlanting(garden);
  expect(garden.jobs.size).toBeGreaterThan(0);
  for (const [name, entries] of garden.jobs)
    for (const {
      center: [x, , z],
      size: [w],
    } of entries) {
      const r = clearance[name] * w;
      expect(x + r).toBeLessThan(back);
      // Only the east side widens behind the bench. The western bed
      // ends beside the narrower branch through the grove.
      const margin = x + r < 588 ? 87.27 : 91.57;
      expect(z + r < 82.53 || z - r > margin).toBe(true);
      expect(z + r).toBeLessThan(102);
      if (z > 87) expect(x + r < 588 || x - r > 606).toBe(true);
    }
});

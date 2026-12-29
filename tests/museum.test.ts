import { expect, it } from 'vitest';
import * as T from 'three';
import { PHILLY_WORLD_LAYOUT as city } from '../src/data/philly-city';
import { museumStairs, museumPlan, museumOrders } from '../src/renderer/museum-plan';
import { MeshBatch } from '../src/renderer/mesh-batch';
import { portico } from '../src/renderer/portico';

it('rises into the existing museum footprint with four landings under the portico', () => {
  const museum = city.landmarks!.find((m) => m.kind === 'art_museum')!;
  const structure = portico(museum, new MeshBatch());
  const solid = new T.Mesh(structure, new T.MeshBasicMaterial());
  const ray = new T.Raycaster();
  const axis = new T.Vector3(0, -1, 0);
  let last = 0;
  for (const { begin, end, top } of museumStairs) {
    expect(begin).toBeCloseTo(last, 6);
    last = end;
    ray.set(new T.Vector3(0, 12, museum.halfLengthZ - (begin + end) * 0.5), axis);
    expect(ray.intersectObject(solid)[0]?.point.y).toBeCloseTo(top, 4);
  }
  expect(last).toBeLessThan(museumPlan.portico);
  expect(museumStairs.at(-1)?.top).toBeCloseTo(museumPlan.terrace, 5);
  const main = museumOrders[0]!;
  for (let i = 0; i < main.count; i++) {
    ray.set(
      new T.Vector3(main.axis + (i - 3.5) * main.pitch, 13, museum.halfLengthZ),
      new T.Vector3(0, 0, -1),
    );
    const hit = ray.intersectObject(solid)[0]!;
    expect(hit.distance).toBeGreaterThan(main.back);
    expect(hit.distance).toBeLessThan(main.back + 1);
  }
  structure.computeBoundingBox();
  expect(structure.boundingBox!.max.y).toBeLessThan(museum.heightM);
  structure.dispose();
  solid.material.dispose();
});

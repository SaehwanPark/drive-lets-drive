import { expect, it } from 'vitest';
import { PHILLY_WORLD_LAYOUT as city } from '../src/data/philly-city';
import { reflectionProfile, setbacks } from '../src/renderer/river-profile';
import { stationPlan } from '../src/renderer/station-plan';
import { MeshBatch } from '../src/renderer/mesh-batch';
import { portico } from '../src/renderer/portico';
import * as THREE from 'three';

it('opens five deep bays between six stone columns on both faces of 30th Street Station', () => {
  const lm = city.landmarks!.find((l) => l.kind === 'station_30th')!;
  const geometry = portico(lm, new MeshBatch());
  const material = new THREE.MeshBasicMaterial();
  const mesh = new THREE.Mesh(geometry, material);
  const ray = new THREE.Raycaster();
  expect(stationPlan.underside - stationPlan.foot).toBeCloseTo(21.6408, 4);
  for (const sign of [-1, 1]) {
    for (let i = -5; i <= 5; i++) {
      ray.set(
        new THREE.Vector3((lm.halfWidthX + 1) * sign, 12, i * 3.04),
        new THREE.Vector3(-sign, 0, 0),
      );
      const depth = ray.intersectObject(mesh)[0]!.distance - 1;
      if (i % 2) expect(depth).toBeLessThan(1);
      else expect(depth).toBeGreaterThan(3.6);
    }
  }
  material.dispose();
  geometry.dispose();
});
it('keeps the high entrance and lower station wings separate in the river reflection', () => {
  const water = city.waterZones![0]!;
  const lm = city.landmarks!.find((l) => l.kind === 'station_30th')!;
  const row =
    2 * setbacks.findIndex(([west]) => west === water.x - water.halfWidthX - lm.x - lm.halfWidthX);
  const tex = reflectionProfile(city, water);
  const { width, data } = tex.image;
  function at(z: number, c: number) {
    const i = Math.floor((((z - water.z) / water.halfLengthZ + 1) * width) / 2);
    return data![4 * (width * row + i) + c]!;
  }
  expect(at(lm.z, 0) / 4).toBe(32);
  for (const side of [-1, 1]) {
    expect(at(lm.z + side * 33, 0) / 4).toBeCloseTo(26.8, 0);
    expect(at(lm.z + side * 3.04, 3)).toBeLessThan(at(lm.z, 3));
  }
  tex.dispose();
});

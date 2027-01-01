import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { Fog, Scene } from 'three';
import { ahrGround, ahrRidge } from '../src/shared/venue-media.json';
import { decodeSurvey } from '../src/renderer/eifel-grid';
import {
  approach,
  decodeRidge,
  depthWeight,
  joinDepth,
  ridgeLayer,
} from '../src/renderer/ahr-ridge';
import type { Disposable } from '../src/renderer/mesh-batch';

const data = (path: string) => Uint8Array.from(readFileSync('public/' + path)).buffer;

it('joins the surveyed west collar behind the intact road view and covers both sightlines', async () => {
  const grid = await decodeRidge(data(ahrRidge.path));
  const survey = await decodeSurvey(data(ahrGround.path));
  const scene = new Scene();
  const fog = new Fog(0xd1e6f4, 177, 707);
  scene.fog = fog;
  const owned: Disposable[] = [];
  const contour = ridgeLayer(grid, survey, (_x, _z, y) => y)(scene, owned);
  expect(scene.fog).toBe(fog);
  expect(contour(-2688, -2358, 273, 671)).toBe(273);
  expect(contour(-2688, -2358, 273, 746)).toBeCloseTo(survey.sample(-2688, -2358)!.y, 5);
  expect(contour(123, -4500, 40, 760)).toBe(40);
  expect(approach(-1490, -1710)).toBe(1);
  expect(approach(-1745, -2342)).toBe(1);
  expect(approach(-1574, -1198)).toBe(0);
  const p = grid.getAttribute('position');
  const used = new Set(grid.index!.array);
  let holes = 0;
  for (let i = 0; i < p.count; i++) {
    const east = p.getX(i) + 1600,
      north = -p.getZ(i) - 2000;
    if (
      Math.hypot(east, north) > 10000 ||
      Math.min(north - 0.32 * east, north - 0.84 * east) < -640
    )
      continue;
    if (!used.has(i) || p.getY(i) < -300) holes++;
  }
  expect(holes).toBe(0);
  // Known DGM1 sample at the 2025 tile 350/5582, and a common vertex
  // of the 8 m and 40 m grids in the 2025 tile 351/5580.
  const index = (east: number, north: number) =>
    ((5590980 - north) / 40) * 500 + (east - 341020) / 40;
  const west = index(350020, 5582980);
  expect(p.getY(west)).toBeCloseTo((433.7 - 324.99585) * 1.00077057, 3);
  const shared = index(351340, 5580340);
  expect(p.getY(shared)).toBeCloseTo(survey.sample(p.getX(shared), p.getZ(shared))!.y, 0);
  const projected = (d: number) => d / (((1 - depthWeight) * d) / joinDepth + depthWeight);
  expect(projected(fog.far)).toBe(fog.far);
  expect(projected(1500)).toBeGreaterThan(fog.far);
  expect(projected(1500)).toBeLessThan(projected(8000));
  expect(projected(12000)).toBeCloseTo(940, 5);
  for (const item of owned) item.dispose();
});

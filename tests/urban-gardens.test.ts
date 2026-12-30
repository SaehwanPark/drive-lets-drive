import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { Mesh } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import { inRoad, sidewalk, streets } from '../src/shared/street-border';
import { fixture } from '../src/shared/street-layout';
import { planting } from '../src/shared/venue-media.json';
import { cityExposure, streetCrown } from '../src/renderer/city-exposure';
import { footwayBeds, plantNames, type PlantName } from '../src/renderer/footway-beds';
import { clearance, urbanGardens, waterLine } from '../src/renderer/urban-gardens';
import { loganPaths } from '../src/renderer/park-walks';
import { AvenueCrown } from '../src/renderer/avenue-leaves';
import { crown } from '../src/renderer/tree-canopy';

const street = layout.street!;
const survey = cityExposure(layout);
const roads = streets(graph);
const { parts, covered } = footwayBeds(street);
urbanGardens(parts, graph, layout, survey);
const at = (seed: number) => street.trees.find((t) => t.seed === seed)!;
const named = (key: PlantName) => parts.jobs.get(key)!;

it('keeps the Broad Street expansion joint under brick and fits the Third Street ironwork', () => {
  const walks = street.borders.props.filter((p) => p.size[1] === sidewalk.height);
  for (const [seed, name] of [
    [16614, 'BrickRim'],
    [21042, 'IronWell'],
  ] as const) {
    const tree = at(seed);
    expect(covered.has(tree)).toBe(true);
    expect(
      named(name).some((b) => b.center[0] === tree.center[0] && b.center[2] === tree.center[2]),
    ).toBe(true);
  }
  expect(covered.has(at(21611))).toBe(false);
  const beds = [...named('BrickRim'), ...named('IronWell')];
  expect(beds).toHaveLength(covered.size);
  const bad = beds.filter(({ center: [x, y, z], yaw }) => {
    if (y !== sidewalk.height + 0.002 || inRoad(roads, x, z, 0.635)) return true;
    const c = Math.cos(yaw),
      s = Math.sin(yaw);
    for (const a of [-0.635, 0.635])
      for (const b of [-0.787, 0.787]) {
        const u = x + a * c + b * s,
          v = z - a * s + b * c;
        if (
          !walks.some(
            (p) =>
              p.yaw === yaw &&
              Math.abs((u - p.center[0]) * c - (v - p.center[2]) * s) <= p.size[0] / 2 &&
              Math.abs((u - p.center[0]) * s + (v - p.center[2]) * c) <= p.size[2] / 2 + 0.01,
          )
        )
          return true;
      }
    return false;
  });
  expect(bad).toEqual([]);
});

it('seats the narrow lids inside a continuous curb clear of signal masts and lamps', () => {
  const bad = named('CurbInlet').filter(({ center: [x, y, z], yaw }) => {
    const s = Math.sin(yaw),
      c = Math.cos(yaw);
    if (
      inRoad(roads, x, z, 0.153) ||
      street.obstacles.some(
        (t) => t.fixture !== 'tree' && Math.hypot(x - t.centerX, z - t.centerZ) < 1.57,
      )
    )
      return true;
    return !street.borders.curbs.some(
      (k) =>
        k.yawRad === yaw &&
        y === k.heightM + 0.001 &&
        Math.abs((x - k.centerX) * c - (z - k.centerZ) * s) + 0.153 <= k.halfWidthX &&
        Math.abs((x - k.centerX) * s + (z - k.centerZ) * c) + 0.422 <= k.halfLengthZ,
    );
  });
  expect(bad).toEqual([]);
});

it('uses the shipped meshes to bound the longest blades and meet the smallest trunk', async () => {
  const bytes = Uint8Array.from(readFileSync('public/' + planting.path));
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(bytes.buffer, '');
  const root = Math.min(...[...covered].map((t) => t.size[0])) * fixture.treeRadius;
  for (const name of plantNames) {
    const object = scene.getObjectByName(name);
    if (!(object instanceof Mesh)) throw Error(name);
    const p = object.geometry.getAttribute('position');
    const r = Array.from({ length: p.count }, (_, i) => Math.hypot(p.getX(i), p.getZ(i)));
    const xyz = object.geometry;
    xyz.computeBoundingBox();
    const box = xyz.boundingBox!;
    expect(box.min.y).toBeLessThan(0);
    expect(box.max.y).toBeGreaterThan(0);
    if (name === 'CurbInlet') {
      expect(Math.max(-box.min.x, box.max.x)).toBeLessThan(0.154);
      expect(Math.max(-box.min.z, box.max.z)).toBeLessThan(0.423);
    } else if (name === 'IronWell' || name === 'BrickRim') {
      expect(Math.min(...r)).toBeLessThan(root);
      expect(Math.max(-box.min.x, box.max.x)).toBeLessThan(0.635);
      expect(Math.max(-box.min.z, box.max.z)).toBeLessThan(0.787);
    } else expect(Math.max(...r)).toBeLessThan(clearance[name]);
    xyz.dispose();
  }
});

it('varies light by building shelter without relocating trees or lowering street clearance', () => {
  const trees = street.trees.map((t) => streetCrown(t, survey));
  expect(streetCrown(at(16614), survey).light).toBeCloseTo(0.56);
  expect(streetCrown(at(21042), survey).light).toBeCloseTo(0.84);
  expect(survey(-883, -147, 0.2).light).toBe(1);
  const dark = streetCrown(at(16614), () => ({ light: 0, clearance: 5 }));
  const lit = streetCrown(at(16614), () => ({ light: 1, clearance: 5 }));
  expect(dark.placement.size[0]).toBeLessThan(lit.placement.size[0]);
  expect(dark.placement.color).not.toBe(lit.placement.color);
  expect(
    trees.every(
      ({ placement, light }, i) =>
        placement.center === street.trees[i]!.center &&
        placement.size[1] === street.trees[i]!.size[1] &&
        light >= 0 &&
        light <= 1,
    ),
  ).toBe(true);
  const lowest = Math.min(...trees.map((t) => t.placement.size[1]));
  for (const kind of new Set(trees.map((t) => t.form))) {
    const g = crown(kind, true);
    g.computeBoundingBox();
    expect(g.boundingBox!.min.y * lowest).toBeGreaterThan(2.8);
    g.dispose();
  }
});

it('leaves river, station cuts, launch routes, diagonal paths and footways open', () => {
  const low = Object.keys(clearance) as (keyof typeof clearance)[];
  const issues = low.flatMap((key) =>
    named(key).filter(({ center: [x, , z], size: [w] }) => {
      const radius = clearance[key] * w;
      if (
        inRoad(roads, x, z, 3.6 + radius) ||
        Math.abs(x + 740) < 46 + radius ||
        survey(x, z, 0.15).clearance < radius
      )
        return true;
      if (x > 846) {
        const path = z + 3.1 * Math.sin((x - 850.8) * 0.091);
        return (
          Math.abs(((path + 52.5) % 105) - 52.5) < 3.6 + radius ||
          Math.abs(x - 875.8 - 5 * Math.sin(z * 0.032)) < 2.66 + radius
        );
      }
      if (x > -430)
        return loganPaths.some(({ sx, sz, length }) => {
          const d = (x + 320) * sx + (z + 315) * sz;
          return (
            Math.max(5.548 - d, d - length, Math.abs((x + 320) * sz - (z + 315) * sx) - 1.456) <
            radius
          );
        });
      if (z < -500)
        return Math.abs(((z + 808) % 26) - 13) < 4.9 + radius || Math.abs(x + 647) < 1.7 + radius;
      if (key === 'WaterStone' && Math.abs(waterLine(z) - x) > 1) return true;
      return Math.abs(((Math.abs(z) + 20.5) % 85) - 42.5) < 3.28 + radius;
    }),
  );
  expect(issues).toEqual([]);
  const other = footwayBeds(street).parts;
  urbanGardens(other, graph, layout, survey);
  expect(named('Coneflower').some((t) => t.center[2] < -500)).toBe(true);
  expect(named('Sedge').some((t) => t.center[0] > 846)).toBe(true);
  for (const k of low) expect(other.jobs.get(k)).toEqual(named(k));
});

it('gives horizontal street branches a full cross section in side view', () => {
  const tree = new AvenueCrown();
  tree.limb([0, 4, 0], [3, 4, 0], 0.1, 0.05);
  const g = tree.build();
  const xyz = g.getAttribute('position');
  const band = Array.from(
    { length: xyz.count },
    (_, i) => [xyz.getX(i), xyz.getY(i), xyz.getZ(i)] as const,
  ).filter((p) => p[0] < 0.01);
  for (const i of [1, 2] as const) {
    const value = band.map((p) => p[i]);
    expect(Math.max(...value) - Math.min(...value)).toBeGreaterThan(0.19);
  }
  g.dispose();
});

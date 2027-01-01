import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { Mesh, PerspectiveCamera, Scene, Vector3, WebGPUCoordinateSystem } from 'three';
import { renderGroup } from 'three/tsl';
import { AhrAir, approach, optics, splitCamera } from '../src/renderer/ahr-air';
import { joinTerrain, outerSurvey, ridgeHeights } from '../src/renderer/ahr-terrain';
import { valleyBounds, valleyCover, wehrApproach } from '../src/renderer/wehrseifen';
import { ahrGround, ahrRidge, ahrSurface } from '../src/shared/venue-media.json';
import { smoothstep } from '../src/shared/math';
import { parseTrack } from '../src/shared/circuit/track';
import { northGround } from '../src/renderer/north-ground';
import { valley } from '../src/renderer/ahr-lands';
import { relief } from '../src/renderer/circuit-relief';
import { decodeSurvey } from '../src/renderer/eifel-grid';
import { terrainPlanes } from '../src/renderer/circuit-planes';

const bytes = (path: string) => Uint8Array.from(readFileSync('public/' + path)).buffer;

it('continues midday optical depth along the viewing ray and partitions the frustum at the same pixel', () => {
  const { start, haze, slope, extinction, length } = optics;
  // Independent scalar reference for the shader. Centre and oblique rays,
  // including the grazing view over the left-hand meadow.
  for (const [cos, alt] of [
    [1, 0],
    [0.89, 0.05],
    [0.73, 0],
  ] as const) {
    const h = 0.52 + 0.48 * Math.exp(-4.83 * alt);
    const base = (v: number) => 1 - v * (h + (1 - h) * v);
    const t0 = base(haze),
      k0 = (slope * (h + 2 * haze * (1 - h)) * cos) / t0;
    const transmission = (depth: number) => {
      const r = (depth - start) / cos;
      return t0 * Math.exp(-extinction * r + (k0 - extinction) * length * Math.expm1(-r / length));
    };
    const old = (d: number) => base(smoothstep(177, 707, d));
    expect(transmission(start)).toBeCloseTo(old(start), 10);
    expect((transmission(start + 0.001) - t0) * 1000).toBeCloseTo(
      (t0 - old(start - 0.001)) * 1000,
      7,
    );
    let prior = t0;
    for (const d of [251, 528, 680, 707, 840, 959.999, 960, 960.001, 1350, 2613, 6248, 9000]) {
      const next = transmission(d);
      expect(next).toBeGreaterThan(0);
      expect(next).toBeLessThan(prior);
      prior = next;
    }
  }
  const main = new PerspectiveCamera(63.8, 1.6, 0.2, 960);
  main.coordinateSystem = WebGPUCoordinateSystem;
  main.updateProjectionMatrix();
  const far = new PerspectiveCamera();
  splitCamera(far, main);
  const project = (camera: PerspectiveCamera, d: number) =>
    new Vector3(-0.74 * d, 0.024 * d, -d).project(camera);
  const a = project(main, 960),
    b = project(far, 960);
  expect([far.near, main.far, main.near]).toEqual([960, 960, 0.2]);
  expect(a.x).toBeCloseTo(b.x, 9);
  expect(a.y).toBeCloseTo(b.y, 9);
  expect(a.z).toBeCloseTo(1, 9);
  expect(b.z).toBeCloseTo(0, 9);
  expect(project(main, 961).z).toBeGreaterThan(1);
  expect(project(far, 959).z).toBeLessThan(0);
  expect(project(far, 961).z).toBeLessThan(project(far, 6248).z);
  expect(approach(-1489.83, -1711.06)).toBe(1);
  expect(approach(-1744.87, -2341.55)).toBe(1);
  expect(approach(-1574, -1198)).toBe(0);
});

it('shares fog weight per render and clears it between the chase and other views', () => {
  const survey = { contour: (_x: number, _z: number, y: number) => y, sample: () => undefined };
  expect(valleyCover(survey)).toBeUndefined();
  const air = new AhrAir(outerSurvey(survey.contour, survey, () => undefined));
  const dome = new Mesh();
  const view = new PerspectiveCamera(64, 1.6, 0.2, 960);
  const weight = air['weight'];
  expect(weight.getGroup()).toBe(renderGroup);
  const wehr = air['wehr'];
  expect(wehr.getGroup()).toBe(renderGroup);
  const north = { edge: new Mesh(), far: new Scene() },
    east = { edge: new Mesh(), far: new Scene() };
  north.edge.visible = east.edge.visible = false;
  air['north'] = north;
  air['east'] = east;
  const submissions: number[] = [];
  const renderer = {
    domElement: { width: 1440, height: 900 },
    renderTo: (scene: Scene) => {
      expect(scene).toBe(wehr.value ? east.far : north.far);
      expect(east.edge.visible).toBe(wehr.value > 0);
      expect(north.edge.visible).toBe(weight.value > 0);
      submissions.push(weight.value - wehr.value);
    },
  };
  const light = new Vector3(0, 1, 0);
  for (const [radius, expected] of [
    [616, 0],
    [510, 0.5],
    [400, 1],
    [510, 0.5],
    [615, 0],
    [635, 0],
  ] as const) {
    view.position.set(radius - 1600, 250, -2000);
    expect(air.draw(renderer, view, light, dome)).toBe(expected > 0);
    expect(weight.value).toBe(expected);
    air.restore(dome);
    expect(weight.value).toBe(0);
    expect(wehr.value).toBe(0);
    expect(north.edge.visible).toBe(false);
    expect(dome.renderOrder).toBe(100);
  }
  for (const [x, z, expected] of [
    [-698, -4660, 0],
    [-634, -4660, 0.5],
    [-471.73, -4662.17, 1],
    [-414.78, -4624.86, 1],
    [-306, -4660, 0.5],
    [-242, -4660, 0],
  ] as const) {
    view.position.set(x, 70, z);
    expect(air.draw(renderer, view, light, dome)).toBe(expected > 0);
    expect(weight.value).toBe(0);
    expect(wehr.value).toBe(expected);
    air.restore(dome);
    expect(wehr.value).toBe(0);
    expect(east.edge.visible).toBe(false);
    expect(dome.renderOrder).toBe(100);
  }
  expect(submissions).toEqual([0.5, 1, 0.5, -0.5, -1, -1, -0.5]);
  air['target'].dispose();
});

it('keeps the inner Ahr field intact and welds the 32 m perimeter to valid DGM samples', async () => {
  const route = parseTrack(JSON.parse(readFileSync('public/circuits/north.json', 'utf8')), 'north');
  const survey = await decodeSurvey(bytes(ahrGround.path), bytes(ahrSurface.path));
  const ridge = await ridgeHeights(bytes(ahrRidge.path));
  expect(ridge(0, 8200)).toBeUndefined();
  expect(ridge(-3980 * 1.00077057, -4980 * 1.00077057)).toBeCloseTo(
    (433.7 - 324.99585) * 1.00077057,
    2,
  );
  const land = outerSurvey(
    northGround(route, undefined, valley(route, survey)).contour,
    survey,
    ridge,
  );
  expect(route.points.some((p) => approach(p.x, p.z) * wehrApproach(p.x, p.z) > 0)).toBe(false);
  const cover = valleyCover(survey);
  expect(cover).toBeDefined();
  cover?.dispose();
  let inner = 0;
  const field = relief(route, (x, z, y, d) => {
    const result = land.contour(x, z, y, d);
    if (d <= 671 && (land.north!.shifts.has(x * 65536 + z) || land.east.shifts.has(x * 65536 + z)))
      inner++;
    return result;
  }).geometry;
  const { all, outer, register } = joinTerrain(field, land.north!);
  const p = field.getAttribute('position');
  const corrected = all.getAttribute('ridgeSample');
  expect(inner).toBe(0);
  const positions = all.getAttribute('position');
  expect(p.array.every((v, i) => v === positions.array[i])).toBe(true);
  // At the old artificial skyline west of Aremberg the presentation
  // height drops back toward the survey, without changing field.ground.
  let adjusted = 0;
  for (let i = 0; i < p.count; i++) {
    if (
      Math.abs(p.getX(i) + 2688) < 33 &&
      Math.abs(p.getZ(i) + 2358) < 33 &&
      corrected.getW(i) < -90
    )
      adjusted++;
  }
  expect(adjusted).toBeGreaterThan(0);
  const near = terrainPlanes(field, 0);
  register(near);
  const q = near.getAttribute('position'),
    delta = near.getAttribute('ridgeSample');
  // At a re-entrant corner three old vertices can form a NEW triangle.
  // Compare the occupied cells, including the refined fans, by centroid.
  const cell = (a: number, b: number, c: number) =>
    Math.floor((positions.getX(a) + positions.getX(b) + positions.getX(c)) / 96) * 65536 +
    Math.floor((positions.getZ(a) + positions.getZ(b) + positions.getZ(c)) / 96);
  const occupied = new Set<number>();
  const base = field.index!.array;
  for (let i = 0; i < base.length; i += 3) occupied.add(cell(base[i]!, base[i + 1]!, base[i + 2]!));
  const edges = new Set<number>();
  const index = outer.index!.array;
  let joins = 0;
  for (let i = 0; i < index.length; i += 3) {
    const a = index[i]!,
      b = index[i + 1]!,
      c = index[i + 2]!;
    if (occupied.has(cell(a, b, c))) throw Error('overlapping face');
    for (const j of [a, b, c]) if (j < p.count) edges.add(j);
  }
  for (let i = 0; i < field.index!.count; i++) {
    const j = field.index!.getX(i);
    if (!edges.has(j)) continue;
    const k = near.index!.getX(i);
    if (
      q.getX(k) !== p.getX(j) ||
      q.getZ(k) !== p.getZ(j) ||
      q.getY(k) + delta.getW(k) !== p.getY(j) + corrected.getW(j)
    )
      throw Error('split vertex');
    joins++;
  }
  expect(joins).toBeGreaterThan(0);
  // East and north may share world coordinates. They cannot share the
  // coarse 40 m samples or overwrite the inactive ground attributes.
  const east = joinTerrain(field, land.east);
  east.register(near);
  expect(near.getAttribute('ridgeSample')).toBe(delta);
  const eastDelta = near.getAttribute('wehrSample');
  const ep = east.all.getAttribute('position'),
    patch = east.all.getAttribute('wehrSample');
  const { west, east: right, north, south } = valleyBounds;
  let area = 0;
  const faces = east.all.index!.array;
  for (let i = 0; i < faces.length; i += 3) {
    const a = faces[i]!,
      b = faces[i + 1]!,
      c = faces[i + 2]!;
    const x = ep.getX(a),
      z = ep.getZ(a);
    if (x < west || x > right || z < north || z > south) throw Error('outside survey');
    area += ((ep.getZ(b) - z) * (ep.getX(c) - x) - (ep.getX(b) - x) * (ep.getZ(c) - z)) / 2;
  }
  expect(area).toBe((right - west) * (south - north));
  let sampled = 0;
  for (let i = 0; i < ep.count; i++) {
    if (i < p.count && !patch.getW(i)) continue;
    const h = survey.sample(ep.getX(i), ep.getZ(i));
    if (!h || Math.abs(ep.getY(i) + patch.getW(i) - h.y) > 0.001)
      throw Error('unmeasured elevation');
    sampled++;
  }
  expect(sampled).toBeGreaterThan(0);
  for (let i = 0; i < field.index!.count; i++) {
    const j = field.index!.getX(i),
      k = near.index!.getX(i);
    if (eastDelta.getW(k) !== patch.getW(j)) throw Error('east seam');
  }
  for (const g of [all, outer, near, field, east.all, east.outer]) g.dispose();
});

import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { Mesh } from 'three';
import { parseTrack } from '../src/shared/circuit/track';
import { edge } from '../src/shared/circuit/ribbon';
import { hohe, hoheGround } from '../src/shared/venue-media.json';
import { offset } from '../src/renderer/circuit-location';
import { relief } from '../src/renderer/circuit-relief';
import { cuttings } from '../src/renderer/circuit-cut';
import { decodeSurvey } from '../src/renderer/eifel-grid';
import { decodeModel, releaseModel } from '../src/renderer/vehicle-decoder';
import { highlands } from '../src/renderer/south-highlands';
import { villageProfile, farmsteads } from '../src/renderer/south-farm';
import { pastures } from '../src/renderer/hohe-pastures';
import { loft } from '../src/renderer/hohe-map';
import { villageGround, yards, footing } from '../src/renderer/hohe-orchard';
import { meadow } from '../src/renderer/bocksberg-meadow';
import { emptyGrove } from '../src/renderer/circuit-grove';
import { harvest } from '../src/renderer/hohe-harvest';
import { parts, type Give } from '../src/renderer/hohe-fence';

const south = parseTrack(JSON.parse(readFileSync('public/circuits/south.json', 'utf8')), 'south');
const file = (path: string) => Uint8Array.from(readFileSync('public/' + path)).buffer;
const source = await decodeSurvey(file(hoheGround.path));
const hill = highlands(south, { contour: villageProfile(south), install() {}, dispose() {} });
const district = pastures(south, source, hill.contour);
const field = relief(south, district.contour);

it('opens the downhill field and keeps the old crossing, farm foundations and track datum', () => {
  function across(index: number, d: number) {
    const p = south.points[index]!;
    const [x, , z] = offset(p, d, 0);
    return { rise: field.ground(x, z) - p.y, cover: district.atlas.sample(x, z)!.cover };
  }
  expect(across(625, -44).rise).toBeCloseTo(9.32, 1);
  expect(across(625, 44).rise).toBeCloseTo(-6.65, 1);
  expect(across(625, 104).cover).toBe(0);
  expect(across(1095, 44).rise).toBeCloseTo(-6.19, 1);
  expect(across(1486, 44).cover).toBeGreaterThan(0.65);
  expect(across(1486, 44).rise).toBeCloseTo(5.13, 1);
  const p = south.points[235]!;
  const [x, , z] = offset(p, 33, 0);
  expect(district.contour(x, z, p.y, 24)).toBe(hill.contour(x, z, p.y, 24));
  for (const [, x, , z] of farmsteads) {
    const d = field.closest(x, z).d;
    expect(district.contour(x, z, 0, d)).toBe(hill.contour(x, z, 0, d));
  }
  let clearance = Infinity;
  for (const p of south.points)
    for (const band of [-4, -2, 0, 2, 4]) {
      const [x, y, z] = offset(p, edge(p, band), 0);
      clearance = Math.min(clearance, y - field.ground(x, z));
    }
  expect(clearance).toBeGreaterThan(0.15);
});

it('restores the west slope behind Bocksberg and seats each gable across the mesh joins', () => {
  const ground = villageGround(field);
  expect(ground(-2272, 1824)).toBeCloseTo(source.sample(-2272, 1824)!.y, 3);
  for (const plot of yards) {
    const [name, x, z, , k] = plot;
    expect(field.closest(x, z).d).toBeGreaterThan(40);
    const frame = footing(ground, plot)!;
    const w = name === 'Farm' ? 4.4 : 5.65,
      l = name === 'Farm' ? 5.7 : 7.65;
    for (const a of [-w, 0, w])
      for (const b of [-l, 0, l]) {
        const [u, y, v] = frame(a, 0, b);
        const rise = (ground(u, v) - y) / k;
        expect(rise).toBeGreaterThan(-1.835);
        expect(rise).toBeLessThan(1.03);
      }
  }
});

const objects: Parameters<Give>[] = [];
const lanes = harvest(south, field, (...args) => objects.push(args));

it('seats the hay loft, wire posts and worn strips on the slope outside the racing surface', () => {
  const pos = lanes.getAttribute('position');
  let clearance = Infinity,
    low = Infinity,
    high = -Infinity;
  for (let k = 0; k < pos.count; k++) {
    const x = pos.getX(k),
      z = pos.getZ(k),
      h = pos.getY(k) - field.ground(x, z);
    low = Math.min(low, h);
    high = Math.max(high, h);
    clearance = Math.min(clearance, field.closest(x, z).d);
  }
  expect(clearance).toBeGreaterThan(12);
  expect(low).toBeGreaterThan(0.015);
  expect(high).toBeLessThan(0.035);
  expect(field.closest(...loft).d).toBeGreaterThan(40);
  const barn = objects.find(([key]) => key === 'Hayloft')![1];
  for (const a of [-3.11, 3.11])
    for (const b of [-4.71, 4.71]) {
      const [x, y, z] = barn(a, 0, b);
      expect(y - field.ground(x, z)).toBeCloseTo(-0.126, 2);
    }
  for (const [key, at] of objects) {
    if (key !== 'SplitPost' && key !== 'FiveBar') continue;
    const [x, y, z] = at(0, 0, 0);
    expect(y - field.ground(x, z)).toBeCloseTo(0, 4);
    expect(field.closest(x, z).d).toBeGreaterThan(9);
  }
  lanes.dispose();
});

it('seats the Bocksberg meadow beyond the wall and gathers hay away from the wet fold', () => {
  const { hazel } = emptyGrove();
  let clearance = Infinity,
    driestFold = Infinity,
    wettestHay = 0;
  function seat(x: number, y: number, z: number) {
    clearance = Math.min(clearance, field.closest(x, z).d);
    expect(y).toBeCloseTo(field.ground(x, z), 4);
  }
  meadow(
    field,
    source,
    (key, place) => {
      const [x, y, z] = place(0, 0, 0);
      seat(x, y, z);
      if (key === 'Windrow') {
        wettestHay = Math.max(wettestHay, source.sample(x, z)!.wet);
        for (const a of [-1, 1]) for (const b of [-1, 1]) seat(...place(a, 0, b));
      }
    },
    hazel,
  );
  for (const {
    center: [x, y, z],
  } of hazel) {
    seat(x, y + 0.12, z);
    if (Math.abs(x + 2058) < 6 && z > 1995)
      driestFold = Math.min(driestFold, source.sample(x, z)!.wet);
  }
  expect(clearance).toBeGreaterThan(8);
  expect(wettestHay).toBeGreaterThan(0);
  expect(driestFold).toBeLessThanOrEqual(1);
  expect(wettestHay).toBeLessThan(driestFold);
});

it('roots both hedge variants in the narrow shoulder and keeps every leaf outside the wall', async () => {
  const src = await decodeModel(file(hohe.path));
  const bed = cuttings(south, field);
  try {
    for (const key of parts) expect(src.getObjectByName(key)).toBeInstanceOf(Mesh);
    const shelf = bed.getAttribute('position');
    const point = (j: number) => [shelf.getX(j), shelf.getY(j), shelf.getZ(j)] as const;
    // Sample the actual two triangles between the wall and drainage lip.
    const at = (j: number, x: number, z: number) => {
      const a = point(j),
        b = point(j + 1),
        c = point(j + 5),
        d = point(j + 4);
      for (const [m, n] of [
        [b, c],
        [c, d],
      ] as const) {
        const u = m[0] - a[0],
          v = m[2] - a[2],
          t = n[0] - a[0],
          w = n[2] - a[2];
        const k = u * w - v * t,
          p = ((x - a[0]) * w - (z - a[2]) * t) / k,
          q = (u * (z - a[2]) - v * (x - a[0])) / k;
        if (p >= -0.0001 && q >= -0.0001 && p + q <= 1.0001)
          return a[1] + p * (m[1] - a[1]) + q * (n[1] - a[1]);
      }
      return NaN;
    };
    let seen = 0,
      clearance = Infinity,
      highest = -Infinity;
    for (const [name, place] of objects) {
      const stem = name === 'Stool' || name === 'Renewal';
      if (!stem && name !== 'HoheLeaf' && name !== 'HoheBud') continue;
      if (stem) seen++;
      const station = 1387 + Math.floor((seen - 1) / 2),
        arm = (seen - 1) % 2;
      const j = 4 * (station + arm * (south.points.length + 1));
      const a = point(j),
        b = point(j + 4);
      const u = b[0] - a[0],
        v = b[2] - a[2];
      const pos = (src.getObjectByName(name) as Mesh).geometry.getAttribute('position');
      for (let i = 0; i < pos.count; i++) {
        const y = pos.getY(i);
        const [x, h, z] = place(pos.getX(i), y, pos.getZ(i));
        const d = (((z - a[2]) * u - (x - a[0]) * v) * (arm ? 1 : -1)) / Math.hypot(u, v);
        clearance = Math.min(clearance, d);
        if (stem && y < -0.18) highest = Math.max(highest, h - at(j, x, z));
      }
    }
    expect(seen).toBe(2 * (1842 - 1387));
    expect(clearance).toBeGreaterThan(0.044);
    expect(highest).toBeLessThan(-0.12);
    expect(Number.isFinite(highest)).toBe(true);
  } finally {
    releaseModel(src);
    bed.dispose();
  }
});

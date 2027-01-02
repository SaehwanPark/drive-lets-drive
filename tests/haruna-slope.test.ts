import { readFileSync } from 'node:fs';
import { DoubleSide, Mesh, MeshBasicMaterial, Raycaster, Vector3 } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { expect, it } from 'vitest';
import { parseTrack } from '../src/shared/circuit/track';
import { cutFirst, cutLast } from '../src/shared/haruna-section';
import { relief } from '../src/renderer/circuit-relief';
import { transform } from '../src/renderer/haruna-bank';
import { fitHillside } from '../src/renderer/haruna-earth';
import { buried, rim } from '../src/renderer/haruna-spur';
import { shoulders } from '../src/renderer/haruna-shoulders';
import { courses } from '../src/renderer/haruna-garden';
import { clusters, footpath } from '../src/renderer/haruna-planting';
import { stairs } from '../src/renderer/haruna-onsen';
import { ravineHeight } from '../src/renderer/haruna-ravine';
import { seatDrain } from '../src/renderer/haruna-drain';
import { StripMesh } from '../src/renderer/haruna-sweep';
import { eastSlope } from '../src/renderer/haruna-hills';
import { linePoles } from '../src/renderer/haruna-feeders';
import { woodland } from '../src/renderer/haruna-woodland';
import { treebelt } from '../src/renderer/haruna-treebelt';
import { woodline } from '../src/renderer/haruna-woodline';
import { forestBed } from '../src/renderer/haruna-forest-bed';
import { openingEnd, beyondBend } from '../src/renderer/haruna-opening';
import { trailBed } from '../src/renderer/haruna-trail';
import {
  eastMeadowShare,
  meadowShare,
  plantEastMeadow,
  plantMeadow,
} from '../src/renderer/haruna-grassland';
import { exposure, grassland, habitat, regrowth } from '../src/renderer/haruna-ecotopes';
import { groundCover } from '../src/renderer/haruna-coppice';
import { emptyGrove } from '../src/renderer/circuit-grove';
import { footwall, lowerWall } from '../src/renderer/haruna-footwall';
import { bankProfile } from '../src/renderer/haruna-embankment';
import { scarpStart, scarpEnd, scarpSurface, weathering } from '../src/renderer/haruna-scarp';
import { outlookTrees, shadeFlank } from '../src/renderer/haruna-outlook';

const down = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const field = relief(down, shoulders, 4);
const east = eastSlope(
  rim,
  {
    fir: [],
    beech: [],
    spruce: [],
    birch: [],
    hazel: [],
    scree: [],
    bracken: [],
  },
  ravineHeight,
);
const hill = fitHillside(down, field, east.ground);

it('turns the outer cut into a drop without raising soil through either arm of the road', () => {
  for (let i = cutFirst - 1; i <= cutLast; i++) {
    for (const side of [-1, 1]) {
      const at = transform(down, i, side);
      for (const r of [-4, -2, -1, -0.6, -0.15, 0]) {
        for (let step = 0; step <= 12; step++) {
          const [x, y, z] = at(r, 0, step / 4);
          if (!(hill.ground(x, z) < y)) throw Error('Earth through pavement at ' + i);
        }
      }
    }
  }
  // D15, 16 m left/right of the centreline. Small-scale texture and
  // regridding account for the tolerance on these independent crossfalls.
  for (const [i, left, right] of [
    [1964, -4.3, 7.7],
    [1981, -1.2, -4.7],
    [2021, 3.8, -5.5],
  ] as const) {
    const p = down.points[i]!;
    for (const [r, above] of [
      [-16, left],
      [16, right],
    ] as const) {
      const h = hill.ground(p.x + r * p.rx, p.z + r * p.rz);
      expect(Math.abs(h - p.y - above)).toBeLessThan(0.6);
    }
  }
  for (const i of [cutFirst - 3, cutLast + 3]) {
    const p = down.points[i]!;
    expect(hill.survey(p.x, p.z).reach).toBe(0);
  }
});

it('fits the wooded opening to D15 without filling the playable corridor or the return leg', () => {
  const reverse = { ...down, direction: 'reverse' } as const;
  for (let i = cutLast - 1; i <= openingEnd + 1; i++) {
    const here = i >= cutLast && i < openingEnd;
    expect(beyondBend(down, i)).toBe(here);
    expect(beyondBend(reverse, down.points.length - 2 - i)).toBe(here);
    for (const side of [-1, 1]) {
      const at = transform(down, i, side);
      for (const r of [-4, -2, -1, -0.15, 0])
        for (let k = 0; k <= 12; k++) {
          const [x, y, z] = at(r, 0, k / 4);
          if (!(hill.ground(x, z) < y))
            throw Error('Earth through road at ' + i + ' side ' + side + ' gap ' + r);
        }
    }
  }
  for (const [i, left, right] of [
    [2089, 2.76, -6.19],
    [2130, 6.43, -3.77],
    [2170, 5.92, -8.71],
    [2195, 3.54, -3.09],
    [2208, 5.33, -2.21],
  ] as const) {
    const p = down.points[i]!;
    for (const [r, dy] of [
      [-16, left],
      [16, right],
    ] as const) {
      const y = hill.ground(p.x + r * p.rx, p.z + r * p.rz);
      expect(Math.abs(y - p.y - dy), 'station ' + i + ' side ' + r).toBeLessThan(0.65);
    }
  }
  for (const p of down.points.slice(openingEnd, openingEnd + 190))
    expect(hill.opening(p.x, p.z)?.reach ?? 0).toBe(0);
});

it('carries D15 down to the east valley without exposing the buried return', () => {
  // Direct samples of the GSI tile, relative to the 690 m track datum.
  // The scene resamples these on the same 4 m grid as the shoulders.
  for (const [x, z, above] of [
    [938, -562, 165.93],
    [962, -558, 144.76],
    [986, -514, 110.5],
  ] as const) {
    const surface = east.ground(x, z);
    expect(Math.abs(surface - above)).toBeLessThan(0.6);
    expect(buried(x, z, rim(x, z))).toBeLessThan(surface);
  }
});

it('keeps every root, road clearance envelope and planting beyond the hairpin', () => {
  const poles = linePoles(down, hill);
  const original = woodland(hill, poles, down);
  const local = woodland(hill, poles, down, true);
  expect(local).toHaveLength(original.length);
  let taller = false;
  let shorter = false;
  for (const [i, tree] of local.entries()) {
    const old = original[i]!;
    if (old.x !== tree.x || old.y !== tree.y || old.z !== tree.z || old.yaw !== tree.yaw)
      throw Error('Moved root ' + i);
    if (!(tree.wide <= old.wide && tree.deep <= old.deep && tree.tall >= 0))
      throw Error('Invalid crown ' + i);
    const { index } = hill.survey(tree.x, tree.z);
    if (index <= 1972 || index >= 2005) {
      if (tree.tall !== old.tall || tree.form !== old.form || tree.light !== old.light)
        throw Error('Changed distant crown ' + i);
    } else if (tree.form >= 10 && tree.form < 14) {
      taller ||= tree.tall > old.tall;
      shorter ||= tree.tall < old.tall;
    }
  }
  expect(taller && shorter).toBe(true);
  for (const i of [1972, 2005]) {
    const base = transform(down, i, 1)(0.17, 0, 0);
    expect(groundCover(hill, i, 0.17, base, true)).toBe(1);
  }
});

it('joins the inner drain at the apex without crossing the edge stripe or covering its grille', () => {
  function ends(i: number, z: number) {
    const mesh = new StripMesh();
    const points = new Set<string>();
    const at = transform(down, i, -1);
    seatDrain(
      mesh,
      (r, h, d) => {
        if (r < -0.96 || (r > -0.32 && r < -0.004)) throw Error('Blocked paint or grille');
        const p = at(r, h, d);
        if (d === z) points.add(p.join(','));
        return p;
      },
      i,
      -1,
    );
    return points;
  }
  const seam = ends(1982, 3);
  expect(seam.size).toBeGreaterThan(0);
  expect(seam).toEqual(ends(1983, 0));
});

it('seats the lower Ikaho wall from the drain lip to the existing earth return', () => {
  const stone = new StripMesh(),
    seat = new StripMesh();
  const key = (p: readonly number[]) => p.map(Math.fround).join(',');
  const seams = new Set<string>();
  for (let i = 2807; i <= 2833; i++) {
    expect(lowerWall(i, -1)).toBe(false);
    expect(lowerWall(i, 1)).toBe(i >= 2808 && i < 2833);
    if (!lowerWall(i, 1)) continue;
    const at = transform(down, i, 1);
    const a = bankProfile(down, field, hill, i, 1);
    const b = bankProfile(down, field, hill, i + 1, 1);
    footwall(
      stone,
      seat,
      (r, h, z) => {
        if (!(r >= 0.064 && z >= 0 && z <= 3 && Number.isFinite(h)))
          throw Error('Outside wall seat at ' + i);
        const point = at(r, h, z);
        if (z === 0 || z === 3) seams.add(key(point));
        return point;
      },
      i,
      a,
      b,
    );
    for (const [z, grade] of [
      [0, a],
      [3, b],
    ] as const) {
      expect(seams.has(key(at(0.064, 0.021, z)))).toBe(true);
      expect(seams.has(key(grade.knots[3]![0]))).toBe(true);
    }
  }
  const mesh = new Mesh(stone.geometry(), new MeshBasicMaterial());
  for (const i of [2816, 2828]) {
    const at = transform(down, i, 1);
    const from = new Vector3(...at(0, 0.91, 1.36));
    const dir = new Vector3(...at(1, 0.91, 1.36)).sub(from).normalize();
    const hit = new Raycaster(from, dir, 0.47, 0.69).intersectObject(mesh);
    expect(hit.length).toBeGreaterThan(0);
  }
  mesh.geometry.dispose();
  mesh.material.dispose();
});

it('keeps the whole swept route clear and recovers the measured crossfalls in all eight sectors', () => {
  for (let i = 0; i < down.points.length - 1; i++)
    for (const side of [-1, 1]) {
      const at = transform(down, i, side);
      for (let j = 0; j < 12; j++)
        for (const r of [0, -0.6, -2, -4]) {
          const [x, y, z] = at(r, 0, j / 4);
          if (!(hill.ground(x, z) < y)) throw Error('Shoulder crosses route at ' + i);
        }
    }
  const sections = readFileSync('docs/data/av/haruna-415/route/heights.csv', 'utf8')
    .trim()
    .split('\n')
    .slice(1);
  expect(sections).toHaveLength(34);
  for (const row of sections) {
    const cells = row.split(',').map(Number);
    const i = cells[0]!;
    const p = down.points[i]!;
    for (const side of [-1, 1]) {
      const x = p.x + 16 * side * p.rx,
        z = p.z + 16 * side * p.rz;
      const target = cells[side < 0 ? 4 : 8]!;
      const y = hill.ground(x, z) - p.y;
      // At 2251 the left sample is less than five metres from the lower
      // leg's shoulder. Retain the return's clearance inside the saddle.
      const close = field.closest(x, z).d < 5;
      expect(Math.abs(y - target), 'station ' + i + ' / ' + side).toBeLessThan(close ? 1.5 : 0.65);
    }
  }
});

it('seats both Ikaho flights above the return and joins the top landing to the recessed gallery', () => {
  const { step, gallery } = stairs(down);
  for (let i = 0; i < 20; i++) {
    const width = i % 10 === 9 ? 1.46 : 0.362;
    const start = i * 0.362 + (i > 9 ? 1.098 : 0);
    for (const dz of [-4.89, -0.63, 0.63, 4.89])
      for (const end of [start, start + width]) {
        const [x, y, z] = step(end, 0.17 * (i + 1), dz);
        expect(field.closest(x, z).d).toBeGreaterThan(1.3);
        expect(hill.ground(x, z)).toBeLessThan(y);
      }
  }
  const high = step(9.436, 3.4, 0);
  const porch = gallery(-3.184, 0, 0);
  expect(Math.hypot(...high.map((p, j) => p - porch[j]!))).toBeLessThan(1e-7);
});

it('opens the flat basin across the road and keeps the surveyed flank of Haruna Fuji', () => {
  const p = down.points[0]!;
  const at = (s: number, r: number) =>
    shoulders(p.x + p.rz * s + p.rx * r, p.z - p.rx * s + p.rz * r, p.y, 64);
  expect(Math.abs(at(600, -150) - at(600, 150))).toBeLessThan(5);
  expect(at(600, 400) - at(600, 0)).toBeGreaterThan(56);
  expect(at(-80, -672) - p.y).toBeGreaterThan(230);
  expect(shoulders(-1952, 1456, p.y, 0)).toBe(p.y);
});

it('supports both granite beds of all fourteen inns and leaves the road free', () => {
  const { place, groups } = clusters();
  footpath(down, field, place);
  let beds = 0;
  for (const [name, cells] of groups)
    if (name.startsWith('Inn')) {
      for (const batch of cells.values())
        for (const { matrix } of batch)
          for (const side of [-1, 1]) {
            const { count, drop, clearance } = courses(matrix, field, side);
            expect(clearance).toBeGreaterThan(2.25);
            expect(count * 0.43 * matrix.elements[5]! - drop).toBeGreaterThan(0.38);
            beds++;
          }
    }
  expect(beds).toBe(28);
});

it('preserves the downhill crossfall beyond 43 m and intercepts runoff before the opposite shoulder', () => {
  const spot = (i: number, d: number) => {
    const p = down.points[i]!;
    const x = p.x + p.rx * d,
      z = p.z + p.rz * d;
    return {
      relative: field.ground(x, z) - p.y,
      site: exposure(x, z)!,
      wet: habitat(x, z).wet,
      grass: grassland(x, z),
    };
  };
  for (const [d, delta] of [
    [96, -63],
    [128, -78],
  ] as const)
    expect(Math.abs(spot(1415, d).relative - delta)).toBeLessThan(2.5);
  expect(shoulders(704, -96, 376, 64)).toBeCloseTo(248.22, 1);
  const inside = spot(1516, -8),
    outside = spot(1516, 8);
  expect(inside.site.north).toBeGreaterThan(0.8);
  expect(inside.site.slope).toBeGreaterThan(30);
  expect(inside.site.runoff - outside.site.runoff).toBeGreaterThan(0.35);
  expect(inside.wet).toBeGreaterThan(outside.wet);
  expect(spot(1352, -42).wet).toBeLessThan(spot(1352, -8).wet);
  expect(spot(60, 16).grass.open).toBe(1);
});
it('anchors the worn path to the same triangles and keeps the drain, path and uncut bank distinct', () => {
  const walk = trailBed(field);
  const p = walk.getAttribute('position');
  let gap = Infinity,
    height = 0;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i);
    gap = Math.min(gap, field.closest(x, z).d);
    height = Math.max(height, Math.abs(p.getY(i) - field.ground(x, z)));
  }
  walk.dispose();
  expect(p.count).toBeGreaterThan(0);
  expect(gap).toBeGreaterThan(14);
  expect(height).toBeLessThan(0.001);
  expect(regrowth(0.14, Infinity, 0).density).toBe(0);
  expect(regrowth(34, 0.15, 0).height).toBe(0);
  expect(regrowth(2, Infinity, 1).height).toBeLessThan(regrowth(2, Infinity, 0).height);
  expect(regrowth(12, 12, 0)).toEqual({ height: 1, density: 1 });
});

it('beds Numanohara roots below the surveyed triangles without crossing the path or shoulder', async () => {
  const kit = Uint8Array.from(readFileSync('public/av/haruna/wayside.glb'));
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(kit.buffer, '');
  const roots = new Map<string, Vector3[]>();
  const radii = new Map<string, number>();
  scene.traverse((mesh) => {
    if (!(mesh instanceof Mesh) || !/^(Susuki|Sasa|Sedge)/.test(mesh.name)) return;
    const vertices = mesh.geometry.getAttribute('position');
    const feet: Vector3[] = [];
    let radius = 0;
    for (let i = 0; i < vertices.count; i++) {
      const v = new Vector3().fromBufferAttribute(vertices, i);
      radius = Math.max(radius, Math.hypot(v.x, v.z));
      if (v.y < -0.1) feet.push(v);
    }
    roots.set(mesh.name, feet);
    radii.set(mesh.name, radius);
  });
  let highest = -Infinity,
    clearance = Infinity;
  let plumes = false;
  plantMeadow(down, field, (part, at) => {
    const [x, , z] = at(0, 0, 0);
    const [a, , b] = at(1, 0, 0);
    const radius = radii.get(part)! * Math.hypot(a - x, b - z);
    const { path, cross, along, open } = grassland(x, z);
    if (cross >= 0 || !open || along < 285 || along > 400) throw Error('Outside the opening');
    clearance = Math.min(clearance, path - radius, field.closest(x, z).d - radius);
    if (part.startsWith('Susuki')) plumes = true;
    for (const v of roots.get(part)!) {
      const [u, y, w] = at(v.x, v.y, v.z);
      highest = Math.max(highest, y - field.ground(u, w));
    }
  });
  expect(plumes).toBe(true);
  expect(Number.isFinite(highest)).toBe(true);
  expect(highest).toBeLessThan(0);
  expect(clearance).toBeGreaterThan(1.08);
  expect([96, 110, 117, 131].map(meadowShare)).toEqual([0, 1, 1, 0]);
});

it('breaks the eastern meadow into actual root-seated colonies without crossing the trail', async () => {
  const kit = Uint8Array.from(readFileSync('public/av/haruna/wayside.glb'));
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(kit.buffer, '');
  let count = 0,
    highest = -Infinity,
    clearance = Infinity;
  const types = new Set<string>();
  const shares = new Set<number>();
  plantEastMeadow(down, field, (part, at) => {
    count++;
    types.add(part.slice(0, -1));
    const [x, , z] = at(0, 0, 0);
    const { cross, along, path, open } = grassland(x, z);
    expect(cross).toBeGreaterThan(8);
    expect(open).toBeGreaterThan(0);
    expect(eastMeadowShare(along / 3, x, z)).toBeGreaterThan(0);
    expect(eastMeadowShare(64, x, z)).toBe(0);
    expect(eastMeadowShare(170, x, z)).toBe(0);
    shares.add(Math.round(eastMeadowShare(along / 3, x, z) * 10));
    const geometry = scene.getObjectByName(part);
    if (!(geometry instanceof Mesh)) throw Error('Missing meadow kit ' + part);
    const points = geometry.geometry.getAttribute('position');
    let radius = 0;
    for (let i = 0; i < points.count; i++) {
      const [u, y, w] = at(points.getX(i), points.getY(i), points.getZ(i));
      radius = Math.max(radius, Math.hypot(u - x, w - z));
      if (points.getY(i) < -0.1) highest = Math.max(highest, y - field.ground(u, w));
    }
    clearance = Math.min(clearance, path - radius, field.closest(x, z).d - radius);
  });
  expect(count).toBeGreaterThan(50);
  expect(types).toEqual(new Set(['Sasa', 'Sedge']));
  expect(shares.size).toBeGreaterThan(3);
  expect(Number.isFinite(highest)).toBe(true);
  expect(highest).toBeLessThan(0);
  expect(clearance).toBeGreaterThan(1.02);
});

it('seats debris at 1368 on the exposed triangles and keeps the gravel shelf clear', () => {
  const sections = down.points
    .slice(scarpStart, scarpEnd + 1)
    .map((_, j) => bankProfile(down, field, hill, scarpStart + j, -1).knots);
  const { geometry, seat } = scarpSurface((i) => sections[i - scarpStart]!, hill);
  const skin = new Mesh(geometry, new MeshBasicMaterial({ side: DoubleSide }));
  const points = geometry.getAttribute('position');
  let gap = Infinity;
  for (let i = 0; i < points.count; i++)
    gap = Math.min(gap, field.closest(points.getX(i), points.getZ(i)).d);
  expect(gap).toBeGreaterThan(0.63);
  for (const [i, section] of sections.entries()) {
    const edge = new Vector3(...section[3]![0]);
    expect(edge.distanceTo(new Vector3(...seat(i * 3, 0)))).toBeLessThan(0.0001);
  }
  for (const [s, r] of [
    [51.58, 1.19],
    [55.97, 2.15],
    [79.36, 1.74],
  ] as const) {
    const [x, y, z] = seat(s, r);
    const ray = new Raycaster(new Vector3(x, y + 2, z), new Vector3(0, -1, 0));
    const face = ray.intersectObject(skin)[0]!;
    expect(Math.max(face.point.y, hill.ground(x, z))).toBeCloseTo(y, 5);
  }
  const dry = weathering(seat(51.6, 1.16));
  const wash = weathering(seat(56, 2));
  expect(wash.wash).toBeGreaterThan(dry.wash);
  expect(weathering(seat(55.5, 2)).damp).toBeGreaterThan(dry.damp);
  skin.material.dispose();
  geometry.dispose();
});

it('keeps the 1368 crowns outside the pole corridor and preserves the distant ridge', async () => {
  const kit = Uint8Array.from(readFileSync('public/av/haruna/coppice.glb'));
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(kit.buffer, '');
  const trees = outlookTrees(down, field);
  expect(trees.length).toBeGreaterThan(0);
  for (const tree of trees) {
    const { x, y, z, wide, deep, form } = tree;
    expect(y).toBe(hill.ground(x, z));
    const crown = scene.getObjectByName('Leaf' + form);
    if (!(crown instanceof Mesh)) throw Error('Missing crown ' + form);
    const points = crown.geometry.getAttribute('position');
    let radius = 0;
    for (let i = 0; i < points.count; i++)
      radius = Math.max(radius, Math.hypot(wide * points.getX(i), deep * points.getZ(i)));
    expect(field.closest(x, z).d - radius).toBeGreaterThan(4);
  }
  const stands = emptyGrove();
  const at = transform(down, 1379, 1);
  for (const offset of [28, 92]) {
    const [x, , z] = at(offset, 0, 0);
    stands.birch.push({
      center: [x, field.ground(x, z), z],
      size: [14, 16, 14],
      yaw: 0,
      color: 0x607141,
    });
  }
  const [near, far] = stands.birch;
  shadeFlank(down, stands);
  expect(stands.birch[0]!.color).not.toBe(near!.color);
  expect(stands.birch[0]).toEqual({ ...near, color: stands.birch[0]!.color });
  expect(stands.birch[1]).toEqual(far);
});

it('keeps roots, mature silhouettes and the adjoining forest at the first wooded bend', () => {
  const planted = treebelt(down, field, hill);
  const edge = woodline(down, planted);
  const { trees, herbs } = edge;
  const at = new Map(planted.map((t) => [t.x, t]));
  expect(herbs.length).toBeGreaterThan(0);
  expect(herbs.length + trees.length).toBe(planted.length);
  const local = (x: number, z: number) => {
    const start = down.points[465]!,
      end = down.points[520]!;
    return (
      (x - start.x) * start.rz > (z - start.z) * start.rx &&
      (x - end.x) * end.rz < (z - end.z) * end.rx &&
      x >= start.x - 30 &&
      x <= end.x + 30
    );
  };
  for (const t of trees) {
    const old = at.get(t.x)!;
    if (old === t) continue;
    expect(local(t.x, t.z)).toBe(true);
    expect([t.y, t.z, t.form, t.yaw]).toEqual([old.y, old.z, old.form, old.yaw]);
    if (t.form < 10) expect([t.wide, t.deep, t.tall]).toEqual([old.wide, old.deep, old.tall]);
    expect(t.wide).toBeLessThanOrEqual(old.wide);
    expect(t.deep).toBeLessThanOrEqual(old.deep);
    expect(t.tall).toBeLessThanOrEqual(old.tall);
  }
  for (const [, [x, y, z], scale] of herbs) {
    expect(local(x, z)).toBe(true);
    const old = at.get(x)!;
    expect(old.form).toBeGreaterThanOrEqual(14);
    expect([y, z]).toEqual([hill.ground(x, z), old.z]);
    expect(field.closest(x, z).d).toBeGreaterThan(2 * scale);
  }
  const geometry = field.geometry.clone();
  const bed = forestBed(down, { ...field, geometry }, hill, edge);
  expect(geometry.getAttribute('position').array).toEqual(
    field.geometry.getAttribute('position').array,
  );
  expect(bed.herbs.length).toBeGreaterThan(0);
  for (const [, [x, y, z], size] of bed.herbs) {
    expect(y).toBeCloseTo(field.ground(x, z) - 0.017, 5);
    expect(field.closest(x, z).d - 2 * size).toBeGreaterThan(2.5);
  }
  const points = bed.litter.getAttribute('position');
  let buried = false,
    exposed = false;
  for (let i = 0; i < points.count; i++) {
    const x = points.getX(i),
      z = points.getZ(i);
    const h = points.getY(i) - field.ground(x, z);
    if (Math.abs(h) > 0.11 || !Number.isFinite(h) || field.closest(x, z).d < 5.7)
      throw Error('Detached litter or gravel on the maintained verge');
    buried ||= h < 0;
    exposed ||= h > 0;
  }
  expect(buried && exposed).toBe(true);
  geometry.dispose();
  bed.litter.dispose();
});

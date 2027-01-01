import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { DoubleSide, Mesh, MeshBasicMaterial, Raycaster, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { parseTrack } from '../src/shared/circuit/track';
import { edge } from '../src/shared/circuit/ribbon';
import { visitors } from '../src/shared/circuit/north-sectors';
import { ahr, ahrGround, ahrSurface, foxhole } from '../src/shared/venue-media.json';
import { offset } from '../src/renderer/circuit-location';
import { relief } from '../src/renderer/circuit-relief';
import { decodeSurvey } from '../src/renderer/eifel-grid';
import { eifelForest } from '../src/renderer/eifel-forest';
import { emptyGrove } from '../src/renderer/circuit-grove';
import { breidscheid } from '../src/renderer/breidscheid';
import { adenau, northGround } from '../src/renderer/north-ground';
import { foxProfile } from '../src/renderer/fox-profile';
import { valley, northSite } from '../src/renderer/ahr-lands';
import { MeshBatch, type Point } from '../src/renderer/mesh-batch';
import { spectatorBanks } from '../src/renderer/north-parks';
import { crowd, walk } from '../src/renderer/ahr-banks';
import { scrub, roofs } from '../src/renderer/ahr-gardens';
import { ways, type Local } from '../src/renderer/ahr-paths';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/north.json', 'utf8')), 'north');
const data = (path: string) => Uint8Array.from(readFileSync('public/' + path)).buffer;
const survey = await decodeSurvey(data(ahrGround.path), data(ahrSurface.path));
const north = northGround(
  track,
  { contour: foxProfile(track).contour, install() {}, dispose() {} },
  valley(track, survey),
);
const field = relief(track, north.contour);

it('resolves the observed open and wooded banks without filling any part of the track', () => {
  function cross(i: number, d: number) {
    const p = track.points[i]!;
    const [x, , z] = offset(p, d, 0);
    return { dy: field.ground(x, z) - p.y, cover: survey.sample(x, z)!.cover };
  }
  expect(cross(920, 104).dy).toBeCloseTo(-13.57, 1);
  expect(cross(2269, -104).dy).toBeCloseTo(-22.57, 1);
  expect(cross(2269, 104).dy).toBeCloseTo(29.13, 1);
  expect(cross(2516, 104).dy).toBeCloseTo(26.2, 1);
  expect(cross(4437, -26).cover).toBeLessThan(0.15);
  expect(cross(4437, -104).cover).toBeGreaterThan(0.7);
  expect(cross(5883, -104).cover).toBeLessThan(0.05);
  let least = Infinity;
  for (const p of track.points)
    for (const b of [-4, -2, 0, 2, 4]) {
      const [x, y, z] = offset(p, edge(p, b), 0);
      least = Math.min(least, y - field.ground(x, z));
    }
  expect(least).toBeGreaterThan(0.03);
});

it('keeps all four spectator areas above terrain and the far-side homes beyond the other road', () => {
  let least = Infinity;
  for (const { i, camp, side } of visitors(track)) {
    const at = walk(track, i, side);
    for (const t of [0, 0.25, 0.5, 0.75, 1])
      for (const [x, h] of [
        [6.86, 0],
        [10.84, 0.24],
        [camp ? 20 : 12, 0.95],
      ] as const) {
        const [u, y, v] = at(x, (camp ? 2.76 : 1.97) + h, t);
        least = Math.min(least, y - field.ground(u, v));
      }
  }
  expect(least).toBeGreaterThan(0.5);
  const houses = roofs(track, survey);
  expect(houses.length).toBeGreaterThan(0);
  for (const [, x, h, z] of houses) {
    expect(field.closest(x, z).d).toBeGreaterThan(54);
    expect(Math.abs(h - field.ground(x, z))).toBeLessThan(1);
  }
});

it('roots the Breidscheid edge above the bend without overhanging the course or roofs', async () => {
  const grove = emptyGrove();
  breidscheid(field, survey, grove, grove.bracken);
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data(foxhole.path), '');
  try {
    for (const [kind, mesh, height] of [
      ['birch', 'Beech', 18.65],
      ['hazel', 'Hedge', 3.7],
    ] as const) {
      const crown = scene.getObjectByName(mesh) as Mesh;
      const pos = crown.geometry.getAttribute('position');
      let reach = 0;
      for (let i = 0; i < pos.count; i++)
        reach = Math.max(reach, Math.hypot(pos.getX(i), pos.getZ(i)));
      expect(grove[kind].length).toBeGreaterThan(0);
      for (const {
        center: [x, y, z],
        size,
      } of grove[kind]) {
        const radius = (reach * size[1]) / height;
        expect(field.ground(x, z) - y).toBeGreaterThan(0);
        expect(field.ground(x, z) - y).toBeLessThan(size[1] * 0.15);
        expect(field.closest(x, z).d - radius).toBeGreaterThan(6);
        for (const [home, u, , v, , scale] of adenau) {
          expect(Math.hypot(x - u, z - v) - radius).toBeGreaterThan(
            (home === 'Inn' ? 12.8 : 8) * scale,
          );
        }
      }
    }
    expect(grove.bracken.length).toBeGreaterThan(0);
    for (const {
      center: [x, y, z],
      grade,
    } of grove.bracken) {
      expect(grade?.every(Number.isFinite)).toBe(true);
      expect(y).toBeLessThan(field.ground(x, z));
      expect(field.closest(x, z).d).toBeGreaterThan(8);
    }
  } finally {
    scene.traverse((o) => {
      if (o instanceof Mesh) o.geometry.dispose();
    });
  }
});

it('keeps Brünnchen supports on the rendered terrace, behind the viewing path', () => {
  const bank = new MeshBatch(),
    cloth = new MeshBatch();
  const feet: Point[] = [];
  spectatorBanks(
    track,
    {
      add(key, at) {
        if (key === 'Caravan') for (const x of [-1.11, 1.11]) feet.push(at(x, -0.002, 0.4));
        if (key === 'Gazebo')
          for (const x of [-2.35, 2.35]) for (const z of [-2.35, 2.35]) feet.push(at(x, 0, z));
      },
    },
    bank,
    cloth,
  );
  crowd(track, (key, at) => {
    if (key === 'Flysheet')
      for (const x of [-1.604, 1.604]) for (const z of [-1.834, 1.834]) feet.push(at(x, 0, z));
  });
  const mesh = new Mesh(bank.build(), new MeshBasicMaterial({ side: DoubleSide }));
  const down = new Raycaster(new Vector3(), new Vector3(0, -1, 0), 0, 2);
  try {
    expect(feet).toHaveLength(5 * (2 + 4 + 4));
    for (const [x, y, z] of feet) {
      down.ray.origin.set(x, y + 1, z);
      const hit = down.intersectObject(mesh)[0];
      expect(hit?.distance).toBeCloseTo(1, 1);
      expect(field.closest(x, z).d).toBeGreaterThan(11);
    }
  } finally {
    mesh.geometry.dispose();
    mesh.material.dispose();
  }
});

it('fits parking and access strips to the actual relief triangles without entering the course', () => {
  const bed = ways(track, field, () => {}),
    pos = bed.getAttribute('position');
  let gap = Infinity,
    max = 0,
    min = Infinity;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i),
      z = pos.getZ(i),
      lift = pos.getY(i) - field.ground(x, z);
    min = Math.min(min, lift);
    max = Math.max(max, lift);
    gap = Math.min(gap, field.closest(x, z).d);
  }
  expect(gap).toBeGreaterThan(10);
  expect(min).toBeGreaterThan(0.017);
  expect(max).toBeLessThan(0.046);
  expect(pos.array.every(Number.isFinite)).toBe(true);
  expect(bed.index!.count).toBeGreaterThan(0);
  bed.dispose();
});

it('checks the decoded module bounds, tyre patches and tree clearances on both sides', async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data(ahr.path), '');
  const grove = eifelForest(survey, northSite)(track, field);
  north.clear(track, field, grove);
  let radius = Infinity,
    margin = Infinity;
  const wheels: number[] = [];
  const seen = new Set<string>();
  for (const t of Object.values(grove).flat())
    radius = Math.min(radius, field.closest(t.center[0], t.center[2]).d - 0.48 * t.size[0]);

  expect(radius).toBeGreaterThan(3.4);
  function inspect(key: string, at: Local) {
    const mesh = scene.getObjectByName(key) as Mesh;
    if (!seen.has(key)) mesh.geometry.computeBoundingBox();
    seen.add(key);
    const { min, max } = mesh.geometry.boundingBox!;
    for (const x of [min.x, max.x])
      for (const z of [min.z, max.z]) {
        const [u, h, v] = at(x, 0, z);
        if (!Number.isFinite(u + h + v)) throw Error(key);
        margin = Math.min(margin, field.closest(u, v).d);
      }
    if (key === 'Tourer')
      for (const x of [-0.823, 0.823])
        for (const z of [-1.408, 1.448]) {
          const [u, y, v] = at(x, min.y, z);
          wheels.push(y - field.ground(u, v) - 0.018);
        }
  }
  ways(track, field, inspect).dispose();
  crowd(track, inspect);
  scrub(track, field, survey, grove, inspect);
  expect(seen.size).toBe(15);
  expect(margin).toBeGreaterThan(2.8);
  expect(wheels.length).toBeGreaterThan(0);
  expect(Math.min(...wheels)).toBeGreaterThan(-0.026);
  expect(Math.max(...wheels)).toBeLessThan(0.002);
  scene.traverse((o) => {
    if (o instanceof Mesh) o.geometry.dispose();
  });
});

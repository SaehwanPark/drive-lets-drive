import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { Mesh, MeshBasicMaterial, DoubleSide, Raycaster, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { parseTrack } from '../src/shared/circuit/track';
import { gpBays } from '../src/shared/circuit/gp-terrace';
import { eifel, eifelGround, eifelSurface } from '../src/shared/venue-media.json';
import { relief } from '../src/renderer/circuit-relief';
import { decodeSurvey } from '../src/renderer/eifel-grid';
import { eifelForest } from '../src/renderer/eifel-forest';
import { clearSeats } from '../src/renderer/gp-pitlane';
import { clearWalks, aprons } from '../src/renderer/gp-grounds';
import { access, gpSite } from '../src/renderer/gp-service';
import { gpBanks, type Local } from '../src/renderer/gp-bank';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/gp.json', 'utf8')), 'gp');
const data = (path: string) => Uint8Array.from(readFileSync('public/' + path)).buffer;
const raw = data(eifelGround.path);
const surface = data(eifelSurface.path);
const survey = await decodeSurvey(raw, surface);
const field = relief(track, survey.contour);

it('registers 2025 8 m samples on both flanks without raising the parallel straight', async () => {
  function across(i: number, offset: number) {
    const p = track.points[i]!,
      x = p.x + p.rx * offset * 1.004903,
      z = p.z + p.rz * offset * 1.004903;
    const q = survey.sample(x, z)!;
    return {
      cover: q.cover,
      above: q.height,
      relative: q.y - p.y,
      shown: field.ground(x, z) - p.y,
      clearance: field.closest(x, z).d,
    };
  }
  const shoulder = across(644, -44),
    edge = across(749, -44),
    beyond = across(749, -104);
  expect(shoulder.shown).toBeCloseTo(5.95, 1);
  expect(shoulder.cover).toBe(0);
  expect(edge.relative).toBeCloseTo(7.6, 1);
  expect(beyond.shown).toBeCloseTo(-11.33, 1);
  expect(beyond.above).toBeGreaterThan(11);
  expect(beyond.cover).toBeGreaterThan(0.7);
  expect(across(878, 44).clearance).toBeLessThan(0);
  expect(across(878, 104).shown).toBeCloseTo(2.84, 1);
  expect(survey.sample(0, 5000)).toBeUndefined();
  expect(survey.contour(0, 0, -1.65, 12)).toBe(-1.65);
  const wrong = surface.slice(0);
  new Uint8Array(wrong)[4] = 1;
  await expect(decodeSurvey(raw, wrong)).rejects.toThrow('Unregistered');
});

it('keeps crowns, the upper walk and all new swales clear of both roads', () => {
  const stands = eifelForest(survey, gpSite)(track, field);
  clearSeats(track, stands);
  clearWalks(track, stands);
  let least = Infinity;
  for (const tree of Object.values(stands).flat()) {
    const [x, , z] = tree.center;
    least = Math.min(least, field.closest(x, z).d - tree.size[0] * 0.48);
  }
  expect(least).toBeGreaterThan(3.4);
  expect(stands.birch.length).toBeGreaterThan(0);
  const apron = [...gpBays(track)].flatMap((b) =>
    [-3.2, 0, 3.2].map((z) => {
      const [u, v, w] = b.at(14.58, 7.52, z);
      return v - field.ground(u, w);
    }),
  );
  expect(Math.min(...apron)).toBeGreaterThan(1.3);
  const slope = gpBanks(track, field, survey, () => {});
  const p = slope.getAttribute('position');
  let gap = Infinity;
  for (let i = 0; i < p.count; i++) gap = Math.min(gap, field.closest(p.getX(i), p.getZ(i)).d);
  expect(gap).toBeGreaterThan(5.8);
  expect(p.array.every(Number.isFinite)).toBe(true);
  slope.dispose();
});

it('fits twelve tyres to the original apron triangles and checks the decoded kit envelope', async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(data(eifel.path), '');
  const lane = new Mesh(aprons(track), new MeshBasicMaterial({ side: DoubleSide }));
  const ray = new Raycaster();
  const gravity = new Vector3(0, -1, 0);
  const gaps: number[] = [];
  let clearance = Infinity;
  const parts = new Set();
  const supports: number[] = [];
  function inspect(key: string, at: Local) {
    const part = scene.getObjectByName(key) as Mesh;
    parts.add(key);
    part.geometry.computeBoundingBox();
    const { min, max } = part.geometry.boundingBox!;
    for (const x of [min.x, max.x])
      for (const z of [min.z, max.z]) {
        const [u, , v] = at(x, 0, z);
        clearance = Math.min(clearance, field.closest(u, v).d);
      }
    if (key === 'Concourse') {
      const [x, y, z] = at(-0.278, min.y, -2.976);
      supports.push(field.ground(x, z) - y);
    }
    if (key !== 'CrewVan') return;
    for (const x of [-0.905, 0.905])
      for (const z of [-1.584, 1.431]) {
        const [u, y, v] = at(x, min.y, z);
        ray.set(new Vector3(u, y + 1, v), gravity);
        const hit = ray.intersectObject(lane, false)[0]!;
        gaps.push(Math.abs(hit.point.y - y));
      }
  }
  access(track, inspect);
  gpBanks(track, field, survey, inspect).dispose();
  expect(gaps).toHaveLength(12);
  expect(Math.max(...gaps)).toBeLessThan(0.015);
  expect(clearance).toBeGreaterThan(3.5);
  expect(parts.size).toBe(12);
  expect(supports).toHaveLength(54);
  expect(Math.min(...supports)).toBeGreaterThan(0);
  lane.geometry.dispose();
  lane.material.dispose();
  scene.traverse((o) => {
    if (o instanceof Mesh) o.geometry.dispose();
  });
});

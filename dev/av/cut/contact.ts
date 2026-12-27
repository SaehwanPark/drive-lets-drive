import { readFileSync, writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { Mesh, Vector3, Triangle, type BufferGeometry } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { parseTrack, circuitLayout, reverseRoute } from '../../../src/shared/circuit/track';
import { edge, circuitTiles } from '../../../src/shared/circuit/ribbon';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { cutFirst, cutLast } from '../../../src/shared/haruna-section';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { RoadLayer } from '../../../src/renderer/haruna-mesh';
import { transform } from '../../../src/renderer/haruna-bank';
import type { Modules } from '../../../src/renderer/haruna-kit';
import { railError } from '../../art/rail-distance';
import { makeInput } from '../../headless/scenarios';

const file = readFileSync(process.argv[3] ?? 'public/av/haruna/bend.glb');
const { scene } = await new GLTFLoader()
  .setMeshoptDecoder(MeshoptDecoder)
  .parseAsync(Uint8Array.from(file).buffer, '');
const part = scene.getObjectByName('Rail');
assert(part instanceof Mesh);
const rail: BufferGeometry = part.geometry;
rail.computeBoundingBox();
assert.equal(rail.boundingBox!.min.x, 0);
const ref = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const xyz = rail.getAttribute('position');
const rows = [];

// Test the finite, decoded triangles at the joint, both ends, each change
// of grade and both sides of the physical segment. Do not extrapolate a plane.
const faces = new Map<number, Triangle[]>();
const key = (i: number, d: number) => 2 * i + (d > 0 ? 1 : 0);
for (let i = cutFirst; i < cutLast; i++)
  for (const d of [-1, 1]) {
    const layer = new RoadLayer();
    layer.add('Rail', transform(ref, i, d));
    const target = layer.build({ Rail: rail } as Modules);
    const vertices = target.getAttribute('position'),
      ids = target.index!;
    const triangles = [];
    for (let u = 0; u < ids.count; u += 3) {
      const a = ids.getX(u),
        b = ids.getX(u + 1),
        c = ids.getX(u + 2);
      if (xyz.getX(a) || xyz.getX(b) || xyz.getX(c)) continue;
      const v = (k: number) => new Vector3().fromBufferAttribute(vertices, k);
      triangles.push(new Triangle(v(a), v(b), v(c)));
    }
    assert(triangles.length >= 2);
    faces.set(key(i, d), triangles);
    target.dispose();
  }
const hit = new Vector3();
function gap(triangles: Triangle[], p: Vector3) {
  let min = Infinity;
  for (const t of triangles) min = Math.min(min, t.closestPointToPoint(p, hit).distanceTo(p));
  return min;
}
const approaches = [];
for (const up of [false, true]) {
  const track = up ? reverseRoute(ref) : ref;
  const at = (i: number) => (up ? track.points.length - 1 - i : i);
  let samples = 0,
    worst = 0,
    segments = 0;
  for (const { wall } of circuitTiles(track))
    for (const [j, index] of wall.segments.entries()) {
      const i = at(index) - (up ? 1 : 0);
      if (i < cutFirst || i >= cutLast) continue;
      const d = j % 2 === 0 ? -1 : 1;
      const visible = faces.get(key(i, up ? -d : d))!;
      const points = Array.from({ length: 4 }, (_, n) =>
        new Vector3().fromArray(wall.xyz, 12 * j + 3 * n),
      );
      for (const t of [0, 0.016, 0.021, 0.038, 0.24, 0.5, 0.89, 0.992, 1]) {
        const lo = points[0]!.clone().lerp(points[1]!, t),
          hi = points[2]!.clone().lerp(points[3]!, t);
        for (let h = 0; h <= 12; h++) {
          worst = Math.max(worst, gap(visible, lo.clone().lerp(hi, h / 12)));
          samples++;
        }
      }
      segments++;
    }
  assert.equal(segments, 2 * (cutLast - cutFirst));
  assert(worst < 0.0001, String(worst));
  approaches.push({ up, segments, samples, worst });
  for (const id of ['r32', 'nsx'] as const) {
    const p = mountainPreset(id);
    const sim = await HeadlessSimulation.create({
      layout: circuitLayout(track, at(1981)),
      seed: 71,
      presetId: p.id,
      drivingMode: 'Sport',
    });
    sim.loadPreset(p, true);
    const field = sim.createCircuitField([{ preset: p, mode: 'Sport' }]);
    const rig = sim['rig'],
      coast = makeInput();
    try {
      for (const k of [1892, 1909, 1926, 1940, 1964, 1976, 1981, 1986, 1997, 2021, 2044, 2065])
        for (const side of [-1, 1]) {
          const angle = 0.51;
          const lateral =
            edge(track.points[at(k)]!, side * 4) -
            side * (p.halfWidthM * Math.cos(angle) + p.halfLengthM * Math.sin(angle) + 0.32);
          sim.loop.reset();
          field.stage(0, at(k), lateral, 16, -side * angle);
          const rails = Array.from(rig['colliderMeta'])
            .filter(([, m]) => m.kind === 'wall')
            .map(([h]) => rig['world'].getCollider(h))
            .filter((c) => c.parent()?.isEnabled());
          const snapshot = sim.getSnapshot();
          let contact = false,
            initial = 0;
          for (let tick = 1; tick <= 35; tick++) {
            let first = null;
            for (const r of rails) {
              const q = rig['chassisCollider'].contactCollider(r, 1);
              if (q && (!first || q.distance < first.distance)) first = q;
            }
            if (tick === 1) {
              assert(
                first && first.distance > 0.035,
                JSON.stringify({ k, id, up, side, d: first?.distance }),
              );
              initial = first.distance;
            }
            sim.step(coast);
            if (!snapshot.lastImpulseNs) continue;
            assert(first, JSON.stringify({ id, k, up, side, tick }));
            const point = new Vector3().copy(first.point2);
            let visible = Infinity;
            for (let n = k - 3; n <= k + 3; n++)
              visible = Math.min(visible, gap(faces.get(key(n, up ? -side : side))!, point));
            const physical = railError(track, at(k), side, first.point2);
            assert(
              Math.max(physical, visible) < 0.002,
              JSON.stringify({ id, k, up, side, tick, visible, physical }),
            );
            rows.push({
              id,
              up,
              k,
              side,
              tick,
              initial,
              point: point.toArray(),
              impulse: snapshot.lastImpulseNs,
              physical,
              visible,
            });
            contact = true;
            break;
          }
          assert(contact, JSON.stringify({ id, k, up, side }));
        }
    } finally {
      sim.dispose();
    }
  }
}
writeFileSync(process.argv[2]!, JSON.stringify({ approaches, rows }));
console.log({ approaches, hits: rows.length, max: Math.max(...rows.map((x) => x.visible)) });

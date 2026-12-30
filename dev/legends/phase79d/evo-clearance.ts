// Static inspection only. Read the preceding pose, extend the ray without
// the suspension stop and intersect the North triangles independently of Rapier.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { Quaternion, Ray, Vector3 } from 'three';
import { circuitTiles } from '../../../src/shared/circuit/ribbon';
import { parseTrack } from '../../../src/shared/circuit/track';

const dir = 'docs/data/drive/79d-evo/';
const game = JSON.parse(readFileSync(dir + 'game.json', 'utf8'));
function checked(file: string, sha: string) {
  const bytes = readFileSync(file);
  assert.equal(createHash('sha256').update(bytes).digest('hex'), sha);
  return bytes;
}
const track = parseTrack(
  JSON.parse(checked('public/circuits/north.json', game.course).toString()),
  'north',
);
const rows = gunzipSync(checked(dir + game.pack.file, game.pack.sha256))
  .toString()
  .trim()
  .split('\n');
assert.equal(rows.shift(), game.columns.join(','));
const at = (i: number) => {
  const fields = rows[i]!.split(',').map(Number);
  return (key: string) => fields[game.columns.indexOf(key)]!;
};
const faces = new Map<number, Vector3[]>();
for (const { floor } of circuitTiles(track)) {
  const xyz = Float32Array.from(floor.xyz);
  for (const [i, segment] of floor.segments.entries()) {
    if (segment < game.start.index - 3 || segment > game.events.end.index + 3) continue;
    const ids = floor.indices.slice(i * 48, (i + 1) * 48);
    faces.set(
      segment,
      ids.map((idx) => new Vector3().fromArray(xyz, 3 * idx)),
    );
  }
}
const f32 = (v: Vector3) => v.set(Math.fround(v.x), Math.fround(v.y), Math.fround(v.z));
const ray = new Ray(),
  hit = new Vector3();
function reach(index: number) {
  let min = Infinity;
  for (let j = index - 3; j <= index + 3; j++) {
    const points = faces.get(j)!;
    for (let k = 0; k < points.length; k += 3) {
      if (ray.intersectTriangle(points[k]!, points[k + 1]!, points[k + 2]!, false, hit)) {
        min = Math.min(min, hit.sub(ray.origin).dot(ray.direction) / ray.direction.lengthSq());
      }
    }
  }
  assert(Number.isFinite(min));
  return min - 0.355;
}
const gaps: number[] = [];
let error = 0,
  unloadedHits = 0,
  noSpring = 0,
  frontOnly = 0;
// The first frame has no preceding archived pose.
for (let i = 1; i < rows.length; i++) {
  const prev = at(i - 1),
    v = at(i);
  const q = new Quaternion(prev('qx'), prev('qy'), prev('qz'), prev('qw'));
  const center = new Vector3(prev('x'), prev('y'), prev('z'));
  f32(ray.direction.set(0, -1, 0).applyQuaternion(q));
  let contacts = 0;
  for (const w of ['fl', 'fr', 'rl', 'rr']) {
    f32(
      ray.origin
        .set(w[1] === 'l' ? -0.798 : 0.798, -0.034, w[0] === 'f' ? -1.44 : 1.5)
        .applyQuaternion(q)
        .add(center),
    );
    const needed = reach(prev('index'));
    const length = v(w + 'Length');
    if (needed > 0.159) {
      assert(w === 'rr' && length === 0.159 && !v(w + 'Load') && !v('rearNm'));
      gaps.push((needed - 0.159) * 1000);
      if (v('frontKW') > 0) frontOnly++;
      continue;
    }
    contacts++;
    error = Math.max(error, Math.abs(needed - length));
    const compression = v(w + 'Compression');
    assert(compression < 0.78);
    const rate = (prev(w + 'Length') - length) * 120;
    const raw = compression * 0.139 * 248000 + rate * (rate < 0 ? 8960 : 7350);
    assert(Math.abs(v(w + 'Spring') - Math.max(0, raw)) < 1e-8);
    if (!v(w + 'Load')) {
      unloadedHits++;
      if (raw <= 0) noSpring++;
    }
  }
  assert.equal(contacts, v('grounded'));
}
assert(error < 1e-6 && gaps.length === game.stats.ungrounded);
console.log({
  ticks: rows.length - 1,
  gaps: gaps.length,
  minMm: Math.min(...gaps),
  maxMm: Math.max(...gaps),
  errorM: error,
  frontOnly,
  unloadedHits,
  noSpring,
});

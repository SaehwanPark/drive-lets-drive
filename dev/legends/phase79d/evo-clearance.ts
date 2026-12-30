// Static inspection only. Read the preceding pose, extend the ray without
// the suspension stop and intersect the North triangles independently of Rapier.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { Quaternion, Ray, Vector3 } from 'three';
import { circuitTiles } from '../../../src/shared/circuit/ribbon';
import { parseTrack } from '../../../src/shared/circuit/track';
import { bilinearDistance, rebound } from './evo-facets';

const radial = process.argv.includes('--contact');
const detail = process.argv.includes('--ticks');
const dir = radial ? 'docs/data/drive/79d-evo-contact/' : 'docs/data/drive/79d-evo/';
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
const data = rows.map((line) => {
  const fields = line.split(',').map(Number);
  return (key: string): number => fields[game.columns.indexOf(key)]!;
});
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
  let min = Infinity,
    segment = -1,
    face = -1;
  for (let j = index - 3; j <= index + 3; j++) {
    const points = faces.get(j)!;
    for (let k = 0; k < points.length; k += 3) {
      if (ray.intersectTriangle(points[k]!, points[k + 1]!, points[k + 2]!, false, hit)) {
        const t = hit.sub(ray.origin).dot(ray.direction) / ray.direction.lengthSq();
        if (t < min) {
          min = t;
          segment = j;
          face = k;
        }
      }
    }
  }
  assert(Number.isFinite(min));
  return { needed: min - 0.355, segment, face };
}
const gaps: number[] = [];
const crests = new Map<number, number>();
let marginMm = Infinity;
if (detail)
  console.log(
    'tick,timeSec,s,segment,band,triangle,prevHeadingDeg,prevPitchDeg,prevRollDeg,prevYawRate,grade,mountY,roadY,requiredMm,patchMinusRayMm,strokeMm,velocityMs,elasticN,dampingN,barN,supportN,loadN,frontDriveN,rearDriveN',
  );
let error = 0,
  unloadedHits = 0,
  noSpring = 0,
  frontOnly = 0;
// The first frame has no preceding archived pose.
for (let i = 1; i < rows.length; i++) {
  const prev = data[i - 1]!,
    v = data[i]!;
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
    const { needed, segment, face } = reach(prev('index'));
    const length = v(w + 'Length');
    marginMm = Math.min(marginMm, (0.159 - needed) * 1000);
    if (radial) assert.equal(+(needed <= 0.159), v(w + 'Hit'));
    const rate = radial
      ? (v(w + 'Stroke') - prev(w + 'Stroke')) * 120
      : (prev(w + 'Length') - length) * 120;
    const x = radial ? v(w + 'Stroke') : v(w + 'Compression') * 0.139;
    const damper = rate * (rate < 0 ? 8960 : 7350);
    if (w === 'rr' && v('s') >= 20590) {
      const t = needed + 0.355;
      const patch = bilinearDistance(ray, faces.get(segment)!, face - (face % 6), t);
      const excess = (patch - t) * 1000;
      if (segment >= 6426 && segment <= 6431)
        crests.set(segment, Math.max(crests.get(segment) ?? -Infinity, excess));
      // A ray miss bypasses the P13 spring entirely. Do not report a
      // fictitious damping force from a length clamped at free extension.
      if (detail) {
        const forward = new Vector3(0, 0, -1).applyQuaternion(q);
        const right = new Vector3(1, 0, 0).applyQuaternion(q);
        const degrees = 180 / Math.PI;
        const tri = faces.get(segment)!;
        const normal = tri[face + 1]!.clone()
          .sub(tri[face]!)
          .cross(tri[face + 2]!.clone().sub(tri[face]!));
        const grade =
          -(prev('vx') * normal.x + prev('vz') * normal.z) /
          (Math.hypot(prev('vx'), prev('vz')) * normal.y);
        console.log(
          [
            v('tick'),
            v('tick') / 120,
            v('s'),
            segment,
            Math.floor(face / 6) - 4,
            (face % 6) / 3,
            Math.atan2(-forward.x, -forward.z) * degrees,
            Math.asin(forward.y) * degrees,
            Math.atan2(right.y, -ray.direction.y) * degrees,
            prev('yaw'),
            grade,
            ray.origin.y,
            ray.origin.y + t * ray.direction.y,
            needed * 1000,
            excess,
            x * 1000,
            radial || needed <= 0.159 ? rate : null,
            248000 * x,
            radial || needed <= 0.159 ? damper : null,
            radial || needed <= 0.159 ? 21000 * (x - v('rlCompression') * 0.139) : null,
            v('rrSupport'),
            v('rrLoad'),
            v('flDrive') + v('frDrive'),
            v('rlDrive') + v('rrDrive'),
          ].join(','),
        );
      }
    }
    if (needed > 0.159) {
      assert(length === 0.159 && !v(w + 'Load') && !v(w + 'Drive'));
      if (!radial) assert(w === 'rr' && !v('rearNm'));
      gaps.push((needed - 0.159) * 1000);
      if (v('frontKW') > 0) frontOnly++;
      continue;
    }
    contacts++;
    error = Math.max(error, Math.abs(needed - length));
    const compression = v(w + 'Compression');
    assert(compression < 0.78);
    const raw = x * 248000 + damper;
    assert(Math.abs(v(w + 'Spring') - (radial ? raw : Math.max(0, raw))) < 1e-8);
    if (!v(w + 'Load')) {
      unloadedHits++;
      if (raw <= 0) noSpring++;
    }
  }
  assert.equal(contacts, v('grounded'));
}
assert(error < 1e-6 && gaps.length === data.reduce((n, v) => n + 4 - v('grounded'), 0));
assert.equal(data.filter((v) => v('grounded') < 4).length, game.stats.ungrounded);
const exit = data.filter((v) => v('s') >= 20590);
const power = exit.filter((v) => v('tick') >= game.stats.firstPowerAfter);
function summarize(window: typeof data) {
  const drops: number[][] = [];
  let unloaded = 0,
    allOff = 0,
    noRear = 0,
    rearShift = 0,
    onlyFront = 0,
    weakest = Infinity,
    strongest = 0;
  for (const v of window) {
    const front = v('flDrive') + v('frDrive'),
      rear = v('rlDrive') + v('rrDrive');
    const sides = ['fl', 'fr', 'rl', 'rr'];
    const support = sides.reduce((n, w) => n + v(w + 'Support'), 0);
    weakest = Math.min(weakest, support);
    strongest = Math.max(strongest, support);
    const free = sides.some((w) => v(w + 'Load') === 0);
    if (free) unloaded++;
    if (!rear && !v('clutch')) rearShift++;
    if (!rear && v('clutch')) {
      noRear++;
      if (front) onlyFront++;
    }
    if (!front && !rear) {
      assert(free && v('pedal') > 0 && !v('outputKW') && !v('frontNm') && !v('rearNm'));
      allOff++;
      const last = drops.at(-1);
      if (last && last[1] === v('tick') - 1) last[1] = v('tick');
      else drops.push([v('tick'), v('tick')]);
    }
  }
  return {
    ticks: window.length,
    unloaded,
    noRear,
    onlyFront,
    rearShift,
    allOff,
    drops,
    weakest,
    strongest,
  };
}
if (!detail) {
  assert.equal(crests.size, 6);
  console.log({
    ticks: rows.length - 1,
    gaps: gaps.length,
    minMm: gaps.length ? Math.min(...gaps) : null,
    maxMm: gaps.length ? Math.max(...gaps) : null,
    marginMm,
    errorM: error,
    frontOnlyOnMiss: frontOnly,
    unloadedHits,
    ...(radial ? {} : { noSpring }),
    peakExcessMm: Object.fromEntries(crests),
  });
  console.log('After service', summarize(power));
  console.log('20615–20632 m', summarize(power.filter((v) => v('s') >= 20615 && v('s') < 20632)));
  if (radial) console.log('Frozen rear stroke', rebound(exit, false), rebound(exit, true));
}

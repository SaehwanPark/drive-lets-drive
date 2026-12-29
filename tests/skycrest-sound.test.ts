import { readFileSync } from 'node:fs';
import { it, expect } from 'vitest';
import { parseTrack, reverseRoute } from '../src/shared/circuit/track';
import { bendLengths } from '../src/shared/haruna-section';
import { descentLayout, repairLayout, routeLayout } from '../src/shared/haruna-repairs';
import { PatchCrossings } from '../src/audio/pass/patch';
import { mountainPreset } from '../src/shared/mountain-cars';
import { EngineAnchors } from '../src/audio/motor/anchors';
import { RB26 } from '../src/audio/motor/rb26';

const track = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const { first, span } = bendLengths(track);

it.each(['hairpin', 'opening', 'meadow', 'last turns'])(
  'hears only the tyre at the %s repair edge on either approach and skips recovery jumps',
  (zone) => {
    const target =
      zone === 'hairpin'
        ? repairLayout(span, () => {}).patches.find((r) => r.y > 210 && r.y < 220)!
        : zone === 'opening'
          ? descentLayout().patches[3]!
          : routeLayout(track).patches[zone === 'meadow' ? 1 : 31]!;
    const metre = first + target.y + (zone === 'opening' ? span : 0);
    const hint = track.points.findIndex((r) => r.s > metre) - 1;
    const a = track.points[hint]!,
      b = track.points[hint + 1]!;
    const sample = (delta: number, grounded = true) => {
      const u = (metre + delta - a.s) / (b.s - a.s);
      const x = a.x + (b.x - a.x) * u + target.x * (a.rx + (b.rx - a.rx) * u);
      const z = a.z + (b.z - a.z) * u + target.x * (a.rz + (b.rz - a.rz) * u);
      return {
        worldPos: { x, y: a.y, z },
        normalLoadN: 3500,
        surface: 'asphalt' as const,
        grounded,
      };
    };
    for (const road of [track, reverseRoute(track)]) {
      const listener = new PatchCrossings(road);
      const i = road === track ? hint : track.points.length - 2 - hint;
      const step = (t: number, d: number, loaded = true) => {
        const other = sample(0, false);
        listener.update(
          {
            simTimeSec: t,
            speedMs: 16,
            wheels: [other, sample(road === track ? d : -d, loaded), other, other],
          },
          i,
        );
        return listener.edge[1]!;
      };
      expect(step(0, -0.22)).toBe(0);
      expect(step(0.025, 0.18)).toBeGreaterThan(0.4);
      expect(Array.from(listener.edge).filter(Boolean)).toHaveLength(1);
      expect(step(0.05, 0.46)).toBe(0);
      expect(step(0.075, -0.21, false)).toBe(0);
      expect(step(0.1, 0.19)).toBe(0);
      expect(step(0, -0.2)).toBe(0);
      listener.clear();
      expect(step(0.025, 0.2)).toBe(0);
    }
  },
);

it('keeps the left outlet behind the right-hand eye and reverses it when looking back', () => {
  const spec = mountainPreset('r32').mountain!;
  const head = new EngineAnchors(spec);
  head.locate('cockpit', spec, 0, 0, 0, 0, 1);
  expect(head.endX).toBeCloseTo(-0.862);
  expect(head.endZ).toBeCloseTo(1.9565);
  head.locate('cockpit', spec, Math.PI, 0, 0, 0, 1);
  expect(head.endX).toBeCloseTo(0.862);
  head.locate('hood', spec, 0, 0, 0, 0, 1);
  expect(head.z).toBeCloseTo(-0.4225);
  head.locate('hood', spec, 0);
  expect(head.endX).toBe(0);
});

it('keeps six firing events per two crank revolutions across a throttle release', () => {
  const motor = new RB26(48000);
  // Only check the timing of combustion. Listening remains independent.
  let count = 0;
  for (let i = 0; i < 48000; i++) {
    const last = motor['shaft'];
    const demand = Number(i < 24000);
    motor.sample(4000, demand, demand, 1 - demand);
    if (Math.floor(last) !== Math.floor(motor['shaft'])) count++;
    if (!Number.isFinite(motor.exhaust + motor.engine)) throw Error('Non-finite pressure');
  }
  expect(count).toBeGreaterThanOrEqual(196);
  expect(count).toBeLessThanOrEqual(201);
});

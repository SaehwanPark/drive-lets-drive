import { strict as assert } from 'node:assert';
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { join } from 'node:path';
import { MotorControls } from '../../../src/audio/motor/controls';
import { streetEngines, type StreetEngine } from '../../../src/shared/street-engines';
import { VEHICLE_PRESET_ORDER } from '../../../src/shared/presets';

interface Pair {
  engine: number;
  exhaust: number;
  sample(rpm: number, load: number, pressure: number, release: number): void;
}
type Model = new (rate: number, spec: StreetEngine) => Pair;

// Render both hypotheses against the same stored straight and pre-shift
// load history. Keep the listening position fixed during the comparison.
const [dir, car, stage, ...sources] = process.argv.slice(2);
const id = VEHICLE_PRESET_ORDER.find((x) => x === car);
assert(dir && id && stage && sources.length === 2);
const root = join(dir, id, 'audio');
const { trace }: { trace: number[][] } = JSON.parse(
  gunzipSync(readFileSync(join(root, 'before', 'stock.json.gz'))).toString(),
);
const spec = streetEngines[id];
assert(trace.length === 960);
mkdirSync(join(root, stage));
for (const source of sources) {
  const [module, which] = source.split(':');
  assert(module && which);
  const Constructor: Model = (await import(module + '.ts'))[which];
  const motor = new Constructor(48000, spec);
  const controls = new MotorControls(spec);
  const pair = new Float32Array(384000 * 2);
  for (let tick = 0; tick < 960; tick += 2) {
    const v = trace[tick + 1]!;
    controls.read({ simTimeSec: v[0]! / 120, gear: v[5]!, engineRpm: v[6]!, engineLoad: v[8]! });
    for (let j = 0; j < 800; j++) {
      motor.sample(controls.rpm, controls.load, controls.charge, controls.relief);
      const n = 2 * (400 * tick + j);
      pair[n] = motor.engine;
      pair[n + 1] = motor.exhaust;
    }
  }
  assert(pair.every((x) => Math.abs(x) < 1));
  writeFileSync(join(root, stage, which + '.pcm'), pair);
}

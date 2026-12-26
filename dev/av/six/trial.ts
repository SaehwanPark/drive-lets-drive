import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { MotorControls } from '../../../src/audio/motor/controls';
import { Inertia, Collector } from './outlet';
import { Duct } from './duct';
import { Modes } from '../../../src/audio/motor/six';

const root = process.argv[2]!,
  stage = process.argv[3]!;
for (const id of ['r32', 'nsx'] as const) {
  const { trace }: { trace: number[][] } = JSON.parse(
    readFileSync(join(root, 'base', id + '.json'), 'utf8'),
  );
  for (const [name, Source] of Object.entries(
    stage === 'outlet' ? { inertia: Inertia, collector: Collector } : { duct: Duct, modes: Modes },
  )) {
    const dir = join(root, stage, name);
    mkdirSync(dir, { recursive: true });
    const mid = id === 'nsx';
    const spec = mountainPreset(id).mountain!;
    for (const fixed of [false, true]) {
      const model = new Source(48000, mid);
      const controls = new MotorControls(spec);
      const data = new Float32Array(trace.length * (fixed ? 400 : 800));
      for (let i = 0; i < trace.length; i += 2) {
        const row = trace[i + 1]!;
        controls.read({
          simTimeSec: (i + 2) / 120,
          engineLoad: fixed ? (i < 480 || i >= 720 ? 1 : 0) : row[8]!,
          engineRpm: fixed ? 4000 : row[6]!,
          gear: fixed ? 2 : row[5]!,
        });
        for (let j = 0; j < 800; j++) {
          const k = i * 400 + j;
          model.sample(controls.rpm, controls.load, controls.charge, controls.relief);
          const sum = model.exhaust + (mid ? 0.88 : 0.65) * model.engine;
          if (fixed) data[k] = sum;
          else data[2 * k] = data[2 * k + 1] = sum;
        }
      }
      writeFileSync(join(dir, fixed ? (mid ? 'v.pcm' : 'fixed.pcm') : id + '.pcm'), data);
    }
  }
}

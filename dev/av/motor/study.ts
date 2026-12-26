import { sampleRig } from './samples';
import { orderRig } from './orders';
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';

const root = process.argv[2]!;
for (const id of ['r32', 'nsx']) {
  const { trace }: { trace: number[][] } = JSON.parse(
    readFileSync(join(root, 'base', id + '.json'), 'utf8'),
  );
  for (const [name, source] of Object.entries({ samples: sampleRig, orders: orderRig })) {
    const folder = join(root, 'design', name);
    mkdirSync(folder, { recursive: true });
    const play = source(false),
      pause = source(false),
      fallback = source(true),
      reboot = source(true),
      steady = source(false);
    const data = new Float32Array(trace.length * 800);
    const fixed = new Float32Array(48000 * 8);
    let gear = 1,
      energy = 0;
    for (let i = 0; i < trace.length; i++) {
      const row = trace[i]!;
      if (i === 574) {
        for (let k = 0; k < 9600; k++) assert.equal(pause(row[6]!, row[8]!, false, true), 0);
      }
      for (let k = 0; k < 400; k++) {
        const sample = i * 400 + k;
        const cut = gear !== row[5] && k === 0;
        const x = play(row[6]!, row[8]!, cut, false);
        assert.equal(pause(row[6]!, row[8]!, cut, false), x);
        const dry = fallback(row[6]!, row[8]!, cut, false);
        assert.equal(reboot(row[6]!, row[8]!, cut, false), dry);
        energy += dry * dry;
        data[sample * 2] = data[sample * 2 + 1] = x;
        fixed[sample] = steady(4000, i >= 480 && i < 720 ? 0 : 1, false, false);
      }
      gear = row[5]!;
    }
    assert(energy > 100);
    writeFileSync(join(folder, id + '.pcm'), Buffer.from(data.buffer));
    if (id === 'r32') {
      writeFileSync(join(folder, 'fixed.pcm'), Buffer.from(fixed.buffer));
      writeFileSync(
        join(folder, 'recovery.json'),
        JSON.stringify({
          holdSamples: 9600,
          restart: trace.length * 400,
          dryRMS: Math.sqrt(energy / fixed.length),
        }),
      );
    }
  }
}

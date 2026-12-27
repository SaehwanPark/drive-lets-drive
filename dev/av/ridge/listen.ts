import { session } from '../cars/browser';
import type { crossing } from './echo';
import { randomInt, createHash } from 'node:crypto';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
const root = process.argv[2]!;
const up = process.argv[3] === 'up';
const first = randomInt(2);
mkdirSync(root, { recursive: true });
await session('ridge', async (open) => {
  const page = await open();
  for (const plan of (up ? ['pair'] : ['old', 'face', 'pair']) as Parameters<
    typeof crossing
  >[0][]) {
    const { raw, events } = await page.evaluate(
      async ({ src, plan, up }): ReturnType<typeof crossing> =>
        (await import(src)).crossing(plan, up),
      { src: '/dev/av/ridge/echo.ts', plan, up },
    );
    const data = Buffer.from(raw, 'base64');
    const samples = new Float32Array(data.buffer, data.byteOffset, data.byteLength / 4);
    let peak = 0,
      minEnergy = Infinity;
    const ear = [0, 0];
    for (let start = 0; start < samples.length; start += 4800) {
      let energy = 0;
      for (let j = start; j < start + 4800; j++) {
        const value = samples[j]!;
        peak = Math.max(peak, Math.abs(value));
        energy += value ** 2;
        if (j >= (up ? 2.05 : 3.55) * 96000 && j < (up ? 2.45 : 3.95) * 96000)
          ear[j % 2] = ear[j % 2]! + value ** 2;
      }
      if (start >= 19200) minEnergy = Math.min(minEnergy, energy / 4800);
    }
    const db = 10 * Math.log10(ear[1]! / ear[0]!);
    assert(Number.isFinite(peak) && minEnergy > 0 && peak < 1, 'signal ' + peak + ' ' + minEnergy);
    const file = up ? 'reverse' : plan === 'old' ? plan : (plan === 'face') === !!first ? 'X' : 'Y';
    writeFileSync(
      join(root, file + '.json'),
      JSON.stringify(
        {
          plan,
          up,
          peak,
          minEnergy,
          db,
          events,
          sha256: createHash('sha256').update(data).digest('hex'),
        },
        null,
        2,
      ) + '\n',
    );
    execFileSync(
      'ffmpeg',
      [
        '-v',
        'error',
        '-y',
        '-f',
        'f32le',
        '-ar',
        '48000',
        '-ac',
        '2',
        '-i',
        'pipe:0',
        '-c:a',
        'pcm_f32le',
        join(root, file + '.wav'),
      ],
      { input: data },
    );
  }
  await page.close();
});

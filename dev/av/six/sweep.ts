import { Inertia, Collector } from './outlet';
import { writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
const folder = process.argv[2]!;
const plans = JSON.parse(readFileSync(join(folder, 'comparison.json'), 'utf8'));
const data = [];
for (const Variant of [Inertia, Collector]) {
  const motor = new Variant(48000, false);
  const trace = [];
  for (const rpm of [4000, 4800, 5200, 6000, 6500, 6000, 5200, 4800, 4000]) {
    const gas: number = trace.length >= 5 ? 0 : 1;
    let lo = 0,
      hi = 0,
      ls = 0,
      hs = 0,
      prev = 0,
      peak = 0;
    for (let i = 0; i < 24000; i++) {
      motor.sample(rpm, gas, gas, 0);
      const y = motor.exhaust + 0.65 * motor.engine;
      peak = Math.max(peak, Math.abs(y - prev));
      prev = y;
      if (i < 9600) continue;
      const angle = (Math.PI * rpm * i) / 20 / 48000;
      lo += Math.cos(angle) * y;
      ls += Math.sin(angle) * y;
      hi += Math.cos(2 * angle) * y;
      hs += Math.sin(2 * angle) * y;
    }
    trace.push({ rpm, gas, peak, ratio: 20 * Math.log10(Math.hypot(lo, ls) / Math.hypot(hi, hs)) });
  }
  data.push(trace);
}
writeFileSync(join(folder, 'sweep.json'), JSON.stringify(data));
for (const i of plans[0].xy)
  console.log(
    data[i]!.map((p) => p.ratio.toFixed(1)),
    Math.max(...data[i]!.map((p) => p.peak)),
  );

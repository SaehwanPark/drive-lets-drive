import { directional } from './directional';
import { duration } from './duration';
import { score } from './score';
import { route } from './input';
import { join } from 'node:path';
import { writeFileSync } from 'node:fs';
const dir = process.argv[2]!;
const frames = score(route(dir));
for (const build of [directional, duration]) {
  const synth = build();
  const out = new Float32Array(frames.length * 800);
  frames.forEach((frame, i) => synth(frame, out, i * 400));
  writeFileSync(join(dir, build.name + '.f32'), out);
}

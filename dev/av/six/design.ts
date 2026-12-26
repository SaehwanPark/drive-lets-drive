import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { branches } from './branches';
import { flow } from './flow';
const root = process.argv[2]!;
for (const id of ['r32', 'nsx']) {
  const { trace }: { trace: number[][] } = JSON.parse(
    readFileSync(join(root, 'base', id + '.json'), 'utf8'),
  );
  for (const [name, make] of Object.entries({ branches, flow })) {
    const out = join(root, 'design', name);
    mkdirSync(out, { recursive: true });
    const render = make(id === 'nsx'),
      constant = make(id === 'nsx');
    const data = new Float32Array(trace.length * 800);
    const held = new Float32Array(trace.length * 400);
    let gear = 1,
      cut = 0;
    for (const row of trace) {
      if (gear !== row[5]) cut = 6;
      gear = row[5]!;
      for (let j = 0; j < 400; j++) {
        const i = (row[0]! - 1) * 400 + j;
        data[i * 2] = data[i * 2 + 1] = render(row[6]!, cut ? 0 : row[8]!);
        held[i] = constant(4000, i >= 192000 && i < 288000 ? 0 : 1);
      }
      if (cut) cut--;
    }
    writeFileSync(join(out, id + '.pcm'), data);
    writeFileSync(join(out, id === 'r32' ? 'fixed.pcm' : 'v.pcm'), held);
  }
}

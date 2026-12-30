// Read only the archived numbers. No game imports, simulator or browser.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';

const dir = 'docs/data/drive/79d-one/';
const sha = (b: Uint8Array) => createHash('sha256').update(b).digest('hex');
const digest = (a: number[]) => sha(new Uint8Array(new Float64Array(a).buffer));
const read = (name: string) => readFileSync(dir + name);
const sums = read('SHA256SUMS').toString().trim().split('\n');
assert.equal(sums.length, 7);
for (const line of sums) {
  const [expected, file] = line.split('  ');
  assert.equal(sha(read(file!)), expected);
}
interface Run {
  pack: { file: string; sha256: string };
  motionSha256: string;
  inputSha256: string;
  initial: number;
  mechanical: number;
  columns: string[];
  stats: {
    ticks: number;
    firstService: number;
    serviceKWh: number;
    wheelKWh: number;
    regenKWh: number;
  };
}
const game: Run & { controls: number[][] } = JSON.parse(read('game.json').toString());
const {
  room,
  full,
  storedKWh,
}: { room: Run; full: Run & { addedKWh: number }; storedKWh: number } = JSON.parse(
  read('comparison.json').toString(),
);
const tape: number[] = [];
for (const [end, ...input] of game.controls) {
  assert(input.length === 5 && end! > tape.length / 5 && end! <= game.stats.ticks);
  while (tape.length < end! * 5) tape.push(...input);
}
assert.equal(digest(tape), game.inputSha256);
const ratios = [12.803, 9.267, 7.058, 5.581, 4.562, 3.878, 3.435];
const eta = 0.953,
  radius = 0.348,
  step = 1 / 432000;
const close = (x: number, y: number) => assert(Math.abs(x - y) < 1e-9, String(x) + ' vs ' + y);

function verify(run: Run, added: number) {
  const bytes = read(run.pack.file);
  assert.equal(sha(bytes), run.pack.sha256);
  const [head, ...lines] = gunzipSync(bytes).toString().trim().split('\n');
  assert.equal(head, game.columns.join(','));
  assert.equal(lines.length, game.stats.ticks);
  const motion: number[] = [];
  const fields = new Map(game.columns.map((key, i) => [key, i]));
  const gas = fields.get('gas')!;
  let pack = 8.4,
    supplied = 0,
    recovered = 0,
    wheel = 0,
    regen = 0,
    service = 0,
    rejected = 0,
    zeroLoad = 0;
  close(run.initial, pack);
  for (const [i, line] of lines.entries()) {
    const row = line.split(',').map(Number);
    assert(row.length === fields.size && row.every(Number.isFinite));
    const v = (key: string) => row[fields.get(key)!]!;
    const tick = i + 1;
    assert.equal(v('tick'), tick);
    assert.deepEqual(row.slice(gas, gas + 5), tape.slice(5 * i, 5 * i + 5));
    motion.push(...row.slice(0, game.mechanical));
    assert(v('grounded') === 4 && !v('collisions') && !v('fault'));
    const ratio = ratios[v('gear') - 1]!;
    close(v('rearNm'), (v('engineNm') + v('crankNm')) * ratio * eta);
    close(v('frontNm'), v('flNm') + v('frNm'));
    close(v('rearNm'), v('rlNm') + v('rrNm'));
    if (!v('clutch')) close(v('rearNm'), 0);
    let front = 0,
      rear = 0,
      brake = 0,
      back = 0,
      drag = 0,
      friction = 0,
      serviceN = 0,
      minLoad = Infinity;
    for (const w of ['fl', 'fr', 'rl', 'rr']) {
      const speed = v(w + 'V'),
        force = v(w + 'Drive'),
        n = v(w + 'Service');
      const recoveredN = w[0] === 'f' ? v(w + 'Regen') : 0;
      minLoad = Math.min(minLoad, v(w + 'Load'));
      assert(force >= 0 && speed >= 0 && force * radius <= v(w + 'Nm') + 1e-9);
      assert(recoveredN >= 0 && recoveredN <= n + 1e-9);
      if (recoveredN) assert(speed > 2 && recoveredN * speed * eta <= 120000 + 1e-6);
      if (w[0] === 'f') {
        assert(force * radius <= 72.5 * 18 * eta + 1e-9 && (force * speed) / eta <= 120000 + 1e-6);
        front += (force * speed) / 1000;
      } else rear += (force * speed) / 1000;
      serviceN += n;
      brake += (n * speed) / 1000;
      drag += (v(w + 'Drag') * speed) / 1000;
      back += (recoveredN * speed) / 1000;
      friction += ((n - recoveredN) * speed) / 1000;
    }
    if (minLoad === 0) zeroLoad++;
    const rearN = v('rlDrive') + v('rrDrive');
    if (v('rearNm') - rearN * radius > 1e-8) rejected++;
    const slip = (v('crankRpm') * Math.PI) / 30 - ((v('rlV') + v('rrV')) * 0.5 * ratio) / radius;
    const heat = (rearN * radius * Math.max(0, slip)) / (ratio * eta * 1000);
    close(heat, v('clutchLossKW'));
    close(front + rear, v('wheelKW'));
    close((front + rear) * (1 / eta - 1), v('gearLossKW'));
    close(front / eta, v('frontKW'));
    close(rear / eta + heat, v('engineKW') + v('crankKW'));
    close((front + rear) / eta + heat, v('outputKW'));
    assert(v('engineKW') <= 422 + 1e-9 && v('crankKW') <= 120 + 1e-9 && back <= 240 + 1e-9);
    close(serviceN, v('serviceN'));
    close(v('flRegen') + v('frRegen'), v('regenN'));
    close(serviceN, v('frictionN') + v('regenN'));
    close(drag, v('engineBrakeKW'));
    close(back, v('regenKW'));
    close(friction, v('frictionKW'));
    const motor = front / eta + v('crankKW') + v('auxKW'),
      exhaust = v('exhaustKW');
    close(motor, v('motorKW'));
    assert(exhaust <= 90 && !(exhaust && (v('auxKW') || back)) && !(back && v('outputKW')));
    if (tick === game.stats.firstService) pack += added;
    close(v('addedKWh'), tick >= game.stats.firstService ? added : 0);
    pack -= (motor * step) / 0.96;
    assert(pack >= -1e-9);
    pack += (back + exhaust) * step * 0.8;
    assert(pack <= 8.4 + 1e-9);
    supplied += motor * step;
    recovered += (back + exhaust) * step;
    close(pack, v('packKWh'));
    close(supplied, v('deliveredKWh'));
    close(recovered, v('recoveredKWh'));
    close(supplied * (1 / 0.96 - 1) + recovered * 0.2, v('lossKWh'));
    service += brake * step;
    regen += back * step;
    wheel += (front + rear) * step;
  }
  close(service, run.stats.serviceKWh);
  close(regen, run.stats.regenKWh);
  close(wheel, run.stats.wheelKWh);
  assert.equal(run.inputSha256, game.inputSha256);
  assert.equal(digest(motion), run.motionSha256);
  console.log(run.pack.file, {
    ticks: lines.length,
    zeroLoad,
    rejected,
    service,
    regen,
    wheel,
    pack,
  });
  return { motion, pack, regen };
}
const browser = verify(game, 0),
  normal = verify(room, 0),
  filled = verify(full, full.addedKWh);
assert.deepEqual(normal.motion, filled.motion);
close(filled.regen, 0);
close(normal.regen * 0.8, storedKWh);
close(normal.pack - filled.pack + full.addedKWh, storedKWh);
let peak = 0,
  field = '',
  differences = 0;
assert.equal(browser.motion.length, normal.motion.length);
for (const [i, x] of browser.motion.entries()) {
  const difference = Math.abs(x - normal.motion[i]!);
  if (difference > 0) differences++;
  if (difference > peak) {
    peak = difference;
    field = game.columns[i % game.mechanical]!;
  }
}
assert(peak < 1e-9);
console.log({ storedKWh, differences, peak, field, matchedControls: room.motionSha256 });

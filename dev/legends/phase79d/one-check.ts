// Read only the archived numbers. No game imports, simulator or browser.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { sprintEnvelope, verifySprint, verifySprintWheel } from './sprint-check.ts';

import { checkRear } from './lock-check.ts';

const impulse = process.argv.includes('--impulse');
if (impulse) assert(process.argv.includes('--one') !== process.argv.includes('--evo'));
const lock = process.argv.includes('--lock') || (impulse && process.argv.includes('--evo'));
const contact = lock || process.argv.includes('--contact');
const evo = contact || process.argv.includes('--evo');
const launch = impulse || evo || process.argv.includes('--launch');
const dir = impulse
  ? 'docs/data/drive/79d-impulse/' + (evo ? 'evo/' : 'one/')
  : lock
    ? 'docs/data/drive/79d-evo-lock/'
    : contact
      ? 'docs/data/drive/79d-evo-contact/'
      : evo
        ? 'docs/data/drive/79d-evo/'
        : launch
          ? 'docs/data/drive/79d-one-launch/'
          : 'docs/data/drive/79d-one/';
const sha = (b: Uint8Array) => createHash('sha256').update(b).digest('hex');
const digest = (a: number[]) => sha(new Uint8Array(new Float64Array(a).buffer));
const read = (name: string) => readFileSync(dir + name);
const sums = read('SHA256SUMS').toString().trim().split('\n');
assert.equal(sums.length, evo && !contact ? 10 : launch ? 9 : 7);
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
    ungrounded: number;
    zeroLoadTicks?: number;
    serviceNs: number;
    regenNs: number;
    frictionNs: number;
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
const ratios = evo
  ? [2.779, 1.996, 1.571, 1.28, 1.072, 0.916, 0.808].map((x) => x * 3.85)
  : [12.803, 9.267, 7.058, 5.581, 4.562, 3.878, 3.435];
const eta = evo ? 0.965 : 0.953,
  radius = evo ? 0.355 : 0.348,
  capacity = evo ? 6 : 8.4,
  efficiency = evo ? 0.965 : 0.96,
  recovery = evo ? 0.855 : 0.8,
  step = 1 / 432000;
const close = (x: number, y: number) => assert(Math.abs(x - y) < 1e-9, String(x) + ' vs ' + y);

// Only the straight and menu P16 samples. All their measured angles
// are on the sine rise, so the desired force can be recovered directly.
function checkImpulse(v: (k: string) => number, w: string) {
  const get = (k: string) => v(w + k);
  const speed = get('V'),
    u = get('Vlat'),
    angle = get('Angle'),
    demand = get('Demand');
  const peak = get('Peak'),
    fy = get('Fy'),
    response = get('Response');
  const start = evo ? 0.075 : 0.08,
    stiffness = evo ? 1.52 : 1.43;
  close(angle, Math.atan2(u, Math.max(1.35, Math.abs(speed))));
  assert(Math.abs(demand) <= Math.abs(angle) && demand * angle >= 0);
  assert(Math.abs(angle) * stiffness <= start);
  const fraction = (Math.abs(demand) * stiffness) / start;
  close(get('Grip'), peak * Math.cos(1.48 * fraction));
  if (!peak) {
    assert(!fy && !get('Fx'));
    return;
  }
  const scale = Math.min(1, Math.hypot(u, speed) / 1.1);
  const original = peak * Math.sin((((Math.abs(angle) * stiffness) / start) * Math.PI) / 2);
  const expected = scale ? Math.min(original, (Math.abs(u) * 120) / (response * scale)) : original;
  assert(response > 0 && fy * u <= 0);
  close(peak * Math.sin((fraction * Math.PI) / 2), expected);
  assert(Math.abs(fy) <= expected * scale + 1e-9);
  if (evo && w[0] === 'r') close(get('RawLat'), -Math.sign(angle) * expected);
}

function verify(run: Run, added: number, flat = false) {
  const inputs = flat
    ? Array.from({ length: run.stats.ticks }, () => [1, 0, 0, 0, 100]).flat()
    : tape;
  assert.deepEqual(run.columns, game.columns);
  assert.equal(run.mechanical, game.mechanical);
  assert.equal(digest(inputs), run.inputSha256);
  const omega = [0, 0];
  const lastSlip = new Map<string, number>();
  let lastYaw = 0,
    lastLateral = 0,
    yawFlips = 0,
    rearFlips = 0;
  const stroke = contact ? Array<number>(4).fill((949 * 9.81) / 4 / 248000) : undefined;
  const speeds: number[] = [];
  const bytes = read(run.pack.file);
  assert.equal(sha(bytes), run.pack.sha256);
  const [head, ...lines] = gunzipSync(bytes).toString().trim().split('\n');
  assert.equal(head, game.columns.join(','));
  assert.equal(lines.length, run.stats.ticks);
  const motion: number[] = [];
  const fields = new Map(game.columns.map((key, i) => [key, i]));
  const gas = fields.get('gas')!;
  let pack = capacity,
    serviceNs = 0,
    regenNs = 0,
    frictionNs = 0,
    ungrounded = 0,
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
    if (evo && flat && tick >= 16 && tick <= 70) {
      assert(!v('steer') && !v('steerRad'));
      const front = v('flFy') + v('frFy'),
        rear = v('rlFy') + v('rrFy');
      if (lastYaw * v('yaw') < 0) yawFlips++;
      if (lastLateral * rear < 0) rearFlips++;
      if (tick === 40) {
        const moment = impulse
          ? v('lateralNm') + v('longitudinalNm')
          : -1.492 * front + 1.448 * rear + 0.798 * (v('frFx') + v('rrFx') - v('flFx') - v('rlFx'));
        console.log('Flat launch tick 40', {
          moment,
          estimate: moment / (120 * 1811.2833122471116),
          delta: v('yaw') - lastYaw,
        });
      }
      lastYaw = v('yaw');
      lastLateral = rear;
      if (tick === 70) console.log('Flat launch 16–70', { yawFlips, rearFlips });
    }
    assert.deepEqual(row.slice(gas, gas + 5), inputs.slice(5 * i, 5 * i + 5));
    speeds.push(v('speed'));
    motion.push(...row.slice(0, game.mechanical));
    assert((evo || v('grounded') === 4) && !v('collisions') && !v('fault'));
    if (v('grounded') < 4) ungrounded++;
    const ratio = ratios[v('gear') - 1]!;
    close(v('rearNm'), (v('engineNm') + v('crankNm')) * ratio * eta);
    close(v('frontNm'), v('flNm') + v('frNm'));
    close(v('rearNm'), v('rlNm') + v('rrNm'));
    if (!v('clutch')) close(v('rearNm'), 0);
    let front = 0,
      rear = 0,
      frontSlip = 0,
      rearSlip = 0,
      brake = 0,
      back = 0,
      drag = 0,
      friction = 0,
      serviceN = 0,
      minLoad = Infinity;
    for (const w of ['fl', 'fr', 'rl', 'rr']) {
      if (impulse) checkImpulse(v, w);
      const speed = v(w + 'V'),
        force = v(w + 'Drive'),
        n = v(w + 'Service');
      const recoveredN = w[0] === 'f' ? v(w + 'Regen') : 0;
      minLoad = Math.min(minLoad, v(w + 'Load'));
      // The second tick can have a small negative contact velocity while
      // the chassis settles. Only positive propulsion earns wheel work.
      const rotor = lock && w[0] === 'r';
      if (!rotor) assert(force >= 0 && force * radius <= v(w + 'Nm') + 1e-9);
      if (speed < 0) assert(launch && tick === 2 && speed > -0.01 && n === 0);
      const tread = launch ? v(w + 'Tread') : speed;
      if (evo) verifySprintWheel(v, w, rotor);
      else if (launch) {
        const load = v(w + 'Load'),
          mu =
            1.855 *
            Math.min(1.18, Math.max(0.72, 1 - (load - 4300) * 0.000011)) *
            (w[0] === 'f' ? 0.97 : 1.03);
        const peak = mu * load,
          limit = Math.min(v(w + 'Grip'), (peak * 0.95 * 0.075) / 0.12);
        close(v(w + 'Peak'), peak);
        close(v(w + 'Limit'), limit);
        assert(force <= limit + 1e-9 && Math.hypot(v(w + 'Fx'), v(w + 'Fy')) <= peak + 1e-9);
        const pulling =
          speed > 0 && v('pedal') > 0 && limit > 0 && (w[0] === 'f' || v('clutch') > 0);
        close(tread, speed * (1 + (pulling ? (lastSlip.get(w) ?? 0) : 0)));
        const kappa = peak > 0 && speed >= 0 ? (force * 0.12) / (0.95 * peak) : 0;
        close(v(w + 'Slip'), kappa);
        lastSlip.set(w, kappa);
        if (!load) assert(!v(w + 'Support') && !force && !n);
      }
      const power = (force * Math.max(0, speed)) / 1000;
      const lost = (force * Math.max(0, tread - speed)) / 1000;
      assert(recoveredN >= 0 && recoveredN <= n + 1e-9);
      if (recoveredN) assert(speed > 2 && (evo || recoveredN * speed * eta <= 120000 + 1e-6));
      if (w[0] === 'f') {
        if (!evo)
          assert(
            force * radius <= 72.5 * 18 * eta + 1e-9 &&
              (force * Math.abs(tread)) / eta <= 120000 + 1e-6,
          );
        front += power;
        frontSlip += lost;
      } else {
        rear += rotor ? (v(w + 'Fx') * speed) / 1000 : power;
        rearSlip += rotor ? (v(w + 'Fx') * (tread - speed)) / 1000 : lost;
      }
      serviceN += n;
      const brakeSpeed = rotor ? Math.abs(tread) : speed;
      brake += (n * brakeSpeed) / 1000;
      drag += (v(w + 'Drag') * brakeSpeed) / 1000;
      back += (recoveredN * speed) / 1000;
      friction += ((n - recoveredN) * brakeSpeed) / 1000;
    }
    if (minLoad === 0) zeroLoad++;
    const rearN = v('rlDrive') + v('rrDrive');
    if (!lock && v('rearNm') - rearN * radius > 1e-8) rejected++;
    const shaft = launch ? 'Tread' : 'V';
    const slip =
      (v('crankRpm') * Math.PI) / 30 -
      ((Math.abs(v('rl' + shaft)) + Math.abs(v('rr' + shaft))) * 0.5 * ratio) / radius;
    if (launch) {
      close(frontSlip, v('frontSlipKW'));
      close(rearSlip, v('rearSlipKW'));
    }
    const rotorKW = lock ? checkRear(v, omega, ratio, impulse) : 0;
    const shaftKW = rear + rearSlip + rotorKW;
    if (lock) close(shaftKW, (v('rearNm') * v('carrierRadS')) / 1000);
    const heat = ((lock ? v('rearNm') : rearN * radius) * Math.max(0, slip)) / (ratio * eta * 1000);
    close(heat, v('clutchLossKW'));
    close(front + rear, v('wheelKW'));
    const frontInput = (front + frontSlip) / eta,
      rearInput = shaftKW / eta + heat;
    close((front + frontSlip + shaftKW) * (1 / eta - 1), v('gearLossKW'));
    close(frontInput, v('frontKW'));
    close(rearInput, v('engineKW') + v('crankKW'));
    close(frontInput + rearInput, v('outputKW'));
    if (!evo)
      assert(v('engineKW') <= 422 + 1e-9 && v('crankKW') <= 120 + 1e-9 && back <= 240 + 1e-9);
    close(serviceN, v('serviceN'));
    close(v('flRegen') + v('frRegen'), v('regenN'));
    close(serviceN, v('frictionN') + v('regenN'));
    close(drag, v('engineBrakeKW'));
    close(back, v('regenKW'));
    close(friction, v('frictionKW'));
    const motor = frontInput + v('crankKW') + v('auxKW'),
      exhaust = v('exhaustKW');
    close(motor, v('motorKW'));
    assert(exhaust <= 90 && !(exhaust && (v('auxKW') || back)) && !(back && v('outputKW')));
    if (tick === run.stats.firstService) pack += added;
    close(v('addedKWh'), tick >= run.stats.firstService ? added : 0);
    if (evo) verifySprint(v, pack, stroke, lock);
    pack -= (motor * step) / efficiency;
    assert(pack >= -1e-9);
    pack += (back + exhaust) * step * recovery;
    assert(pack <= capacity + 1e-9);
    supplied += motor * step;
    recovered += (back + exhaust) * step;
    close(pack, v('packKWh'));
    close(supplied, v('deliveredKWh'));
    close(recovered, v('recoveredKWh'));
    close(supplied * (1 / efficiency - 1) + recovered * (1 - recovery), v('lossKWh'));
    serviceNs += serviceN / 120;
    regenNs += (v('flRegen') + v('frRegen')) / 120;
    frictionNs += (serviceN - v('regenN')) / 120;
    service += brake * step;
    regen += back * step;
    wheel += (front + rear) * step;
  }
  if (evo) {
    assert.equal(ungrounded, run.stats.ungrounded);
    assert.equal(zeroLoad, run.stats.zeroLoadTicks);
    close(serviceNs, run.stats.serviceNs);
    close(regenNs, run.stats.regenNs);
    close(frictionNs, run.stats.frictionNs);
  }
  close(service, run.stats.serviceKWh);
  close(regen, run.stats.regenKWh);
  close(wheel, run.stats.wheelKWh);
  assert.equal(digest(motion), run.motionSha256);
  console.log(run.pack.file, {
    ticks: lines.length,
    ungrounded,
    serviceNs,
    zeroLoad,
    ...(lock ? {} : { rejected }),
    service,
    regen,
    wheel,
    pack,
  });
  return { motion, pack, regen, speeds };
}
if (launch) {
  const straight: Run & { crossings: { tick: number; kmh: number; elapsed: number }[] } =
    JSON.parse(read('launch.json').toString());
  const { speeds } = verify(straight, 0, true);
  if (!lock || impulse) {
    assert.deepEqual(
      straight.crossings.map((c) => c.kmh),
      [100, 200],
    );
    for (const c of straight.crossings) {
      const i = speeds.findIndex((x) => x >= c.kmh),
        prior = speeds[i - 1]!;
      assert.equal(i + 1, c.tick);
      close((i + (c.kmh - prior) / (speeds[i]! - prior)) / 120, c.elapsed);
      console.log(c.kmh, 'km/h', c.elapsed, 'seconds');
    }
  }
  if (evo) assert.equal(speeds.length, 720);
  else assert.equal(straight.crossings[1]!.tick, speeds.length);
}
const browser = verify(game, 0),
  normal = verify(room, 0),
  filled = verify(full, full.addedKWh);
assert.deepEqual(normal.motion, filled.motion);
close(filled.regen, 0);
close(normal.regen * recovery, storedKWh);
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
if (evo && !lock) sprintEnvelope();

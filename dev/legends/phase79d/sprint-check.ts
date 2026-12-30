// Archive-only calculation. No live presets, implementation or simulator imports.
import assert from 'node:assert/strict';

type Read = (k: string) => number;
const close = (a: number, b: number) => assert(Math.abs(a - b) < 1e-9, String(a) + ' vs ' + b);
const eta = 0.965,
  radius = 0.355,
  reduction = 14.8,
  frontKW = 440 * 0.73549875,
  rearKW = 720 * 0.73549875;

export function verifySprintWheel(v: Read, w: string, rotor = false) {
  const load = v(w + 'Load');
  const mu = 2.46 * Math.min(1.18, Math.max(0.72, 1 - (load - 3000) * 0.000012));
  const peak = load * mu * (w[0] === 'f' ? 0.975 : 1.025);
  const limit = Math.min(v(w + 'Grip'), 0.95 * peak);
  const request = v(w + 'Nm') / radius;
  close(peak, v(w + 'Peak'));
  close(limit, v(w + 'Limit'));
  assert(Math.hypot(v(w + 'Fx'), v(w + 'Fy')) <= peak + 1e-9);
  if (!rotor) {
    assert(request >= 0 && request <= limit + 1e-9);
    const kappa = peak > 0 ? (request * 0.12) / (0.95 * peak) : 0;
    close(v(w + 'Slip'), kappa);
    close(v(w + 'Tread'), v(w + 'V') * (1 + kappa));
  }
  assert(v(w + 'BrakeTarget') >= 0 && v(w + 'Service') <= v(w + 'BrakeTarget') + 1e-9);
  if (!load) assert(!v(w + 'Support') && !v(w + 'Drive') && !v(w + 'Service'));
}

// Independently balance the two sides, including any free-rebound phase.
// Use the previous logged strut position, never the derivative of ray length.
function verifyRide(v: Read, prev: number[], lock: boolean) {
  const names = ['fl', 'fr', 'rl', 'rr'];
  let hits = 0;
  for (const [i, w] of names.entries()) {
    const hit = v(w + 'Hit'),
      d = v(w + 'Travel'),
      x = v(w + 'Stroke'),
      length = v(w + 'Length'),
      load = v(w + 'Load'),
      support = v(w + 'Support');
    assert(hit === 0 || hit === 1);
    hits += hit;
    assert(d >= 0 && d <= 0.139 && x >= 0 && x <= (0.139 * 320) / 568);
    if (hit) {
      assert(length <= 0.159 && Math.abs(d + length - 0.159) <= 0.002);
      close(v(w + 'Compression'), x / 0.139);
    } else assert(length === 0.159 && !d && !support);
    const speed = (x - prev[i]!) * 120;
    const spring = x * 248000 + speed * (speed < 0 ? 8960 : 7350);
    const bar = (i < 2 ? 24000 : 21000) * (x - v(names[i ^ 1]! + 'Stroke'));
    close(v(w + 'Spring'), spring);
    close(support, 320000 * Math.max(0, d - x));
    close(support, spring + bar);
    assert(load >= 0.35 * support && load <= 1.75 * support);
    if (!support) {
      if (!lock || i < 2) assert(!v(w + 'Nm'));
      assert(!v(w + 'Fx') && !v(w + 'Fy'));
    }
    prev[i] = x;
  }
  assert.equal(hits, v('grounded'));
}

export function verifySprint(v: Read, pack: number, stroke?: number[], lock = false) {
  const f = v('flBrakeTarget'),
    g = v('frBrakeTarget'),
    r = v('rlBrakeTarget'),
    s = v('rrBrakeTarget');
  const demand = 55100 * v('service');
  close(f + g, demand * 0.564);
  close(r + s, demand * 0.436);
  close((f - g + (r - s)) * 0.798, v('brakeYawNm'));
  assert(Math.abs(v('brakeYawNm')) <= Math.abs(v('brakeYawRequestNm')) + 1e-9);
  assert(!v('crankNm') && !v('crankKW') && !v('auxKW'));
  close(v('flNm'), v('frNm'));
  if (!lock) close(v('rlNm'), v('rrNm'));
  close(v('flRegen'), v('frRegen'));
  if (stroke) verifyRide(v, stroke, lock);
  else if (v('grounded') < 4) {
    assert(v('grounded') === 3 && v('rrLength') === 0.159);
    assert(!v('rrLoad') && !v('rearNm') && !v('engineKW'));
  }
  const rotor = ((Math.abs(v('flTread')) + Math.abs(v('frTread'))) * reduction) / (2 * radius);
  close(v('mguRpm'), (rotor * 30) / Math.PI);
  close(v('mguNm'), v('frontNm') / (reduction * eta));
  close(v('regenTorqueNm'), (v('regenN') * radius * eta) / reduction);
  assert(v('mguRpm') <= 50000 && v('crankRpm') <= 9000);
  const boost = v('boostRequest');
  assert(boost >= 0 && boost <= 1);
  assert(v('mguNm') <= 218 * boost + 1e-9 && v('regenTorqueNm') <= 218 + 1e-9);
  const front = (v('mguNm') * rotor) / 1000;
  const rear = (v('engineNm') * v('crankRpm') * Math.PI) / 30000;
  assert(v('frontKW') <= front + 1e-9 && front <= frontKW * boost + 1e-9);
  assert(v('engineKW') <= rear + 1e-9 && rear <= rearKW + 1e-9);
  assert(v('regenKW') * eta <= frontKW + 1e-9);
  // Positive front wheel work and exhaust recovery can coincide. Account
  // for discharge first, then shared room. Braking has no exhaust source.
  const room = ((6 - pack + v('frontKW') / (432000 * eta)) * 432000) / 0.855;
  const powered = lock
    ? v('rearNm') * v('carrierRadS') > 0 && v('rlFx') * v('rlV') + v('rrFx') * v('rrV') > 0
    : v('rlDrive') + v('rrDrive') > 0 && v('rlV') + v('rrV') > 0;
  const gen = powered ? (50 * v('boost') * v('engineKW')) / rearKW : 0;
  const speed = (v('flV') + v('frV')) / 2;
  const kers =
    v('flV') > 2 && v('frV') > 2
      ? Math.min(
          360,
          frontKW / eta,
          (218 * reduction * speed) / (radius * eta * 1000),
          (2 * Math.min(v('flService'), v('frService')) * speed) / 1000,
        )
      : 0;
  // The independently integrated pack is rounded at each transfer.
  assert(Math.abs(v('exhaustKW') - Math.min(gen, room)) < 1e-7);
  assert(Math.abs(v('regenKW') - Math.min(kers, room)) < 1e-7);
}

// Two published operating points. Quasi-static estimates only, with no
// vehicle steps, track model, lap target or fitted correction.
export function sprintEnvelope() {
  const mass = 949,
    g = 9.81,
    front = (1.5 - 0.052) / 2.94;
  const axes = [
    { share: front, area: 2.16, bias: 0.975, ratio: reduction, power: frontKW },
    { share: 1 - front, area: 2.07, bias: 1.025, ratio: 0.808 * 3.85, power: rearKW },
  ];
  const peak = (load: number, bias: number) =>
    load * 2.46 * bias * Math.min(1.18, Math.max(0.72, 1 - (load - 3000) * 0.000012));
  const straight = 369.4 / 3.6;
  for (const open of [true, false]) {
    const pressure = 0.6125 * straight ** 2;
    const resistanceKW = ((pressure * 1.595 * (open ? 0.73 : 1) + 138) * straight) / 1000;
    const axles = axes.map(({ share, area, bias, ratio, power }) => {
      const load = mass * g * share + pressure * area * (open ? 0.76 : 1);
      const compliance = 0.12 / (0.95 * peak(load / 2, bias));
      const ideal = (power * 1000 * eta) / (2 * straight);
      const force = (2 * ideal) / (1 + Math.sqrt(1 + 4 * compliance * ideal));
      const rpm = (straight * (1 + force * compliance) * ratio * 30) / (radius * Math.PI);
      assert(force * compliance < 0.12);
      return { rpm, roadKW: (2 * force * straight) / 1000 };
    });
    assert(axles[0]!.rpm < 50000 && axles[1]!.rpm < 9000);
    const marginKW = axles.reduce((sum, a) => sum + a.roadKW, 0) - resistanceKW;
    console.log('369.4 km/h', { open, resistanceKW, axles, marginKW });
  }
  // One feasible force budget to inspect. Split lateral transfer equally
  // between axles and charge all drag and rolling resistance to the rear.
  const pressure = 0.6125 * (260 / 3.6) ** 2;
  const lateral = mass * g * 5.5;
  const transfer = (lateral * 0.181) / (2 * 1.596);
  console.log(
    '260 km/h at 5.5 g',
    axes.map(({ share, area, bias }, i) => {
      const load = mass * g * share + pressure * area;
      const fx = i ? (pressure * 1.595 + 138) / 2 : 0;
      const available = (fz: number) => Math.sqrt(peak(fz, bias) ** 2 - fx ** 2);
      return {
        load,
        demand: lateral * share,
        upperN: available(load / 2 - transfer) + available(load / 2 + transfer),
      };
    }),
  );
}

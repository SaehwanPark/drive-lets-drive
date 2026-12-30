// Archive-only calculation. No live presets, implementation or simulator imports.
import assert from 'node:assert/strict';

type Read = (k: string) => number;
const close = (a: number, b: number) => assert(Math.abs(a - b) < 1e-9, String(a) + ' vs ' + b);
const eta = 0.965,
  radius = 0.355,
  reduction = 14.8,
  frontKW = 440 * 0.73549875,
  rearKW = 720 * 0.73549875;

export function verifySprintWheel(v: Read, w: string) {
  const load = v(w + 'Load');
  const mu = 2.46 * Math.min(1.18, Math.max(0.72, 1 - (load - 3000) * 0.000012));
  const peak = load * mu * (w[0] === 'f' ? 0.975 : 1.025);
  const limit = Math.min(v(w + 'Grip'), 0.95 * peak);
  const request = v(w + 'Nm') / radius;
  close(peak, v(w + 'Peak'));
  close(limit, v(w + 'Limit'));
  assert(request >= 0 && request <= limit + 1e-9);
  assert(Math.hypot(v(w + 'Fx'), v(w + 'Fy')) <= peak + 1e-9);
  const kappa = peak > 0 ? (request * 0.12) / (0.95 * peak) : 0;
  close(v(w + 'Slip'), kappa);
  close(v(w + 'Tread'), v(w + 'V') * (1 + kappa));
  assert(v(w + 'BrakeTarget') >= 0 && v(w + 'Service') <= v(w + 'BrakeTarget') + 1e-9);
  if (!load) assert(!v(w + 'Support') && !v(w + 'Drive') && !v(w + 'Service'));
}

export function verifySprint(v: Read, pack: number) {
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
  close(v('rlNm'), v('rrNm'));
  close(v('flRegen'), v('frRegen'));
  if (v('grounded') < 4) {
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
  const gen =
    v('rlDrive') + v('rrDrive') > 0 && v('rlV') + v('rrV') > 0
      ? (50 * v('boost') * v('engineKW')) / rearKW
      : 0;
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

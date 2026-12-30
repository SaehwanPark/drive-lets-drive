// P15 and P16 archives. Reconstruct forces and work from wheel speeds and
// contact samples without the differential, renderer or live car model.
import assert from 'node:assert/strict';

type Read = (key: string) => number;
const close = (x: number, y: number) => assert(Math.abs(x - y) < 1e-9, String(x) + ' vs ' + y);
const r = 0.355,
  j = 1.2,
  rate = 120;

export function checkRear(v: Read, prior: number[], ratio: number, impulse = false) {
  const torque = v('rearNm'),
    lock = v('lockNm'),
    relative = v('rrOmega') - v('rlOmega');
  const cap = Math.max(90, Math.abs(torque) * 0.185, 0.52 * r * Math.min(v('rlDrag'), v('rrDrag')));
  close(v('lockCapNm'), cap);
  assert(Math.abs(lock) <= cap + 1e-9 && lock * relative >= -1e-9);
  if (Math.abs(relative) > 1e-9) close(lock, Math.sign(relative) * cap);
  close(v('lockKW'), (lock * relative) / 1000);
  close(v('carrierRadS'), (v('rlOmega') + v('rrOmega')) / 2);
  assert((v('carrierRadS') * ratio * 30) / Math.PI <= v('crankRpm') + 1e-9);
  assert(v('engineKW') <= 529.5591 * v('clutch') * v('pedal') * v('tcsFactor') + 1e-9);
  assert(Math.abs(torque) <= r * (v('rlCap') + v('rrCap')) + 1e-9);
  if (!v('rlLoad') && !v('rrLoad')) close(torque, 0);

  let inertia = 0,
    integration = 0,
    discs = 0,
    rolling = 0,
    hand = 0;
  for (const [i, w] of ['rl', 'rr'].entries()) {
    const get = (key: string) => v(w + key);
    const omega = get('Omega'),
      delta = omega - prior[i]!,
      tread = omega * r;
    const speed = get('V'),
      lat = get('Vlat'),
      fx = get('Fx'),
      fy = get('Fy'),
      peak = get('Peak');
    const lim = get('Limit'),
      raw = get('RawLat');
    close(get('Prev'), prior[i]!);
    close(get('Tread'), tread);
    close(get('Nm'), torque / 2 + (i ? -lock : lock));
    close(j * rate * delta, get('Nm') - get('ResistNm') - fx * r);
    const disc = (get('Service') + get('Drag')) * Math.abs(tread);
    const loss = get('Rolling') * Math.abs(tread),
      slide = get('Hand') * Math.abs(tread);
    close((get('ResistNm') * omega) / 1000, (disc + loss + slide) / 1000);
    close(get('Drive'), Math.max(0, fx)); // Forward-only tape.
    assert(speed >= 0 && fx * (tread - speed) >= -1e-9 && fy * lat <= 1e-9);
    const slip = peak ? (tread - speed) / Math.max(1.35, speed) : 0;
    close(get('Slip'), slip);
    close(
      get('Grip'),
      peak *
        Math.cos(1.48 * Math.min(1, (Math.abs(get(impulse ? 'Demand' : 'Angle')) * 1.52) / 0.075)),
    );
    const budget = Math.hypot(lim, raw) > peak ? (peak * lim) / Math.hypot(lim, raw) : lim;
    close(get('Cap'), budget);
    close(fx, Math.sign(slip) * Math.min(budget, (0.95 * peak * Math.abs(slip)) / 0.12));
    const scale =
      Math.max(Math.abs(speed), Math.abs(lat)) >= 1.1
        ? 1
        : Math.min(1, Math.hypot(speed, lat) / 1.1);
    close(
      fy,
      Math.sign(raw) * Math.min(Math.abs(raw), Math.sqrt(Math.max(0, peak ** 2 - fx ** 2))) * scale,
    );
    if (!get('Load')) assert(!fx && !fy && !get('Drive') && !get('Service'));
    inertia += (j * rate * (omega ** 2 - prior[i]! ** 2)) / 2000;
    integration += (j * rate * delta ** 2) / 2000;
    discs += disc / 1000;
    rolling += loss / 1000;
    hand += slide / 1000;
    prior[i] = omega;
  }
  close(v('inertiaKW'), inertia);
  close(v('integrationKW'), integration);
  close(v('rollingKW'), rolling);
  close(v('handKW'), hand);
  return inertia + integration + discs + rolling + hand + v('lockKW');
}
